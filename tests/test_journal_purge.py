import json
import os
from pathlib import Path

import customer_number_processor_single as app


def _write(directory: Path, name: str, document: dict, mtime: float) -> Path:
    path = directory / name
    path.write_text(json.dumps(document), encoding="utf-8")
    os.utime(path, (mtime, mtime))
    return path


def test_purges_old_committed_journal_and_backup(tmp_path: Path):
    now = 1_700_000_000.0
    backup = tmp_path / "out.txt.bak"
    backup.write_text("old", encoding="utf-8")
    journal = _write(
        tmp_path,
        ".number-transaction-abc.json",
        {
            "state": "committed",
            "created_at": now - 8 * 86400,
            "entries": [{"backup": str(backup)}],
        },
        now,
    )
    removed = app.purge_expired_committed_journals(str(tmp_path), now=now)
    assert removed == 1
    assert not journal.exists()
    assert not backup.exists()


def test_keeps_pending_and_referenced_backup(tmp_path: Path):
    now = 1_700_000_000.0
    backup = tmp_path / "out.txt.bak"
    backup.write_text("old", encoding="utf-8")
    pending = _write(
        tmp_path,
        ".number-transaction-pending.json",
        {
            "state": "pending",
            "created_at": now - 30 * 86400,
            "entries": [{"backup": str(backup)}],
        },
        now - 30 * 86400,
    )
    committed = _write(
        tmp_path,
        ".number-transaction-done.json",
        {
            "state": "committed",
            "entries": [{"backup": str(backup)}],
        },
        now - 30 * 86400,
    )
    removed = app.purge_expired_committed_journals(str(tmp_path), now=now)
    assert removed == 0
    assert pending.exists() and committed.exists() and backup.exists()


def test_keeps_recent_committed_journal(tmp_path: Path):
    now = 1_700_000_000.0
    journal = _write(
        tmp_path,
        ".number-transaction-new.json",
        {
            "state": "committed",
            "entries": [],
        },
        now - 86400,
    )
    assert app.purge_expired_committed_journals(str(tmp_path), now=now) == 0
    assert journal.exists()


def test_skips_backup_outside_directory(tmp_path: Path):
    now = 1_700_000_000.0
    outside = tmp_path.parent / "elsewhere.bak"
    outside.write_text("keep", encoding="utf-8")
    journal = _write(
        tmp_path,
        ".number-transaction-out.json",
        {
            "state": "committed",
            "created_at": now - 10 * 86400,
            "entries": [{"backup": str(outside)}],
        },
        now,
    )
    assert app.purge_expired_committed_journals(str(tmp_path), now=now) == 0
    assert journal.exists() and outside.exists()
    outside.unlink()
