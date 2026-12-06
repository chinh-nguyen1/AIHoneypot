import hashlib
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import source_recovery
import checkpoint as checkpoint_module
from checkpoint import Checkpoint, CheckpointWriteError, load_checkpoint, write_checkpoint
from inbox_consumer import ConsumerState, ConsumerStatus, _state_filename, _write_state_file
from inbox_record import create_inbox_event, inbox_event_filename
from log_watcher import DurableLogWatcher
from single_writer_lock import LockContentionError, SingleWriterLock
from source_recovery import SourceRecoveryError, recover_source_remount


class SourceRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.inbox = self.state / "inbox"
        self.consumer = self.state / "consumer"
        self.inbox.mkdir()
        self.consumer.mkdir()
        self.source = self.root / "access.log"
        self.raw = b'{"a":1}\n{"a":2}\n'
        self.source.write_bytes(self.raw)
        st = self.source.stat()
        self.actual = f"stat-v1:{st.st_dev}:{st.st_ino}"
        self.old_identity = f"stat-v1:{st.st_dev + 1}:{st.st_ino}"
        self.checkpoint = self.state / "checkpoint.json"
        self.paths = dict(source_path=self.source, checkpoint_path=self.checkpoint,
                          inbox_directory=self.inbox, consumer_state_directory=self.consumer,
                          lock_path=self.state / "watcher.lock", consumer_lock_path=self.state / "consumer.lock",
                          rejected_file_path=self.state / "rejected.jsonl", backup_directory=self.root / "backups")
        self.events = []
        offset = 0
        for raw in self.raw.splitlines(keepends=True):
            event = create_inbox_event(self.old_identity, offset, offset + len(raw), raw)
            (self.inbox / inbox_event_filename(event.ingestion_key)).write_text(event.to_json(), encoding="utf-8")
            sidecar = ConsumerState(1, event.ingestion_key, ConsumerStatus.PROCESSED, 0,
                                   datetime.now(timezone.utc).isoformat(), None, None)
            _write_state_file(self.consumer / _state_filename(event.ingestion_key), sidecar)
            self.events.append(event)
            offset += len(raw)
        self.old = Checkpoint(2, str(self.source.resolve()), self.old_identity, offset,
                              self.events[-1].ingestion_key, datetime.now(timezone.utc).isoformat(),
                              hashlib.sha256(self.raw).hexdigest())
        write_checkpoint(self.checkpoint, self.old)
        self.original_checkpoint = self.checkpoint.read_bytes()

    def assert_refused(self, **kwargs):
        with self.assertRaises((SourceRecoveryError, ValueError, OSError)):
            recover_source_remount(**{**self.paths, **kwargs}, apply=True)
        self.assertEqual(self.checkpoint.read_bytes(), self.original_checkpoint)

    def test_dry_run_does_not_change_checkpoint_or_write_backup(self):
        result = recover_source_remount(**self.paths)
        self.assertFalse(result.changed)
        self.assertEqual(result.verified_events, 2)
        self.assertEqual(self.checkpoint.read_bytes(), self.original_checkpoint)
        self.assertFalse(self.paths["backup_directory"].exists())

    def test_recovers_device_only_with_backup_and_resumes_without_replaying(self):
        self.source.write_bytes(self.raw + b'{"a":3}\n')
        old_inbox = {p.name: p.read_bytes() for p in self.inbox.iterdir()}
        result = recover_source_remount(**self.paths, apply=True)
        self.assertTrue(result.changed)
        self.assertEqual(load_checkpoint(result.backup_path), self.old)
        current = load_checkpoint(self.checkpoint)
        self.assertEqual(current.source_file_identity, self.actual)
        self.assertEqual(current.next_byte_offset, len(self.raw))
        self.assertEqual(current.source_prefix_sha256, self.old.source_prefix_sha256)
        self.assertIsNone(current.last_ingestion_key)
        with DurableLogWatcher(**{k: v for k, v in self.paths.items() if k != "backup_directory"}) as watcher:
            self.assertEqual(watcher.poll_once(), 1)
            self.assertEqual(watcher.poll_once(), 0)
        self.assertEqual(len(list(self.inbox.iterdir())), 3)
        for name, raw in old_inbox.items():
            self.assertEqual((self.inbox / name).read_bytes(), raw)

    def test_same_identity_is_an_idempotent_noop(self):
        recover_source_remount(**self.paths, apply=True)
        current = self.checkpoint.read_bytes()
        self.assertFalse(recover_source_remount(**self.paths, apply=True).changed)
        self.assertEqual(self.checkpoint.read_bytes(), current)

    def test_changed_inode_is_refused_even_when_bytes_match(self):
        new = self.root / "replacement.log"
        new.write_bytes(self.raw)
        new.replace(self.source)
        self.assert_refused()

    def test_truncated_or_modified_prefix_is_refused(self):
        for raw in (self.raw[:-1], self.raw.replace(b"1", b"9")):
            with self.subTest(raw=raw):
                self.source.write_bytes(raw)
                self.assert_refused()

    def test_checkpoint_without_lf_boundary_is_refused(self):
        raw = self.raw[:-1]
        self.source.write_bytes(raw)
        write_checkpoint(self.checkpoint, replace(self.old, next_byte_offset=len(raw),
                         last_ingestion_key=None, source_prefix_sha256=hashlib.sha256(raw).hexdigest()))
        self.original_checkpoint = self.checkpoint.read_bytes()
        self.assert_refused()

    def test_missing_inbox_event_is_refused(self):
        (self.inbox / inbox_event_filename(self.events[0].ingestion_key)).unlink()
        self.assert_refused()

    def test_from_end_history_requires_an_explicit_verified_initial_offset(self):
        first = self.events[0]
        (self.inbox / inbox_event_filename(first.ingestion_key)).unlink()
        (self.consumer / _state_filename(first.ingestion_key)).unlink()
        self.assert_refused()
        self.assert_refused(source_start_offset=1)
        result = recover_source_remount(**self.paths, apply=True, source_start_offset=first.byte_offset_end)
        self.assertEqual(result.verified_events, 1)
        self.assertEqual(result.next_byte_offset, self.old.next_byte_offset)

    def test_missing_or_pending_consumer_sidecar_is_refused(self):
        sidecar = self.consumer / _state_filename(self.events[0].ingestion_key)
        original = sidecar.read_bytes()
        sidecar.unlink()
        self.assert_refused()
        sidecar.write_bytes(original.replace(b'"PROCESSED"', b'"REJECTED"').replace(b'"reason":null', b'"reason":"test"'))
        self.assert_refused()
        sidecar.write_bytes(original.replace(b'"PROCESSED"', b'"RETRY"').replace(b'"reason":null', b'"reason":"test"')
                            .replace(b'"next_attempt_at":null', b'"next_attempt_at":"2099-01-01T00:00:00+00:00"'))
        self.assert_refused()

    def test_uncommitted_inbox_tail_is_refused(self):
        tail = b'{"a":3}\n'
        self.source.write_bytes(self.raw + tail)
        event = create_inbox_event(self.old_identity, len(self.raw), len(self.raw) + len(tail), tail)
        (self.inbox / inbox_event_filename(event.ingestion_key)).write_text(event.to_json(), encoding="utf-8")
        _write_state_file(self.consumer / _state_filename(event.ingestion_key),
                         ConsumerState(1, event.ingestion_key, ConsumerStatus.PROCESSED, 0,
                                       datetime.now(timezone.utc).isoformat(), None, None))
        self.assert_refused()

    def test_raw_inbox_corruption_or_extra_state_is_refused(self):
        event_path = self.inbox / inbox_event_filename(self.events[0].ingestion_key)
        original = event_path.read_bytes()
        event_path.write_bytes(original.replace(b'"raw_bytes_sha256":"', b'"raw_bytes_sha256":"bad'))
        self.assert_refused()
        event_path.write_bytes(original)
        (self.state / "unexpected").write_text("unverified", encoding="utf-8")
        self.assert_refused()

    def test_both_active_pipeline_locks_prevent_recovery(self):
        for key in ("lock_path", "consumer_lock_path"):
            with self.subTest(key=key), SingleWriterLock(self.paths[key], checkpoint_path=self.checkpoint, inbox_directory=self.inbox):
                with self.assertRaises(LockContentionError):
                    recover_source_remount(**self.paths, apply=True)
                self.assertEqual(self.checkpoint.read_bytes(), self.original_checkpoint)

    def test_source_change_during_validation_is_refused(self):
        original_verify = source_recovery._verify_inbox
        def corrupt(*args):
            count = original_verify(*args)
            self.source.write_bytes(self.raw.replace(b"1", b"9"))
            return count
        with patch.object(source_recovery, "_verify_inbox", side_effect=corrupt):
            self.assert_refused()

    def test_backup_inside_state_or_backup_write_failure_does_not_publish(self):
        self.assert_refused(backup_directory=self.state / "backup")
        with patch.object(source_recovery, "write_checkpoint", side_effect=OSError("backup fsync failed")):
            self.assert_refused()

    def test_checkpoint_write_failure_keeps_old_checkpoint_and_backup(self):
        def fail_checkpoint(path, value, **kwargs):
            if path == self.checkpoint:
                raise OSError("checkpoint write failed before publication")
            return write_checkpoint(path, value, **kwargs)
        with patch.object(source_recovery, "write_checkpoint", side_effect=fail_checkpoint):
            self.assert_refused()
        backups = list(self.paths["backup_directory"].glob("*.json"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(load_checkpoint(backups[0]), self.old)

    def test_new_backup_directory_sync_failure_never_changes_checkpoint(self):
        with patch.object(checkpoint_module, "_fsync_directory", side_effect=OSError("parent fsync failed")):
            self.assert_refused()

    def test_published_backup_without_directory_sync_does_not_update_checkpoint(self):
        real_sync = checkpoint_module._fsync_directory
        def sync(directory):
            if directory == self.paths["backup_directory"]:
                raise OSError("backup directory fsync failed")
            return real_sync(directory)
        with patch.object(checkpoint_module, "_fsync_directory", side_effect=sync):
            with self.assertRaises(CheckpointWriteError) as caught:
                recover_source_remount(**self.paths, apply=True)
        self.assertTrue(caught.exception.published)
        self.assertEqual(self.checkpoint.read_bytes(), self.original_checkpoint)

    def test_published_checkpoint_sync_failure_is_reported_not_success(self):
        real_sync = checkpoint_module._fsync_directory
        def sync(directory):
            if directory == self.state:
                raise OSError("checkpoint directory fsync failed")
            return real_sync(directory)
        with patch.object(checkpoint_module, "_fsync_directory", side_effect=sync):
            with self.assertRaises(CheckpointWriteError) as caught:
                recover_source_remount(**self.paths, apply=True)
        self.assertTrue(caught.exception.published)
        self.assertEqual(load_checkpoint(self.checkpoint).source_file_identity, self.actual)
        self.assertEqual(load_checkpoint(next(self.paths["backup_directory"].glob("*.json"))), self.old)

    def test_repeated_remount_accepts_verified_events_from_previous_devices(self):
        recover_source_remount(**self.paths, apply=True)
        # Model an earlier committed recovery: retained Inbox keys use the old
        # device, while the checkpoint uses a newer device and has no last key.
        write_checkpoint(self.checkpoint, replace(load_checkpoint(self.checkpoint),
                         source_file_identity=f"stat-v1:{self.source.stat().st_dev + 2}:{self.source.stat().st_ino}"))
        self.assertTrue(recover_source_remount(**self.paths, apply=True).changed)


if __name__ == "__main__":
    unittest.main()
