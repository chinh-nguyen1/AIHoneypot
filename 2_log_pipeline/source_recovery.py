"""Verified device-only remount recovery; never reset or replay source offsets."""

import argparse
import base64
import hashlib
import json
import os
import re
import stat
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

import checkpoint as checkpoint_module
from bootstrap_state import PipelineStateStatus, inspect_pipeline_state
from checkpoint import hash_source_prefix, load_checkpoint, write_checkpoint
from config import (
    CHECKPOINT_FILE_PATH, CONSUMER_LOCK_FILE_PATH, CONSUMER_STATE_DIRECTORY_PATH,
    INBOX_DIRECTORY_PATH, LOCK_FILE_PATH, LOG_FILE_PATH, REJECTED_FILE_PATH,
)
from inbox_consumer import ConsumerStatus, _state_filename, _state_from_json
from inbox_record import inbox_event_filename, inbox_event_from_json
from single_writer_lock import SingleWriterLock


class SourceRecoveryError(RuntimeError):
    """Source continuity could not be proven; leave the checkpoint unchanged."""


@dataclass(frozen=True)
class RecoveryResult:
    changed: bool
    previous_identity: str
    current_identity: str
    next_byte_offset: int
    verified_events: int = 0
    backup_path: str | None = None


def _identity_parts(identity):
    match = re.fullmatch(r"stat-v1:(\d+):([1-9]\d*)", identity)
    if not match:
        raise SourceRecoveryError("Unsupported source identity; manual review required")
    return tuple(map(int, match.groups()))


def _regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise SourceRecoveryError(f"Expected a regular non-symlink file: {path}")


def _prepare_backup_directory(path):
    missing = []
    current = path
    while not current.exists():
        missing.append(current)
        current = current.parent
    if not current.is_dir():
        raise SourceRecoveryError("Backup parent must be a directory")
    for directory in reversed(missing):
        directory.mkdir()
        checkpoint_module._fsync_directory(directory.parent)
    if not path.is_dir():
        raise SourceRecoveryError("Backup location must be a directory")
    # Also confirm an existing directory entry after an interrupted attempt.
    checkpoint_module._fsync_directory(path.parent)


def _verify_inbox(source_file, checkpoint, inbox, consumer, source_start_offset):
    events = []
    expected_sidecars = set()
    for path in inbox.iterdir():
        _regular(path)
        event = inbox_event_from_json(path.read_text(encoding="utf-8"))
        if path.name != inbox_event_filename(event.ingestion_key):
            raise SourceRecoveryError("Inbox filename does not match its ingestion key")
        if _identity_parts(event.source_file_identity)[1] != _identity_parts(checkpoint.source_file_identity)[1]:
            raise SourceRecoveryError("Inbox contains a different source inode")
        sidecar_name = _state_filename(event.ingestion_key)
        sidecar = consumer / sidecar_name
        _regular(sidecar)
        state = _state_from_json(sidecar.read_text(encoding="utf-8"), event.ingestion_key)
        if state.status is not ConsumerStatus.PROCESSED:
            raise SourceRecoveryError("Recovery requires every Inbox event to be PROCESSED")
        expected_sidecars.add(sidecar_name)
        events.append(event)
    actual_sidecars = {path.name for path in consumer.iterdir()} if consumer.exists() else set()
    if actual_sidecars != expected_sidecars:
        raise SourceRecoveryError("Inbox and consumer sidecar sets differ")
    offset = source_start_offset
    if offset:
        source_file.seek(offset - 1)
        if source_file.read(1) != b"\n":
            raise SourceRecoveryError("The explicitly configured initial offset must end after LF")
    for event in sorted(events, key=lambda item: item.byte_offset_start):
        if event.byte_offset_start != offset or event.byte_offset_end > checkpoint.next_byte_offset:
            raise SourceRecoveryError("Inbox has a gap, overlap, or uncommitted tail")
        source_file.seek(offset)
        raw = source_file.read(event.byte_offset_end - offset)
        if (raw != base64.b64decode(event.raw_record_bytes_b64, validate=True)
                or hashlib.sha256(raw).hexdigest() != event.raw_bytes_sha256):
            raise SourceRecoveryError("Inbox bytes differ from the committed source prefix")
        offset = event.byte_offset_end
    if offset != checkpoint.next_byte_offset:
        raise SourceRecoveryError("Inbox does not cover the committed range after the explicit initial offset")
    if checkpoint.last_ingestion_key and not any(event.ingestion_key == checkpoint.last_ingestion_key for event in events):
        raise SourceRecoveryError("Checkpoint last ingestion key is missing from Inbox")
    return len(events)


