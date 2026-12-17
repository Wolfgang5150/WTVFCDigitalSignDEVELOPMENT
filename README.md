# WTVFC Website v0.24

A complete static, portable development release for Station 42. No build step, package manager, external CDN, proprietary runtime, or API credentials required.

## Deploy
Extract the ZIP and upload its **contents**, including directories and `.nojekyll`, directly into the existing repository root. Overwrite matching files. Commit as `WTVFC Website v0.24 - Winter holiday hero`. GitHub Pages: main branch, /(root). Do not configure the official domain yet. Any stale unused v0.1 files are harmless.

## Editing
`data/site.json` holds the homepage hero, six feature cards, mission line and release version. Edit text and commit. Images are relative filenames in `assets/images/`; card links are relative internal paths. To add a card, copy a JSON card object and change its fields. The static HTML is a fallback for disabled JavaScript or unavailable JSON; update the matching static text if you need both versions to be identical. Subpage content lives in each page's `index.html`. Shared styling is in `css/site.css`; shared behaviors and JSON loading are in `js/site.js`. The shared header/footer markup is duplicated in each static page to remain usable without JS.

Local preview: `python3 -m http.server 8000` in the extracted directory; open http://localhost:8000. A double-click on index.html also works for the static fallback, but some browsers block local JSON fetches.

## Development safeguards
Concept crest and photography are AI-generated/cropped from the approved visual mockup, not verified photos of Station 42. Replace with approved real crest and photography before public launch. No fabricated establishment dates, contact details, testimonials, statistics or upcoming event listings are included as facts. Existing bingo schedule is carried forward for review. Donation/payment processing, forms and live feeds are not enabled. Search indexing is discouraged by meta robots; this is not privacy protection and GitHub Pages is publicly reachable. No production domain changes are included.

## Portability
All internal paths are relative; copy the entire root folder to any static hosting service, whether at domain root or under a subdirectory. Keep file names and directory structure intact. At launch, review metadata, remove development labels and noindex tags, replace concept artwork, verify facts and configure HTTPS/domain/redirects.

## v0.3 – Bingo display integration
The bingo page embeds the rotating signage in a responsive 16:9 iframe. Its URL is configurable as `bingoDisplayUrl` in `data/site.json`; the HTML also contains a default URL for static fallback. The initial URL is https://wolfgang5150.github.io/WTVFCDigitalSign/ (inferred from repository name; live availability and iframe permissions have not been verified). The full-display link opens the same URL in a separate tab. No signage files or settings are changed.

## v0.4 — Navigation
Primary navigation is Home, About, Monday Night Bingo, Events, News, Hall Rental, Contact, More. More uses native details/summary and includes secondary pages. Six new local pages provide interim links to legacy resources; replace those links and migrate content before retiring the old site. The existing bingo display and artwork are unchanged.

## v0.5 — Bingo schedule
The bingo page retains the existing live display and adds the standard 26-game paytable. `bingo/schedule.html` is a standalone, scrollable phone view with optional browser fullscreen support. Edit `data/bingo.json` for shared schedule changes; static HTML fallback remains available if fetching fails (update the fallback for offline changes). Pattern diagrams are illustrative pending house-rule verification; individual game times are not specified on the source sheet. Live progressive amounts remain in the existing signage feed.

## v0.6
Compact bingo schedule and admission card in red banner; play order on left, live display and patterns on right. Mobile stacks sections. Version labels simplified; preview noindex retained. Pattern definitions and payouts unchanged.

## v0.10
Clarifies admission coverage and separately purchased cards in the bingo banner and standalone schedule. All existing game payouts, patterns and live display retained.

## v0.10
Compact bingo header: explicit scoped typography, reduced row spacing and smaller admission notes. Intermission remains in the paytable.

## v0.11
Reduced Bingo banner padding and title spacing. Independent diamond-plate divider above the navigation on every standard page; existing footer plate retained. Admission price emphasis preserved.

