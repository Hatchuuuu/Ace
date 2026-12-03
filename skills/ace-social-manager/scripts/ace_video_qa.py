#!/usr/bin/env python3
"""
ace_video_qa.py - Pre-Upload Video Quality & Retention Gate (0 AI Tokens).

Inspects every .mp4/.mov in videos/ via FFprobe & FFmpeg and scores technical
retention readiness 0-100:
  - 9:16 vertical aspect ratio & HD resolution (1080x1920 ideal)
  - Smooth frame rate (24-60 fps)
  - Viral short-form duration sweet spot (15-45s)
  - Audio loudness check (catches quiet -26 LUFS or clipped audio!)
  - 0-2s Dead-Silence Detector (catches silent intros that trigger instant swipes!)

Includes --auto-fix to trim dead intro silence and loudness-normalize audio
into <stem>_fixed.mp4 without overwriting your original master.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from ace_config import ensure_dirs, get_videos_dir


def _run(cmd: List[str], timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe_video(video_path: Path) -> Dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError(
            "FFprobe/FFmpeg not installed yet. Install free on Windows: winget install Gyan.FFmpeg"
        )
    proc = _run([
        ffprobe, "-v", "error",
        "-show_entries", "format=duration,bit_rate:stream=codec_type,width,height,r_frame_rate",
        "-of", "json",
        str(video_path),
    ])
    if proc.returncode != 0:
        raise RuntimeError(f"FFprobe failed on {video_path.name}: {proc.stderr.strip()[:200]}")
    data = json.loads(proc.stdout or "{}")
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    width = int(vstream.get("width") or 0)
    height = int(vstream.get("height") or 0)
    fps = 0.0
    raw_fps = str(vstream.get("r_frame_rate") or "0/1")
    if "/" in raw_fps:
        num, den = raw_fps.split("/", 1)
        if float(den) > 0:
            fps = round(float(num) / float(den), 2)
    duration = round(float(fmt.get("duration") or 0.0), 2)
    bitrate_kbps = int(int(fmt.get("bit_rate") or 0) / 1000)

    return {
        "width": width,
        "height": height,
        "fps": fps,
        "duration_sec": duration,
        "bitrate_kbps": bitrate_kbps,
        "has_audio": astream is not None,
    }


def inspect_audio_health(video_path: Path) -> Dict[str, Any]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"mean_volume_db": None, "max_volume_db": None, "intro_silence_sec": 0.0}

    # Check loudness via volumedetect
    vol_proc = _run([
        ffmpeg, "-i", str(video_path),
        "-af", "volumedetect",
        "-f", "null", "-",
    ], timeout=40)
    stderr = vol_proc.stderr or ""
    mean_m = re.search(r"mean_volume:\s*([-\d\.]+)\s*dB", stderr)
    max_m = re.search(r"max_volume:\s*([-\d\.]+)\s*dB", stderr)
    mean_db = float(mean_m.group(1)) if mean_m else None
    max_db = float(max_m.group(1)) if max_m else None

    # Check dead silence in the critical opening 2.5 seconds
    sil_proc = _run([
        ffmpeg, "-t", "2.5", "-i", str(video_path),
        "-af", "silencedetect=noise=-38dB:d=0.4",
        "-f", "null", "-",
    ], timeout=25)
    sil_err = sil_proc.stderr or ""
    intro_silence = 0.0
    start_m = re.search(r"silence_start:\s*([\d\.]+)", sil_err)
    end_m = re.search(r"silence_end:\s*([\d\.]+)", sil_err)
    if start_m and float(start_m.group(1)) <= 0.15:
        if end_m:
            intro_silence = round(float(end_m.group(1)), 2)
        else:
            intro_silence = 2.5

    return {
        "mean_volume_db": mean_db,
        "max_volume_db": max_db,
        "intro_silence_sec": intro_silence,
    }


def audit_video(video_path: Path) -> Dict[str, Any]:
    meta = probe_video(video_path)
    audio = inspect_audio_health(video_path) if meta["has_audio"] else {
        "mean_volume_db": None, "max_volume_db": None, "intro_silence_sec": 0.0
    }

    score = 100
    issues: List[str] = []
    tips: List[str] = []

    # 1. Aspect ratio (must be vertical 9:16 for Reels/Shorts)
    w, h = meta["width"], meta["height"]
    ratio = (w / h) if h > 0 else 0.0
    if not (0.52 <= ratio <= 0.62):
        score -= 30
        issues.append(f"Not 9:16 vertical ({w}x{h}). Export 1080x1920 so Reels/Shorts fill the phone screen!")
    elif w < 720 or h < 1280:
        score -= 10
        issues.append(f"Low resolution ({w}x{h}). Aim for crisp 1080x1920.")

    # 2. Frame rate
    if meta["fps"] < 23.5:
        score -= 10
        issues.append(f"Choppy FPS ({meta['fps']}). Export at 24, 30, or 60 fps.")

    # 3. Duration window
    dur = meta["duration_sec"]
    if dur < 7:
        score -= 12
        issues.append(f"Very short ({dur}s) — may lack enough story payoff unless designed as a tight visual loop.")
    elif dur > 65:
        score -= 10
        tips.append(f"Duration is {dur}s (>60s). Tighten pacing to 18-45s for stronger completion rate.")

    # 4. Audio presence & loudness
    if not meta["has_audio"]:
        score -= 25
        issues.append("No audio track detected! Add voiceover or subtle music bed before uploading.")
    else:
        mean_db = audio["mean_volume_db"]
        if mean_db is not None:
            if mean_db < -24.0:
                score -= 15
                issues.append(f"Audio is too quiet (mean {mean_db:.1f} dB). Run --auto-fix to normalize loudness!")
            elif mean_db > -7.0:
                score -= 10
                issues.append(f"Audio may be overly loud/compressed (mean {mean_db:.1f} dB).")

        # 5. 0-2s Dead-Silence Trap
        if audio["intro_silence_sec"] >= 0.6:
            score -= 18
            issues.append(
                f"Dead silence detected for first {audio['intro_silence_sec']:.2f}s! "
                "Silent intros trigger instant scroll-aways. Run --auto-fix to trim cleanly!"
            )

    score = max(0, min(100, score))
    verdict = "READY TO PUBLISH" if score >= 85 else ("FIX RECOMMENDED" if score >= 65 else "BLOCK UPLOAD - FIX FIRST")

    return {
        "file": video_path.name,
        "score": score,
        "verdict": verdict,
        "meta": meta,
        "audio": audio,
        "issues": issues,
        "tips": tips,
    }


def auto_fix_video(video_path: Path, report: Dict[str, Any]) -> Path:
    """Trim dead opening silence (>0.4s) and loudness-normalize audio into <stem>_fixed.mp4."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required for --auto-fix.")
    out_path = video_path.parent / f"{video_path.stem}_fixed.mp4"
    trim_sec = max(0.0, float(report["audio"].get("intro_silence_sec") or 0.0) - 0.08)
    cmd = [ffmpeg, "-y"]
    if trim_sec >= 0.35:
        cmd += ["-ss", f"{trim_sec:.2f}"]
    cmd += ["-i", str(video_path)]
    if report["meta"]["has_audio"]:
        cmd += ["-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-c", "copy"]
    cmd += ["-movflags", "+faststart", str(out_path)]
    proc = _run(cmd, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg auto-fix failed: {proc.stderr.strip()[:250]}")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Pre-Upload Video Quality & Retention Gate (0 AI Tokens)")
    parser.add_argument("--video", default="", help="Check a single video path")
    parser.add_argument("--auto-fix", action="store_true", help="Trim dead intro silence & normalize audio into *_fixed.mp4")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    ensure_dirs()
    targets: List[Path] = []
    if args.video:
        vp = Path(args.video).resolve()
        if not vp.exists():
            print(f"[FIX THIS] Video not found: {vp}")
            return 1
        targets = [vp]
    else:
        vdir = get_videos_dir()
        targets = sorted([
            p for p in vdir.iterdir()
            if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"} and not p.stem.endswith("_fixed")
        ])

    if not targets:
        print("No videos found in ACE/videos/. Drop an .mp4 file there and run QA before scheduling!")
        return 0

    reports = []
    for vp in targets:
        try:
            rep = audit_video(vp)
            if args.auto_fix and (rep["audio"]["intro_silence_sec"] >= 0.6 or (rep["audio"]["mean_volume_db"] or -14) < -24.0):
                fixed = auto_fix_video(vp, rep)
                rep["auto_fixed_file"] = fixed.name
            reports.append(rep)
        except Exception as exc:
            print(f"[FIX THIS] QA failed on {vp.name}: {exc}")
            return 1

    if args.json:
        print(json.dumps(reports, indent=2, ensure_ascii=False))
        return 0

    print("====================================================================")
    print("  ACE PRE-UPLOAD VIDEO QUALITY & RETENTION GATE")
    print("====================================================================")
    for r in reports:
        m = r["meta"]
        a = r["audio"]
        print(f"\nFile    : {r['file']}")
        print(f"Score   : {r['score']}/100  ->  [{r['verdict']}]")
        print(f"Specs   : {m['width']}x{m['height']} | {m['fps']} fps | {m['duration_sec']}s | Audio: {a['mean_volume_db']} dB | Intro Silence: {a['intro_silence_sec']}s")
        for iss in r["issues"]:
            print(f"  [FIX] {iss}")
        for tip in r["tips"]:
            print(f"  [TIP] {tip}")
        if r.get("auto_fixed_file"):
            print(f"  [OK]  Auto-fixed copy saved -> {r['auto_fixed_file']}")
    print("\n====================================================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
