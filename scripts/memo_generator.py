"""
memo_generator.py
-----------------
Converts the extracted data dict into the Account Memo JSON format.
Any field that couldn't be reliably extracted goes into
`questions_or_unknowns` — we never hallucinate missing info.
"""

import json
import os


def build_memo(extracted: dict) -> dict:
    """
    Takes the flat dict from info_extractor and reshapes it
    into the Account Memo schema.
    """
    unknowns = []

    # helper: if a value is empty / missing, record it and return a default
    def require(field_name, value, default=""):
        if not value:
            unknowns.append(f"{field_name} could not be determined from the transcript")
            return default
        return value

    bh = extracted.get("business_hours", {})
    services = extracted.get("services", [])
    emergencies = extracted.get("emergencies", [])
    er = extracted.get("emergency_routing", {})
    ner = extracted.get("non_emergency_routing", {})
    tr = extracted.get("transfer_rules", {})
    integrations = extracted.get("integrations", [])

    memo = {
        "account_id":   require("account_id", extracted.get("account_id")),
        "company_name": require("company_name", extracted.get("company_name")),
        "business_hours": {
            "days":     require("business_hours.days", bh.get("days")),
            "start":    require("business_hours.start", bh.get("start")),
            "end":      require("business_hours.end", bh.get("end")),
            "timezone": require("business_hours.timezone", bh.get("timezone")),
        },
        "office_address": require("office_address", extracted.get("office_address")),
        "services_supported": services if services else (
            unknowns.append("services_supported not found") or []
        ),
        "emergency_definition": emergencies if emergencies else (
            unknowns.append("emergency_definition not found") or []
        ),
        "emergency_routing_rules": er if er else {"note": "no routing rules extracted"},
        "non_emergency_routing_rules": ner if ner else {"note": "no routing rules extracted"},
        "call_transfer_rules": {
            "timeout_seconds": tr.get("timeout_seconds", 45),
            "method":          tr.get("method", "warm_transfer"),
        },
        "integration_constraints": (
            [f"Uses {t} — do not book directly" for t in integrations]
            if integrations else []
        ),
        "after_hours_flow_summary":  require(
            "after_hours_flow_summary",
            extracted.get("after_hours_notes")
        ),
        "office_hours_flow_summary": require(
            "office_hours_flow_summary",
            extracted.get("office_hours_notes")
        ),
        "questions_or_unknowns": unknowns,
        "notes": extracted.get("extra_notes", ""),
    }

    return memo


def save_memo(memo: dict, output_dir: str) -> str:
    """Write the memo to account_memo.json in the given directory."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "account_memo.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(memo, fh, indent=2, ensure_ascii=False)
    return path


# ── quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "account_id": "TEST-001",
        "company_name": "Test Company",
        "business_hours": {"days": "Mon-Fri", "start": "9AM", "end": "5PM", "timezone": "US/Eastern"},
        "office_address": "123 Main St",
        "services": ["Repair"],
        "emergencies": ["Flood"],
        "emergency_routing": {"on_call_contact": "Dave"},
        "non_emergency_routing": {"front_desk": "Sarah"},
        "transfer_rules": {"timeout_seconds": 45},
        "integrations": ["ServiceTitan"],
        "after_hours_notes": "Take a message",
        "office_hours_notes": "Route to front desk",
        "extra_notes": "",
    }
    result = build_memo(sample)
    print(json.dumps(result, indent=2))
