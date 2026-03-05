"""
pipeline.py
-----------
Orchestrates the full processing pipeline for a single account.

Stage 1 (demo):
  transcript → normalise → extract → generate memo v1 → generate spec v1 → validate → store → track

Stage 2 (onboarding):
  load v1 memo → transcript → normalise → extract → merge updates → generate memo v2
  → generate spec v2 → validate → store → generate changelog → track
"""

import os
import sys
import json

# make sure sibling imports work regardless of how we're invoked
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
sys.path.insert(0, _SCRIPT_DIR)
sys.path.insert(0, _PROJECT_ROOT)

from transcript_normalizer import normalize_file
from info_extractor import extract
from memo_generator import build_memo, save_memo
from agent_spec_generator import build_agent_spec, save_agent_spec, save_system_prompt
from schema_validator import validate_memo, validate_agent_spec
from version_manager import (
    get_version_dir, version_exists, load_memo as load_existing_memo,
    generate_changelog, save_changelog, get_account_dir,
)
from task_tracker import log_task
import config


def run_demo(account_key: str) -> dict:
    """
    Process a demo call transcript and produce v1 outputs.
    Returns the generated Account Memo.
    """
    account_id = config.ACCOUNT_MAP[account_key]
    transcript_path = os.path.join(config.DEMO_TRANSCRIPTS_DIR, f"{account_key}.txt")

    if not os.path.isfile(transcript_path):
        raise FileNotFoundError(f"Demo transcript not found: {transcript_path}")

    # check idempotency — skip if v1 already exists
    if version_exists(config.ACCOUNTS_DIR, account_id, "v1"):
        print(f"  [skip] v1 already exists for {account_id}")
        return load_existing_memo(config.ACCOUNTS_DIR, account_id, "v1")

    print(f"  [demo] Processing {account_key} -> {account_id}")

    # step 1: normalise
    normalised = normalize_file(transcript_path)

    # step 2: extract structured data
    company_name = account_key.replace("_", " ").title()
    extracted = extract(normalised, account_id=account_id, company_name=company_name)

    # step 3: build memo
    memo = build_memo(extracted)

    # step 4: validate memo
    memo_errors = validate_memo(memo)
    if memo_errors:
        print(f"  [warn] Memo validation issues: {memo_errors}")

    # step 5: save memo
    v1_dir = get_version_dir(config.ACCOUNTS_DIR, account_id, "v1")
    save_memo(memo, v1_dir)

    # step 6: build and save agent spec
    spec = build_agent_spec(memo, version="v1")
    spec_errors = validate_agent_spec(spec)
    if spec_errors:
        print(f"  [warn] Spec validation issues: {spec_errors}")
    save_agent_spec(spec, v1_dir)
    save_system_prompt(spec, v1_dir)

    # step 7: log task
    log_task(config.TASK_LOG_PATH, account_id, "demo_processing",
             details=f"v1 generated from demo transcript")

    print(f"  [done] v1 saved to {v1_dir}")
    return memo


def run_onboarding(account_key: str) -> dict:
    """
    Process an onboarding transcript — loads v1, applies updates, saves v2,
    and generates a changelog.
    """
    account_id = config.ACCOUNT_MAP[account_key]
    transcript_path = os.path.join(config.ONBOARDING_TRANSCRIPTS_DIR, f"{account_key}.txt")

    if not os.path.isfile(transcript_path):
        raise FileNotFoundError(f"Onboarding transcript not found: {transcript_path}")

    # check idempotency
    if version_exists(config.ACCOUNTS_DIR, account_id, "v2"):
        print(f"  [skip] v2 already exists for {account_id}")
        return load_existing_memo(config.ACCOUNTS_DIR, account_id, "v2")

    # load v1 memo
    if not version_exists(config.ACCOUNTS_DIR, account_id, "v1"):
        raise RuntimeError(f"Cannot run onboarding — v1 not found for {account_id}. Run demo first.")

    v1_memo = load_existing_memo(config.ACCOUNTS_DIR, account_id, "v1")
    print(f"  [onboard] Processing {account_key} -> {account_id}")

    # step 1: normalise onboarding transcript
    normalised = normalize_file(transcript_path)

    # step 2: extract new data
    company_name = account_key.replace("_", " ").title()
    extracted = extract(normalised, account_id=account_id, company_name=company_name)

    # step 3: build memo from onboarding data
    onboarding_memo = build_memo(extracted)

    # step 4: merge — onboarding data patches v1, but doesn't blank out existing fields
    v2_memo = _merge_memos(v1_memo, onboarding_memo)

    # step 5: validate
    memo_errors = validate_memo(v2_memo)
    if memo_errors:
        print(f"  [warn] v2 Memo validation issues: {memo_errors}")

    # step 6: save v2
    v2_dir = get_version_dir(config.ACCOUNTS_DIR, account_id, "v2")
    save_memo(v2_memo, v2_dir)

    # step 7: build and save v2 agent spec
    spec = build_agent_spec(v2_memo, version="v2")
    spec_errors = validate_agent_spec(spec)
    if spec_errors:
        print(f"  [warn] v2 Spec validation issues: {spec_errors}")
    save_agent_spec(spec, v2_dir)
    save_system_prompt(spec, v2_dir)

    # step 8: generate changelog
    changelog_text = generate_changelog(v1_memo, v2_memo)
    acct_dir = get_account_dir(config.ACCOUNTS_DIR, account_id)
    save_changelog(changelog_text, acct_dir)

    # step 9: log task
    log_task(config.TASK_LOG_PATH, account_id, "onboarding_processing",
             details="v2 generated and changelog created")

    print(f"  [done] v2 saved to {v2_dir}")
    return v2_memo


def _merge_memos(base: dict, update: dict) -> dict:
    """
    Merge update memo into base memo.
    Rules:
    - non-empty update fields overwrite base fields
    - list fields are unioned (not replaced)
    - dict fields are deep-merged
    - questions_or_unknowns from base are kept only if still unresolved
    """
    merged = {}

    for key in set(list(base.keys()) + list(update.keys())):
        base_val = base.get(key)
        update_val = update.get(key)

        if key == "questions_or_unknowns":
            # keep only questions still relevant after onboarding
            merged[key] = update_val if update_val else []
            continue

        if isinstance(base_val, dict) and isinstance(update_val, dict):
            # deep merge dicts
            merged[key] = _merge_dicts(base_val, update_val)
        elif isinstance(base_val, list) and isinstance(update_val, list):
            # union lists, preserving order
            seen = set()
            combined = []
            for item in base_val + update_val:
                if item not in seen:
                    seen.add(item)
                    combined.append(item)
            merged[key] = combined
        elif update_val not in (None, "", [], {}):
            merged[key] = update_val
        else:
            merged[key] = base_val

    return merged


def _merge_dicts(base: dict, update: dict) -> dict:
    result = dict(base)
    for k, v in update.items():
        if v not in (None, "", [], {}):
            result[k] = v
    return result


# ── direct invocation ───────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python pipeline.py <account_key> <demo|onboarding|both>")
        print("Example: python pipeline.py green_valley_plumbing both")
        sys.exit(1)

    key = sys.argv[1]
    stage = sys.argv[2]

    if key not in config.ACCOUNT_MAP:
        print(f"Unknown account key: {key}")
        print(f"Available: {', '.join(config.ACCOUNT_MAP.keys())}")
        sys.exit(1)

    if stage in ("demo", "both"):
        run_demo(key)
    if stage in ("onboarding", "both"):
        run_onboarding(key)
