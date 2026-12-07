"""Paths for source and portable Windows deployments."""
import sys
from pathlib import Path

BASE_DIR = (Path(sys.executable).resolve().parent
            if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parent.parent)
CONTEXT_DIR = BASE_DIR / "outputs" / "ai_context"
REPORT_DIR = BASE_DIR / "outputs" / "explanations"
ENV_FILE = BASE_DIR / ".env"