def recover_source_remount(
    *, source_path=LOG_FILE_PATH, checkpoint_path=CHECKPOINT_FILE_PATH,
    inbox_directory=INBOX_DIRECTORY_PATH, consumer_state_directory=CONSUMER_STATE_DIRECTORY_PATH,
    lock_path=LOCK_FILE_PATH, consumer_lock_path=CONSUMER_LOCK_FILE_PATH,
    rejected_file_path=REJECTED_FILE_PATH, backup_directory=None, apply=False, source_start_offset=0,
):
    """Accept only a device change with the same inode and proven byte history.

    The watcher remains strict. This separate operation is opt-in, holds both
    pipeline locks, preserves offset/hash and all historical Inbox/DB keys, and
    requires a durable backup outside the state tree before publication.
    """
    source, checkpoint_path = Path(source_path), Path(checkpoint_path)
    inbox, consumer = Path(inbox_directory), Path(consumer_state_directory)
    paths = dict(source_path=source, checkpoint_path=checkpoint_path, inbox_directory=inbox,
                 consumer_state_directory=consumer, lock_path=lock_path,
                 consumer_lock_path=consumer_lock_path, rejected_file_path=rejected_file_path)
    with SingleWriterLock(lock_path, checkpoint_path=checkpoint_path, inbox_directory=inbox):
        with SingleWriterLock(consumer_lock_path, checkpoint_path=checkpoint_path, inbox_directory=inbox):
            inspection = inspect_pipeline_state(**paths, watcher_lock_owned=True)
            if inspection.status not in (PipelineStateStatus.SOURCE_MISMATCH, PipelineStateStatus.BOOTSTRAPPED_V2):
                raise SourceRecoveryError(f"Cannot recover {inspection.status.value}: {'; '.join(inspection.details)}")
            old = load_checkpoint(checkpoint_path)
            if type(source_start_offset) is not int or not 0 <= source_start_offset <= old.next_byte_offset:
                raise SourceRecoveryError("Initial source offset must be an integer within the committed prefix")
            _regular(source)
            resolved_source = source.resolve(strict=True)
            if str(resolved_source) != old.source_path:
                raise SourceRecoveryError("Configured source path differs from the checkpoint")
            with source.open("rb") as source_file:
                initial = os.fstat(source_file.fileno())
                identity = f"stat-v1:{initial.st_dev}:{initial.st_ino}"
                if identity == old.source_file_identity:
                    return RecoveryResult(False, identity, identity, old.next_byte_offset)
                old_device, old_inode = _identity_parts(old.source_file_identity)
                device, inode = _identity_parts(identity)
                if inode != old_inode or device == old_device:
                    raise SourceRecoveryError("Only a device-only remount with the same inode may be recovered")

                def verify_prefix():
                    _regular(source)
                    descriptor, current = os.fstat(source_file.fileno()), source.stat()
                    for info in (descriptor, current):
                        if (not stat.S_ISREG(info.st_mode) or info.st_dev != device or info.st_ino != inode
                                or info.st_size < initial.st_size or info.st_size < old.next_byte_offset):
                            raise SourceRecoveryError("Source identity or size changed during recovery")
                    if source.resolve(strict=True) != resolved_source:
                        raise SourceRecoveryError("Source path changed during recovery")
                    digest, last_byte, _ = hash_source_prefix(source_file, old.next_byte_offset)
                    if digest != old.source_prefix_sha256 or (old.next_byte_offset and last_byte != b"\n"):
                        raise SourceRecoveryError("Committed prefix SHA-256 or LF boundary does not match")

                verify_prefix()
                count = _verify_inbox(source_file, old, inbox, consumer, source_start_offset)
                verify_prefix()
                result = RecoveryResult(False, old.source_file_identity, identity, old.next_byte_offset, count)
                if not apply:
                    return result
                if not backup_directory:
                    raise SourceRecoveryError("A separate backup directory is required before applying recovery")
                backup_root = Path(backup_directory).resolve()
                state_root = checkpoint_path.parent.resolve()
                if backup_root == state_root or state_root in backup_root.parents:
                    raise SourceRecoveryError("Backup must be outside the pipeline state directory")
                _prepare_backup_directory(backup_root)
                backup = backup_root / ("checkpoint-" + hashlib.sha256(old.to_json().encode()).hexdigest() + ".json")
                if backup.exists():
                    _regular(backup)
                    if load_checkpoint(backup) != old:
                        raise SourceRecoveryError("Existing recovery backup does not match")
                # Re-persist an identical existing backup as well, confirming its
                # directory durability after a previously interrupted attempt.
                write_checkpoint(backup, old, create_directories=False)
                if load_checkpoint(backup) != old:
                    raise SourceRecoveryError("Recovery backup verification failed")
                verify_prefix()
                new = replace(old, source_file_identity=identity, last_ingestion_key=None,
                              updated_at=datetime.now(timezone.utc).isoformat())
                write_checkpoint(checkpoint_path, new, create_directories=False)
                return replace(result, changed=True, backup_path=str(backup))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply verified recovery; otherwise only validate")
    parser.add_argument("--backup-dir", default=os.getenv("PIPELINE_RECOVERY_DIRECTORY"))
    parser.add_argument("--start-offset", type=int, default=int(os.getenv("PIPELINE_RECOVERY_START_OFFSET", "0")),
                        help="Previously verified bootstrap start offset; never infer it from a missing Inbox event")
    args = parser.parse_args()
    result = recover_source_remount(apply=args.apply, backup_directory=args.backup_dir,
                                    source_start_offset=args.start_offset)
    print(json.dumps(result.__dict__))


if __name__ == "__main__":
    main()