## v0.12
Shortened the homepage hero headline and supporting copy in both static HTML and centralized site.json. All other layouts retained.

## v0.13 — Monthly calls
News and Call Statistics use the same `data/calls.json` data and `js/calls.js` renderer. Snapshot from https://wtvfc42.org/ on December 17, 2026; source displays 418 total. Backend and live feed not confirmed. To refresh, update the year, asOf and twelve monthly counts in JSON, and update the static HTML fallback on both pages for offline use. The total is calculated automatically when JSON loads. No cross-origin scraping or credentials required.

## v0.14 — External fire service news

### Install and deploy
Upload the full ZIP contents, including hidden `.github/workflows/` (GitHub web drag/drop or Finder can omit dot directories; use Git locally or explicitly upload the two workflow files). Set Settings → Pages → Build and deployment → Source **GitHub Actions** (not Deploy from a branch). Actions must be enabled; the collection workflow needs contents: write. The deployment workflow explicitly runs after collection because commits using GITHUB_TOKEN may not trigger a branch Pages build. The default branch is main; adjust workflow refs if yours differs. Run Actions → Collect fire service news → Run workflow manually, then check logs and the Deploy WTVFC Pages run. Scheduled execution at minute 17 hourly is best effort, not an SLA; GitHub may delay or disable inactive public-repo schedules. No secret/API key needed. Branch protection may require a permitted bot workflow or manual approval. No changes are made to the original website.

### Source validation and moderation
Public article pages verified 2026-12-17: Rostraver official news (rtfd.us and rostravercentral.com), Auditor General (paauditor.gov), Mon Valley Independent (monvalleyindependent.com). Seven real dated articles are seeded. Source validation is **not** feed validation: web access could not retrieve raw RSS, and the build container has no external DNS. Google News query endpoints are configured for discovery only, pending the first successful GitHub Actions fetch. Native MVI, Auditor General and township feed URLs are candidates, disabled pending verification. Targeted Google searches cover all requested towns and named publisher domains; coverage is keyword-based, not measured radius. No scraping or paywall bypass. Google redirects require editorial resolution to original publisher URLs. All new candidates are held by default; verified native RSS feeds may opt into automatic publication of narrowly filtered non-incident regional/state news by setting `auto_publish:true` and `validation:"verified"` after reviewing feed-health and terms. Station articles, incident claims, and uncertain or time-sensitive news remain reviewed. Keyword classification and headline similarity are heuristics, not proof of involvement or perfect incident deduplication. No RSS content summaries or images are republished automatically. No automatic event date extraction; editors supply expiry dates. Only explicit incident dates are displayed.

### Administration
Edit `news-config/sources.json` for feed URLs, enable flags, source allowlist, geographic aliases, keyword lists, limits, retention and retry parameters. For a new publisher add its domain and review its permissions. `news-config/feed-health.json` reports last run results. `news-config/review-queue.json` contains public candidate metadata and stable IDs. To approve an item, edit `news-config/editorial.json` overrides keyed by candidate ID, e.g. `{"approved":true,"url":"https://original-publisher.example/article","category":"regional","published":"2026-12-17","summary":"Your original short summary","expires":"2026-12-31","pinned":false}` (example only, not live data). Verify actual link, publisher, date, topic and involvement first. Grant/event items must have an expiry supplied by the editor. Pin existing entries using their ID in data/news.json, set `pinned:true`; unpin with false. Remove by ID or exact URL in `removed`; remove manual entries from `manual` too if desired. Add manual entries following the seeded objects. Rerun workflow or `python tools/collect_news.py --offline` for editorial-only changes. Never store passwords, personal information or private notes in this public repository. Review queue and config are excluded from Pages deployment but remain visible in the public repository. Use a private repository or restricted sheet if confidential review is needed.

Google Sheets is a reasonable future UI: use a private sheet with authorized editors, export only approved public fields through a server-side authenticated job (service account or Apps Script with secrets held in GitHub Actions), and keep source configuration under version control. Not connected or implemented in this release. Current GitHub web editor requires repository write authorization and no credentials in the website.

