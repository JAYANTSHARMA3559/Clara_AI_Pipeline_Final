"""
agent_spec_generator.py
-----------------------
Produces the Retell Agent Specification JSON from an Account Memo
and a generated system prompt.
"""

import json
import os
import sys

# allow imports from sibling modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from prompt_builder import build_system_prompt


# defaults — can be overridden via config
_DEFAULT_VOICE_STYLE = "professional, warm, and empathetic"
_DEFAULT_TRANSFER_PROTOCOL = "SIP REFER"
_DEFAULT_FALLBACK_PROTOCOL = "voicemail_then_callback"


def build_agent_spec(memo: dict, version: str = "v1") -> dict:
    """
    Build a Retell-compatible agent spec from an Account Memo dict.
    """
    bh = memo.get("business_hours", {})
    system_prompt = build_system_prompt(memo)

    spec = {
        "agent_name": f"{memo.get('company_name', 'Agent')} Virtual Receptionist",
        "voice_style": _DEFAULT_VOICE_STYLE,
        "system_prompt": system_prompt,
        "variables": {
            "timezone":       bh.get("timezone", ""),
            "business_hours": _format_hours_short(bh),
            "address":        memo.get("office_address", ""),
            "account_id":     memo.get("account_id", ""),
        },
        "transfer_protocol":  _DEFAULT_TRANSFER_PROTOCOL,
        "fallback_protocol":  _DEFAULT_FALLBACK_PROTOCOL,
        "version": version,
    }

    return spec


def save_agent_spec(spec: dict, output_dir: str) -> str:
    """Write the agent spec to agent_spec.json in the given directory."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "agent_spec.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=2, ensure_ascii=False)
    return path


def save_system_prompt(spec: dict, output_dir: str) -> str:
    """Also write the system prompt separately for easy review."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "system_prompt.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(spec.get("system_prompt", ""))
    return path


def _format_hours_short(bh: dict) -> str:
    parts = []
    if bh.get("days"):
        parts.append(bh["days"])
    if bh.get("start") and bh.get("end"):
        parts.append(f"{bh['start']}-{bh['end']}")
    return " ".join(parts) if parts else ""


# ── quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "account_id": "TEST-001",
        "company_name": "Test Company",
        "business_hours": {"days": "Mon-Fri", "start": "9AM", "end": "5PM", "timezone": "US/Eastern"},
        "office_address": "123 Main St, Springfield",
        "services_supported": ["Repair"],
        "emergency_definition": ["Flood"],
        "emergency_routing_rules": {"on_call_contact": "Dave"},
        "non_emergency_routing_rules": {"front_desk": "Sarah"},
        "call_transfer_rules": {"timeout_seconds": 45},
        "notes": "",
    }
    result = build_agent_spec(sample)
    print(json.dumps(result, indent=2)[:800])
