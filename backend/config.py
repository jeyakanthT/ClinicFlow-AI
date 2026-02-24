"""ClinicFlow AI - Configuration Management"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Server
BACKEND_HOST = os.getenv("BACKEND_HOST", "127.0.0.1")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))

# LLM Settings
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.0-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))

# Paths
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
PATIENTS_FILE = os.path.join(DATA_DIR, "patients.json")

# Guardrail Disclaimer
DISCLAIMER = (
    "DISCLAIMER: This is an AI-generated summary for clinical workflow support only. "
    "It does NOT constitute a medical diagnosis. All outputs must be reviewed and "
    "validated by a qualified healthcare professional before any clinical action."
)
