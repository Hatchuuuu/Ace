#!/usr/bin/env python3
"""
ace_brain.py - ACE Self-Learning Brain Engine.

Remembers your niche, style, approved/rejected topics, scheduled posts, and
historical metrics across every new AI conversation. In Mode 3 (or when metrics
are logged), computes +Deltas, detects winning hook/topic/hour DNA, flags flops
to avoid, and spots 2x+ Viral Breakouts for immediate Part 2 sequels.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from ace_config import BRAIN_PATH, REPORTS_DIR, ensure_dirs, load_config


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def default_brain() -> Dict[str, Any]:
    cfg = load_config()
    return {
        "schema_version": 1,
        "created_at": utc_now_iso(),
        "updated_at": utc_now_iso(),
        "profile": {
            "channel_name": cfg.get("channel_name", "My Channel"),
            "niche": cfg.get("niche", "everyday psychology"),
            "sub_niche": cfg.get("sub_niche", ""),
            "target_country": cfg.get("target_country", "US"),
            "target_timezone": cfg.get("target_timezone", "America/New_York"),
            "content_style": cfg.get("content_style", "faceless"),
            "brand_voice": cfg.get("brand_voice", ""),
        },
        "ideas_history": [],
        "posts_log": [],
        "metrics_snapshots": [],
        "learned_dna": {
            "winning_hooks": [],
            "winning_topics": [],
            "winning_hours": [],
            "avoid_patterns": [],
            "viral_breakouts": [],
            "rules": [
                "Open every short video with an instant curiosity hook in under 2.5 seconds (zero slow intros).",
                "Keep vertical 9:16 covers 100% real-frame with a 5-7 word two-line headline inside the center grid-safe zone.",
                "Never use engagement-bait captions ('Comment YES', 'Tag 5 friends'); ask one natural human question instead.",
            ],
        },
    }


def load_brain() -> Dict[str, Any]:
    ensure_dirs()
    if not BRAIN_PATH.exists():
        brain = default_brain()
        save_brain(brain)
        return brain
    try:
        data = json.loads(BRAIN_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            base = default_brain()
            for k, v in base.items():
                data.setdefault(k, v)
            for k, v in base["learned_dna"].items():
                data["learned_dna"].setdefault(k, v)
            return data
    except Exception:
        pass
    brain = default_brain()
    save_brain(brain)
    return brain


def save_brain(brain: Dict[str, Any]) -> Path:
    ensure_dirs()
    brain["updated_at"] = utc_now_iso()
    BRAIN_PATH.write_text(json.dumps(brain, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return BRAIN_PATH


def sync_profile_from_config(brain: Dict[str, Any] | None = None) -> Dict[str, Any]:
    brain = brain or load_brain()
    cfg = load_config()
    brain["profile"].update({
        "channel_name": cfg.get("channel_name", brain["profile"].get("channel_name", "My Channel")),
        "niche": cfg.get("niche", brain["profile"].get("niche", "")),
        "sub_niche": cfg.get("sub_niche", brain["profile"].get("sub_niche", "")),
        "target_country": cfg.get("target_country", brain["profile"].get("target_country", "US")),
        "target_timezone": cfg.get("target_timezone", brain["profile"].get("target_timezone", "America/New_York")),
        "content_style": cfg.get("content_style", brain["profile"].get("content_style", "faceless")),
        "brand_voice": cfg.get("brand_voice", brain["profile"].get("brand_voice", "")),
    })
    save_brain(brain)
    return brain


def log_idea(
    title: str,
    status: str = "pitched",
    score: int = 0,
    hook_style: str = "curiosity",
    notes: str = "",
) -> Dict[str, Any]:
    brain = load_brain()
    entry = {
        "timestamp": utc_now_iso(),
        "title": title.strip(),
        "status": status.strip().lower(),
        "score": int(score),
        "hook_style": hook_style.strip().lower(),
        "notes": notes.strip(),
    }
    brain["ideas_history"].append(entry)
    # Keep recent 250 ideas bounded
    brain["ideas_history"] = brain["ideas_history"][-250:]
    if entry["status"] == "rejected":
        pattern = f"Avoid topic angle similar to rejected idea: '{entry['title']}'"
        if pattern not in brain["learned_dna"]["avoid_patterns"]:
            brain["learned_dna"]["avoid_patterns"].append(pattern)
            brain["learned_dna"]["avoid_patterns"] = brain["learned_dna"]["avoid_patterns"][-30:]
    save_brain(brain)
    return entry


def log_post(
    title: str,
    platform: str = "facebook_reels",
    hook_style: str = "curiosity",
    topic_tag: str = "general",
    posting_hour: str = "08:30",
    duration_sec: int = 25,
    status: str = "scheduled",
    external_id: str = "",
) -> Dict[str, Any]:
    brain = load_brain()
    entry = {
        "timestamp": utc_now_iso(),
        "title": title.strip(),
        "platform": platform.strip().lower(),
        "hook_style": hook_style.strip().lower(),
        "topic_tag": topic_tag.strip().lower(),
        "posting_hour": posting_hour.strip(),
        "duration_sec": int(duration_sec),
        "status": status.strip().lower(),
        "external_id": external_id.strip(),
    }
    brain["posts_log"].append(entry)
    brain["posts_log"] = brain["posts_log"][-500:]
    save_brain(brain)
    return entry


def ingest_metrics_snapshot(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ingest a metrics snapshot:
      {
        "followers": 120,
        "total_views": 4500,
        "target_country_pct": 64.5,
        "videos": [
          {"id": "...", "title": "...", "views": 1800, "replays": 420,
           "shares": 35, "comments": 19, "hook_style": "mystery",
           "topic_tag": "sleep", "posting_hour": "08:30"}
        ]
      }
    Computes +Deltas against previous snapshot and refreshes learned_dna!
    """
    brain = load_brain()
    prev = brain["metrics_snapshots"][-1] if brain["metrics_snapshots"] else None

    followers = int(snapshot.get("followers", 0) or 0)
    total_views = int(snapshot.get("total_views", 0) or 0)
    target_pct = float(snapshot.get("target_country_pct", 0.0) or 0.0)
    videos = snapshot.get("videos", []) or []

    deltas = {
        "followers_delta": followers - int(prev.get("followers", 0)) if prev else 0,
        "views_delta": total_views - int(prev.get("total_views", 0)) if prev else 0,
        "target_pct_delta": round(target_pct - float(prev.get("target_country_pct", 0.0)), 1) if prev else 0.0,
    }

    record = {
        "timestamp": utc_now_iso(),
        "followers": followers,
        "total_views": total_views,
        "target_country_pct": round(target_pct, 1),
        "deltas": deltas,
        "videos": videos[:50],
    }
    brain["metrics_snapshots"].append(record)
    brain["metrics_snapshots"] = brain["metrics_snapshots"][-90:]

    _recompute_learning(brain, videos, target_pct)
    save_brain(brain)
    return {"deltas": deltas, "learned_dna": brain["learned_dna"]}


