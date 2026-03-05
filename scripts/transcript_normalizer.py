"""
transcript_normalizer.py
------------------------
Reads a raw call transcript and returns clean, standardized text.
- strips leading/trailing whitespace
- normalizes speaker labels  (e.g. "Client:", "Sales Rep:", "Onboarding Rep:")
- removes timestamps if present  (patterns like [00:01:23])
- collapses multiple blank lines into one
"""

import re
import os


# Patterns we want to tidy up
_TIMESTAMP_RE = re.compile(r"\[\d{1,2}:\d{2}(:\d{2})?\]\s*")
_MULTI_BLANK_RE = re.compile(r"\n{3,}")
_SPEAKER_ALIASES = {
    "agent":           "Rep",
    "sales rep":       "Rep",
    "onboarding rep":  "Rep",
    "representative":  "Rep",
    "client":          "Client",
    "customer":        "Client",
}


def normalize(raw_text: str) -> str:
    """Return a cleaned version of the transcript."""
    text = raw_text.strip()

    # strip any embedded timestamps  [00:01:23]
    text = _TIMESTAMP_RE.sub("", text)

    # normalise speaker labels so downstream parsing is easier
    for alias, canonical in _SPEAKER_ALIASES.items():
        # case-insensitive replacement at line start
        pattern = re.compile(rf"^{re.escape(alias)}\s*:", re.IGNORECASE | re.MULTILINE)
        text = pattern.sub(f"{canonical}:", text)

    # collapse extra blank lines
    text = _MULTI_BLANK_RE.sub("\n\n", text)

    return text


def normalize_file(filepath: str) -> str:
    """Read a transcript file and return normalised text."""
    with open(filepath, "r", encoding="utf-8") as fh:
        raw = fh.read()
    return normalize(raw)


# ── quick sanity check when run directly ────────────────────────
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python transcript_normalizer.py <path_to_transcript>")
        sys.exit(1)
    result = normalize_file(sys.argv[1])
    print(result[:500], "\n... (truncated)")
