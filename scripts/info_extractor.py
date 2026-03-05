"""
info_extractor.py
-----------------
Rule-based extraction of structured business information from normalised
call transcripts.  No LLM calls — everything runs on regex patterns and
keyword matching, keeping the pipeline zero-cost.

Returns a flat dict of extracted fields that downstream generators
(memo_generator, agent_spec_generator) consume.
"""

import re
from typing import Optional


# ────────────────────────────────────────────────────────────────
# helper patterns
# ────────────────────────────────────────────────────────────────

# Matches times like 8AM, 8:30 AM, 9 am, five PM, etc.
_TIME_PATTERN = re.compile(
    r"\b(\d{1,2}(?::\d{2})?\s*(?:AM|PM|am|pm|a\.m\.|p\.m\.))\b"
)

# Matches spoken times like "eight in the morning", "five", "six PM"
_SPOKEN_TIME_MAP = {
    "seven thirty": "7:30 AM", "seven": "7:00 AM",
    "eight thirty": "8:30 AM", "eight": "8:00 AM",
    "nine": "9:00 AM", "nine thirty": "9:30 AM",
    "ten": "10:00 AM", "eleven": "11:00 AM",
    "noon": "12:00 PM", "twelve": "12:00 PM",
    "one": "1:00 PM", "two": "2:00 PM",
    "three": "3:00 PM", "four": "4:00 PM",
    "five": "5:00 PM", "five thirty": "5:30 PM",
    "six": "6:00 PM", "seven pm": "7:00 PM",
    "eight pm": "8:00 PM",
}

_DAYS_PATTERN = re.compile(
    r"((?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
    r"(?:\s+(?:through|to|–|-|thru)\s+"
    r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday))?)",
    re.IGNORECASE
)

_TIMEZONE_KEYWORDS = {
    "eastern":  "US/Eastern",
    "central":  "US/Central",
    "mountain": "US/Mountain",
    "pacific":  "US/Pacific",
}

_PHONE_PATTERN = re.compile(r"(\d{3}[-.\s]\d{3}[-.\s]\d{4})")

_ADDRESS_PATTERN = re.compile(
    r"(\d+\s+[\w\s]+(?:Street|St|Boulevard|Blvd|Avenue|Ave|Road|Rd|Drive|Dr"
    r"|Court|Ct|Lane|Ln|Way|Circle|Terrace|Place|Pl)"
    r"(?:[,\s]+(?:Suite|Ste|Unit|Apt|#)\s*\w+)?"
    r"(?:[,\s]+[\w\s]+)*)",
    re.IGNORECASE,
)


# ────────────────────────────────────────────────────────────────
# main extraction logic
# ────────────────────────────────────────────────────────────────

def extract(text: str, account_id: str = "", company_name: str = "") -> dict:
    """Extract structured fields from transcript text."""
    data = {
        "account_id":      account_id,
        "company_name":    company_name or _guess_company_name(text),
        "business_hours":  _extract_business_hours(text),
        "office_address":  _extract_address(text),
        "services":        _extract_services(text),
        "emergencies":     _extract_emergencies(text),
        "emergency_routing":     _extract_emergency_routing(text),
        "non_emergency_routing": _extract_non_emergency_routing(text),
        "transfer_rules":        _extract_transfer_rules(text),
        "integrations":          _extract_integrations(text),
        "after_hours_notes":     _extract_after_hours_notes(text),
        "office_hours_notes":    _extract_office_hours_notes(text),
        "extra_notes":           _extract_extra_notes(text),
        "phone_numbers":         _PHONE_PATTERN.findall(text),
    }
    return data


# ────────────────────────────────────────────────────────────────
# field-specific extractors
# ────────────────────────────────────────────────────────────────

def _guess_company_name(text: str) -> str:
    for line in text.split("\n")[:20]:
        low = line.lower()
        for trigger in ("i run ", "i own ", "i'm the ", "i manage ",
                        "our company is ", "we are ", "we're "):
            if trigger in low:
                idx = low.index(trigger) + len(trigger)
                rest = line[idx:].split(".")[0].strip()
                for suffix in (" here", " based", " in ", " we"):
                    pos = rest.lower().find(suffix)
                    if pos > 0:
                        rest = rest[:pos]
                return rest.strip().rstrip(",").strip()
    return ""


