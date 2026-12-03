#!/usr/bin/env python3
"""
ace_idea_lab.py - Offline Viral Idea Lab, Niche Picker, 100-Point Viral Scorecard,
7-Day Content Calendar & 10-Minute Human Warmup Coach.

Works 100% in MODE 1 (No Page or API Key needed!) and reads your Self-Learning
Brain (data/ace_brain.json) to boost winning hooks and skip rejected topics.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List

from ace_brain import get_brain_summary, log_idea
from ace_config import REPORTS_DIR, ensure_dirs, load_config

NICHE_BLUEPRINTS: Dict[str, Dict[str, Any]] = {
    "everyday psychology": {
        "rpm_tier": "High (Global English)",
        "best_formats": ["Faceless explainer", "Relatable POV", "Stylized story clip"],
        "starter_topics": [
            ("Why your brain wakes you up right before your alarm", "mystery"),
            ("The doorway effect: why you walk into a room and forget everything", "relatable"),
            ("Why your brain replays 5-year-old embarrassing moments at 2 AM", "relatable"),
            ("The spotlight effect: why nobody actually noticed your mistake", "comfort"),
            ("Why time feels faster every single year after age 18", "curiosity"),
            ("The 3-second eye contact trick that changes any conversation", "practical"),
            ("Why you instantly dislike someone before they even speak", "mystery"),
        ],
    },
    "tech & ai shortcuts": {
        "rpm_tier": "Very High (Tech/SaaS Advertisers)",
        "best_formats": ["20-second screen demo", "Stop doing X, do Y", "Free tool breakdown"],
        "starter_topics": [
            ("3 free keyboard shortcuts that save 5 hours every week", "practical"),
            ("Stop paying for this app — this free built-in tool does it faster", "contrarian"),
            ("One browser setting that speeds up slow laptops immediately", "practical"),
            ("How to turn messy lecture notes into flashcards in 15 seconds", "student"),
            ("The hidden phone feature 90% of people never turn on", "curiosity"),
            ("Why copying and pasting wrong leaks your private info", "warning"),
            ("3 websites that feel illegal to know (100% free & legit)", "curiosity"),
        ],
    },
    "dark & hidden history": {
        "rpm_tier": "High (Long Watch-Time Retention)",
        "best_formats": ["Atmospheric voiceover + archival B-roll", "3-beat twist reveal"],
        "starter_topics": [
            ("The town that vanished overnight and left warm coffee on the table", "mystery"),
            ("The soldier who fought in 3 different armies and survived them all", "story"),
            ("Why ancient Roman concrete lasts 2,000 years while ours cracks in 20", "curiosity"),
            ("The 1914 Christmas night when enemy soldiers stopped fighting to play football", "emotional"),
            ("The forgotten map error that accidentally created a fake island for 100 years", "mystery"),
            ("The library fire that erased 500 years of human inventions", "dramatic"),
            ("The strangest royal rule nobody could break in the 1700s", "curiosity"),
        ],
    },
    "student & career hacks": {
        "rpm_tier": "Very High (Education / Career)",
        "best_formats": ["Whiteboard breakdown", "Talking head", "POV skit"],
        "starter_topics": [
            ("The 1 resume line that makes recruiters close your file in 4 seconds", "warning"),
            ("How to study for an exam in half the time using active recall", "practical"),
            ("What to say when an interviewer asks 'What is your biggest weakness?'", "practical"),
            ("Why highlighting your textbook is actually the worst way to memorize", "contrarian"),
            ("The 2-minute rule that beats procrastination every single morning", "relatable"),
            ("How to handle the teammate who does zero work in a group project", "relatable"),
            ("3 free certificates students can finish in one weekend", "practical"),
        ],
    },
    "science & what if": {
        "rpm_tier": "High (Global Cross-Border Appeal)",
        "best_formats": ["Visual scale comparison", "Fast countdown", "Myth buster"],
        "starter_topics": [
            ("What happens to your body if you stop drinking water for 48 hours", "curiosity"),
            ("Why airplanes still fly in a curve instead of a straight line", "curiosity"),
            ("How deep the ocean really is (visual scale in 25 seconds)", "visual"),
            ("What would actually happen if Earth stopped spinning for 1 second", "what_if"),
            ("Why astronauts grow 2 inches taller in space", "curiosity"),
            ("The loudest sound ever recorded in human history", "dramatic"),
            ("Why your voice always sounds weird on a recording", "relatable"),
        ],
    },
}

HOOK_POWER_WORDS = {
    "why", "stop", "never", "secret", "hidden", "weird", "nobody", "actually",
    "mistake", "rule", "what if", "3", "2", "1", "90%", "am", "pm", "trick", "vanished",
}
RELATABLE_WORDS = {"you", "your", "people", "brain", "sleep", "phone", "work", "exam", "friend", "morning", "room"}
SHARE_WORDS = {"friend", "teammate", "boss", "nobody", "everyone", "90%", "free", "save", "trick", "weird", "actually"}
DEBATE_WORDS = {"worst", "best", "wrong", "never", "always", "stop", "weird", "illegal", "truth", "actually"}
VISUAL_WORDS = {"scale", "seconds", "room", "mirror", "ocean", "space", "face", "screen", "before", "after", "curve"}


def score_idea(idea: str) -> Dict[str, Any]:
    """Score any video topic from 0 to 100 across ACE's 5 Viral Pillars."""
    text = idea.strip()
    lower = text.lower()
    words = re.findall(r"[a-z0-9%]+", lower)
    word_count = len(words)

    # 1. Hook (0-20)
    hook = 11
    if any(w in lower for w in HOOK_POWER_WORDS):
        hook += 5
    if re.search(r"\d", lower):
        hook += 2
    if 5 <= word_count <= 14:
        hook += 2
    hook = min(20, hook)

    # 2. Relatability / Stakes (0-20)
    rel = 11
    rel_hits = sum(1 for w in RELATABLE_WORDS if w in lower)
    rel += min(7, rel_hits * 3)
    if "?" in text or lower.startswith(("why ", "how ", "what ")):
        rel += 2
    rel = min(20, rel)

    # 3. Loop / Replay Factor (0-20)
    loop = 12
    if any(k in lower for k in ("why", "what happens", "what if", "actually", "hidden", "secret", "vanished", "twist")):
        loop += 5
    if word_count <= 13:
        loop += 3
    loop = min(20, loop)

    # 4. Share Trigger (0-20)
    share = 11
    share_hits = sum(1 for w in SHARE_WORDS if w in lower)
    share += min(7, share_hits * 3)
    if "free" in lower or "brain" in lower or "friend" in lower:
        share += 2
    share = min(20, share)

    # 5. Comment Spark (0-20)
    comment = 11
    deb_hits = sum(1 for w in DEBATE_WORDS if w in lower)
    comment += min(6, deb_hits * 3)
    if any(w in lower for w in ("your", "you", "people", "everyone")):
        comment += 3
    comment = min(20, comment)

    total = hook + rel + loop + share + comment
    verdict = "GREENLIGHT (Viral-Ready!)" if total >= 85 else "REWRITE HOOK (Below 85 Floor)"

    upgrades = []
    if hook < 17:
        upgrades.append("Add a specific number, time, or curiosity trigger ('Why...', 'Stop...', '3 AM', '90% of people').")
    if rel < 17:
        upgrades.append("Speak directly to 'you' or 'your' so the viewer immediately feels seen.")
    if share < 17:
        upgrades.append("Add a send-to-a-friend angle (a free shortcut or a 'that is literally you' habit).")
    if comment < 17:
        upgrades.append("Frame a mild opinion split or relatable debate ('wrong way vs right way').")
    if not upgrades:
        upgrades.append("Strong concept! Film the visual payoff in the first 1.5 seconds and cut all slow outros.")

    rewritten_hook = (
        text if total >= 88 else f"Why 90% of people don't realize this about {text.rstrip('?.!').lower()}"
    )

    return {
        "idea": text,
        "total_score": total,
        "verdict": verdict,
        "pillars": {
            "0_3s_hook": hook,
            "relatability": rel,
            "loop_replay": loop,
            "share_trigger": share,
            "comment_spark": comment,
        },
        "upgrades": upgrades,
        "suggested_hook_line": rewritten_hook,
    }


