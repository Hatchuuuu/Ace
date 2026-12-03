#!/usr/bin/env python3
"""
meta_graph_client.py - Meta Graph API v21.0 Client for ACE (Mode 3).

Used safely on Standard Access for:
  - Live Page profile & followers
  - Recent Reels/Videos performance & Country Geo % demographics
  - Own-Page fan comments reader + Reply & Like
  - Live cover/thumbnail updates on already-published Reels

PERMANENT DEV-MODE SAFETY GUARD:
  Direct Reel publishing through Meta Graph API is BLOCKED unless
  FB_APP_LIVE_VERIFIED=true (prevents hidden 0-view Gear-Icon Reels!).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

from ace_config import load_env

GRAPH_BASE = "https://graph.facebook.com/v21.0"


def _require_requests():
    try:
        import requests  # type: ignore

        return requests
    except ImportError as exc:
        raise RuntimeError("Missing 'requests'. Run: pip install -r requirements.txt") from exc


def get_meta_creds() -> Tuple[str, str]:
    load_env()
    page_id = os.environ.get("FB_PAGE_ID", "").strip()
    token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not page_id or not token:
        raise RuntimeError(
            "FB_PAGE_ID or FB_PAGE_ACCESS_TOKEN is missing in .env.local. "
            "Follow Path C in skills/ace-social-manager/references/beginner-setup-guide.md."
        )
    return page_id, token


def graph_get(path: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
    requests = _require_requests()
    _, token = get_meta_creds()
    q = dict(params or {})
    q["access_token"] = token
    resp = requests.get(f"{GRAPH_BASE}/{path.lstrip('/')}", params=q, timeout=20)
    data = resp.json()
    if resp.status_code >= 400 or "error" in data:
        msg = data.get("error", {}).get("message", f"HTTP {resp.status_code}")
        raise RuntimeError(f"Meta Graph API error: {msg}")
    return data


def graph_post(path: str, payload: Dict[str, Any] | None = None, files: Dict[str, Any] | None = None) -> Dict[str, Any]:
    requests = _require_requests()
    _, token = get_meta_creds()
    body = dict(payload or {})
    body["access_token"] = token
    resp = requests.post(f"{GRAPH_BASE}/{path.lstrip('/')}", data=body, files=files, timeout=30)
    data = resp.json()
    if resp.status_code >= 400 or "error" in data:
        msg = data.get("error", {}).get("message", f"HTTP {resp.status_code}")
        raise RuntimeError(f"Meta Graph API error: {msg}")
    return data


def assert_direct_publish_allowed() -> None:
    """Dev-Mode Safety Guard: prevents accidentally publishing 0-view private Reels."""
    load_env()
    verified = os.environ.get("FB_APP_LIVE_VERIFIED", "false").strip().lower() == "true"
    if not verified:
        raise SystemExit(
            "[SAFETY GUARD BLOCKED] Direct Meta Graph API Reel publishing is disabled because "
            "FB_APP_LIVE_VERIFIED is false. Unreviewed Meta apps trap Reels behind a private "
            "Gear Icon (0 public views)! Use ace_scheduler.py (Zernio) or META_BUSINESS_SUITE_QUEUE.txt instead."
        )


def fetch_page_overview() -> Dict[str, Any]:
    page_id, _ = get_meta_creds()
    return graph_get(page_id, {"fields": "id,name,followers_count,fan_count,category"})


def fetch_recent_videos(limit: int = 20) -> List[Dict[str, Any]]:
    page_id, _ = get_meta_creds()
    data = graph_get(
        f"{page_id}/videos",
        {"fields": "id,title,description,created_time,length,views,permalink_url", "limit": limit},
    )
    return data.get("data", [])


def fetch_video_insights(video_id: str) -> Dict[str, int]:
    metrics: Dict[str, int] = {}
    try:
        res = graph_get(
            f"{video_id}/video_insights",
            {"metric": "total_video_views,total_video_impressions,total_video_avg_time_watched"},
        )
        for item in res.get("data", []):
            name = item.get("name", "")
            vals = item.get("values", [])
            if vals and isinstance(vals[0].get("value"), (int, float)):
                metrics[name] = int(vals[0]["value"])
    except Exception:
        pass
    return metrics


def fetch_country_breakdown() -> Dict[str, int]:
    """Read Page follower/reach country counts when available on the Page."""
    page_id, _ = get_meta_creds()
    for metric in ("page_fans_country", "page_impressions_by_country_unique"):
        try:
            res = graph_get(f"{page_id}/insights", {"metric": metric, "period": "day"})
            items = res.get("data", [])
            if items and items[0].get("values"):
                val = items[0]["values"][-1].get("value", {})
                if isinstance(val, dict) and val:
                    return {str(k): int(v) for k, v in val.items() if isinstance(v, (int, float))}
        except Exception:
            continue
    return {}


def fetch_own_page_comments(video_limit: int = 10) -> List[Dict[str, Any]]:
    page_id, _ = get_meta_creds()
    videos = fetch_recent_videos(limit=video_limit)
    results: List[Dict[str, Any]] = []
    for vid in videos:
        vid_id = vid.get("id", "")
        vid_title = (vid.get("title") or vid.get("description") or "Untitled Video").splitlines()[0][:60]
        try:
            cdata = graph_get(
                f"{vid_id}/comments",
                {"fields": "id,message,created_time,from,comment_count,comments{from,message}", "limit": 25},
            )
            for c in cdata.get("data", []):
                author_id = str((c.get("from") or {}).get("id", ""))
                if author_id == page_id:
                    continue
                replies = (c.get("comments") or {}).get("data", [])
                page_replied = any(str((r.get("from") or {}).get("id", "")) == page_id for r in replies)
                if not page_replied:
                    results.append({
                        "comment_id": c.get("id", ""),
                        "video_id": vid_id,
                        "video_title": vid_title,
                        "author_name": (c.get("from") or {}).get("name", "Fan"),
                        "message": (c.get("message") or "").strip(),
                        "created_time": c.get("created_time", ""),
                    })
        except Exception:
            continue
    return results


def reply_and_like_comment(comment_id: str, reply_text: str = "", like: bool = True) -> Dict[str, Any]:
    out: Dict[str, Any] = {"comment_id": comment_id}
    if like:
        out["like"] = graph_post(f"{comment_id}/likes")
    if reply_text.strip():
        out["reply"] = graph_post(f"{comment_id}/comments", {"message": reply_text.strip()})
    return out


def update_video_thumbnail(video_id: str, image_path: Path) -> Dict[str, Any]:
    if not image_path.exists():
        raise FileNotFoundError(f"Thumbnail not found: {image_path}")
    with image_path.open("rb") as fh:
        return graph_post(
            f"{video_id}/thumbnails",
            payload={"is_preferred": "true"},
            files={"source": (image_path.name, fh, "image/jpeg")},
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="ACE Meta Graph API Client (Analytics, Comments & Thumbnails)")
    parser.add_argument("--overview", action="store_true", help="Show Page overview")
    parser.add_argument("--videos", action="store_true", help="List recent Page videos")
    parser.add_argument("--update-thumb", nargs=2, metavar=("VIDEO_ID", "IMAGE_PATH"), help="Update live video cover")
    args = parser.parse_args()

    try:
        if args.overview:
            print(json.dumps(fetch_page_overview(), indent=2, ensure_ascii=False))
            return 0
        if args.videos:
            print(json.dumps(fetch_recent_videos(), indent=2, ensure_ascii=False))
            return 0
        if args.update_thumb:
            vid_id, img = args.update_thumb
            print(json.dumps(update_video_thumbnail(vid_id, Path(img)), indent=2, ensure_ascii=False))
            return 0
        parser.print_help()
        return 0
    except Exception as exc:
        print(f"[FIX THIS] {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
