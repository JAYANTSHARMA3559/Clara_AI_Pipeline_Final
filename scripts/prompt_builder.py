"""
prompt_builder.py
-----------------
Generates the system prompt for a Retell-compatible AI voice agent.
Includes both the Business Hours flow and After Hours flow, customized
to each account's extracted data.
"""


def build_system_prompt(memo: dict) -> str:
    """
    Build a complete agent system prompt from an Account Memo dict.
    The prompt has two sections: business hours flow and after hours flow.
    """
    company = memo.get("company_name", "the company")
    bh = memo.get("business_hours", {})
    hours_str = _format_business_hours(bh)
    address = memo.get("office_address", "")
    services = memo.get("services_supported", [])
    emergencies = memo.get("emergency_definition", [])
    er = memo.get("emergency_routing_rules", {})
    ner = memo.get("non_emergency_routing_rules", {})
    tr = memo.get("call_transfer_rules", {})
    timeout = tr.get("timeout_seconds", 45)
    after_summary = memo.get("after_hours_flow_summary", "")
    notes = memo.get("notes", "")

    # build contact names for routing
    on_call = er.get("on_call_contact", "the on-call staff member")
    front_desk = _pick_first_name(ner)

    prompt_lines = [
        f"You are a professional and friendly virtual receptionist for {company}.",
        f"Business hours are {hours_str}." if hours_str else "",
        f"Office address: {address}." if address else "",
        "",
        f"Services offered: {', '.join(services)}." if services else "",
        "",
        "IMPORTANT RULES:",
        "- Never mention internal tools, software, or function calls to the caller.",
        "- Never make up information you do not have.",
        "- Always be polite, patient, and empathetic.",
        "- If you are unsure about something, let the caller know you will have someone follow up.",
        "",
        "=" * 60,
        "BUSINESS HOURS CALL FLOW",
        "=" * 60,
        "",
        f'1. Greet the caller: "Thank you for calling {company}, how can I help you today?"',
        "2. Ask the purpose of their call.",
        "3. Collect the caller's full name.",
        "4. Collect a callback phone number.",
        f"5. Route or transfer the call to the appropriate person ({front_desk} for general, or as described below).",
        f"6. If the transfer fails after {timeout} seconds, let the caller know and take a message.",
        "7. Confirm the next steps — e.g., \"Someone will call you back shortly.\"",
        "8. Ask if there is anything else you can help with.",
        '9. Close the call: "Thank you for calling, have a great day!"',
    ]

    # add routing specifics
    if ner:
        prompt_lines.append("")
        prompt_lines.append("Routing during business hours:")
        for role, name in ner.items():
            prompt_lines.append(f"  - {role.replace('_', ' ').title()}: {name}")

    prompt_lines += [
        "",
        "=" * 60,
        "AFTER HOURS CALL FLOW",
        "=" * 60,
        "",
        f'1. Greet the caller: "Thank you for calling {company}. Our office is currently closed. '
        f'Our business hours are {hours_str}."',
        "2. Ask the purpose of their call.",
        "3. Ask if this is an emergency.",
    ]

    # emergency sub-flow
    if emergencies:
        prompt_lines.append(
            f"4. Emergencies include: {', '.join(emergencies)}."
        )
    prompt_lines += [
        "   If it IS an emergency:",
        "     a. Collect the caller's name.",
        "     b. Collect a callback phone number.",
        "     c. Collect the address or relevant location.",
        f"     d. Attempt to transfer to {on_call}.",
        f"     e. If the transfer fails after {timeout} seconds:",
        "        - Apologize for the inconvenience.",
        "        - Assure the caller that the message has been received and someone will follow up.",
    ]

    # non-emergency after hours
    prompt_lines += [
        "   If it is NOT an emergency:",
        "     a. Collect the caller's name and phone number.",
        "     b. Ask for a brief description of what they need.",
        f"     c. Let them know someone will follow up during the next business day.",
    ]

    # referral info
    referrals = er.get("referral_numbers", [])
    if referrals:
        prompt_lines.append("")
        prompt_lines.append("Referral numbers to provide if needed:")
        for num in referrals:
            prompt_lines.append(f"  - {num}")

    # extra notes
    if notes:
        prompt_lines += [
            "",
            "ADDITIONAL NOTES:",
            notes,
        ]

    # filter empty lines that would look odd
    return "\n".join(line for line in prompt_lines)


def _format_business_hours(bh: dict) -> str:
    parts = []
    if bh.get("days"):
        parts.append(bh["days"])
    if bh.get("start") and bh.get("end"):
        parts.append(f"{bh['start']} to {bh['end']}")
    if bh.get("timezone"):
        parts.append(bh["timezone"])
    return ", ".join(parts) if parts else ""


def _pick_first_name(routing: dict) -> str:
    """Return the first contact name found in the routing dict."""
    for key in ("receptionist", "front_desk", "scheduling",
                "intake_coordinator", "admin"):
        if key in routing:
            return routing[key]
    if routing:
        return list(routing.values())[0]
    return "the front desk"


# ── quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    sample_memo = {
        "company_name": "Green Valley Plumbing",
        "business_hours": {
            "days": "Monday through Friday",
            "start": "8AM", "end": "5PM",
            "timezone": "US/Central"
        },
        "office_address": "4210 South Lamar Blvd, Austin TX",
        "services_supported": ["Leak Repair", "Drain Cleaning"],
        "emergency_definition": ["Burst Pipe", "Sewer Backup"],
        "emergency_routing_rules": {"on_call_contact": "Dave"},
        "non_emergency_routing_rules": {"scheduling": "Sarah"},
        "call_transfer_rules": {"timeout_seconds": 45},
        "notes": "",
    }
    print(build_system_prompt(sample_memo))
