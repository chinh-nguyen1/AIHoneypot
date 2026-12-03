"""Initialize a new demo pipeline without replacing existing state."""

import os
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from bootstrap_state import bootstrap_state
from config import CHECKPOINT_FILE_PATH, LOG_FILE_PATH

if os.getenv("PIPELINE_BOOTSTRAP_NEW") == "1" and not Path(CHECKPOINT_FILE_PATH).exists():
    source = Path(LOG_FILE_PATH)
    for _ in range(30):
        if source.is_file():
            break
        try:
            with urlopen("http://decoy_web/", timeout=2):
                pass
        except (URLError, TimeoutError):
            pass
        time.sleep(1)
    bootstrap_state("from-start")

os.execvpe("python", ["python", "log_watcher.py"], os.environ)
