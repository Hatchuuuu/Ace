#!/usr/bin/env python3
"""
ace_ab_lab.py - A/B Hook & Cover Variant Generator + Live Cover-Swap Advisor.

1. Before uploading: generates 3 distinct Hook + 2-Line Cover Variants
   (A: Mystery, B: Contrarian, C: Relatable) and scores each out of 100 so
   Boss always publishes the sharpest hook & cover.
2. After uploading (--audit-live): scans ace_brain.json metrics to identify
   underperforming Reels (<0.65x channel average) that deserve a 1-command
   live Facebook cover swap via meta_graph_client.py --update-thumb!
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any, Dict, List

from ace_brain import load_brain
from ace_config import REPORTS_DIR, ensure_dirs
from ace_idea_lab import score_idea


def compact_topic_words(topic: str, max_words: int = 4) -> str:
    stop = {"why", "how", "what", "the", "your", "you", "actually", "happens", "when"}
    words = [w.upper() for w in re.findall(r"[A-Za-z0-9']+", topic) if w.lower() not in stop]
    if not words:
        words = [w.upper() for w in re.findall(r"[A-Za-z0-9']+", topic)]
    return " ".join(words[:max_words]) or "THIS TRUTH"


def build_ab_variants(topic: str) -> List[Dict[str, Any]]:
    clean = topic.strip().rstrip("?.!")
    core = compact_topic_words(clean, 3)

    candidates = [
        {
            "variant": "A",
            "angle": "MYSTERY / CURIOSITY",
            "hook": f"Why 90% of people still don't know the real reason behind {clean.lower()}...",
            "cover_line_1": "THE HIDDEN REASON",
            "cover_line_2": core,
        },
        {
            "variant": "B",
            "angle": "CONTRARIAN / PATTERN INTERRUPT",
            "hook": f"Stop believing the myth about {clean.lower()} — here is what actually happens.",
            "cover_line_1": "YOU WERE WRONG",
            "cover_line_2": f"ABOUT {core.split()[0]}",
        },
        {
            "variant": "C",
            "angle": "DIRECT MIRROR / RELATABLE",
            "hook": f"If you have ever wondered about {clean.lower()}, watch the next 20 seconds.",
            "cover_line_1": "WAIT — DOES THIS",
            "cover_line_2": "HAPPEN TO YOU?",
        },
    ]

    for c in candidates:
        sc = score_idea(c["hook"])
        c["score"] = sc["total_score"]
        c["verdict"] = sc["verdict"]
    candidates.sort(key=lambda x: x["score"], reverse=True)
    return candidates


def audit_underperformers() -> List[Dict[str, Any]]:
    brain = load_brain()
    snaps = brain.get("metrics_snapshots", [])
    if not snaps:
        return []
    videos = snaps[-1].get("videos", [])
    if len(videos) < 2:
        return []
    avg_views = max(1.0, sum(int(v.get("views", 0) or 0) for v in videos) / len(videos))
    rescue_list = []
    for v in videos:
        views = int(v.get("views", 0) or 0)
        ratio = round(views / avg_views, 2)
        if ratio < 0.65:
            title = str(v.get("title", "Untitled"))
            best_var = build_ab_variants(title)[0]
            rescue_list.append({
                "video_id": str(v.get("id", "")),
                "title": title,
                "views": views,
                "vs_average": f"{ratio}x",
                "recommended_cover": f"{best_var['cover_line_1']} / {best_var['cover_line_2']}",
                "swap_command": (
                    f"python skills/ace-social-manager/scripts/meta_graph_client.py "
                    f"--update-thumb {v.get('id', '<VIDEO_ID>')} videos/<NEW_COVER.jpg>"
                ),
            })
    return rescue_list


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE A/B Hook & Cover Variant Lab")
    parser.add_argument("--topic", default="", help="Generate 3 scored Hook + Cover variants for a topic")
    parser.add_argument("--audit-live", action="store_true", help="Find low-CTR Reels in ace_brain.json ready for a live cover swap")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    ensure_dirs()
    if args.audit_live:
        recs = audit_underperformers()
        if args.json:
            print(json.dumps(recs, indent=2, ensure_ascii=False))
            return 0
        print("====================================================================")
        print("  ACE LIVE COVER-SWAP RESCUE ADVISOR")
        print("====================================================================")
        if not recs:
            print("No underperforming videos (<0.65x avg) found in ace_brain.json yet.")
            print("Run Traffic Radar (Mode 3) after publishing 2+ videos to unlock live cover swaps!")
        else:
            for i, r in enumerate(recs, 1):
                print(f"\n[{i}] {r['title']}  ({r['views']:,} views — {r['vs_average']} channel avg)")
                print(f"    New Cover Text : {r['recommended_cover']}")
                print(f"    1-Line Swap    : {r['swap_command']}")
        print("====================================================================")
        return 0

    if not args.topic:
        print("Pass --topic \"Your video idea\" to generate 3 A/B Hook & Cover variants, or --audit-live.")
        return 0

    variants = build_ab_variants(args.topic)
    if args.json:
        print(json.dumps(variants, indent=2, ensure_ascii=False))
        return 0

    lines = [
        "====================================================================",
        "  ACE A/B HOOK & COVER VARIANT LAB (RANKED BEST FIRST)",
        "====================================================================",
        f"Topic : {args.topic}",
        "--------------------------------------------------------------------",
    ]
    for rank, v in enumerate(variants, 1):
        star = " <-- RECOMMENDED WINNER" if rank == 1 else ""
        lines += [
            f"\nVariant {v['variant']} ({v['angle']}) — Score: {v['score']}/100{star}",
            f"  0-3s Hook  : \"{v['hook']}\"",
            f"  Cover Top  : {v['cover_line_1']}   (White)",
            f"  Cover Gold : {v['cover_line_2']}   (Gold)",
        ]
    lines.append("\n====================================================================")
    text = "\n".join(lines) + "\n"
    out = REPORTS_DIR / "AB_HOOK_COVER_VARIANTS.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[OK] Saved -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
