#!/usr/bin/env python3
"""
ace_comment_radar.py - Own-Page [HOT <1h!] Fan Comment Radar & 1-Key Reply + Like.
Strictly operates ONLY on comments posted on YOUR own Facebook Page (100% Meta-safe).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from typing import Dict

from ace_config import detect_mode


def minutes_since(iso_ts: str) -> float:
    if not iso_ts:
        return 9999.0
    try:
        clean = iso_ts.replace("Z", "+00:00")
        if len(clean) >= 5 and clean[-5] in {"+", "-"} and ":" not in clean[-5:]:
            clean = clean[:-2] + ":" + clean[-2:]
        dt = datetime.fromisoformat(clean)
        return (datetime.now(timezone.utc) - dt.astimezone(timezone.utc)).total_seconds() / 60.0
    except Exception:
        return 9999.0


def suggest_reply(comment_text: str, author: str) -> str:
    low = comment_text.lower()
    first = author.split()[0] if author else "there"
    if "?" in comment_text:
        return f"Great question {first}! Appreciate you asking — should I break that down in a full follow-up clip?"
    if any(w in low for w in ("real", "true", "me", "literally", "same", "relatable")):
        return f"Right?! It hits way too close to home. Glad it wasn't just me, {first}!"
    if any(w in low for w in ("part 2", "more", "next", "sequel")):
        return f"On it! Part 2 is officially on the list — thanks for watching, {first}!"
    return f"Appreciate you watching and commenting, {first}! What topic should we cover next?"


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Own-Page Fan Comment Radar (100% Meta-Safe)")
    parser.add_argument("--limit", type=int, default=10, help="Number of recent videos to scan")
    parser.add_argument("--interactive", action="store_true", help="1-key Reply + Like mode on your own Page")
    args = parser.parse_args()

    mode, flags = detect_mode()
    if not flags["meta_ready"]:
        print("====================================================================")
        print("  ACE FAN COMMENT RADAR (REQUIRES MODE 3 - META GRAPH API)")
        print("====================================================================")
        print(f"Current Mode: {mode}")
        print("Connect your free Meta Page Token (Path C in beginner-setup-guide.md)")
        print("via 2_Setup_My_Channel.bat to catch [HOT <1h!] fan comments in 1 click!")
        print("====================================================================")
        return 0

    from meta_graph_client import fetch_own_page_comments, reply_and_like_comment

    try:
        comments = fetch_own_page_comments(video_limit=args.limit)
    except Exception as exc:
        print(f"[FIX THIS] Could not read comments: {exc}")
        return 1

    print("====================================================================")
    print("  ACE OWN-PAGE FAN COMMENT RADAR")
    print("====================================================================")
    if not comments:
        print("All caught up! Zero unanswered fan comments on your recent videos.")
        print("====================================================================")
        return 0

    # Sort freshest first so [HOT <1h!] appears at the very top
    comments.sort(key=lambda c: minutes_since(c.get("created_time", "")))

    for idx, c in enumerate(comments, 1):
        age_m = minutes_since(c.get("created_time", ""))
        hot = "[HOT <1h!] " if age_m <= 60 else ""
        suggestion = suggest_reply(c["message"], c["author_name"])
        print(f"\n[{idx}] {hot}{c['author_name']} on '{c['video_title']}'")
        print(f"    Comment   : \"{c['message']}\"")
        print(f"    Suggested : \"{suggestion}\"")

        if args.interactive:
            try:
                cmd = input("    Action ([r]=Reply+Like, [c]=Custom reply+Like, [l]=Like only, [s]=Skip, [q]=Quit): ").strip().lower()
            except EOFError:
                break
            if cmd == "q":
                break
            if cmd == "r":
                reply_and_like_comment(c["comment_id"], reply_text=suggestion, like=True)
                print("    [OK] Replied + Liked!")
            elif cmd == "c":
                custom = input("    Type your reply: ").strip()
                if custom:
                    reply_and_like_comment(c["comment_id"], reply_text=custom, like=True)
                    print("    [OK] Custom reply sent + Liked!")
            elif cmd == "l":
                reply_and_like_comment(c["comment_id"], reply_text="", like=True)
                print("    [OK] Liked!")
            else:
                print("    [SKIP]")

    print("\n====================================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
