# ACE Complete-Beginner Setup Guide (Zero Coding Required!)

Welcome to **ACE (Automation Chief Executive)**!
This guide is written for **complete beginners** — even if you have never coded, never used GitHub, and never connected an API in your life.

You have **3 simple paths**. Pick the one that matches where you are right now:

| Path | Time Needed | Cost | Business Docs Needed? | What You Unlock |
| :--- | :---: | :---: | :---: | :--- |
| **Path A: Strategy Mode** | 0 mins | \$0 | No | Niche finder, viral topic scorecard, 7-day calendar, scripts/captions, real-frame covers, self-learning memory |
| **Path B: Auto-Publisher (Zernio)** | 2 mins | \$0 | **No!** | Everything in Path A + **Auto-Schedule 20 Public `🌍` Reels/Shorts per month** + unlimited free Meta Business Suite overflow sheet |
| **Path C: Full CEO Autopilot** | 10 mins | \$0 | No (for analytics/comments) | Everything in Path B + **Live views/followers, Country % radar, Viral Breakout alerts, 1-key Fan Comment Reply & Like** |

> **SECURITY RULE:** Never paste your real API key or Facebook token into an AI chat! Always save keys privately inside your local `.env.local` file (or let `2_Setup_My_Channel.bat` save it for you).

---

## Step 0: Install ACE on Your Computer (1 Double-Click)

1. Download or clone the `ACE` folder onto your PC (for example, on your Desktop).
2. **Windows:** Double-click **`1_Install_ACE_Skill.bat`**.
   **Mac / Linux:** Open Terminal inside the `ACE` folder and run `bash install_ace.sh`.
3. What this does automatically:
   - Installs the `ace-social-manager` skill into your AI agent folder so typing **`run automation`** works in any brand-new chat!
   - Creates a clean Python environment (`.venv`) and installs the small helper libraries (`requests`, `Pillow`, `python-dotenv`, `tzdata`).
4. Double-click **`0_Check_My_Setup.bat`** anytime to verify everything shows `[OK]`.

*(Optional for Real-Frame Covers: Install free **FFmpeg** — on Windows, open Command Prompt and run `winget install Gyan.FFmpeg`, then restart your terminal.)*

---

## Path A: Start Right Now With ZERO Page Connected (0 Minutes)

You do **NOT** need a Facebook Page or API key to get huge value from ACE!

1. Double-click **`2_Setup_My_Channel.bat`** and answer 5 simple questions (your channel name, niche, target country — press Enter to skip API keys for now!).
2. Open a new AI conversation and simply type:
   ```text
   run automation
   ```
3. ACE immediately helps you:
   - Pick a profitable niche & sub-niche
   - Discover & score viral video ideas (`0–100`)
   - Plan a full 7-day content calendar
   - Write hooks, captions, hashtags, and pinned first comments
   - Generate Real-Frame `9:16` Reel covers from any `.mp4` you drop in `videos/`!

---

## Path B: Connect Free Auto-Scheduling via Zernio (2 Minutes — Best for Beginners!)

### Why Zernio instead of direct Facebook API for posting?
If you create your own Meta Developer App from scratch, Facebook locks your app on **`Standard Access`** until you submit official registered business documents for **Meta Business Verification + App Review**. Posting Reels through an unverified app hides your videos behind a private **`⚙️` Gear Icon (`0` public views)**.

**Zernio (`https://zernio.com`)** has ALREADY passed Meta App Review! Its free tier costs **\$0/month**, needs **no credit card**, needs **no business documents**, and gives you **2 connected accounts + 20 Public `🌍` Reels/Shorts per month** with automatic custom thumbnails!