def _extract_business_hours(text: str) -> dict:
    """
    Extract business hours from lines that talk about hours, open times, etc.
    Only look at lines where the context is clearly about business hours.
    """
    hours = {"days": "", "start": "", "end": "", "timezone": ""}

    # collect lines that mention hours/open/close
    hour_lines = []
    for line in text.split("\n"):
        low = line.lower()
        if any(kw in low for kw in ("open", "hours", "close", "office opens",
                                     "we're open", "AM to", "PM to",
                                     "moved our hours", "shifted",
                                     "seven thirty", "eight thirty",
                                     "eight to", "nine to", "a.m", "p.m")):
            hour_lines.append(line)

    hour_text = " ".join(hour_lines)

    # look for day ranges
    day_matches = _DAYS_PATTERN.findall(hour_text)
    if day_matches:
        hours["days"] = day_matches[0]
    else:
        # fallback: check full text but only for first mention near "open/hours"
        day_matches = _DAYS_PATTERN.findall(text)
        if day_matches:
            hours["days"] = day_matches[0]

    # look for explicit time patterns (e.g. "8:30 AM")
    time_matches = _TIME_PATTERN.findall(hour_text)
    if len(time_matches) >= 2:
        hours["start"] = time_matches[0].strip()
        hours["end"] = time_matches[1].strip()
    elif len(time_matches) == 1:
        hours["start"] = time_matches[0].strip()

    # if no explicit times found, try spoken times
    if not hours["start"]:
        hours["start"], hours["end"] = _extract_spoken_times(hour_text)

    # timezone
    for kw, tz in _TIMEZONE_KEYWORDS.items():
        if re.search(rf"\b{kw}\b", text, re.IGNORECASE):
            hours["timezone"] = tz
            break

    return hours


def _extract_spoken_times(text: str) -> tuple:
    """
    Find spoken times by their position in the text.
    Returns (start_time, end_time) based on order of appearance.
    """
    low = text.lower()
    found = []  # list of (position, formal_time)

    # first pass: find compound times like "seven thirty" (longer matches first)
    used_positions = set()
    for spoken, formal in sorted(_SPOKEN_TIME_MAP.items(), key=lambda x: -len(x[0])):
        idx = low.find(spoken)
        while idx != -1:
            # make sure this position isn't already covered by a longer match
            overlap = False
            for used_start, used_end in used_positions:
                if used_start <= idx < used_end or used_start < idx + len(spoken) <= used_end:
                    overlap = True
                    break
            if not overlap:
                # check the match is near a time context (near "to", "open", "close", etc.)
                found.append((idx, formal))
                used_positions.add((idx, idx + len(spoken)))
                break  # only take the first occurrence of each spoken time
            idx = low.find(spoken, idx + 1)

    # sort by position in text
    found.sort(key=lambda x: x[0])

    start = found[0][1] if len(found) >= 1 else ""
    end = found[1][1] if len(found) >= 2 else ""
    return start, end


def _extract_address(text: str) -> str:
    """Pull address from lines that mention address/location/directions."""
    # focus on lines where someone mentions address
    address_lines = []
    for line in text.split("\n"):
        low = line.lower()
        if any(kw in low for kw in ("address", "located", "directions", "office is",
                                      "boulevard", "street", "avenue", "road", "court")):
            address_lines.append(line)

    search_text = " ".join(address_lines) if address_lines else text
    matches = _ADDRESS_PATTERN.findall(search_text)

    if matches:
        # pick the longest match — usually the most complete address
        best = max(matches, key=len).strip()
        # clean up trailing whitespace/punctuation
        best = re.sub(r"[.\s]+$", "", best)
        return best
    return ""


