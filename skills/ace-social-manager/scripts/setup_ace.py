#!/usr/bin/env python3
"""
setup_ace.py - Interactive Complete-Beginner Setup Wizard for ACE.
Guides users step-by-step in plain English and safely saves ace_config.json
and .env.local privately on their computer.
"""
from __future__ import annotations

import argparse
import os
from typing import Dict

from ace_brain import sync_profile_from_config
from ace_config import (
    ACE_HOME,
    CONFIG_PATH,
    ENV_LOCAL_PATH,
    ensure_dirs,
    load_config,
    load_env,
    save_config,
    write_env_local,
)

COUNTRY_TIMEZONES = {
    "US": "America/New_York",
    "CA": "America/Toronto",
    "UK": "Europe/London",
    "AU": "Australia/Sydney",
    "PH": "Asia/Manila",
    "IN": "Asia/Kolkata",
    "SG": "Asia/Singapore",
    "GLOBAL": "America/New_York",
}


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        val = input(f"  {prompt}{suffix}: ").strip()
    except EOFError:
        return default
    return val if val else default


def run_wizard() -> int:
    ensure_dirs()
    cfg = load_config()
    load_env()

    print("====================================================================")
    print("  WELCOME BOSS — ACE (AUTOMATION CHIEF EXECUTIVE) SETUP WIZARD")
    print("====================================================================")
    print("You are the Boss. ACE is your Chief Executive.")
    print(f"Workspace : {ACE_HOME}")
    print("Tip: Just press ENTER to keep any [default] answer.\n")

    print("--- STEP 1 OF 3: YOUR CHANNEL & NICHE ------------------------------")
    cfg["creator_name"] = ask("What should ACE call you? (default: Boss)", cfg.get("creator_name", "Boss"))
    cfg["channel_name"] = ask("Your Page/Channel name (or working title)", cfg.get("channel_name", "My Channel"))
    cfg["niche"] = ask(
        "Main niche (e.g. everyday psychology, tech tips, dark history, student life)",
        cfg.get("niche", "everyday psychology"),
    )
    cfg["sub_niche"] = ask(
        "Short focus / angle",
        cfg.get("sub_niche", "relatable short stories & facts"),
    )
    cfg["content_style"] = ask("Content style (faceless / on-camera / animation)", cfg.get("content_style", "faceless"))

    print("\n--- STEP 2 OF 3: TARGET AUDIENCE & TIMEZONE ------------------------")
    print("  Options: US (highest ad RPM), UK, CA, AU, PH, IN, SG, GLOBAL")
    country = ask("Target viewer country code", cfg.get("target_country", "US")).upper()
    cfg["target_country"] = country
    default_tz = COUNTRY_TIMEZONES.get(country, cfg.get("target_timezone", "America/New_York"))
    cfg["target_timezone"] = ask("Target audience timezone", default_tz)
    cfg["local_timezone"] = ask("YOUR local timezone (e.g. Asia/Manila, America/New_York)", cfg.get("local_timezone", "Asia/Manila"))
    cfg["language"] = ask("Video language", cfg.get("language", "English"))

    cfg["setup_completed"] = True
    save_config(cfg)
    sync_profile_from_config()
    print(f"\n  [OK] Saved your channel profile -> {CONFIG_PATH}")

    print("\n--- STEP 3 OF 3: CONNECT YOUR PAGE? (100% OPTIONAL!) ---------------")
    print("  You can skip this right now and STILL use ACE for niche finding,")
    print("  viral topic ideas, 7-day calendars, captions, and Real-Frame covers!")
    print("")
    print("  1. Skip for now (Start in Mode 1: Strategy & Planning Mode)")
    print("  2. Connect Free Zernio (2 mins, $0, NO business docs -> Auto-Schedule Public Reels!)")
    print("  3. Connect Zernio + Free Meta Graph API (Full CEO Analytics & Fan Comment Replies)")
    choice = ask("Pick 1, 2, or 3", "1")

    env_updates: Dict[str, str] = {}
    if choice in {"2", "3"}:
        print("\n  [Zernio Setup]")
        print("  1) Sign up free at https://zernio.com (no credit card).")
        print("  2) Connect your Facebook Page (and optional YouTube/Instagram).")
        print("  3) Go to Settings -> API Keys -> Create Key.")
        z_key = ask("Paste ZERNIO_API_KEY (or press Enter to skip)", os.environ.get("ZERNIO_API_KEY", ""))
        z_acct = ask(
            "Paste ZERNIO_ACCOUNT_ID (or press Enter — ACE can auto-detect it later!)",
            os.environ.get("ZERNIO_ACCOUNT_ID", ""),
        )
        if z_key:
            env_updates["ZERNIO_API_KEY"] = z_key
        if z_acct:
            env_updates["ZERNIO_ACCOUNT_ID"] = z_acct

    if choice == "3":
        print("\n  [Meta Graph API Setup - For Analytics & Own-Page Comment Replies]")
        print("  See skills/ace-social-manager/references/beginner-setup-guide.md (Path C).")
        fb_id = ask("Paste FB_PAGE_ID (or press Enter to skip)", os.environ.get("FB_PAGE_ID", ""))
        fb_tok = ask("Paste FB_PAGE_ACCESS_TOKEN (or press Enter to skip)", os.environ.get("FB_PAGE_ACCESS_TOKEN", ""))
        if fb_id:
            env_updates["FB_PAGE_ID"] = fb_id
        if fb_tok:
            env_updates["FB_PAGE_ACCESS_TOKEN"] = fb_tok
        env_updates["FB_APP_LIVE_VERIFIED"] = "false"

    if env_updates or not ENV_LOCAL_PATH.exists():
        write_env_local(env_updates)
        print(f"  [OK] Saved private credentials locally -> {ENV_LOCAL_PATH} (gitignored!)")

    print("\n====================================================================")
    print("  SETUP COMPLETE!")
    print("  Next step: Open any new AI conversation and type:")
    print("")
    print("      run automation")
    print("====================================================================")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Beginner Setup Wizard")
    parser.add_argument("--non-interactive", action="store_true", help="Create default ace_config.json without prompting")
    args = parser.parse_args()
    if args.non_interactive:
        ensure_dirs()
        cfg = load_config()
        save_config(cfg)
        sync_profile_from_config()
        print(f"OK: Initialized default config at {CONFIG_PATH}")
        return 0
    return run_wizard()


if __name__ == "__main__":
    raise SystemExit(main())