### Click-by-Click Steps:
1. Make sure your Facebook Page is created (and switched to **Professional Mode / Public Page**).
2. Go to **[https://zernio.com](https://zernio.com)** and create a free account (**\$0, no credit card**).
3. Inside Zernio, click **Connections / Accounts → Connect Facebook** (and optionally **YouTube** or **Instagram** — free tier supports 2 accounts!). Approve the permissions for your Page.
4. Copy your connected **Account ID** (or let `ACE` detect it automatically via `zernio_client.py --accounts`!).
5. Go to **Settings → API Keys** inside Zernio and click **Create API Key**. Copy the key.
6. Double-click **`2_Setup_My_Channel.bat`** (or open `.env.local` in Notepad) and paste your `ZERNIO_API_KEY` (and `ZERNIO_ACCOUNT_ID`).
7. Double-click **`0_Check_My_Setup.bat`** — you should see `[OK] Zernio connected!`.
8. Done! Drop `.mp4` videos in `videos/`, run captions + covers, and schedule **100% Public `🌍` Reels** at prime time with 1 click!

*(Posting more than 20 Reels/month? ACE automatically writes extra videos into `reports/META_BUSINESS_SUITE_QUEUE.txt` so you can schedule unlimited extras for \$0 in [Meta Business Suite](https://business.facebook.com)!)*

---

## Path C: Add Free Live Analytics & 1-Key Fan Comment Replies (Optional — 10 Minutes)

Even without business documents, a free **Meta Developer App (`Standard Access`)** lets ACE safely:
- Read your **live Page followers, Reel views, watch time, and Country % traffic**
- Monitor **`[HOT <1h!]` unanswered fan comments** on your own Page
- **Reply and Like** fan comments in 1 key press
- Update custom covers on already-published Reels!

*(Note: Keep `FB_APP_LIVE_VERIFIED=false` in `.env.local`! ACE's Safety Guard ensures Meta Graph API is used ONLY for analytics/comments/covers while Zernio handles Public `🌍` publishing.)*

### Click-by-Click Steps:
1. Go to **[https://developers.facebook.com](https://developers.facebook.com)** and sign in with the Facebook account that owns your Page.
2. Click **My Apps → Create App**.
   - Choose **Other** → **Business** (or **Manage everything on your Page**).
   - Give it any name like `My ACE Analytics`, skip Business Portfolio if you don't have one, and click **Create App**.
3. Open **[Graph API Explorer](https://developers.facebook.com/tools/explorer/)**:
   - Under **Meta App**, select your new app.
   - Under **User or Page**, select **Get Page Access Token** → choose your Facebook Page.
   - Add these read & own-page permissions:
     - `pages_show_list`
     - `pages_read_engagement`
     - `pages_read_user_content`
     - `read_insights`
     - `pages_manage_engagement` *(lets you reply to & like comments on YOUR own Page)*
   - Click **Generate Access Token** and approve the popup for your Page.
4. *(Recommended — Make Token Last 60+ Days Instead of 1 Hour!)*
   - Click the blue **`(i)`** icon next to the token → click **Open in Access Token Tool** → click **Extend Access Token** at the bottom. Copy the extended Page Token!
5. Find your **Facebook Page ID**:
   - In Graph API Explorer, type `me?fields=id,name` and click **Submit** — copy the numeric `id`.
6. Double-click **`2_Setup_My_Channel.bat`** (or edit `.env.local` in Notepad) and save `FB_PAGE_ID` and `FB_PAGE_ACCESS_TOKEN`.
7. Double-click **`0_Check_My_Setup.bat`** — once it says `[OK] Meta Graph API connected`, type **`run automation`** in any AI chat to launch **Mode 3: Full CEO Autopilot**!

---

## Quick Beginner Troubleshooting

- **`python` is not recognized:** Install Python 3.11+ from [https://www.python.org/downloads/](https://www.python.org/downloads/) and **CHECK the box "Add Python to PATH"** before clicking Install.
- **`ffmpeg` not found when making covers:** Run `winget install Gyan.FFmpeg` in Command Prompt (or download from [https://www.gyan.dev/ffmpeg/builds/](https://www.gyan.dev/ffmpeg/builds/)), close and reopen your terminal.
- **Reels showing `⚙️` Gear Icon (`0` views):** Never publish via unverified Meta Graph API — always schedule through **Path B (Zernio)** or copy-paste from `META_BUSINESS_SUITE_QUEUE.txt` into Meta Business Suite.
- **Expired Facebook Token (Error 190):** Repeat Step 3 & Step 4 in Path C to grab a fresh extended Page Token and update `.env.local`.