def match_blueprint(niche: str) -> tuple[str, Dict[str, Any]]:
    low = (niche or "").lower()
    for key, val in NICHE_BLUEPRINTS.items():
        if any(tok in low for tok in key.split() if len(tok) > 2):
            return key, val
    if any(k in low for k in ("code", "ai", "app", "laptop", "phone", "software")):
        return "tech & ai shortcuts", NICHE_BLUEPRINTS["tech & ai shortcuts"]
    if any(k in low for k in ("history", "mystery", "crime", "ancient", "war")):
        return "dark & hidden history", NICHE_BLUEPRINTS["dark & hidden history"]
    if any(k in low for k in ("school", "study", "college", "job", "resume", "money", "career")):
        return "student & career hacks", NICHE_BLUEPRINTS["student & career hacks"]
    if any(k in low for k in ("space", "physics", "ocean", "science", "body")):
        return "science & what if", NICHE_BLUEPRINTS["science & what if"]
    return "everyday psychology", NICHE_BLUEPRINTS["everyday psychology"]


def build_7day_calendar(custom_niche: str = "") -> str:
    ensure_dirs()
    cfg = load_config()
    brain = get_brain_summary()
    niche = custom_niche.strip() or cfg.get("niche", "everyday psychology")
    matched_name, blueprint = match_blueprint(niche)
    rejected_lower = {r.lower() for r in brain.get("rejected_recent", [])}
    winning_hooks = brain.get("learned_dna", {}).get("winning_hooks", [])
    slots = cfg.get("posting_slots_target_tz", ["08:30", "12:30", "18:30"])
    tz = cfg.get("target_timezone", "America/New_York")
    target_country = cfg.get("target_country", "US")

    start_date = datetime.now() + timedelta(days=1)
    lines = [
        "====================================================================",
        "  ACE 7-DAY VIRAL CONTENT PLAN & SCORECARD",
        "====================================================================",
        f"Channel        : {cfg.get('channel_name', 'My Channel')}",
        f"Niche          : {niche} (Blueprint: {matched_name})",
        f"Target Country : {target_country} ({tz})",
        f"Best Formats   : {', '.join(blueprint['best_formats'])}",
        f"RPM Tier       : {blueprint['rpm_tier']}",
    ]
    if winning_hooks:
        lines.append(f"Brain Boost    : Prioritizing your winning hook(s): {', '.join(winning_hooks)}")
    lines.append("--------------------------------------------------------------------")

    day_idx = 0
    for topic, hook_style in blueprint["starter_topics"]:
        if topic.lower() in rejected_lower:
            continue
        day_date = (start_date + timedelta(days=day_idx)).strftime("%a %b %d")
        slot = slots[day_idx % len(slots)]
        scored = score_idea(topic)
        ep_num = f"{cfg.get('series_prefix', 'EP')}{day_idx + 1:02d}"
        lines += [
            "",
            f"DAY {day_idx + 1} ({day_date} @ {slot} {tz}) — {ep_num}",
            f"  Topic      : {topic}",
            f"  Viral Score: {scored['total_score']}/100 ({scored['verdict']})",
            f"  Hook Style : {hook_style}",
            f"  0-3s Open  : \"{scored['suggested_hook_line']}\"",
            f"  Cover Text : Line 1 (White) + Line 2 (Gold) — max 6 words, Real Video Frame!",
        ]
        day_idx += 1

    lines += [
        "",
        "====================================================================",
        "Next Step: Film/edit EP01, drop the .mp4 into ACE/videos/, then run:",
        "  - Tools\\4_Video_QA_And_AutoFix.bat",
        "  - Tools\\5_Generate_Captions.bat",
        "  - Tools\\6_Make_Reel_Covers.bat",
        "====================================================================",
    ]
    text = "\n".join(lines) + "\n"
    out = REPORTS_DIR / "CONTENT_PLAN.txt"
    out.write_text(text, encoding="utf-8")
    return text


