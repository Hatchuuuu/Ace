#!/usr/bin/env python3
"""
ace_script_studio.py - Second-by-Second Viral Script & Shot-by-Shot Storyboard Studio.

Works 100% offline in Mode 1 (zero Page or API key required!). Turns any video
topic into a tight, retention-engineered 25-32 second spoken script with visual
cut cues every 3 seconds, on-screen caption lines, speaking-speed timing (~150 WPM),
and a seamless loop ending.
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any, Dict

from ace_brain import get_brain_summary
from ace_config import REPORTS_DIR, ensure_dirs, load_config
from ace_idea_lab import score_idea


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return s[:42] or "script"


def build_script(topic: str, episode: str = "EP01", style: str = "") -> Dict[str, Any]:
    cfg = load_config()
    brain = get_brain_summary()
    scored = score_idea(topic)
    content_style = style.strip() or cfg.get("content_style", "faceless")
    winning_hooks = brain.get("learned_dna", {}).get("winning_hooks", [])
    hook_tag = winning_hooks[0] if winning_hooks else "curiosity"

    clean_topic = topic.strip().rstrip(".")
    hook_line = scored["suggested_hook_line"]
    if not hook_line.endswith(("?", "!", ".")):
        hook_line += "?"

    beats = [
        {
            "time": "0.0s - 2.5s",
            "stage": "THE SCROLL-STOP HOOK",
            "spoken": hook_line,
            "visual": (
                f"[{content_style.upper()}] Immediate high-contrast peak visual at frame 1 (ZERO logo, ZERO 'hey guys'). "
                "Quick 108% punch-in zoom on the key word."
            ),
            "on_screen_text": " ".join(clean_topic.upper().split()[:5]),
        },
        {
            "time": "2.5s - 7.5s",
            "stage": "RELATABLE TENSION",
            "spoken": "You have probably felt this happen to you before — and brushed it off like nothing.",
            "visual": "Cut to crisp relatable close-up / everyday scene. Subtle whoosh SFX on cut.",
            "on_screen_text": "MOST PEOPLE IGNORE THIS...",
        },
        {
            "time": "7.5s - 14.5s",
            "stage": "PATTERN INTERRUPT & MECHANISM",
            "spoken": f"Here is what is actually going on behind {clean_topic.lower()}: your brain runs a hidden shortcut in the background to protect your energy.",
            "visual": "Hard visual switch (split screen, quick diagram, or camera angle change every 3 seconds).",
            "on_screen_text": "THE HIDDEN SHORTCUT",
        },
        {
            "time": "14.5s - 22.0s",
            "stage": "THE REVEAL / PAYOFF",
            "spoken": "Once it spots a familiar trigger, it fires before your conscious mind even catches up — which is why it feels so weirdly automatic.",
            "visual": "Hold sharpest visual reveal frame (this exact frame also makes your 9:16 Real-Frame Cover!).",
            "on_screen_text": "THAT'S WHY IT HAPPENS",
        },
        {
            "time": "22.0s - 27.5s",
            "stage": "SEAMLESS LOOP + COMMENT SPARK (ZERO SLOW OUTRO!)",
            "spoken": "Be honest — does this hit you more late at night, or in the middle of the day? Because that explains...",
            "visual": "Cut cleanly on the last syllable so it loops smoothly straight back into second 0.0!",
            "on_screen_text": "LATE AT NIGHT OR MIDDAY?",
        },
    ]

    full_spoken = " ".join(b["spoken"] for b in beats)
    words = len(re.findall(r"[A-Za-z0-9']+", full_spoken))
    est_seconds = round((words / 150.0) * 60.0, 1)

    return {
        "episode": episode.upper(),
        "topic": clean_topic,
        "viral_score": scored["total_score"],
        "verdict": scored["verdict"],
        "hook_style": hook_tag,
        "content_style": content_style,
        "word_count": words,
        "estimated_duration_sec": est_seconds,
        "beats": beats,
    }


def render_script_text(data: Dict[str, Any]) -> str:
    lines = [
        "====================================================================",
        f"  ACE VIRAL SCRIPT & SHOT STUDIO  —  {data['episode']}",
        "====================================================================",
        f"Topic          : {data['topic']}",
        f"Viral Score    : {data['viral_score']}/100 ({data['verdict']})",
        f"Hook DNA       : {data['hook_style']}  |  Style: {data['content_style']}",
        f"Word Count     : {data['word_count']} words  (~{data['estimated_duration_sec']}s at crisp 150 WPM)",
        "--------------------------------------------------------------------",
    ]
    for idx, b in enumerate(data["beats"], 1):
        lines += [
            "",
            f"[{idx}] {b['time']}  |  {b['stage']}",
            f"    VOICEOVER : \"{b['spoken']}\"",
            f"    VISUAL    : {b['visual']}",
            f"    TEXT POP  : {b['on_screen_text']}",
        ]
    lines += [
        "",
        "--------------------------------------------------------------------",
        "BOSS PRODUCTION CHECKLIST:",
        "  [ ] Zero dead silence at 0.0s (start voiceover on frame 1!)",
        "  [ ] Visual cut or zoom every 2.5 - 3.5 seconds",
        "  [ ] Export 1080x1920 (9:16), drop in ACE/videos/, run Video QA!",
        "====================================================================",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Second-by-Second Viral Script & Shot Studio")
    parser.add_argument("--topic", required=True, help="Video topic to turn into a second-by-second script")
    parser.add_argument("--episode", default="EP01", help="Episode label (e.g. EP01)")
    parser.add_argument("--style", default="", help="Override content style (faceless / on-camera / animation)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    ensure_dirs()
    data = build_script(args.topic, episode=args.episode, style=args.style)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    text = render_script_text(data)
    out = REPORTS_DIR / f"SCRIPT_{data['episode']}_{slugify(args.topic)}.txt"
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[OK] Saved ready-to-record script -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
