#!/usr/bin/env python3
"""
ace_config.py - Portable workspace, config, and .env.local loader for ACE.
Zero hardcoded personal paths or channel names. Works both inside the ACE repo
and when installed into an AI agent's global skills directory.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

# Ensure Windows terminals handle Unicode cleanly without crashing on emojis/symbols
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent

DEFAULT_CONFIG: Dict[str, Any] = {
    "channel_name": "My Channel",
    "creator_name": "Boss",
    "niche": "everyday psychology",
    "sub_niche": "relatable brain glitches & short stories",
    "platforms": ["facebook_reels", "youtube_shorts"],
    "target_country": "US",
    "target_timezone": "America/New_York",
    "local_timezone": "UTC",
    "language": "English",
    "content_style": "faceless",
    "brand_voice": "punchy, curiosity-driven, plain English, zero clickbait",
    "posting_slots_target_tz": ["08:30", "12:30", "18:30"],
    "goals": {
        "tier_1_views": 30000,
        "tier_2_views": 100000,
        "tier_3_views": 1000000,
        "follower_goal": 10000,
    },
    "series_prefix": "EP",
    "default_hashtags": ["#Reels", "#Shorts", "#DidYouKnow"],
    "videos_dir": "videos",
    "setup_completed": False,
}


def resolve_ace_home() -> Path:
    """Resolve the ACE workspace directory reliably from any execution location."""
    env_home = os.environ.get("ACE_HOME", "").strip()
    if env_home:
        p = Path(env_home).expanduser().resolve()
        if p.exists():
            return p

    # Pointer file created by 1_Install_ACE_Skill.bat / install_ace.sh
    pointer = SKILL_DIR / "ace_workspace.txt"
    if pointer.exists():
        raw = pointer.read_text(encoding="utf-8", errors="ignore").strip()
        if raw:
            p = Path(raw).expanduser().resolve()
            if p.exists():
                return p

    # Running directly inside <ACE_REPO>/skills/ace-social-manager/scripts/
    repo_candidate = SKILL_DIR.parent.parent
    if (repo_candidate / "ace_config.example.json").exists() or (repo_candidate / ".env.example").exists():
        return repo_candidate.resolve()

    # Fallback portable home directory
    fallback = Path.home() / ".ace"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


ACE_HOME = resolve_ace_home()
CONFIG_PATH = ACE_HOME / "ace_config.json"
EXAMPLE_CONFIG_PATH = ACE_HOME / "ace_config.example.json"
ENV_LOCAL_PATH = ACE_HOME / ".env.local"
DATA_DIR = ACE_HOME / "data"
REPORTS_DIR = ACE_HOME / "reports"
BRAIN_PATH = DATA_DIR / "ace_brain.json"


def ensure_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    get_videos_dir().mkdir(parents=True, exist_ok=True)


def parse_env_file(path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not path.exists():
        return values
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def load_env(override: bool = False) -> Dict[str, str]:
    """Load .env.local (and fallback .env) into os.environ safely."""
    merged: Dict[str, str] = {}
    for candidate in (ACE_HOME / ".env", ENV_LOCAL_PATH):
        parsed = parse_env_file(candidate)
        for k, v in parsed.items():
            merged[k] = v
            if override or not os.environ.get(k):
                if v:
                    os.environ[k] = v
    return merged


def write_env_local(updates: Dict[str, str]) -> Path:
    """Safely create or update .env.local without printing secrets."""
    existing = parse_env_file(ENV_LOCAL_PATH)
    existing.update({k: v for k, v in updates.items() if v is not None})

    ordered_keys = [
        "ZERNIO_API_KEY",
        "ZERNIO_ACCOUNT_ID",
        "ZERNIO_YOUTUBE_ACCOUNT_ID",
        "ZERNIO_INSTAGRAM_ACCOUNT_ID",
        "FB_PAGE_ID",
        "FB_PAGE_ACCESS_TOKEN",
        "FB_APP_LIVE_VERIFIED",
    ]
    if "FB_APP_LIVE_VERIFIED" not in existing or not existing["FB_APP_LIVE_VERIFIED"]:
        existing["FB_APP_LIVE_VERIFIED"] = "false"

    lines = [
        "# ACE Local Credentials (Private - Ignored by Git)",
        "# NEVER paste real keys into an AI chat or push this file to GitHub.",
        "",
    ]
    seen = set()
    for key in ordered_keys:
        lines.append(f"{key}={existing.get(key, '')}")
        seen.add(key)
    for key, val in existing.items():
        if key not in seen:
            lines.append(f"{key}={val}")

    ENV_LOCAL_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ENV_LOCAL_PATH


def load_config() -> Dict[str, Any]:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if EXAMPLE_CONFIG_PATH.exists():
        try:
            example_data = json.loads(EXAMPLE_CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(example_data, dict):
                cfg.update(example_data)
        except Exception:
            pass
    if CONFIG_PATH.exists():
        try:
            user_data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(user_data, dict):
                cfg.update(user_data)
        except Exception:
            pass
    return cfg


def save_config(cfg: Dict[str, Any]) -> Path:
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return CONFIG_PATH


def get_videos_dir(cfg: Dict[str, Any] | None = None) -> Path:
    cfg = cfg or load_config()
    raw = str(cfg.get("videos_dir") or "videos").strip()
    p = Path(raw)
    if not p.is_absolute():
        p = ACE_HOME / p
    return p


def detect_mode() -> Tuple[str, Dict[str, bool]]:
    """Detect active ACE operating mode based on configured credentials."""
    load_env()
    has_zernio_key = bool(os.environ.get("ZERNIO_API_KEY", "").strip())
    has_zernio_acct = bool(
        os.environ.get("ZERNIO_ACCOUNT_ID", "").strip()
        or os.environ.get("ZERNIO_YOUTUBE_ACCOUNT_ID", "").strip()
        or os.environ.get("ZERNIO_INSTAGRAM_ACCOUNT_ID", "").strip()
    )
    has_meta_id = bool(os.environ.get("FB_PAGE_ID", "").strip())
    has_meta_token = bool(os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip())

    zernio_ready = has_zernio_key
    meta_ready = has_meta_id and has_meta_token

    flags = {
        "has_config": CONFIG_PATH.exists(),
        "has_env_local": ENV_LOCAL_PATH.exists(),
        "zernio_ready": zernio_ready,
        "zernio_account_configured": has_zernio_acct,
        "meta_ready": meta_ready,
        "fb_app_live_verified": os.environ.get("FB_APP_LIVE_VERIFIED", "false").strip().lower() == "true",
    }

    if zernio_ready and meta_ready:
        return "MODE_3_FULL_CEO", flags
    if meta_ready and not zernio_ready:
        return "MODE_3_FULL_CEO", flags
    if zernio_ready:
        return "MODE_2_ZERNIO_PUBLISHER", flags
    return "MODE_1_NOT_CONNECTED", flags


def mask_secret(value: str) -> str:
    val = (value or "").strip()
    if not val:
        return "(not set)"
    if len(val) <= 8:
        return "*" * len(val)
    return f"{val[:4]}...{val[-4:]}"