def _extract_services(text: str) -> list:
    """Collect service mentions from Client lines."""
    services = []
    service_keywords = [
        "leak repair", "drain cleaning", "water heater", "toilet replacement",
        "faucet replacement", "re-piping", "pipe repair",
        "cleaning", "filling", "crown", "whitening", "veneer",
        "invisalign", "orthodontic", "dental implant",
        "maintenance request", "lockout",
        "wellness exam", "vaccination", "spay and neuter", "diagnostic",
        "blood work", "x-ray", "dermatology", "acupuncture", "ultrasound",
        "divorce", "custody", "child support", "adoption",
        "estate planning", "mediation",
    ]
    text_lower = text.lower()
    for kw in service_keywords:
        if kw in text_lower:
            # capitalize nicely
            services.append(kw.title())
    return sorted(set(services))


def _extract_emergencies(text: str) -> list:
    """Find emergency definitions mentioned in the transcript."""
    emergencies = []
    emergency_keywords = [
        "burst pipe", "major leak", "sewer backup", "flooding",
        "gas leak", "no heat", "electrical issue", "fire alarm",
        "knocked-out tooth", "severe tooth pain", "severe pain",
        "broken crown", "uncontrolled bleeding",
        "broken lock", "security issue",
        "custody emergency", "child safety", "protective order",
        "emergency court paper",
        "hot water heater failure", "no hot water",
        "sprinkler leak",
    ]
    text_lower = text.lower()
    for kw in emergency_keywords:
        if kw in text_lower:
            emergencies.append(kw.title())
    return sorted(set(emergencies))


def _extract_emergency_routing(text: str) -> dict:
    """Pull out after-hours emergency contact and routing info."""
    routing = {}

    # look for named on-call contacts — "Dave", "Carlos", "Dr. Ramirez", etc.
    # pattern: "on-call [role], NAME" or "NAME is on call" or "technician, NAME"
    on_call_patterns = [
        re.compile(r"on[\s-]?call\s+\w*\s*[,.]?\s*(?:His name'?s?|name is|named)\s+(\w+)", re.IGNORECASE),
        re.compile(r"on[\s-]?call\s+(?:technician|tech|coordinator|doctor|attorney)[,\s]+(\w+)", re.IGNORECASE),
        re.compile(r"(\w+)\s+(?:is|covers?)\s+(?:on[\s-]?call|after[\s-]?hours|emergenc)", re.IGNORECASE),
        re.compile(r"(?:transfer|connect|reach|patch)\s+(?:to|them to)\s+(?:Dr\.?\s+)?(\w+)", re.IGNORECASE),
    ]
    for pattern in on_call_patterns:
        match = pattern.search(text)
        if match:
            name = match.group(1).strip().title()
            # filter out common false positives
            if name.lower() not in ("the", "a", "an", "our", "them", "if", "to",
                                     "we", "and", "but", "not", "or", "his"):
                routing["on_call_contact"] = name
                break

    # transfer timeout — look near "timeout" or "seconds" in context of transfers
    timeout_matches = re.findall(r"(\d+)\s*seconds?", text, re.IGNORECASE)
    if timeout_matches:
        # use the last mentioned timeout (most specific)
        routing["transfer_timeout_seconds"] = int(timeout_matches[-1])

    # callback window
    cb_match = re.search(
        r"call\s*(?:them\s+)?back\s+within\s+(\w+(?:\s+\w+)?)\s+(minute|hour|min)",
        text, re.IGNORECASE
    )
    if cb_match:
        routing["callback_window"] = f"{cb_match.group(1)} {cb_match.group(2)}s"

    # referral phone numbers for emergency services
    phones = _PHONE_PATTERN.findall(text)
    if phones:
        routing["referral_numbers"] = phones

    return routing


