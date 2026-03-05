"""
Central configuration for the Clara AI automation pipeline.
All paths and default settings live here so nothing is hardcoded in individual scripts.
"""

import os

# ── Project root ────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Input paths ─────────────────────────────────────────────────
DATA_DIR = os.path.join(BASE_DIR, "data")
TRANSCRIPTS_DIR = os.path.join(DATA_DIR, "transcripts")
DEMO_TRANSCRIPTS_DIR = os.path.join(TRANSCRIPTS_DIR, "demo")
ONBOARDING_TRANSCRIPTS_DIR = os.path.join(TRANSCRIPTS_DIR, "onboarding")

# ── Output paths ────────────────────────────────────────────────
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
ACCOUNTS_DIR = os.path.join(OUTPUTS_DIR, "accounts")

# ── Schema directory ────────────────────────────────────────────
SCHEMAS_DIR = os.path.join(BASE_DIR, "schemas")

# ── Task tracker ────────────────────────────────────────────────
TASK_LOG_PATH = os.path.join(OUTPUTS_DIR, "task_log.json")

# ── Account mapping ────────────────────────────────────────────
# Maps transcript filename stems to account IDs
ACCOUNT_MAP = {
    "green_valley_plumbing":   "GVP-001",
    "sunshine_dental_care":    "SDC-002",
    "metro_property_mgmt":     "MPM-003",
    "riverside_vet_clinic":    "RVC-004",
    "summit_legal_services":   "SLS-005",
    "bens_electric":           "BES-006",
}

# ── Default values ──────────────────────────────────────────────
DEFAULT_VOICE_STYLE = "professional, warm, and empathetic"
DEFAULT_TRANSFER_TIMEOUT = 45  # seconds
DEFAULT_TRANSFER_PROTOCOL = "SIP REFER"
DEFAULT_FALLBACK_PROTOCOL = "voicemail_then_callback"
