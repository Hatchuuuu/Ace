#!/usr/bin/env python3
"""
zernio_client.py - Official Meta-Approved Zernio API Client for ACE.
Publishes 100% Public Reels & Shorts (no Gear-Icon dev-mode lock, no browser,
no business documents required) with automatic custom cover attachment.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from ace_config import load_env

ZERNIO_BASE = "https://zernio.com/api/v1"


def _require_requests():
    try:
        import requests  # type: ignore

        return requests
    except ImportError as exc:
        raise RuntimeError("Missing 'requests'. Run: pip install -r requirements.txt") from exc


def get_api_key() -> str:
    load_env()
    key = os.environ.get("ZERNIO_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "ZERNIO_API_KEY is not set in .env.local. "
            "Run 2_Setup_My_Channel.bat or follow Path B in references/beginner-setup-guide.md."
        )
    return key


def _headers(json_mode: bool = True) -> Dict[str, str]:
    h = {"Authorization": f"Bearer {get_api_key()}"}
    if json_mode:
        h["Content-Type"] = "application/json"
    return h


def list_accounts() -> List[Dict[str, Any]]:
    requests = _require_requests()
    resp = requests.get(f"{ZERNIO_BASE}/accounts", headers=_headers(False), timeout=20)
    resp.raise_for_status()
    raw = resp.json()
    if isinstance(raw, list):
        return raw
    return raw.get("accounts", raw.get("data", []))


def list_posts(limit: int = 25) -> List[Dict[str, Any]]:
    requests = _require_requests()
    resp = requests.get(f"{ZERNIO_BASE}/posts", headers=_headers(False), params={"limit": limit}, timeout=20)
    resp.raise_for_status()
    raw = resp.json()
    if isinstance(raw, list):
        return raw
    return raw.get("posts", raw.get("data", []))


def upload_media(file_path: Path) -> str:
    """Upload a local video or cover image to Zernio presigned storage and return public URL."""
    requests = _require_requests()
    if not file_path.exists():
        raise FileNotFoundError(f"Media file not found: {file_path}")
    mime, _ = mimetypes.guess_type(str(file_path))
    mime = mime or ("video/mp4" if file_path.suffix.lower() == ".mp4" else "image/jpeg")

    presign_resp = requests.post(
        f"{ZERNIO_BASE}/media/presign",
        headers=_headers(True),
        json={"filename": file_path.name, "contentType": mime, "size": file_path.stat().st_size},
        timeout=30,
    )
    presign_resp.raise_for_status()
    pdata = presign_resp.json()
    upload_url = pdata.get("uploadUrl") or pdata.get("presignedUrl") or pdata.get("url")
    public_url = pdata.get("publicUrl") or pdata.get("fileUrl") or pdata.get("mediaUrl")
    if not upload_url or not public_url:
        raise RuntimeError(f"Unexpected Zernio presign response: {pdata}")

    with file_path.open("rb") as fh:
        put_resp = requests.put(
            upload_url,
            data=fh,
            headers={"Content-Type": mime},
            timeout=300,
        )
        put_resp.raise_for_status()
    return public_url


def create_post(
    account_id: str,
    platform: str,
    video_path: Path,
    caption: str,
    cover_path: Optional[Path] = None,
    scheduled_for_iso: Optional[str] = None,
    title: str = "",
) -> Dict[str, Any]:
    """Upload video (+ optional cover) and publish or schedule a Public Reel/Short via Zernio."""
    requests = _require_requests()
    video_url = upload_media(video_path)
    media_item: Dict[str, Any] = {"type": "video", "url": video_url}
    if cover_path and cover_path.exists():
        thumb_url = upload_media(cover_path)
        media_item["thumbnail"] = thumb_url

    plat_entry: Dict[str, Any] = {"platform": platform, "accountId": account_id}
    if platform == "facebook":
        plat_entry["platformSpecificData"] = {"contentType": "reel"}
    elif platform == "instagram":
        plat_entry["platformSpecificData"] = {"contentType": "reel"}
    elif platform == "youtube" and title:
        plat_entry["platformSpecificData"] = {"title": title[:100]}

    payload: Dict[str, Any] = {
        "content": caption,
        "mediaItems": [media_item],
        "platforms": [plat_entry],
    }
    if scheduled_for_iso:
        payload["scheduledFor"] = scheduled_for_iso
    else:
        payload["publishNow"] = True

    resp = requests.post(f"{ZERNIO_BASE}/posts", headers=_headers(True), json=payload, timeout=60)
    if resp.status_code >= 400:
        raise RuntimeError(f"Zernio API error ({resp.status_code}): {resp.text[:400]}")
    return resp.json()


def resolve_account_id(platform: str = "facebook") -> str:
    load_env()
    env_map = {
        "facebook": "ZERNIO_ACCOUNT_ID",
        "youtube": "ZERNIO_YOUTUBE_ACCOUNT_ID",
        "instagram": "ZERNIO_INSTAGRAM_ACCOUNT_ID",
    }
    direct = os.environ.get(env_map.get(platform, "ZERNIO_ACCOUNT_ID"), "").strip()
    if direct:
        return direct
    # Auto-detect matching connected account from Zernio
    for acct in list_accounts():
        if str(acct.get("platform", "")).lower() == platform.lower():
            aid = str(acct.get("_id") or acct.get("id") or "").strip()
            if aid:
                return aid
    raise RuntimeError(
        f"No connected Zernio '{platform}' account found. Connect it at https://zernio.com first!"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Zernio Official Public Reels/Shorts Client")
    parser.add_argument("--accounts", action="store_true", help="List connected Zernio accounts & IDs")
    parser.add_argument("--list", action="store_true", help="List recent/scheduled Zernio posts")
    parser.add_argument("--video", default="", help="Path to local video file to publish/schedule")
    parser.add_argument("--cover", default="", help="Optional path to 9:16 cover JPG")
    parser.add_argument("--caption", default="", help="Caption text")
    parser.add_argument("--platform", default="facebook", choices=["facebook", "youtube", "instagram"])
    parser.add_argument("--schedule", default="", help="ISO-8601 UTC/offset time (omit for publish now)")
    parser.add_argument("--title", default="", help="Optional YouTube Shorts title")
    args = parser.parse_args()

    try:
        if args.accounts:
            accts = list_accounts()
            print(json.dumps(accts, indent=2, ensure_ascii=False))
            return 0
        if args.list:
            posts = list_posts()
            print(json.dumps(posts, indent=2, ensure_ascii=False))
            return 0
        if args.video:
            aid = resolve_account_id(args.platform)
            res = create_post(
                account_id=aid,
                platform=args.platform,
                video_path=Path(args.video),
                caption=args.caption,
                cover_path=Path(args.cover) if args.cover else None,
                scheduled_for_iso=args.schedule or None,
                title=args.title,
            )
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 0
        parser.print_help()
        return 0
    except Exception as exc:
        print(f"[FIX THIS] {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
