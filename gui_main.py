"""Windowed entry for the packaged exe. Does not import or dispatch the CLI."""

from __future__ import annotations

import faulthandler
import logging
import logging.handlers
import os
import sys
import tempfile
from pathlib import Path

LOG_DIR = (
    Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir())
    / "NumberWorkbench"
    / "logs"
)
LOG_FILE = LOG_DIR / "workbench.log"
FAULT_FILE = LOG_DIR / "fault.log"
_fault_handle = None


class _NullStream:
    def write(self, data: str) -> int:
        return len(data) if isinstance(data, str) else 0

    def flush(self) -> None:
        return None

    def isatty(self) -> bool:
        return False


def setup_runtime() -> None:
    """File logging plus a separate faulthandler stream so log rotation can still rename."""
    global _fault_handle
    if sys.stdout is None:
        sys.stdout = _NullStream()  # type: ignore[assignment]
    if sys.stderr is None:
        sys.stderr = _NullStream()  # type: ignore[assignment]
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(
        LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[handler],
    )
    _fault_handle = open(FAULT_FILE, "a", encoding="utf-8")
    faulthandler.enable(file=_fault_handle, all_threads=True)
    logging.info("GUI 进程启动")


def main() -> None:
    setup_runtime()
    try:
        from customer_number_processor_single import launch_gui

        launch_gui()
    except SystemExit:
        raise
    except Exception:
        logging.critical("GUI 启动失败", exc_info=True)
        raise


if __name__ == "__main__":
    main()