def _extract_non_emergency_routing(text: str) -> dict:
    """Extract daytime routing — who handles what."""
    routing = {}

    # look for "Name handles scheduling/reception/billing/intake"
    role_patterns = [
        (re.compile(r"receptionist[,\s]+(\w+)", re.IGNORECASE), "receptionist"),
        (re.compile(r"(\w+)\s+handles?\s+scheduling", re.IGNORECASE), "scheduling"),
        (re.compile(r"(\w+)\s+handles?\s+(?:new patient )?intake", re.IGNORECASE), "intake"),
        (re.compile(r"(\w+)\s+(?:handles?|is in)\s+(?:our\s+)?billing", re.IGNORECASE), "billing"),
        (re.compile(r"intake coordinator[,\s]+(\w+)", re.IGNORECASE), "intake_coordinator"),
        (re.compile(r"front desk.*?(\w+)\s+and\s+(\w+)", re.IGNORECASE), "front_desk"),
        (re.compile(r"(\w+)\s+(?:at|on)\s+(?:the\s+)?front desk", re.IGNORECASE), "front_desk"),
        (re.compile(r"admin(?:istration)?\s+team.*?(\w+)", re.IGNORECASE), "admin"),
    ]

    exclude_names = {"the", "a", "an", "our", "them", "if", "to", "we", "and",
                     "but", "not", "or", "most", "some", "all", "who", "for"}

    for pattern, role in role_patterns:
        match = pattern.search(text)
        if match:
            name = match.group(1).strip().title()
            if name.lower() not in exclude_names:
                routing[role] = name

    return routing


def _extract_transfer_rules(text: str) -> dict:
    rules = {}

    # transfer timeout — get the largest mentioned seconds value (usually the more specific one)
    timeout_matches = re.findall(r"(\d+)\s*seconds?", text, re.IGNORECASE)
    if timeout_matches:
        rules["timeout_seconds"] = max(int(t) for t in timeout_matches)

    # transfer method
    if any(kw in text.lower() for kw in ("transfer", "route", "patch through",
                                          "connect them", "reach")):
        rules["method"] = "warm_transfer"

    return rules


def _extract_integrations(text: str) -> list:
    known_tools = [
        "ServiceTitan", "Dentrix", "Buildium", "Cornerstone", "IDEXX",
        "Clio", "Salesforce", "HubSpot", "Zendesk",
    ]
    found = []
    text_lower = text.lower()
    for tool in known_tools:
        if tool.lower() in text_lower:
            found.append(tool)
    return found


def _extract_after_hours_notes(text: str) -> str:
    """
    Build a concise summary of after-hours handling from the transcript.
    Only capture Client responses (not rep questions).
    """
    notes = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        low = line.lower()
        # only capture client answers about after hours
        if line.startswith("Client:") and any(kw in low for kw in (
            "take a message", "name, number", "name, phone",
            "call back", "next business day", "first thing in the morning",
            "reach out", "follow up"
        )):
            cleaned = line.split(":", 1)[-1].strip()
            notes.append(cleaned)

    if notes:
        return " ".join(notes)

    # fallback: generate a generic summary
    return "Take a message with caller's name, phone, and reason for calling. Follow up next business day."


def _extract_office_hours_notes(text: str) -> str:
    """
    Build a concise summary of daytime routing from the transcript.
    Only capture Client responses about daytime handling.
    """
    notes = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        low = line.lower()
        if line.startswith("Client:") and any(kw in low for kw in (
            "front desk", "route to", "go to", "handles scheduling",
            "receptionist", "reception", "should go to",
            "handles intake", "billing", "during the day",
            "most calls", "general inquiries"
        )):
            cleaned = line.split(":", 1)[-1].strip()
            # trim to first 200 chars to avoid bloating
            if len(cleaned) > 200:
                cleaned = cleaned[:200] + "..."
            notes.append(cleaned)

    if notes:
        return " ".join(notes)
    return "Route calls to the front desk during business hours."


def _extract_extra_notes(text: str) -> str:
    """
    Pull targeted extra details — only capture concise, specific info
    from client about extras (parking, referrals, special mentions).
    """
    detail_notes = []
    lines = text.split("\n")

    for line in lines:
        low = line.lower()
        if not line.startswith("Client:"):
            continue

        content = line.split(":", 1)[-1].strip()

        # look for specific actionable details
        if any(kw in low for kw in ("parking", "referral", "partner with",
                                     "spanish", "bilingual", "free",
                                     "consultation", "boarding",
                                     "community", "greeting")):
            if len(content) < 250:
                detail_notes.append(content)

    return " | ".join(detail_notes) if detail_notes else ""


# ── quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    import sys, json
    if len(sys.argv) < 2:
        print("Usage: python info_extractor.py <normalised_transcript>")
        sys.exit(1)
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        txt = f.read()
    result = extract(txt, account_id="TEST-001")
    print(json.dumps(result, indent=2))
