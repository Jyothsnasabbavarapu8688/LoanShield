"""Centralized environment-driven configuration for LoanShield."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _load_dotenv(env_path: Path) -> None:
    """Load key=value entries from a local .env file without overwriting real env vars."""
    if not env_path.is_file():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
    except OSError:
        pass


_load_dotenv(Path(BASE_DIR) / ".env")

_PLACEHOLDER_SECRETS = {
    "",
    "replace-with-a-secure-random-key",
    "replace-with-a-secure-random-secret",
    "change-me",
    "dev",
    "secret",
}


def _parse_bool(value: str | bool | None, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def _parse_float(value: str | None, default: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    try:
        parsed = float(value) if value is not None else default
    except (TypeError, ValueError):
        return default
    return max(min_val, min(max_val, parsed))


def _parse_rate_options(raw: str | None, default_rate: float) -> tuple[float, ...]:
    default_options = [7.5, 8.5, 9.5, 10.5, 11.5, 12.5]
    if raw:
        parsed: list[float] = []
        for token in raw.split(","):
            try:
                val = round(float(token.strip()), 2)
                if 0.0 <= val <= 40.0 and val not in parsed:
                    parsed.append(val)
            except ValueError:
                continue
        if parsed:
            default_options = parsed
    if default_rate not in default_options:
        default_options.append(default_rate)
    return tuple(sorted(default_options))


MODEL_DIR = os.path.join(BASE_DIR, "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.environ.get("LOANSHIELD_DB_PATH") or os.environ.get("DB_PATH") or os.path.join(DATA_DIR, "loanshield.db")

_is_production = (
    _parse_bool(os.environ.get("RENDER"), default=False)
    or os.environ.get("FLASK_ENV", "").strip().lower() == "production"
    or os.environ.get("APP_ENV", "").strip().lower() == "production"
)
_raw_secret = os.environ.get("SECRET_KEY", "").strip()
if _is_production and _raw_secret.lower() in _PLACEHOLDER_SECRETS:
    raise RuntimeError(
        "SECRET_KEY environment variable must be set to a strong random value in production."
    )
SECRET_KEY = _raw_secret if _raw_secret.lower() not in _PLACEHOLDER_SECRETS else secrets.token_hex(32)
DEBUG = _parse_bool(os.environ.get("FLASK_DEBUG"), default=False)

# Configurable Risk Classification Thresholds (based on estimated model approval score)
RISK_LOW_THRESHOLD = _parse_float(os.environ.get("RISK_LOW_THRESHOLD"), default=0.70)
RISK_MEDIUM_THRESHOLD = _parse_float(os.environ.get("RISK_MEDIUM_THRESHOLD"), default=0.45)
if RISK_MEDIUM_THRESHOLD >= RISK_LOW_THRESHOLD:
    RISK_MEDIUM_THRESHOLD = max(0.10, round(RISK_LOW_THRESHOLD - 0.25, 2))

# Illustrative annual interest rate assumption for repayment indicator calculation (not a bank quote)
ILLUSTRATIVE_ANNUAL_RATE_PCT = _parse_float(
    os.environ.get("ILLUSTRATIVE_ANNUAL_RATE_PCT"), default=9.5, min_val=0.0, max_val=40.0
)
ILLUSTRATIVE_RATE_OPTIONS = _parse_rate_options(
    os.environ.get("ILLUSTRATIVE_RATE_OPTIONS"), ILLUSTRATIVE_ANNUAL_RATE_PCT
)

APP_NAME = "LoanShield"
APP_TAGLINE = "Clear Loan Risk Assessments & Repayment Planning."
APP_VERSION = "1.0.0"
