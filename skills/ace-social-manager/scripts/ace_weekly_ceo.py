#!/usr/bin/env python3
"""
ace_weekly_ceo.py - Weekly Executive CEO Report Card & Monetization ETA.

Delivered straight from ACE (Automation Chief Executive) to Boss:
  - Consistency Streak & Posting Cadence
  - Weekly +Deltas (Views, Followers, Target-Country Geo %)
  - Best Video of the Week vs. Biggest Drop-Off Lesson
  - Monetization ETA (projected days to 30K / 100K / 1M views at current pace)
  - Next Week's Top 3 High-ROI Executive Actions
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from typing import Any, Dict, List

from ace_brain import load_brain
from ace_config import REPORTS_DIR, detect_mode, ensure_dirs, load_config


def compute_streak_days(posts_log: List[Dict[str, Any]]) -> int:
    dates = set()
    for p in posts_log:
        ts = str(p.get("timestamp", ""))[:10]
        if len(ts) == 10:
            dates.add(ts)
    if not dates:
        return 0
    ordered = sorted(dates, reverse=True)
    streak = 1
    for i in range(len(ordered) - 1):
        d1 = datetime.strptime(ordered[i], "%Y-%m-%d").date()
        d2 = datetime.strptime(ordered[i + 1], "%Y-%m-%d").date()
        if (d1 - d2).days <= 2:  # Allow 1 rest day between uploads
            streak += 1
        else:
            break
    return streak


def estimate_eta_days(current: int, target: int, daily_velocity: float) -> str:
    if current >= target:
        return "UNLOCKED!"
    if daily_velocity <= 0:
        return "Need 2+ analytics scans to project"
    days = int(round((target - current) / daily_velocity))
    return f"~{max(1, days)} day(s) at {int(daily_velocity):,}/day"


def build_weekly_report() -> Dict[str, Any]:
    ensure_dirs()
    cfg = load_config()
    brain = load_brain()
    mode, _ = detect_mode()

    posts = brain.get("posts_log", [])
    snaps = brain.get("metrics_snapshots", [])
    dna = brain.get("learned_dna", {})
    goals = cfg.get("goals", {})
    g1 = int(goals.get("tier_1_views", 30000))
    g2 = int(goals.get("tier_2_views", 100000))
    g3 = int(goals.get("tier_3_views", 1000000))

    streak = compute_streak_days(posts)
    followers = 0
    total_views = 0
    weekly_views_gain = 0
    weekly_followers_gain = 0
    daily_velocity = 0.0
    best_video = None
    lesson_video = None

    if snaps:
        latest = snaps[-1]
        baseline = snaps[max(0, len(snaps) - 7)]
        followers = int(latest.get("followers", 0) or 0)
        total_views = int(latest.get("total_views", 0) or 0)
        weekly_views_gain = max(0, total_views - int(baseline.get("total_views", 0) or 0))
        weekly_followers_gain = followers - int(baseline.get("followers", 0) or 0)

        # Estimate daily velocity cleanly across snapshot window
        span_days = max(1, min(7, len(snaps)))
        if weekly_views_gain > 0:
            daily_velocity = weekly_views_gain / span_days
        elif total_views > 0:
            daily_velocity = total_views / max(1, len(posts) or 7)

        vids = latest.get("videos", [])
        if vids:
            ranked = sorted(vids, key=lambda x: int(x.get("views", 0) or 0), reverse=True)
            best_video = ranked[0]
            if len(ranked) >= 2:
                lesson_video = ranked[-1]

    actions: List[str] = []
    if dna.get("viral_breakouts"):
        top_b = dna["viral_breakouts"][0]
        actions.append(f"Film Part 2 sequel to '{top_b['title']}' ({top_b['multiplier']}x channel avg!) within 48 hours.")
    if mode == "MODE_1_NOT_CONNECTED":
        actions.append("Pick 3 scored ideas (>=85/100), generate scripts via Script Studio, and film your first batch.")
        actions.append("Connect free Zernio (2 mins, no business docs) via 2_Setup_My_Channel.bat to unlock Public auto-scheduling.")
    elif mode == "MODE_2_ZERNIO_PUBLISHER":
        actions.append("Keep your posting streak alive with 3-5 Public Reels scheduled in target prime-time slots.")
        actions.append("Connect free Meta Graph API (Path C, 10 mins) to unlock live +Deltas, Geo %, and automated ETA projections.")
    else:
        actions.append("Run Pre-Upload Video QA (Tools/4_Video_QA_And_AutoFix.bat) on every new clip before scheduling.")
        actions.append("Reply to all [HOT <1h!] fan comments on your Page to double early comment momentum.")
        if lesson_video:
            actions.append(f"Swap the live cover on '{lesson_video.get('title', 'lowest video')}' using A/B Lab to rescue CTR.")

    return {
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "boss_name": cfg.get("creator_name", "Boss"),
        "channel_name": cfg.get("channel_name", "My Channel"),
        "mode": mode,
        "streak_sessions": streak,
        "total_posts_logged": len(posts),
        "followers": followers,
        "weekly_followers_gain": weekly_followers_gain,
        "total_views": total_views,
        "weekly_views_gain": weekly_views_gain,
        "eta": {
            "30k_tier": estimate_eta_days(total_views, g1, daily_velocity),
            "100k_tier": estimate_eta_days(total_views, g2, daily_velocity),
            "1m_tier": estimate_eta_days(total_views, g3, daily_velocity),
        },
        "best_video": best_video,
        "lesson_video": lesson_video,
        "learned_rules": dna.get("rules", [])[:4],
        "top_3_actions": actions[:3],
    }


def render_weekly_text(data: Dict[str, Any]) -> str:
    boss = data["boss_name"]
    lines = [
        "====================================================================",
        f"  ACE WEEKLY EXECUTIVE BRIEFING — FOR {boss.upper()}",
        "====================================================================",
        f"Prepared By   : ACE (Automation Chief Executive)",
        f"Channel       : {data['channel_name']}  |  Active Mode: {data['mode']}",
        f"Generated UTC : {data['generated_utc']}",
        "",
        "--- MOMENTUM & CONSISTENCY STREAK ----------------------------------",
        f"  Active Streak  : {data['streak_sessions']} posting day(s)  |  Total Tracked Posts: {data['total_posts_logged']}",
        f"  Followers      : {data['followers']:,} ({data['weekly_followers_gain']:+d} recent)",
        f"  Tracked Views  : {data['total_views']:,} ({data['weekly_views_gain']:+d} recent)",
        "",
        "--- MONETIZATION VELOCITY ETA --------------------------------------",
        f"  30K View Tier  : {data['eta']['30k_tier']}",
        f"  100K View Tier : {data['eta']['100k_tier']}",
        f"  1M View Tier   : {data['eta']['1m_tier']}",
        "",
        "--- WINNER VS. LESSON ----------------------------------------------",
    ]
    if data["best_video"]:
        bv = data["best_video"]
        lines.append(f"  TOP WINNER : \"{bv.get('title', 'Untitled')}\" ({int(bv.get('views', 0)):,} views)")
    else:
        lines.append("  TOP WINNER : Publish & sync Mode 3 analytics to crown your first weekly winner!")
    if data["lesson_video"]:
        lv = data["lesson_video"]
        lines.append(f"  TO IMPROVE : \"{lv.get('title', 'Untitled')}\" ({int(lv.get('views', 0)):,} views) -> Test new cover via A/B Lab")

    lines += ["", f"--- NEXT WEEK'S TOP 3 HIGH-ROI MOVES FOR {boss.upper()} -------------------"]
    for i, act in enumerate(data["top_3_actions"], 1):
        lines.append(f"  {i}. {act}")

    lines.append("====================================================================")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Weekly Executive CEO Report Card")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    data = build_weekly_report()
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    text = render_weekly_text(data)
    out = REPORTS_DIR / "WEEKLY_CEO_REPORT.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[OK] Saved Executive Report Card -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
