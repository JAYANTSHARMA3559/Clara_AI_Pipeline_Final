"""
batch_processor.py
------------------
Runs the full pipeline (demo → v1, onboarding → v2 + changelog) for
every account defined in config.ACCOUNT_MAP.

Usage:
    python scripts/batch_processor.py
"""

import os
import sys
import time

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
sys.path.insert(0, _SCRIPT_DIR)
sys.path.insert(0, _PROJECT_ROOT)

from pipeline import run_demo, run_onboarding
import config


def run_all():
    """Process every account end-to-end."""
    accounts = list(config.ACCOUNT_MAP.keys())
    total = len(accounts)
    print(f"{'=' * 60}")
    print(f"Clara AI — Batch Processor")
    print(f"Processing {total} accounts")
    print(f"{'=' * 60}")

    start = time.time()
    results = {"success": [], "failed": []}

    for idx, account_key in enumerate(accounts, 1):
        print(f"\n[{idx}/{total}] {account_key}")
        try:
            # Stage 1 — demo
            run_demo(account_key)
            # Stage 2 — onboarding
            run_onboarding(account_key)
            results["success"].append(account_key)
        except Exception as exc:
            print(f"  [ERROR] {exc}")
            results["failed"].append((account_key, str(exc)))

    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"Batch complete in {elapsed:.1f}s")
    print(f"  Succeeded: {len(results['success'])}")
    print(f"  Failed:    {len(results['failed'])}")
    if results["failed"]:
        for name, err in results["failed"]:
            print(f"    - {name}: {err}")
    print(f"{'=' * 60}")

    return results


if __name__ == "__main__":
    run_all()
