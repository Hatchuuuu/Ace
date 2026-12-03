#!/usr/bin/env python3
"""
ace_traffic_radar.py - Live Goal Bars (30K/100K/1M), Geo Country % Radar,
Viral Breakout Detector & Automatic Self-Learning Brain Sync.
"""
from __future__ import annotations

import argparse
from typing import Any, Dict, List

from ace_brain import ingest_metrics_snapshot
from ace_config import REPORTS_DIR, detect_mode, ensure_dirs, load_config


def progress_bar(current: int, target: int, width: int = 24) -> str:
    target = max(1, target)
    pct = min(100.0, (current / target) * 100.0)
    filled = int(round((pct / 100.0) * width))
    return f"[{'#' * filled}{'.' * (width - filled)}] {pct:5.1f}% ({current:,} / {target:,})"


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Traffic, Geo % & Viral Breakout Radar")
    parser.add_argument("--limit", type=int, default=20, help="Number of recent Reels/videos to analyze")
    args = parser.parse_args()

    ensure_dirs()
    cfg = load_config()
    mode, flags = detect_mode()

    if not flags["meta_ready"]:
        print("====================================================================")
        print("  ACE TRAFFIC & GEO RADAR (REQUIRES MODE 3 - META GRAPH API)")
        print("====================================================================")
        print(f"Current Mode: {mode}")
        print("")
        print("You haven't connected Meta Graph API yet — and that's completely fine!")
        print("Whenever you want live views, 30K/100K/1M goal bars, Country % radar,")
        print("and automatic Self-Learning Brain updates:")
        print("  1. Follow Path C (10 mins, $0) in:")
        print("     skills/ace-social-manager/references/beginner-setup-guide.md")
        print("  2. Double-click 2_Setup_My_Channel.bat to save FB_PAGE_ID & Token.")
        print("====================================================================")
        return 0

    from meta_graph_client import (
        fetch_country_breakdown,
        fetch_page_overview,
        fetch_recent_videos,
        fetch_video_insights,
    )

    try:
        overview = fetch_page_overview()
        videos = fetch_recent_videos(limit=args.limit)
        countries = fetch_country_breakdown()
    except Exception as exc:
        print(f"[FIX THIS] Could not fetch Meta analytics: {exc}")
        return 1

    followers = int(overview.get("followers_count") or overview.get("fan_count") or 0)
    page_name = overview.get("name", cfg.get("channel_name", "Page"))
    target_country = str(cfg.get("target_country", "US")).upper()

    total_country_sum = sum(countries.values()) or 0
    target_country_count = countries.get(target_country, 0)
    target_country_pct = (target_country_count / total_country_sum * 100.0) if total_country_sum else 0.0

    video_rows: List[Dict[str, Any]] = []
    total_views = 0
    for v in videos:
        vid_id = str(v.get("id", ""))
        title = (v.get("title") or v.get("description") or "Untitled").splitlines()[0][:65]
        views = int(v.get("views") or 0)
        if views == 0 and vid_id:
            ins = fetch_video_insights(vid_id)
            views = ins.get("total_video_views", 0)
        total_views += views
        video_rows.append({"id": vid_id, "title": title, "views": views, "replays": 0, "shares": 0, "comments": 0})

    # Feed live metrics straight into the Self-Learning Brain!
    learned = ingest_metrics_snapshot({
        "followers": followers,
        "total_views": total_views,
        "target_country_pct": round(target_country_pct, 1),
        "videos": video_rows,
    })
    deltas = learned["deltas"]
    dna = learned["learned_dna"]

    goals = cfg.get("goals", {})
    g1 = int(goals.get("tier_1_views", 30000))
    g2 = int(goals.get("tier_2_views", 100000))
    g3 = int(goals.get("tier_3_views", 1000000))
    gf = int(goals.get("follower_goal", 10000))

    lines = [
        "====================================================================",
        "  ACE LIVE TRAFFIC, GEO COUNTRY % & GOAL RADAR",
        "====================================================================",
        f"Page          : {page_name}",
        f"Followers     : {followers:,} ({deltas['followers_delta']:+d} since last scan)",
        f"Recent Views  : {total_views:,} ({deltas['views_delta']:+d} since last scan across {len(video_rows)} videos)",
        "",
        "--- MONETIZATION & GROWTH PROGRESS BARS ----------------------------",
        f"  Followers : {progress_bar(followers, gf)}",
        f"  30K Tier  : {progress_bar(total_views, g1)}",
        f"  100K Tier : {progress_bar(total_views, g2)}",
        f"  1M Tier   : {progress_bar(total_views, g3)}",
        "",
        f"--- GEO AUDIENCE RADAR (TARGET: {target_country}) -----------------------------",
    ]
    if total_country_sum:
        top_c = sorted(countries.items(), key=lambda kv: kv[1], reverse=True)[:6]
        for code, cnt in top_c:
            pct = cnt / total_country_sum * 100.0
            marker = " <-- TARGET" if code.upper() == target_country else ""
            lines.append(f"  {code:4}: {pct:5.1f}% ({cnt:,}){marker}")
    else:
        lines.append("  Country breakdown needs ~100+ followers/views before Meta unlocks geo insights.")

    lines += ["", "--- TOP VIDEOS RANKED BY VIEWS -------------------------------------"]
    for idx, row in enumerate(sorted(video_rows, key=lambda x: x["views"], reverse=True)[:10], 1):
        lines.append(f"  {idx:2d}. {row['views']:7,} views | {row['title']}")

    lines += ["", "--- SELF-LEARNING BRAIN AUTO-INSIGHTS ------------------------------"]
    for idx, r in enumerate(dna.get("rules", []), 1):
        lines.append(f"  {idx}. {r}")

    lines.append("====================================================================")
    report = "\n".join(lines) + "\n"
    out = REPORTS_DIR / "TRAFFIC_REPORT.txt"
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"[OK] Saved -> {out}  (and synced into Self-Learning Brain!)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