def _recompute_learning(brain: Dict[str, Any], videos: List[Dict[str, Any]], target_pct: float) -> None:
    if not videos:
        return

    # Cross-reference posts_log metadata by title if video lacks hook_style/posting_hour
    log_by_title = {p.get("title", "").lower(): p for p in brain.get("posts_log", [])}

    views_list = [int(v.get("views", 0) or 0) for v in videos]
    avg_views = max(1.0, sum(views_list) / max(1, len(views_list)))

    hook_scores: Dict[str, List[float]] = defaultdict(list)
    topic_scores: Dict[str, List[float]] = defaultdict(list)
    hour_scores: Dict[str, List[float]] = defaultdict(list)

    breakouts: List[Dict[str, Any]] = []
    avoid: List[str] = [a for a in brain["learned_dna"].get("avoid_patterns", []) if a.startswith("Avoid topic angle")]

    for v in videos:
        title = str(v.get("title", "Untitled")).strip()
        views = int(v.get("views", 0) or 0)
        replays = int(v.get("replays", 0) or 0)
        shares = int(v.get("shares", 0) or 0)
        comments = int(v.get("comments", 0) or 0)
        ratio = round(views / avg_views, 2)

        meta = log_by_title.get(title.lower(), {})
        hook = str(v.get("hook_style") or meta.get("hook_style") or "general").lower()
        topic = str(v.get("topic_tag") or meta.get("topic_tag") or "general").lower()
        hour = str(v.get("posting_hour") or meta.get("posting_hour") or "").strip()

        # Composite quality score weights views + replays + shares + comments
        quality = views + (replays * 2.0) + (shares * 15.0) + (comments * 8.0)
        hook_scores[hook].append(quality)
        topic_scores[topic].append(quality)
        if hour:
            hour_scores[hour].append(quality)

        if views >= 100 and ratio >= 2.0:
            breakouts.append({
                "title": title,
                "views": views,
                "multiplier": ratio,
                "sequel_pitch": f"Part 2 / Deep-Dive Sequel to '{title}' (beat channel average by {ratio}x!)",
                "detected_at": utc_now_iso(),
            })
        elif len(videos) >= 4 and ratio <= 0.45 and avg_views >= 80:
            avoid.append(
                f"Low traction ({ratio}x avg): '{title}' [hook={hook}, hour={hour or 'unknown'}] - tighten 0-2s hook"
            )

    def rank_bucket(bucket: Dict[str, List[float]]) -> List[str]:
        scored = [
            (sum(vals) / len(vals), name)
            for name, vals in bucket.items()
            if name and name != "general"
        ]
        scored.sort(reverse=True)
        return [name for _, name in scored[:5]]

    winning_hooks = rank_bucket(hook_scores)
    winning_topics = rank_bucket(topic_scores)
    winning_hours = rank_bucket(hour_scores)

    rules: List[str] = []
    if winning_hooks:
        rules.append(f"DOUBLE DOWN on winning hook style(s): {', '.join(winning_hooks[:3])}.")
    if winning_topics:
        rules.append(f"HIGH-DEMAND topics on your channel: {', '.join(winning_topics[:3])}.")
    if winning_hours:
        rules.append(f"BEST proven posting hour(s) (target TZ): {', '.join(winning_hours[:3])}.")
    if breakouts:
        top_b = sorted(breakouts, key=lambda x: x["views"], reverse=True)[0]
        rules.append(f"VIRAL BREAKOUT DETECTED: '{top_b['title']}' ({top_b['multiplier']}x avg) - film Part 2 within 48h!")
    if target_pct > 0 and target_pct < 40.0:
        target_c = brain["profile"].get("target_country", "US")
        rules.append(
            f"GEO ALERT: Target country ({target_c}) is {target_pct:.1f}% (<40%). "
            "Stop sharing to local groups and stick strictly to target-timezone prime slots."
        )
    elif target_pct >= 50.0:
        target_c = brain["profile"].get("target_country", "US")
        rules.append(f"STRONG GEO LOCK: Target country ({target_c}) is at {target_pct:.1f}% - keep exact cadence!")

    if not rules:
        rules = brain["learned_dna"].get("rules", [])[:3]

    brain["learned_dna"]["winning_hooks"] = winning_hooks
    brain["learned_dna"]["winning_topics"] = winning_topics
    brain["learned_dna"]["winning_hours"] = winning_hours
    brain["learned_dna"]["avoid_patterns"] = list(dict.fromkeys(avoid))[-20:]
    brain["learned_dna"]["viral_breakouts"] = sorted(breakouts, key=lambda x: x["views"], reverse=True)[:10]
    brain["learned_dna"]["rules"] = rules


