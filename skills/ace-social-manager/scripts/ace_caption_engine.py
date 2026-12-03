#!/usr/bin/env python3
"""
ace_caption_engine.py - 0-Token Niche-Adaptive Caption, Hook, Hashtag &
Pinned First-Comment Pack Generator for Facebook Reels, YouTube Shorts & IG Reels.

Works 100% offline in Mode 1 and automatically adapts to ace_config.json and
your Self-Learning Brain's winning hooks!
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List

from ace_brain import get_brain_summary
from ace_config import ensure_dirs, get_videos_dir, load_config

ENGAGEMENT_BAIT_PATTERNS = [
    r"\bcomment\s+yes\b",
    r"\btag\s+\d+\s+friends\b",
    r"\blike\s+if\s+you\b",
    r"\bfollow\s+for\s+part\s*2\b",
]


def filename_to_topic(stem: str) -> tuple[str, str]:
    """Turn 'EP01_why_you_wake_up_at_3am' into ('EP01', 'Why you wake up at 3am')."""
    m = re.match(r"^([A-Za-z]{1,4}\s*0*\d+)[_\-\s]+(.+)$", stem)
    if m:
        ep = m.group(1).upper().replace(" ", "")
        raw_title = m.group(2)
    else:
        ep = ""
        raw_title = stem
    clean = re.sub(r"[_\-]+", " ", raw_title).strip()
    clean = re.sub(r"\s+", " ", clean)
    if clean:
        clean = clean[0].upper() + clean[1:]
    return ep, clean or "Short Story"


def build_hashtags(topic: str, cfg: Dict) -> List[str]:
    base = list(cfg.get("default_hashtags") or ["#Reels", "#Shorts"])
    niche = str(cfg.get("niche", "")).strip()
    niche_tag = "#" + "".join(w.capitalize() for w in re.findall(r"[a-zA-Z0-9]+", niche)[:2])
    if len(niche_tag) > 2 and niche_tag not in base:
        base.append(niche_tag)

    stop = {"why", "the", "you", "your", "this", "that", "with", "from", "into", "when", "what", "about", "have", "they"}
    for word in re.findall(r"[a-zA-Z]{4,}", topic):
        if word.lower() not in stop:
            tag = "#" + word.capitalize()
            if tag not in base:
                base.append(tag)
        if len(base) >= 5:
            break
    return base[:5]


def generate_pack(topic: str, episode_code: str = "", cfg: Dict | None = None) -> Dict[str, str]:
    cfg = cfg or load_config()
    brain = get_brain_summary()
    winning_hooks = brain.get("learned_dna", {}).get("winning_hooks", [])
    hook_style = winning_hooks[0] if winning_hooks else "curiosity"
    tags = build_hashtags(topic, cfg)
    tag_line = " ".join(tags)
    prefix = f"[{episode_code}] " if episode_code else ""

    # Clean, human, anti-bait Facebook Reels caption
    if topic.lower().startswith(("why ", "how ", "what ")):
        fb_hook = f"{topic} — once you notice this, you can't unsee it."
        yt_title = f"{topic}?" if not topic.endswith("?") else topic
    else:
        fb_hook = f"Wait until the end — {topic.lower()} makes way more sense than you think."
        yt_title = f"{prefix}{topic}"

    if len(yt_title) > 95:
        yt_title = yt_title[:92].rstrip() + "..."

    question = "Has this ever happened to you, or is it just me?"
    pinned_comment = "Be honest — did you already know this one, or did the ending catch you off guard?"

    fb_caption = f"{fb_hook}\n\n{question}\n\n{tag_line}"
    ig_caption = f"{fb_hook}\n.\n{question}\n.\n{tag_line}"
    yt_desc = f"{fb_hook}\n\n{question}\n\n{tag_line}"

    # Safety check: never output engagement bait
    for pat in ENGAGEMENT_BAIT_PATTERNS:
        assert not re.search(pat, fb_caption, re.IGNORECASE), "Engagement bait detected!"

    # Suggested crisp 2-line cover text (5-7 words max)
    words = [w.upper() for w in re.findall(r"[A-Za-z0-9']+", topic)][:6]
    mid = max(1, len(words) // 2)
    cover_line1 = " ".join(words[:mid]) or "WAIT FOR"
    cover_line2 = " ".join(words[mid:]) or "THE TRUTH"

    return {
        "episode": episode_code,
        "topic": topic,
        "hook_style": hook_style,
        "facebook_reels_caption": fb_caption,
        "youtube_shorts_title": yt_title,
        "youtube_shorts_description": yt_desc,
        "instagram_reels_caption": ig_caption,
        "pinned_first_comment": pinned_comment,
        "hashtags": tag_line,
        "cover_line_1": cover_line1,
        "cover_line_2": cover_line2,
    }


def format_upload_pack(pack: Dict[str, str]) -> str:
    return f"""====================================================================
  ACE UPLOAD PACK (0 AI TOKENS - ANTI-BAIT & MULTI-PLATFORM)
====================================================================
Episode    : {pack['episode'] or '(standalone)'}
Topic      : {pack['topic']}
Hook Style : {pack['hook_style']}
Cover Text : {pack['cover_line_1']} / {pack['cover_line_2']}

--- FACEBOOK REELS CAPTION (COPY-PASTE) ----------------------------
{pack['facebook_reels_caption']}

--- YOUTUBE SHORTS TITLE -------------------------------------------
{pack['youtube_shorts_title']}

--- YOUTUBE SHORTS DESCRIPTION -------------------------------------
{pack['youtube_shorts_description']}

--- INSTAGRAM REELS CAPTION ----------------------------------------
{pack['instagram_reels_caption']}

--- PINNED FIRST COMMENT (POST RIGHT AFTER GOING LIVE) -------------
{pack['pinned_first_comment']}
====================================================================
"""


def process_videos_dir(force: bool = False) -> int:
    ensure_dirs()
    cfg = load_config()
    vdir = get_videos_dir(cfg)
    exts = {".mp4", ".mov", ".mkv", ".webm"}
    vids = sorted([p for p in vdir.iterdir() if p.is_file() and p.suffix.lower() in exts])
    if not vids:
        print(f"No video files found in {vdir}.")
        print("Tip: Drop an .mp4 file into videos/ OR run with --topic \"Your video idea\"")
        return 0

    created = 0
    for vid in vids:
        out_txt = vdir / f"{vid.stem}_upload_pack.txt"
        out_json = vdir / f"{vid.stem}_upload_pack.json"
        if out_txt.exists() and not force:
            print(f"[SKIP] Already exists: {out_txt.name} (use --force to regenerate)")
            continue
        ep, topic = filename_to_topic(vid.stem)
        pack = generate_pack(topic, ep, cfg)
        out_txt.write_text(format_upload_pack(pack), encoding="utf-8")
        out_json.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] Generated caption pack -> {out_txt.name}")
        created += 1

    print(f"\nDone! Created {created} upload pack(s) in {vdir}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE 0-Token Multi-Platform Caption Engine")
    parser.add_argument("--topic", default="", help="Generate a caption pack for one topic without needing an .mp4 file")
    parser.add_argument("--episode", default="", help="Optional episode code (e.g. EP01)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing upload_pack.txt files")
    parser.add_argument("--json", action="store_true", help="Print JSON output when using --topic")
    args = parser.parse_args()

    if args.topic:
        pack = generate_pack(args.topic, args.episode)
        if args.json:
            print(json.dumps(pack, indent=2, ensure_ascii=False))
        else:
            print(format_upload_pack(pack))
        return 0

    return process_videos_dir(force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