### Portability
Python 3.10+ standard library only. Run `python tools/collect_news.py` hourly from cron or another scheduler, then publish the static site and updated data/news.json atomically; exclude `.github`, `tools`, `news-config`, and README from web root. Keep the previous JSON if a task fails. No browser RSS requests. Offline tests: `python -m unittest discover -s tools -p 'test_*.py'`. `--offline --as-of 2026-12-17` rebuilds seed data for reproducible testing, not a live fetch. Dates are publisher publication dates, date-only unless manually verified incident date supplied. Retention defaults: Station permanent, regional 30 days, state 60 days, pinned unless explicitly expired. News page progressively reveals more items, including Station archive. Existing monthly calls panel remains unchanged.

## v0.15 — Compact banners and news presentation
Shared subpage banners reduced; publication and incident dates shown MM-DD-YYYY, muted metadata, editorial paraphrases and original article links. Calls panel uses a three-column grid on both pages; public source link removed (original backend still unknown). Existing GitHub Actions and review workflow unchanged. Store approved preview text in news-config/editorial.json; never copy article bodies.

## v0.16
Moved the News monthly calls panel into the title banner; compact three-column design, full-width news stream, MM/DD/YYYY article dates and lighter gray metadata. Call Statistics page and automation unchanged.

## v0.17 — Article photographs
Headlines no longer carry external-link arrows; Read More remains unchanged. Optional right-side thumbnails use locally hosted, rights-cleared photos only. No current seed article has verified photo reuse permission; no third-party photos have been copied or hotlinked. To add an authorized photo, put a JPG, PNG or WebP in `assets/images/news/` and add an `image` object to its manual article or ID override in `news-config/editorial.json`: `{"approved":true,"path":"assets/images/news/approved-photo.webp","credit":"Photographer / owner","rights":"Permission or license reference","alt":"Accurate description of the photo"}`. Keep a record of permission; do not assume publicly viewable or RSS images are free to reuse. Run the collector to publish. The collector checks the local file and required approval/attribution fields; the browser omits missing/broken photos. The automated feed does not download images.

## v0.19
Removed More menu; retained former links in footer. Migrated About specifications and hall details. Calendar and inquiry embed use original public URLs. Google calendar interior styling is controlled by Google; public iCal endpoint could not be verified. Original apparatus photos are referenced remotely pending download; migrate locally before old server retirement. Hall gallery uses data/hall-photos.json (array of {"src":"../assets/images/photo.webp","caption":"Social hall"}); original gallery image URLs unavailable, so fallback link is shown. Facebook and X links supported by public evidence; X activity and Instagram destination not confirmed. Instagram omitted rather than linking to wrong department. Verify original leadership and capacity before launch.

### v0.21
Hall cards now span the page, with details left and independent photo tour right (stacked on mobile). The six Social Hall photos are embedded in the HTML as a fallback; JavaScript enhances navigation and reads hall-photos.json. Cache-busted hall CSS/JS. Small Hall gallery awaits photographs.


## v0.22 — Right-to-Know request form
The revised, fillable PDF is included at `assets/documents/WTVFC-Right-to-Know-Request-Form.pdf`. The Right to Know page has local Download Form and View Form links. No legacy server or external form service is needed. The PDF contains the original form contact information and statutory references; verify these before official publication. No personal data is submitted to or stored by the site.

## v0.23 — Masthead cleanup
Removed the decorative horizontal highlight above the gold title on all screen sizes; retained masthead edges, gold lettering, social icons and diamond-plate navigation divider. Updated shared stylesheet cache key.

## v0.24 — Winter holiday hero
Replaced homepage hero with the approved AI-generated winter holiday artwork, based on the supplied firehouse reference. Optimized local WebP (1672 × 941), with matching static HTML and data/site.json. Retained the prior hero-station.webp for seasonal switching; update both the JSON image and static HTML image attributes when changing the hero. No other layout or content changes.
