#!/usr/bin/env python3
"""
ace_cover_maker.py - Dual-Track Thumbnail Engine (0 AI Tokens).
  - Track 1 (9:16 Vertical Reels / Shorts): Extracts the sharpest 100% REAL video
    frame via FFmpeg, applies pro color/contrast polish + top/bottom dark scrims,
    places a grid-safe episode pill + bold 2-line White/Gold headline inside the
    center 1:1 safe zone so profile grids NEVER crop text.
  - Track 2 (16:9 YouTube Long-Form): Outputs a high-CTR poster art brief.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple

from ace_caption_engine import filename_to_topic, generate_pack
from ace_config import ensure_dirs, get_videos_dir, load_config

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat
except ImportError:
    Image = None  # type: ignore

TARGET_W, TARGET_H = 1080, 1920


def find_font(size: int, bold: bool = True) -> "ImageFont.FreeTypeFont":
    candidates = [
        # Windows clean bold sans fonts
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\bahnschrift.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\impact.ttf",
        # macOS / Linux clean fallbacks
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def probe_duration_seconds(video_path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return 15.0
    try:
        out = subprocess.check_output(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(video_path),
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10,
        ).strip()
        return max(1.0, float(out))
    except Exception:
        return 15.0


def score_frame_quality(img: "Image.Image") -> float:
    """Prefer sharp, vibrant, non-black frames."""
    small = img.convert("RGB").resize((270, 480))
    gray = small.convert("L")
    mean_luma = ImageStat.Stat(gray).mean[0]
    std_luma = ImageStat.Stat(gray).stddev[0]
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_score = ImageStat.Stat(edges).mean[0]
    if mean_luma < 18 or mean_luma > 245:
        return 0.0
    return (edge_score * 2.2) + (std_luma * 1.1) + min(mean_luma, 140) * 0.25


def extract_best_frame(video_path: Path) -> "Image.Image":
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg is not installed yet. Install it free on Windows with: winget install Gyan.FFmpeg"
        )
    duration = probe_duration_seconds(video_path)
    sample_fracs = [0.14, 0.28, 0.42, 0.56, 0.70, 0.80]
    best_img: Optional["Image.Image"] = None
    best_score = -1.0

    with tempfile.TemporaryDirectory() as tmp:
        for idx, frac in enumerate(sample_fracs):
            ts = max(0.2, min(duration - 0.2, duration * frac))
            frame_out = Path(tmp) / f"frame_{idx}.jpg"
            cmd = [
                ffmpeg,
                "-y",
                "-ss",
                f"{ts:.2f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                str(frame_out),
            ]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            if frame_out.exists():
                with Image.open(frame_out) as im:
                    candidate = im.convert("RGB")
                sc = score_frame_quality(candidate)
                if sc > best_score:
                    best_score = sc
                    best_img = candidate

    if best_img is None:
        raise RuntimeError(f"Could not extract any frame from {video_path.name}")
    return best_img


def fit_cover_9x16(img: "Image.Image") -> "Image.Image":
    src_w, src_h = img.size
    target_ratio = TARGET_W / TARGET_H
    src_ratio = src_w / max(1, src_h)
    if src_ratio > target_ratio:
        new_h = TARGET_H
        new_w = int(round(src_w * (TARGET_H / src_h)))
    else:
        new_w = TARGET_W
        new_h = int(round(src_h * (TARGET_W / src_w)))
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - TARGET_W) // 2
    top = (new_h - TARGET_H) // 2
    return resized.crop((left, top, left + TARGET_W, top + TARGET_H))


def polish_and_overlay(
    frame: "Image.Image",
    line1: str,
    line2: str,
    pill_text: str = "",
) -> "Image.Image":
    canvas = fit_cover_9x16(frame)
    # Subtle pro grade (clean contrast + natural color boost)
    canvas = ImageEnhance.Contrast(canvas).enhance(1.12)
    canvas = ImageEnhance.Color(canvas).enhance(1.15)
    canvas = ImageEnhance.Sharpness(canvas).enhance(1.18)

    overlay = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    # Smooth dark scrim in upper-mid & lower-mid safe zone for effortless readability
    for y in range(360, 740):
        alpha = int(145 * (1.0 - abs(y - 520) / 240.0))
        if alpha > 0:
            odraw.line([(0, y), (TARGET_W, y)], fill=(8, 10, 14, min(145, alpha)))
    for y in range(1140, 1620):
        alpha = int(190 * (1.0 - abs(y - 1340) / 280.0))
        if alpha > 0:
            odraw.line([(0, y), (TARGET_W, y)], fill=(8, 10, 14, min(190, alpha)))

    composed = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(composed)

    # Center 1:1 grid-safe zone is y = 420 .. 1500
    if pill_text:
        pill_font = find_font(38, bold=True)
        bbox = draw.textbbox((0, 0), pill_text, font=pill_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 28, 14
        rx1 = (TARGET_W - (tw + px * 2)) // 2
        ry1 = 480
        rx2 = rx1 + tw + px * 2
        ry2 = ry1 + th + py * 2
        draw.rounded_rectangle([rx1, ry1, rx2, ry2], radius=24, fill=(14, 16, 22, 220), outline=(229, 169, 59, 255), width=3)
        draw.text((rx1 + px, ry1 + py - 2), pill_text, font=pill_font, fill=(245, 242, 235, 255))

    # Dynamic bold headline fitting cleanly inside safe width (920px)
    def fit_font(text: str, start_size: int) -> "ImageFont.FreeTypeFont":
        size = start_size
        while size >= 52:
            f = find_font(size, bold=True)
            b = draw.textbbox((0, 0), text, font=f)
            if (b[2] - b[0]) <= 920:
                return f
            size -= 6
        return find_font(52, bold=True)

    f1 = fit_font(line1, 108)
    f2 = fit_font(line2, 118)

    def draw_stroked_center(text: str, y: int, font: "ImageFont.FreeTypeFont", fill: Tuple[int, int, int, int]) -> None:
        if not text:
            return
        b = draw.textbbox((0, 0), text, font=font)
        tw = b[2] - b[0]
        x = (TARGET_W - tw) // 2
        # Soft drop shadow + crisp dark outline
        draw.text((x, y + 6), text, font=font, fill=(0, 0, 0, 180))
        draw.text((x, y), text, font=font, fill=fill, stroke_width=6, stroke_fill=(10, 12, 16, 255))

    draw_stroked_center(line1.upper(), 1185, f1, (255, 255, 255, 255))
    draw_stroked_center(line2.upper(), 1310, f2, (245, 196, 81, 255))

    return composed.convert("RGB")


def make_cover_for_video(video_path: Path, line1: str = "", line2: str = "", pill: str = "", force: bool = False) -> Path:
    if Image is None:
        raise RuntimeError("Pillow is not installed. Run: pip install Pillow")
    out_path = video_path.parent / f"{video_path.stem}_cover_9x16.jpg"
    if out_path.exists() and not force:
        return out_path

    # Load headline from existing upload_pack.json if available
    pack_json = video_path.parent / f"{video_path.stem}_upload_pack.json"
    ep, topic = filename_to_topic(video_path.stem)
    if pack_json.exists():
        try:
            pack = json.loads(pack_json.read_text(encoding="utf-8"))
        except Exception:
            pack = generate_pack(topic, ep)
    else:
        pack = generate_pack(topic, ep)

    l1 = line1 or pack.get("cover_line_1", "WAIT FOR")
    l2 = line2 or pack.get("cover_line_2", "THE TRUTH")
    badge = pill or (pack.get("episode") or load_config().get("channel_name", "ACE").upper()[:16])

    frame = extract_best_frame(video_path)
    cover = polish_and_overlay(frame, l1, l2, badge)
    cover.save(out_path, format="JPEG", quality=93, optimize=True)
    return out_path


def print_poster_brief(topic: str) -> None:
    print("====================================================================")
    print("  ACE TRACK-2 (16:9 YOUTUBE LONG-FORM) HIGH-CTR POSTER BRIEF")
    print("====================================================================")
    print(f"Topic         : {topic}")
    print("Aspect Ratio  : 16:9 (1920x1080 / 1280x720)")
    print("Visual Rule   : Max 3 focal elements (1 hero subject + 1 dramatic cue + 2-4 words)")
    print("Color Contrast: Deep matte dark background + high-contrast rim light + Gold/White text")
    print("Text Rule     : 2-4 huge readable words on mobile — NEVER repeat the full video title!")
    print("Prompt Draft  :")
    print(f"  Editorial cinematic 16:9 YouTube thumbnail about '{topic}', dramatic rim lighting,")
    print("  clear focal subject on left third, clean dark negative space on right for 3-word")
    print("  headline, crisp high-contrast film look, zero cluttered text, zero watermarks.")
    print("====================================================================")


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Dual-Track Real-Frame Cover Maker (0 AI Tokens)")
    parser.add_argument("--video", default="", help="Single video file path (.mp4/.mov)")
    parser.add_argument("--line1", default="", help="Optional custom top headline (White)")
    parser.add_argument("--line2", default="", help="Optional custom bottom headline (Gold)")
    parser.add_argument("--pill", default="", help="Optional top badge text (e.g. EP01)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing covers")
    parser.add_argument("--poster-brief", default="", help="Generate a 16:9 YouTube Long-Form thumbnail brief")
    args = parser.parse_args()

    if args.poster_brief:
        print_poster_brief(args.poster_brief)
        return 0

    if args.video:
        vp = Path(args.video).resolve()
        if not vp.exists():
            print(f"[FIX THIS] Video file not found: {vp}")
            return 1
        out = make_cover_for_video(vp, args.line1, args.line2, args.pill, force=True)
        print(f"[OK] Real-Frame 9:16 Cover created -> {out}")
        return 0

    ensure_dirs()
    vdir = get_videos_dir()
    vids = sorted([p for p in vdir.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}])
    if not vids:
        print(f"No video files found in {vdir}. Drop an .mp4 file into videos/ first!")
        return 0

    made = 0
    for vp in vids:
        out_path = vp.parent / f"{vp.stem}_cover_9x16.jpg"
        if out_path.exists() and not args.force:
            print(f"[SKIP] Cover already exists: {out_path.name}")
            continue
        try:
            out = make_cover_for_video(vp, force=args.force)
            print(f"[OK] Real-Frame Cover -> {out.name}")
            made += 1
        except Exception as exc:
            print(f"[FIX THIS] Failed on {vp.name}: {exc}")
            return 1

    print(f"\nDone! Generated {made} Real-Frame 9:16 cover(s) in {vdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
