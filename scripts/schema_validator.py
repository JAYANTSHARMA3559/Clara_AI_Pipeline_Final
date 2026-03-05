"""
schema_validator.py
-------------------
Validates output JSON files against the project's JSON Schemas.
Uses jsonschema library.  Falls back to a basic structural check
if jsonschema is not installed, so the pipeline never hard-fails
on a missing dependency.
"""

import json
import os
import sys

# try to use jsonschema; if unavailable we do a lightweight check
try:
    from jsonschema import validate, ValidationError
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

# resolve schema dir relative to this file
_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMAS_DIR = os.path.join(os.path.dirname(_HERE), "schemas")


def _load_schema(name: str) -> dict:
    path = os.path.join(_SCHEMAS_DIR, name)
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_memo(data: dict) -> list:
    """Validate an Account Memo dict.  Returns a list of error strings (empty = valid)."""
    return _validate(data, "account_memo_schema.json")


def validate_agent_spec(data: dict) -> list:
    """Validate an Agent Spec dict.  Returns a list of error strings (empty = valid)."""
    return _validate(data, "agent_spec_schema.json")


def _validate(data: dict, schema_file: str) -> list:
    schema = _load_schema(schema_file)
    errors = []

    if HAS_JSONSCHEMA:
        try:
            validate(instance=data, schema=schema)
        except ValidationError as exc:
            errors.append(str(exc.message))
    else:
        # lightweight fallback: just check required top-level keys
        required = schema.get("required", [])
        for key in required:
            if key not in data:
                errors.append(f"Missing required field: {key}")

    return errors


# ── CLI helper ──────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python schema_validator.py <memo|spec> <json_file>")
        sys.exit(1)

    kind = sys.argv[1]
    filepath = sys.argv[2]

    with open(filepath, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    if kind == "memo":
        errs = validate_memo(payload)
    elif kind == "spec":
        errs = validate_agent_spec(payload)
    else:
        print(f"Unknown type '{kind}'. Use 'memo' or 'spec'.")
        sys.exit(1)

    if errs:
        print(f"Validation FAILED ({len(errs)} error(s)):")
        for e in errs:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print("Validation PASSED.")