def build_warmup_checklist() -> str:
    ensure_dirs()
    cfg = load_config()
    niche = cfg.get("niche", "everyday psychology")
    country = cfg.get("target_country", "US")
    lang = cfg.get("language", "English")
    slots = ", ".join(cfg.get("posting_slots_target_tz", ["08:30", "12:30", "18:30"]))
    tz = cfg.get("target_timezone", "America/New_York")

    text = f"""====================================================================
  ACE 10-MINUTE DAILY HUMAN WARMUP COACH (100% PLATFORM-SAFE!)
====================================================================
Channel        : {cfg.get('channel_name', 'My Channel')}
Niche          : {niche}
Target Audience: {country} ({lang})
Prime Slots    : {slots} ({tz})

WHY THIS MATTERS:
  Never use auto-watch, auto-like, or auto-comment bots — bots trigger
  shadowbans and 0-view locks. This 10-minute human routine trains the
  algorithm safely and grows your target-country reach organically.

--------------------------------------------------------------------
  MINUTES 1-8 (80% NICHE FEED TRAINING - HUMAN ONLY)
--------------------------------------------------------------------
  [ ] Search 2-3 top creators in '{niche}' speaking {lang}.
  [ ] Watch 5 high-performing Reels/Shorts ALL THE WAY TO THE END.
  [ ] Like 3 videos you genuinely enjoyed (never spam-like fast!).
  [ ] Leave 2 thoughtful human comments that add real insight
      (NEVER write 'follow me' or 'check my page').
  [ ] Swipe away quickly from off-niche or off-language videos.

--------------------------------------------------------------------
  MINUTES 9-10 (20% OWN-PAGE MOMENTUM)
--------------------------------------------------------------------
  [ ] Run Tools\\9_Fan_Comment_Radar.bat and reply warmly to every
      comment on YOUR own videos (especially [HOT <1h!] comments!).
  [ ] Pin 1 clever follow-up question on your newest published video.

--------------------------------------------------------------------
  NEVER-DO HYGIENE RULES
--------------------------------------------------------------------
  [X] NEVER share brand-new Reels into random family or mismatched
      local groups (protects your {country} audience seed!).
  [X] NEVER upload videos with another app's bouncing watermark.
  [X] NEVER write engagement bait ('Comment YES for luck!').
====================================================================
"""
    out = REPORTS_DIR / "WARMUP_CHECKLIST.txt"
    out.write_text(text, encoding="utf-8")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Offline Viral Idea Lab & Content Calendar")
    parser.add_argument("--score", default="", help="Score a video idea from 0 to 100")
    parser.add_argument("--log-approved", action="store_true", help="Save scored idea as approved in ace_brain.json")
    parser.add_argument("--calendar", action="store_true", help="Generate a 7-day Content Plan in reports/CONTENT_PLAN.txt")
    parser.add_argument("--niche", default="", help="Override niche for calendar generation")
    parser.add_argument("--niches", action="store_true", help="List beginner-friendly profitable niche blueprints")
    parser.add_argument("--warmup", action="store_true", help="Generate personalized 10-minute daily Warmup Checklist")
    parser.add_argument("--json", action="store_true", help="Output JSON when scoring")
    args = parser.parse_args()

    if args.niches:
        print("====================================================================")
        print("  ACE BEGINNER-FRIENDLY PROFITABLE NICHE BLUEPRINTS")
        print("====================================================================")
        for name, info in NICHE_BLUEPRINTS.items():
            print(f"\n* {name.upper()}  [{info['rpm_tier']}]")
            print(f"  Formats : {', '.join(info['best_formats'])}")
            print(f"  Example : \"{info['starter_topics'][0][0]}\"")
        print("\n====================================================================")
        return 0

    if args.score:
        res = score_idea(args.score)
        if args.log_approved:
            log_idea(args.score, status="approved", score=res["total_score"])
        if args.json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0
        print("====================================================================")
        print("  ACE 100-POINT VIRAL IDEA SCORECARD")
        print("====================================================================")
        print(f"Idea        : {res['idea']}")
        print(f"Total Score : {res['total_score']} / 100  ->  {res['verdict']}")
        print("--------------------------------------------------------------------")
        for k, v in res["pillars"].items():
            bar = "#" * v + "." * (20 - v)
            print(f"  {k:15}: [{bar}] {v:2d}/20")
        print("--------------------------------------------------------------------")
        print("Upgrades:")
        for u in res["upgrades"]:
            print(f"  - {u}")
        print(f"Sharper Hook: \"{res['suggested_hook_line']}\"")
        print("====================================================================")
        return 0

    if args.warmup:
        print(build_warmup_checklist())
        return 0

    # Default action: generate 7-day calendar + warmup checklist!
    print(build_7day_calendar(custom_niche=args.niche))
    build_warmup_checklist()
    print(f"Saved -> {REPORTS_DIR / 'CONTENT_PLAN.txt'}")
    print(f"Saved -> {REPORTS_DIR / 'WARMUP_CHECKLIST.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
