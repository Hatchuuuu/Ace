#!/usr/bin/env python3
"""
ace_sweep.py - The 'run automation' 1-Second Smart-State Router.

Automatically detects whether the user is in:
  - MODE_1_NOT_CONNECTED   (Zero setup -> Full Niche, Topic, Idea, Caption & Cover Strategist)
  - MODE_2_ZERNIO_PUBLISHER (Free Zernio connected -> Strategy + Auto-Schedule Public Reels)
  - MODE_3_FULL_CEO        (Zernio + Meta Graph API -> Full Live Analytics, Geo %, Hot Comments & Learning)
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from ace_brain import get_brain_summary, sync_profile_from_config
from ace_config import (
    ACE_HOME,
    detect_mode,
    get_videos_dir,
    load_config,
    load_env,
)


def scan_local_videos(vdir: Path) -> Dict[str, Any]:
    if not vdir.exists():
        return {"total": 0, "ready_to_schedule": 0, "needs_caption": 0, "needs_cover": 0, "files": []}
    exts = {".mp4", ".mov", ".mkv", ".webm"}
    files: List[Dict[str, Any]] = []
    for p in sorted(vdir.iterdir()):
        if p.is_file() and p.suffix.lower() in exts:
            cap_file = vdir / f"{p.stem}_upload_pack.txt"
            cover_file = vdir / f"{p.stem}_cover_9x16.jpg"
            files.append({
                "filename": p.name,
                "size_mb": round(p.stat().st_size / (1024 * 1024), 2),
                "has_caption": cap_file.exists(),
                "has_cover": cover_file.exists(),
            })
    return {
        "total": len(files),
        "ready_to_schedule": sum(1 for f in files if f["has_caption"] and f["has_cover"]),
        "needs_caption": sum(1 for f in files if not f["has_caption"]),
        "needs_cover": sum(1 for f in files if not f["has_cover"]),
        "files": files[:30],
    }


def quick_zernio_status() -> Dict[str, Any]:
    api_key = os.environ.get("ZERNIO_API_KEY", "").strip()
    if not api_key:
        return {"connected": False}
    try:
        import requests  # type: ignore

        resp = requests.get(
            "https://zernio.com/api/v1/accounts",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=6,
        )
        if resp.status_code != 200:
            return {"connected": False, "error": f"HTTP {resp.status_code}"}
        raw = resp.json()
        accounts = raw if isinstance(raw, list) else raw.get("accounts", raw.get("data", []))
        return {
            "connected": True,
            "accounts_count": len(accounts),
            "platforms": [a.get("platform", "unknown") for a in accounts if isinstance(a, dict)],
        }
    except Exception as exc:
        return {"connected": False, "error": exc.__class__.__name__}


def quick_meta_status() -> Dict[str, Any]:
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not (page_id and token):
        return {"connected": False}
    try:
        import requests  # type: ignore

        resp = requests.get(
            f"https://graph.facebook.com/v21.0/{page_id}",
            params={"fields": "id,name,followers_count,fan_count", "access_token": token},
            timeout=6,
        )
        data = resp.json()
        if resp.status_code == 200 and "id" in data:
            return {
                "connected": True,
                "page_name": data.get("name", "Page"),
                "followers": data.get("followers_count", data.get("fan_count", 0)),
            }
        return {"connected": False, "error": data.get("error", {}).get("message", f"HTTP {resp.status_code}")}
    except Exception as exc:
        return {"connected": False, "error": exc.__class__.__name__}


def run_sweep(offline: bool = False) -> Dict[str, Any]:
    load_env()
    cfg = load_config()
    sync_profile_from_config()
    mode, flags = detect_mode()
    vdir = get_videos_dir(cfg)
    videos = scan_local_videos(vdir)
    brain = get_brain_summary()

    live: Dict[str, Any] = {"zernio": None, "meta": None}
    if not offline:
        if flags["zernio_ready"]:
            live["zernio"] = quick_zernio_status()
        if flags["meta_ready"]:
            live["meta"] = quick_meta_status()

    recommended_actions = []
    if mode == "MODE_1_NOT_CONNECTED":
        recommended_actions = [
            "Pick or sharpen your niche + scout TODAY'S live trending topics (no Page needed!)",
            "Score video ideas (0-100), build a 7-day calendar & generate a second-by-second Viral Script",
            "Deconstruct a viral winner you spotted OR generate 3 A/B Hook & Cover variants",
            f"Run Pre-Upload Video QA + captions + Real-Frame covers ({videos['total']} video(s) in videos/)",
            "Connect your Facebook Page / YouTube / Instagram step-by-step (2-min beginner guide)",
        ]
    elif mode == "MODE_2_ZERNIO_PUBLISHER":
        recommended_actions = [
            "Scout today's live trends & generate second-by-second viral scripts guided by your Brain",
            f"Run Video QA + build captions ({videos['needs_caption']} pending) & Real-Frame covers ({videos['needs_cover']} pending)",
            f"Auto-schedule {videos['ready_to_schedule']} ready video(s) as Public Reels at Target Prime Time",
            "Open Weekly CEO Report Card OR upgrade to Mode 3 (free Meta API) for live views & hot fan replies",
        ]
    else:
        recommended_actions = [
            "Run Traffic & Geo Country % Radar + Weekly CEO Report Card (updates Self-Learning Brain!)",
            "Check [HOT <1h!] own-page fan comments and reply in 1 key press",
            "Scout today's live trends / viral Part 2 sequels + generate A/B Hooks & Live Cover Swaps",
            f"Run Video QA + auto-schedule ready videos ({videos['total']} in folder)",
        ]

    return {
        "timestamp_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "ace_home": str(ACE_HOME),
        "mode": mode,
        "flags": flags,
        "channel": {
            "creator_name": cfg.get("creator_name", "Boss"),
            "channel_name": cfg.get("channel_name", "My Channel"),
            "niche": cfg.get("niche", "everyday psychology"),
            "sub_niche": cfg.get("sub_niche", ""),
            "target_country": cfg.get("target_country", "US"),
            "target_timezone": cfg.get("target_timezone", "America/New_York"),
            "setup_completed": bool(cfg.get("setup_completed", False)),
        },
        "videos": videos,
        "brain_summary": {
            "ideas_logged": brain["ideas_logged"],
            "posts_logged": brain["posts_logged"],
            "snapshots_count": brain["snapshots_count"],
            "latest_deltas": brain["latest_deltas"],
            "rules": brain["learned_dna"].get("rules", [])[:4],
            "viral_breakouts": brain["learned_dna"].get("viral_breakouts", [])[:3],
        },
        "live_status": live,
        "recommended_actions": recommended_actions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE 'run automation' Smart-State Sweep")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    parser.add_argument("--offline", action="store_true", help="Skip live API pings")
    args = parser.parse_args()

    data = run_sweep(offline=args.offline)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    ch = data["channel"]
    vids = data["videos"]
    brain = data["brain_summary"]
    print("====================================================================")
    print(f"  ACE (AUTOMATION CHIEF EXECUTIVE) — EXECUTIVE BRIEF FOR {ch['creator_name'].upper()}")
    print("====================================================================")
    print(f"Active Mode   : {data['mode']}")
    print(f"Channel       : {ch['channel_name']}  |  Niche: {ch['niche']}")
    print(f"Target Market : {ch['target_country']} ({ch['target_timezone']})")
    print(f"Local Videos  : {vids['total']} total | {vids['ready_to_schedule']} ready | {vids['needs_caption']} need captions | {vids['needs_cover']} need covers")
    print(f"Brain Memory  : {brain['ideas_logged']} ideas | {brain['posts_logged']} posts | {brain['snapshots_count']} metric snapshots")
    if brain["rules"]:
        print("\nTop Learned Rules:")
        for i, r in enumerate(brain["rules"], 1):
            print(f"  {i}. {r}")
    print("\nRecommended Next Actions:")
    for i, act in enumerate(data["recommended_actions"], 1):
        print(f"  {i}. {act}")
    print("====================================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