def get_brain_summary() -> Dict[str, Any]:
    brain = load_brain()
    ideas = brain.get("ideas_history", [])
    approved = [i["title"] for i in ideas if i.get("status") == "approved"][-10:]
    rejected = [i["title"] for i in ideas if i.get("status") == "rejected"][-15:]
    latest_snap = brain["metrics_snapshots"][-1] if brain["metrics_snapshots"] else None
    return {
        "updated_at": brain.get("updated_at"),
        "profile": brain.get("profile", {}),
        "ideas_logged": len(ideas),
        "approved_recent": approved,
        "rejected_recent": rejected,
        "posts_logged": len(brain.get("posts_log", [])),
        "snapshots_count": len(brain.get("metrics_snapshots", [])),
        "latest_deltas": latest_snap.get("deltas") if latest_snap else None,
        "learned_dna": brain.get("learned_dna", {}),
    }


def render_report_text() -> str:
    summary = get_brain_summary()
    prof = summary["profile"]
    dna = summary["learned_dna"]
    lines = [
        "====================================================================",
        "  ACE SELF-LEARNING BRAIN - MEMORY & INSIGHTS REPORT",
        "====================================================================",
        f"Updated (UTC)  : {summary['updated_at']}",
        f"Channel        : {prof.get('channel_name', 'My Channel')}",
        f"Niche          : {prof.get('niche', '')} ({prof.get('sub_niche', '')})",
        f"Target Country : {prof.get('target_country', 'US')} ({prof.get('target_timezone', 'America/New_York')})",
        f"Style / Voice  : {prof.get('content_style', 'faceless')} | {prof.get('brand_voice', '')}",
        "",
        "--- MEMORY COUNTERS ------------------------------------------------",
        f"Ideas Tracked      : {summary['ideas_logged']} ({len(summary['approved_recent'])} approved, {len(summary['rejected_recent'])} rejected)",
        f"Posts Tracked      : {summary['posts_logged']}",
        f"Analytics Snapshots: {summary['snapshots_count']}",
    ]
    if summary.get("latest_deltas"):
        d = summary["latest_deltas"]
        lines.append(
            f"Latest +Deltas     : Followers {d['followers_delta']:+d} | "
            f"Views {d['views_delta']:+d} | Target Geo {d['target_pct_delta']:+.1f}%"
        )

    lines += ["", "--- ACTIVE LEARNED RULES (AUTO-FED INTO EVERY ACE TOOL) ------------"]
    for idx, rule in enumerate(dna.get("rules", []), 1):
        lines.append(f"  {idx}. {rule}")

    lines += ["", "--- WINNING DNA (DOUBLE DOWN) --------------------------------------"]
    lines.append(f"  Winning Hooks  : {', '.join(dna.get('winning_hooks', [])) or 'Learning (post & sync metrics to unlock)'}")
    lines.append(f"  Winning Topics : {', '.join(dna.get('winning_topics', [])) or 'Learning'}")
    lines.append(f"  Best Hours     : {', '.join(dna.get('winning_hours', [])) or 'Learning'}")

    breakouts = dna.get("viral_breakouts", [])
    lines += ["", "--- VIRAL BREAKOUT SEQUEL QUEUE (2x+ AVG) --------------------------"]
    if breakouts:
        for b in breakouts[:5]:
            lines.append(f"  * {b['title']} ({b['views']} views, {b['multiplier']}x avg)")
            lines.append(f"    -> Next Pitch: {b['sequel_pitch']}")
    else:
        lines.append("  No 2x+ breakouts logged yet. Keep publishing consistently!")

    avoids = dna.get("avoid_patterns", [])
    lines += ["", "--- AVOID LIST (NEVER REPEAT) --------------------------------------"]
    if avoids:
        for a in avoids[-8:]:
            lines.append(f"  - {a}")
    else:
        lines.append("  None yet (rejected ideas and low-retention patterns appear here automatically).")

    lines += ["", "===================================================================="]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Self-Learning Brain Engine")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("summary", help="Print JSON summary of ACE brain")
    p_rep = sub.add_parser("report", help="Generate plain-English ACE_BRAIN_REPORT.txt")
    p_rep.add_argument("--save", action="store_true", help="Save report to reports/ACE_BRAIN_REPORT.txt")

    sub.add_parser("sync-profile", help="Sync channel profile from ace_config.json into brain")

    p_idea = sub.add_parser("log-idea", help="Log an approved, rejected, or pitched video idea")
    p_idea.add_argument("--title", required=True)
    p_idea.add_argument("--status", default="approved", choices=["pitched", "approved", "rejected", "published"])
    p_idea.add_argument("--score", type=int, default=85)
    p_idea.add_argument("--hook", default="curiosity")
    p_idea.add_argument("--notes", default="")

    p_post = sub.add_parser("log-post", help="Log a scheduled or published video")
    p_post.add_argument("--title", required=True)
    p_post.add_argument("--platform", default="facebook_reels")
    p_post.add_argument("--hook", default="curiosity")
    p_post.add_argument("--topic", default="general")
    p_post.add_argument("--hour", default="08:30")
    p_post.add_argument("--duration", type=int, default=25)
    p_post.add_argument("--status", default="scheduled")
    p_post.add_argument("--external-id", default="")

    p_learn = sub.add_parser("learn", help="Ingest a metrics JSON file and update learned rules")
    p_learn.add_argument("--file", required=True, help="Path to metrics snapshot JSON")

    args = parser.parse_args()
    cmd = args.cmd or "report"

    if cmd == "summary":
        print(json.dumps(get_brain_summary(), indent=2, ensure_ascii=False))
        return 0
    if cmd == "sync-profile":
        sync_profile_from_config()
        print("OK: Brain profile synced from ace_config.json")
        return 0
    if cmd == "log-idea":
        entry = log_idea(args.title, args.status, args.score, args.hook, args.notes)
        print(f"OK: Logged idea [{entry['status']}] -> {entry['title']}")
        return 0
    if cmd == "log-post":
        entry = log_post(args.title, args.platform, args.hook, args.topic, args.hour, args.duration, args.status, args.external_id)
        print(f"OK: Logged post [{entry['platform']}] -> {entry['title']}")
        return 0
    if cmd == "learn":
        payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
        result = ingest_metrics_snapshot(payload)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    text = render_report_text()
    print(text)
    if getattr(args, "save", True):
        ensure_dirs()
        out = REPORTS_DIR / "ACE_BRAIN_REPORT.txt"
        out.write_text(text, encoding="utf-8")
        print(f"Saved report -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
