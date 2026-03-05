"""
task_tracker.py
---------------
Lightweight local task tracker.  Appends entries to a JSON file so we have
a record of every pipeline run.  Designed to be a mock of what would
normally be a Jira / Linear / Trello integration.
"""

import json
import os
from datetime import datetime, timezone


def log_task(log_path: str, account_id: str, stage: str,
             status: str = "completed", details: str = "") -> dict:
    """
    Append a task entry to the JSON log file.

    Parameters
    ----------
    log_path  : path to task_log.json
    account_id: e.g. "GVP-001"
    stage     : "demo_processing" | "onboarding_processing"
    status    : "completed" | "failed" | "pending"
    details   : any extra info

    Returns
    -------
    The newly created task entry dict.
    """
    # load existing log (or start fresh)
    entries = _load_log(log_path)

    # check for duplicates (idempotency) — if same account+stage already
    # exists with status "completed", skip
    for entry in entries:
        if (entry.get("account_id") == account_id
                and entry.get("stage") == stage
                and entry.get("status") == "completed"):
            # already logged — return the existing entry instead
            return entry

    new_entry = {
        "task_id":    f"TASK-{len(entries) + 1:04d}",
        "account_id": account_id,
        "stage":      stage,
        "status":     status,
        "details":    details,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    entries.append(new_entry)
    _save_log(log_path, entries)
    return new_entry


def _load_log(log_path: str) -> list:
    if os.path.isfile(log_path):
        with open(log_path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return []


def _save_log(log_path: str, entries: list):
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as fh:
        json.dump(entries, fh, indent=2, ensure_ascii=False)


# ── CLI test ────────────────────────────────────────────────────
if __name__ == "__main__":
    import tempfile
    tmp = os.path.join(tempfile.gettempdir(), "test_task_log.json")
    entry = log_task(tmp, "TEST-001", "demo_processing", details="test run")
    print(json.dumps(entry, indent=2))
    print(f"Log written to: {tmp}")
