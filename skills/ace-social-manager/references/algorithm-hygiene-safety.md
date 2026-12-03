# ACE Algorithm Hygiene & Platform Safety Guide

Grow fast **without** ever getting shadowbanned, stuck in the wrong country's feed, or losing your account.

---

## 1. The 4 Golden Safety Rules (Non-Negotiable)

1. **ZERO Third-Party Engagement Bots:**
   - Never run automated scripts or browser bots that auto-watch, auto-like, auto-comment, or auto-follow other people's accounts or Reels.
   - Meta and YouTube detect inhuman click cadence, identical fingerprints, and bot loops fast — resulting in **silent reach suppression (`0–50` views forever)** or permanent account suspension.
2. **ZERO Dev-Mode Direct Graph API Publishing:**
   - A brand-new Meta Developer App only has `Standard Access`. Publishing Reels directly through Graph API without passing Meta Business Verification + App Review locks videos to private **`⚙️` Gear Icon visibility (`0` public reach)**.
   - Always publish Public `🌍` Reels via **Zernio** (already Meta-approved!) or copy-paste into **Meta Business Suite** (`META_BUSINESS_SUITE_QUEUE.txt`).
3. **ZERO Engagement-Bait Captions:**
   - Avoid *"Comment YES"*, *"Share to 10 friends"*, *"Follow for Part 2"*, or misleading fake countdowns. Meta's classifier automatically throttles Reels flagged as engagement bait.
4. **ZERO Reposted Watermarks:**
   - Never upload a TikTok video with a bouncing TikTok watermark onto Facebook Reels or YouTube Shorts — both platforms explicitly downrank rival watermarks. Always export your clean master `.mp4`.

---

## 2. How to Reach a Target Country (e.g., US / Tier-1) From Anywhere Safely

If you live in another country (for example, the Philippines, India, Brazil, etc.) and want **US / UK / CA / AU** viewers legally:

1. **Post strictly in Target-Country Prime Time** (ACE's `ace_scheduler.py` handles Daylight Saving Time automatically!):
   - Morning commute: **8:00–9:00 AM** target local time
   - Lunch break: **12:00–1:30 PM** target local time
   - Evening couch scroll: **6:00–8:30 PM** target local time
2. **100% Target Language & Cultural Signals:**
   - Audio, on-screen captions, cover headline, description, pinned comment, and Page bio should all use natural phrasing for your target audience.
3. **NEVER Share New Reels to Local Personal Profiles or Random Family/Classmate Groups:**
   - The first 100–300 viewers teach the algorithm *who* your audience is. If your first 50 views come from mismatched local groups who swipe away in 2 seconds, the algorithm stops testing your Reel in your target country!
   - Wait until the organic algorithm tests your Reel with your target audience first.
4. **Use Official Zero-Browser APIs for Scheduling & Own-Page Replies:**
   - Zernio schedules directly through official APIs at exact target-timezone slots, and `ace_comment_radar.py` lets you reply fast to your own Page's fans within the critical **first 60 minutes** (`[HOT <1h!]`).

---

## 3. The Safe 10-Minute Daily Human Warmup (80/20 Rule)

Before or after posting, spend **10 real human minutes** on your phone/browser (NO bots!):
- **8 minutes (80%):** Watch full videos from **top creators in your exact target niche & target language** (let good videos finish, genuinely like 3–5 winners, leave 2 thoughtful human comments that add real value — NOT *"check out my page!"*).
- **2 minutes (20%):** Check your own Page's comments via `Tools\9_Fan_Comment_Radar.bat` and reply warmly to every fan who commented in the last 24 hours (especially `[HOT <1h!]` comments — fast creator replies double comment threads!).

---

## 4. What to Do When a Video Breaks Out (`2x+` Normal Views)

When `ace_traffic_radar.py` or `ace_brain.py` flags a **Viral Breakout**:
1. **DO NOT delete or re-edit the winning video** (editing captions/metadata mid-spike can reset momentum).
2. **Pin a smart follow-up question** in the comments within the first hour.
3. **Reply to the top 5–10 comments** with genuine warmth or curiosity.
4. **Produce a clean Sequel / Part 2 within 24–48 hours** using the exact same visual hook rhythm and pacing — log it in `ace_brain.py` so ACE locks in your winning DNA!
