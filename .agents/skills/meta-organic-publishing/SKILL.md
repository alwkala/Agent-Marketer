---
name: meta-organic-publishing
description: >-
  Create, schedule, and publish organic Facebook and Instagram content (single posts, multi-photo carousels, Stories, and Reels) using Official Meta Graph API v21.0 or the Chrome browser subagent in Meta Business Suite Planner/Composer.
---

# Meta Organic Publishing (Posts, Carousels, Stories & Reels)

Operational playbook for publishing and scheduling organic content on **Facebook Pages** and **Instagram Business Accounts** via **Official Meta Graph API (`v21.0`)** or **Meta Business Suite (`browser` subagent)**.

---

## 1. Method Routing (API vs. Chrome Browser)

| Goal | Best Method | Key Requirement / Constraint |
| :--- | :--- | :--- |
| **Facebook Photo / Multi-Photo / Scheduled Posts** | Official Meta Graph API (`v21.0`) | Requires `pages_manage_posts` + Page Access Token (`GET /<page_id>?fields=access_token`). Supports local `multipart/form-data` binary upload and `scheduled_publish_time`. |
| **Facebook Page Stories** | Official Meta Graph API (`v21.0`) | Uses `POST /<page_id>/photo_stories` (with unpublished `photo_id`) or `/video_stories`. |
| **Instagram Posts, Carousels, Stories & Reels (API)** | Official Instagram Graph API (`v21.0`) | Requires `instagram_basic` + `instagram_content_publish`. Media **must** be hosted at a publicly accessible `HTTPS` URL (`image_url` / `video_url`); no local binary upload or native API scheduling. |
| **Cross-Post & Schedule FB + IG Together (Local Files)** | Chrome `browser` Subagent (Meta Business Suite) | Open `https://business.facebook.com/latest/content_calendar?asset_id=<PAGE_ID>&business_id=<BIZ_ID>`. Supports scheduling FB + IG simultaneously for Posts, Carousels, Stories, and Reels. |

---

## 2. Official Meta Graph API Workflows (`v21.0`)

### A. Token & Permissions Setup
1. In **Meta for Developers** (`Use cases > Add use cases`):
   - Add **Manage everything on your Page** -> enable `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`.
   - Add **Manage messaging & content on Instagram** -> enable `instagram_basic`, `instagram_content_publish`.
   - All permissions show `Ready for testing` for app admins/developers/testers without App Review.
2. Generate the User Token in **Graph API Explorer** (`https://developers.facebook.com/tools/explorer/<APP_ID>/`) and exchange it for the **Page Access Token**:
   - `GET /v21.0/<PAGE_ID>?fields=access_token` (never print or commit tokens in tracked files).

### B. Facebook Page Posts & Scheduling
- **Single Photo (Immediate or Scheduled):**
  - `POST /v21.0/<PAGE_ID>/photos` (`multipart/form-data`):
    - `source`: image binary
    - `caption`: post copy
    - `published`: `"false"` (for scheduling) or `"true"` (immediate)
    - `scheduled_publish_time`: Unix timestamp (between 10 minutes and 30 days in the future)
- **Multi-Photo / Organic Carousel:**
  1. Upload each image to `POST /v21.0/<PAGE_ID>/photos` with `published="false"`, `no_story="true"` -> collect `id` (`media_fbid`).
  2. `POST /v21.0/<PAGE_ID>/feed` with `message`, `attached_media[i]={"media_fbid":"<id>"}`, and optional `published="false"` + `scheduled_publish_time`.
- **Verify Scheduled Posts:**
  - `GET /v21.0/<PAGE_ID>/scheduled_posts?fields=id,scheduled_publish_time,created_time`

### C. Facebook Page Stories
- **Photo Story:**
  1. Upload unpublished photo (`POST /v21.0/<PAGE_ID>/photos` with `published="false"`) -> get `photo_id`.
  2. `POST /v21.0/<PAGE_ID>/photo_stories` with `photo_id`.
- **Video Story (Reels/Vertical `9:16`):**
  1. `POST /v21.0/<PAGE_ID>/video_stories` with `upload_phase="start"` -> get `video_id` + `upload_url`.
  2. Upload binary to `upload_url`, then `upload_phase="finish"`.

### D. Instagram Graph API (Requires Public HTTPS `image_url` / `video_url`)
- **Single Image / Story:**
  1. `POST /v21.0/<IG_USER_ID>/media` (`image_url`, `caption`, or `media_type="STORIES"`).
  2. `POST /v21.0/<IG_USER_ID>/media_publish` (`creation_id`).
- **Carousel:** Create child items (`is_carousel_item=true`), create parent (`media_type="CAROUSEL"`, `children`), then `media_publish`.
- **Reels:** `media_type="REELS"`, `video_url`, poll container `status_code=FINISHED`, then `media_publish`.

### E. Local CLI & Batch Automation (`agent-marketer meta publish-post` / `batch-publish`)
- When `TokenVault` holds `pages_manage_posts` (and `instagram_content_publish` for IG), use:
  - Single item: `$env:PYTHONPATH="src"; py -3 -m agent_marketer.cli meta publish-post --account act_<id> --page-id <page_id> --kind fb_photo|fb_video|fb_story --media <path> --caption "<text>" [--schedule "<ISO-8601>"] --dry-run` (then `--yes`).
  - Batch calendar: `$env:PYTHONPATH="src"; py -3 -m agent_marketer.cli meta batch-publish --file <calendar.json> [--public-media-base-url <https://...>] --dry-run` (then `--yes`).
  - Relative `--media` paths resolve relative to `data/`, or pass an absolute file path. For IG items, configure `PUBLIC_MEDIA_BASE_URL` or pass `https://` URLs.
  - Pair high-intent organic posts/Reels with `Comment to message` triggers from `config/meta_inbox_automation_pack.yaml`.
  - **Cross-Posted FB+IG Edit Limitation:** Graph API returns `(#100) Failed to edit object` when editing `message` on cross-posted FB+IG photo posts; prefer publishing via `meta publish-post` or edit directly in the Facebook Page UI.

---

## 3. Chrome Browser Subagent Workflow (Meta Business Suite)

1. **Pre-Flight Checks:**
   - Ensure Chrome Remote Debugging is active (`chrome://inspect/#remote-debugging` / `DevToolsActivePort`).
   - **Business ID Match:** Always use the client's owning `business_id` for `asset_id` in Meta Business Suite URLs (using an unlinked agency `business_id` returns *"Sorry, this content isn't available right now"*).
   - Copy local media into a directory inside the configured workspace root (e.g., `data/reports/meta_ads/assets/<client>/`). If `chrome_devtools` `upload_file` rejects the path (`Access denied: path is not within any of the configured workspace roots`), fill the caption/schedule/channels in Composer and have the user pick the local file in Chrome.
2. **Composer / Planner Flow:**
   - Open `https://business.facebook.com/latest/content_calendar?asset_id=<PAGE_ID>&business_id=<BIZ_ID>`.
   - Click **Create post** (or **Create story** / **Create reel**), select both **Facebook** and **Instagram** checkboxes under **Post to**, upload media, paste caption, toggle **Set date and time** -> **Schedule**, and verify the post appears in the calendar.
