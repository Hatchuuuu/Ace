#!/usr/bin/env python3
"""
ace_doctor.py - Plain-English 1-Click Beginner Health Checker for ACE.
Shows simple [OK] / [INFO] / [FIX THIS] checks with zero scary tracebacks.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import sys
from pathlib import Path

from ace_config import (
    ACE_HOME,
    BRAIN_PATH,
    CONFIG_PATH,
    ENV_LOCAL_PATH,
    detect_mode,
    get_videos_dir,
    load_config,
    load_env,
    mask_secret,
)


def check_package(import_name: str) -> bool:
    try:
        importlib.import_module(import_name)
        return True
    except Exception:
        return False


def ping_zernio(api_key: str) -> tuple[bool, str]:
    try:
        import requests  # type: ignore

        resp = requests.get(
            "https://zernio.com/api/v1/accounts",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            accounts = data if isinstance(data, list) else data.get("accounts", data.get("data", []))
            return True, f"Connected! Found {len(accounts)} linked social account(s)."
        return False, f"Zernio returned HTTP {resp.status_code} (double-check ZERNIO_API_KEY in .env.local)."
    except Exception as exc:
        return False, f"Could not reach Zernio ({exc.__class__.__name__}). Check internet connection."


def ping_meta(page_id: str, token: str) -> tuple[bool, str]:
    try:
        import requests  # type: ignore

        resp = requests.get(
            f"https://graph.facebook.com/v21.0/{page_id}",
            params={"fields": "id,name,followers_count", "access_token": token},
            timeout=10,
        )
        data = resp.json()
        if resp.status_code == 200 and "id" in data:
            name = data.get("name", "Page")
            followers = data.get("followers_count", "?")
            return True, f"Connected to Page '{name}' (Followers: {followers})."
        err = data.get("error", {}).get("message", f"HTTP {resp.status_code}")
        return False, f"Meta API error: {err}"
    except Exception as exc:
        return False, f"Could not reach Meta Graph API ({exc.__class__.__name__})."


def run_doctor(offline: bool = False) -> dict:
    load_env()
    cfg = load_config()
    mode, flags = detect_mode()
    checks = []

    # 1. Python version
    py_ok = sys.version_info >= (3, 9)
    checks.append({
        "name": "Python Version",
        "status": "OK" if py_ok else "FIX THIS",
        "detail": f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        + ("" if py_ok else " (Install Python 3.10+ from python.org)"),
    })

    # 2. Required packages
    pkgs = [("requests", "requests"), ("PIL", "Pillow"), ("dotenv", "python-dotenv")]
    missing = [pip_name for mod, pip_name in pkgs if not check_package(mod)]
    checks.append({
        "name": "Python Libraries",
        "status": "OK" if not missing else "FIX THIS",
        "detail": "All installed (requests, Pillow, python-dotenv)."
        if not missing
        else f"Missing: {', '.join(missing)}. Run 1_Install_ACE_Skill.bat or 'pip install -r requirements.txt'.",
    })

    # 3. FFmpeg (for Real-Frame Covers)
    ffmpeg_path = shutil.which("ffmpeg")
    checks.append({
        "name": "FFmpeg (Real-Frame Covers)",
        "status": "OK" if ffmpeg_path else "INFO",
        "detail": f"Ready ({ffmpeg_path})"
        if ffmpeg_path
        else "Not installed yet (optional). Needed only for automatic video frame covers: run 'winget install Gyan.FFmpeg'.",
    })

    # 4. Channel Config
    checks.append({
        "name": "Channel Profile (ace_config.json)",
        "status": "OK" if CONFIG_PATH.exists() else "INFO",
        "detail": f"Channel: '{cfg.get('channel_name')}' | Niche: '{cfg.get('niche')}' | Target: {cfg.get('target_country')}"
        if CONFIG_PATH.exists()
        else "Using defaults. Double-click 2_Setup_My_Channel.bat anytime to personalize your channel!",
    })

    # 5. Self-Learning Brain
    checks.append({
        "name": "Self-Learning Brain (data/ace_brain.json)",
        "status": "OK" if BRAIN_PATH.exists() else "INFO",
        "detail": f"Active at {BRAIN_PATH}" if BRAIN_PATH.exists() else "Will auto-create on your first 'run automation'!",
    })

    # 6. Videos drop folder
    vdir = get_videos_dir(cfg)
    vids = sorted([p for p in vdir.glob("*") if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}]) if vdir.exists() else []
    checks.append({
        "name": "Videos Folder",
        "status": "OK",
        "detail": f"{len(vids)} video file(s) ready in {vdir}",
    })

    # 7. Zernio Connection (Mode 2)
    z_key = os.environ.get("ZERNIO_API_KEY", "").strip()
    if not z_key:
        checks.append({
            "name": "Zernio Auto-Publisher (Mode 2 - Optional)",
            "status": "INFO",
            "detail": "Not connected yet (totally fine! Mode 1 Strategy Mode works 100% without it). Connect free at zernio.com anytime.",
        })
    elif offline:
        checks.append({
            "name": "Zernio Auto-Publisher (Mode 2)",
            "status": "OK",
            "detail": f"API key configured ({mask_secret(z_key)}). Offline check skipped.",
        })
    else:
        ok, msg = ping_zernio(z_key)
        checks.append({
            "name": "Zernio Auto-Publisher (Mode 2)",
            "status": "OK" if ok else "FIX THIS",
            "detail": msg,
        })

    # 8. Meta Graph API (Mode 3)
    fb_id = os.environ.get("FB_PAGE_ID", "").strip()
    fb_tok = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not (fb_id and fb_tok):
        checks.append({
            "name": "Meta Graph API Analytics (Mode 3 - Optional)",
            "status": "INFO",
            "detail": "Not connected yet (optional). Add later for live views, Country % radar, and 1-key fan comment replies.",
        })
    elif offline:
        checks.append({
            "name": "Meta Graph API Analytics (Mode 3)",
            "status": "OK",
            "detail": f"Page ID {fb_id} + Token ({mask_secret(fb_tok)}) configured. Offline check skipped.",
        })
    else:
        ok, msg = ping_meta(fb_id, fb_tok)
        checks.append({
            "name": "Meta Graph API Analytics (Mode 3)",
            "status": "OK" if ok else "FIX THIS",
            "detail": msg,
        })

    # 9. Dev-Mode Safety Guard
    checks.append({
        "name": "Dev-Mode Gear-Icon Safety Guard",
        "status": "OK",
        "detail": "ARMED (blocks accidental 0-view private Graph API Reels!)"
        if not flags["fb_app_live_verified"]
        else "LIVE VERIFIED (FB_APP_LIVE_VERIFIED=true — only use if your Meta App passed App Review).",
    })

    # 10. Global AI Skill Installation Check
    agent_skill = Path.home() / ".agents" / "skills" / "ace-social-manager" / "SKILL.md"
    checks.append({
        "name": "Global AI Skill ('run automation' trigger)",
        "status": "OK" if agent_skill.exists() else "INFO",
        "detail": f"Installed at {agent_skill}"
        if agent_skill.exists()
        else "Not copied to ~/.agents/skills yet. Double-click 1_Install_ACE_Skill.bat so 'run automation' works in any new AI chat!",
    })

    return {
        "ace_home": str(ACE_HOME),
        "active_mode": mode,
        "env_local_exists": ENV_LOCAL_PATH.exists(),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Beginner Setup Health Checker")
    parser.add_argument("--offline", action="store_true", help="Skip live API network pings")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    result = run_doctor(offline=args.offline)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    print("====================================================================")
    print("  ACE SETUP DOCTOR - PLAIN-ENGLISH HEALTH CHECK")
    print("====================================================================")
    print(f"ACE Folder  : {result['ace_home']}")
    print(f"Active Mode : {result['active_mode']}")
    print("--------------------------------------------------------------------")
    has_error = False
    for c in result["checks"]:
        badge = f"[{c['status']:^8}]"
        if c["status"] == "FIX THIS":
            has_error = True
        print(f" {badge} {c['name']}")
        print(f"            {c['detail']}")
    print("====================================================================")
    if has_error:
        print("Action needed: Fix the [FIX THIS] items above, then run this check again!")
        return 1
    print("All clear! Open any new AI chat and type:  run automation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
