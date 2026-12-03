#!/usr/bin/env python3
"""
ace_scheduler.py - DST-Aware Target-Country Prime-Time Auto-Scheduler.

- Reads ace_config.json (target_timezone, local_timezone, posting_slots_target_tz)
  and ace_brain.json (boosts proven winning posting hours automatically!).
- Dry-run by default so beginners always preview exact times in BOTH Target TZ
  and their Local TZ before anything is scheduled.
- Uses Zernio (--execute) for 100% Public Reels/Shorts + custom covers, and routes
  any overflow past --max-zernio (default 20/month free tier) cleanly into
  reports/META_BUSINESS_SUITE_QUEUE.txt!
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

from ace_brain import get_brain_summary, log_post
from ace_caption_engine import filename_to_topic, generate_pack
from ace_config import REPORTS_DIR, detect_mode, ensure_dirs, get_videos_dir, load_config

try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None  # type: ignore


def get_tz(tz_name: str):
    if ZoneInfo is not None:
        try:
            return ZoneInfo(tz_name)
        except Exception:
            pass
    # Safe UTC fallback if tzdata is missing on older Python installs
    return timezone.utc


def compute_prime_slots(count: int, target_tz_name: str, slots_hhmm: List[str], start_hours_ahead: int = 2) -> List[datetime]:
    tz = get_tz(target_tz_name)
    now_target = datetime.now(tz)
    earliest = now_target + timedelta(hours=start_hours_ahead)
    parsed_slots = []
    for s in slots_hhmm:
        try:
            hh, mm = s.strip().split(":")
            parsed_slots.append((int(hh), int(mm)))
        except Exception:
            continue
    if not parsed_slots:
        parsed_slots = [(8, 30), (12, 30), (18, 30)]

    chosen: List[datetime] = []
    day_offset = 0
    while len(chosen) < count:
        day = (now_target + timedelta(days=day_offset)).date()
        for hh, mm in parsed_slots:
            dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            if dt >= earliest:
                chosen.append(dt)
                if len(chosen) >= count:
                    break
        day_offset += 1
    return chosen


def load_video_pack(video_path: Path, cfg: Dict[str, Any]) -> Dict[str, str]:
    pjson = video_path.parent / f"{video_path.stem}_upload_pack.json"
    if pjson.exists():
        try:
            return json.loads(pjson.read_text(encoding="utf-8"))
        except Exception:
            pass
    ep, topic = filename_to_topic(video_path.stem)
    return generate_pack(topic, ep, cfg)


def write_mbs_overflow_sheet(items: List[Dict[str, Any]], target_tz: str, local_tz: str) -> Path:
    ensure_dirs()
    out = REPORTS_DIR / "META_BUSINESS_SUITE_QUEUE.txt"
    lines = [
        "====================================================================",
        "  ACE - FREE META BUSINESS SUITE OVERFLOW SCHEDULE QUEUE ($0)",
        "====================================================================",
        "Use https://business.facebook.com -> Planner / Create Reel to schedule",
        "unlimited Public Reels for free whenever you exceed Zernio's 20/mo cap!",
        f"Target TZ: {target_tz}  |  Your Local TZ: {local_tz}",
        "====================================================================",
    ]
    for idx, it in enumerate(items, 1):
        lines += [
            "",
            f"[{idx}] {it['video'].name}",
            f"    Target Time : {it['target_time_str']}",
            f"    Local Time  : {it['local_time_str']}",
            f"    Cover File  : {it['cover'].name if it['cover'] else '(run Tools\\6_Make_Reel_Covers.bat)'}",
            "    Caption     :",
        ]
        for cl in it["pack"]["facebook_reels_caption"].splitlines():
            lines.append(f"      {cl}")
        lines += [
            "    First Comment:",
            f"      {it['pack']['pinned_first_comment']}",
            "--------------------------------------------------------------------",
        ]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE DST-Aware Prime-Time Auto-Scheduler")
    parser.add_argument("--platform", default="facebook", choices=["facebook", "youtube", "instagram"])
    parser.add_argument("--max-zernio", type=int, default=20, help="Monthly free Zernio slot cap (default 20)")
    parser.add_argument("--execute", action="store_true", help="Actually schedule via Zernio (default is dry-run preview!)")
    args = parser.parse_args()

    ensure_dirs()
    cfg = load_config()
    mode, flags = detect_mode()
    brain = get_brain_summary()
    vdir = get_videos_dir(cfg)
    vids = sorted([p for p in vdir.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}])

    if not vids:
        print(f"No videos found in {vdir}.")
        print("Drop finished .mp4 files in ACE/videos/, generate captions & covers, then run this again!")
        return 0

    target_tz_name = cfg.get("target_timezone", "America/New_York")
    local_tz_name = cfg.get("local_timezone", "UTC")
    # Prioritize brain-learned winning hours first if available!
    learned_hours = brain.get("learned_dna", {}).get("winning_hours", [])
    cfg_slots = cfg.get("posting_slots_target_tz", ["08:30", "12:30", "18:30"])
    slots = list(dict.fromkeys(learned_hours + cfg_slots))[:4]

    datetimes = compute_prime_slots(len(vids), target_tz_name, slots)
    local_tz = get_tz(local_tz_name)

    plan: List[Dict[str, Any]] = []
    for vid, dt_target in zip(vids, datetimes):
        pack = load_video_pack(vid, cfg)
        cover = vid.parent / f"{vid.stem}_cover_9x16.jpg"
        dt_local = dt_target.astimezone(local_tz)
        plan.append({
            "video": vid,
            "cover": cover if cover.exists() else None,
            "pack": pack,
            "dt_target": dt_target,
            "iso_utc": dt_target.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "target_time_str": dt_target.strftime("%a %b %d, %I:%M %p %Z"),
            "local_time_str": dt_local.strftime("%a %b %d, %I:%M %p %Z"),
            "slot_hhmm": dt_target.strftime("%H:%M"),
        })

    zernio_batch = plan[: args.max_zernio]
    mbs_overflow = plan[args.max_zernio :]

    print("====================================================================")
    print(f"  ACE PRIME-TIME SCHEDULER ({'LIVE EXECUTE' if args.execute else 'DRY-RUN PREVIEW'})")
    print("====================================================================")
    print(f"Active Mode : {mode}")
    print(f"Platform    : {args.platform.upper()}  |  Target TZ: {target_tz_name}  |  Local TZ: {local_tz_name}")
    print(f"Videos Found: {len(plan)}  (Zernio auto: {len(zernio_batch)} | Free MBS Overflow: {len(mbs_overflow)})")
    print("--------------------------------------------------------------------")
    for idx, it in enumerate(plan, 1):
        route = "ZERNIO AUTO" if idx <= args.max_zernio else "MBS OVERFLOW"
        cov = "Cover OK" if it["cover"] else "No Cover"
        print(f"  {idx:2d}. [{route:12}] {it['video'].name}")
        print(f"      Target: {it['target_time_str']}  |  Local: {it['local_time_str']}  |  {cov}")

    # Always write full MBS queue sheet so users can inspect or manually upload anytime!
    mbs_file = write_mbs_overflow_sheet(mbs_overflow if mbs_overflow else plan, target_tz_name, local_tz_name)
    print("--------------------------------------------------------------------")
    print(f"[OK] Saved Meta Business Suite sheet -> {mbs_file}")

    if not args.execute:
        print("\nDry-run complete (nothing posted yet). To schedule live via Zernio, run with --execute.")
        return 0

    if not flags["zernio_ready"]:
        print("\n[INFO] Zernio is not connected yet (Mode 1) — your free Meta Business Suite sheet is ready above!")
        print("       To unlock 1-click auto-scheduling, connect free Zernio in 2 mins via 2_Setup_My_Channel.bat.")
        return 0

    from zernio_client import create_post, resolve_account_id

    try:
        account_id = resolve_account_id(args.platform)
    except Exception as exc:
        print(f"[FIX THIS] {exc}")
        return 1

    scheduled_ok = 0
    for it in zernio_batch:
        caption = (
            it["pack"]["youtube_shorts_description"]
            if args.platform == "youtube"
            else it["pack"]["instagram_reels_caption"]
            if args.platform == "instagram"
            else it["pack"]["facebook_reels_caption"]
        )
        try:
            res = create_post(
                account_id=account_id,
                platform=args.platform,
                video_path=it["video"],
                caption=caption,
                cover_path=it["cover"],
                scheduled_for_iso=it["iso_utc"],
                title=it["pack"].get("youtube_shorts_title", ""),
            )
            post_id = str(res.get("post", {}).get("_id") or res.get("_id") or res.get("id") or "")
            log_post(
                title=it["pack"]["topic"],
                platform=f"{args.platform}_reels",
                hook_style=it["pack"].get("hook_style", "curiosity"),
                topic_tag=cfg.get("niche", "general"),
                posting_hour=it["slot_hhmm"],
                status="scheduled",
                external_id=post_id,
            )
            print(f"[SCHEDULED PUBLIC] {it['video'].name} -> {it['target_time_str']} (id={post_id})")
            scheduled_ok += 1
        except Exception as exc:
            print(f"[FIX THIS] Failed scheduling {it['video'].name}: {exc}")

    print(f"\nDone! Scheduled {scheduled_ok}/{len(zernio_batch)} Public video(s) via Zernio and logged into ace_brain.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
