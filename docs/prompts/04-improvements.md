# TeestaGuard — Prompt 4: Improvements for the national round

Run this in Claude Code from the ROOT of your local `Hack4SocialCause` clone. Save this file as `docs/prompts/04-improvements.md` first and commit it, because it belongs with the other three prompts as part of the AI-use record.

---

## 0. How you must work (read first, follow for every task)

**Context.** TeestaGuard is our entry for Hack for Social Cause 2027 (Government of India, MoYAS; IIT Bombay knowledge partner). The jury scores relevance, technical strength, functionality, creativity, social impact, presentation and teamwork. The app already works: FastAPI backend (`backend/app/`), React + Vite frontend (`frontend/src/`), 27 passing pytest tests, docs in the repo root. This prompt adds six focused improvements. **Do not rewrite or restructure what already works.**

**Working rules:**

1. **One task at a time, in the order below.** Finish a task completely, verify it, commit, push, and print the task report (section 0.4) before starting the next one.
2. **Small commits.** Each commit is ONE logical change: a service, its tests, its endpoint, a UI component, a doc. A task usually has 2–5 commits. Never bundle two tasks in one commit.
3. **Before every commit:**
   - backend touched → `cd backend && pytest -q` must pass
   - frontend touched → `cd frontend && npm run lint && npm run build` must pass
   - `git status` shows no `.env`, `*.db`, `node_modules`, `dist`, uploads or secrets staged
4. **After every commit:** `git push origin main`. If push fails (auth, rejected, conflict): STOP, do not force-push, do not rewrite history, tell me the exact error.
5. **Commit message format:** `<area>: <what changed>`, lower case, ≤ 72 chars, e.g. `backend: add 2023 replay service`, `frontend: replay timeline controls`, `docs: CAP export in README`. Areas: `backend`, `frontend`, `data`, `docs`, `scripts`, `chore`.
6. **Reuse what exists.** Check `services/risk_engine.py`, `services/geo.py`, `services/alerts.py`, `lib/risk.ts`, `hooks/usePolling.ts`, `api/client.ts`, `i18n/strings.ts` before writing anything new. **No new dependencies** unless a task explicitly allows one.
7. **Honesty rule.** Anything modelled, simulated, approximate or unverified must be labelled as such, in the UI and in docs. Never invent a statistic, a quote, an official endorsement or a source.
8. **If you are blocked** (no network, missing credentials, a decision only I can make): finish what you can, commit it, push, and tell me exactly what I must do, as a numbered list.

### 0.4 Task report (print after each task, keep it short)

```
TASK N — <name>: DONE | PARTIAL | BLOCKED
Commits pushed: <hash> <message> (one line each)
Tests: backend <n passed> · frontend lint/build <ok/failed>
What I (Arka) must do now: <numbered list, or "nothing">
```

**How I will run this:** I'll say "Do Task 1", then "next" after each report. If I say "run all", do every task in order without waiting. You must still commit, push and print the report after each one, and stop at the first BLOCKED.

---

## TASK 0 — Health check (no code changes)

1. `git checkout main && git pull --ff-only`.
2. `git remote -v` shows `github.com/arkabera2004/Hack4SocialCause`.
3. Backend: create/activate venv, `pip install -r requirements.txt`, `WEATHER_MODE=offline pytest -q` → expect 27 passed.
4. Frontend: `npm ci`, `npm run lint`, `npm run build`.
5. Test push access with a harmless commit: add this prompt file at `docs/prompts/04-improvements.md`, commit `docs: add improvement prompt`, push.
6. Report. If anything fails, fix only what is needed to make it pass (separate commit: `chore: fix <thing>`).

---

## TASK 1 — Make the live demo deployable

**Goal:** a judge clicks one link and sees the working app. The backend deploys to Vercel from the repo root (existing `vercel.json` + `backend/api/index.py`). The frontend deploys as a second Vercel project with root directory `frontend/` (existing `frontend/vercel.json`).

**Problem to fix:** Vercel's filesystem is read-only except `/tmp`, so the default `sqlite:///./teestaguard.db` and `./uploads` fail there.

1. In `backend/app/config.py`: when the env var `VERCEL` is set and `DATABASE_URL` is not, default `database_url` to `sqlite:////tmp/teestaguard.db` and `upload_dir` to `/tmp/uploads`. Keep local defaults unchanged. Add one line: `# shortcut: /tmp is per-instance and wiped on cold start, so demo data resets; set DATABASE_URL to Postgres (already supported) for persistence.` Add a test for both cases (monkeypatch env, re-instantiate `Settings`). Commit `backend: use /tmp storage on Vercel`.
2. Make sure `sample-data/` is found from the serverless function (paths are relative to `backend/`). Fix the path resolution only if it breaks when imported via `backend/api/index.py`; add a test that imports `api.index` and calls `/api/health` with `TestClient`. Commit `backend: verify serverless entrypoint`.
3. Make sure startup seeding runs on a cold start (the lifespan handler). If Vercel's Python runtime skips lifespan, seed lazily on the first request in `get_db` (guarded, runs once). Test it. Commit if changed.
4. Create `DEPLOY.md` with exact click-by-click steps for me:
   - **Backend project:** import the repo on vercel.com, root directory = repo root, env vars `WEATHER_MODE=live`, `ADMIN_TOKEN=<choose one>`, `CORS_ORIGINS=<frontend URL>`, optional `DATABASE_URL` (free Postgres from Neon or Supabase for persistent data).
   - **Frontend project:** same repo, root directory `frontend`, env vars `VITE_API_URL=<backend URL>`, `VITE_ADMIN_TOKEN=<same token>`.
   - The order: backend first → copy URL → frontend → copy URL → update backend `CORS_ORIGINS` → redeploy backend.
   - A 5-line smoke test I can do in the browser (health, dashboard loads, surge, alert, citizen check-in, reset).
   - Honest note: the admin token is visible in the browser bundle, which is acceptable for a demo where all SMS sending is simulated; real deployment needs proper login.
   Commit `docs: deployment guide`.
5. If the `vercel` CLI is installed AND logged in (`vercel whoami` succeeds), deploy both projects yourself and give me the URLs. Otherwise mark the task PARTIAL and list the DEPLOY.md steps for me.

---

## TASK 2 — "Replay October 2023" backtest (headline feature)

**Goal:** replay the night of the South Lhonak GLOF through our real risk engine, hour by hour, and show when each village would have reached High/Severe compared with when the flood wave arrived. Our slide then has a number to report instead of only a description. It must be labelled everywhere as a **reconstruction**.

### 2a. Data (one-off script, output committed)
1. Write `scripts/fetch_replay_2023.py` (stdlib + `httpx`, already a dependency). One batched request to the Open-Meteo historical archive for all villages:
   `https://archive-api.open-meteo.com/v1/archive?latitude=<list>&longitude=<list>&start_date=2023-10-01&end_date=2023-10-04&hourly=precipitation&timezone=Asia%2FKolkata`
2. Save `sample-data/replay_2023_10.json`:
   ```json
   {
     "note": "Hourly precipitation from Open-Meteo historical archive (ERA5 reanalysis, ~25 km grid, coarse for mountain valleys). Reconstruction for demonstration, not official data.",
     "source": "https://open-meteo.com/en/docs/historical-weather-api",
     "licence": "CC BY 4.0",
     "timezone": "Asia/Kolkata",
     "start": "2023-10-01T00:00",
     "hourly_mm": { "<village_id>": [96 floats] }
   }
   ```
3. If the network is blocked: STOP this task, commit nothing for it, report BLOCKED, and tell me to run `python scripts/fetch_replay_2023.py` myself and then say "continue Task 2". **Never generate fake "historical" rainfall.**
   Commit `scripts: fetch 2023 historical rainfall` and `data: add October 2023 replay rainfall`.

### 2b. Scenario file `sample-data/replay_2023_scenario.json`
```json
{
  "note": "Event times are approximate, based on public news reports; verify against official SSDMA/CWC reports before quoting.",
  "lake_breach_time": "2023-10-04T00:30",
  "wave_speed_kmh": 25,
  "peak_level_above_danger_m": 3.0,
  "sources": ["https://en.wikipedia.org/wiki/2023_Sikkim_flash_floods"]
}
```
`lake_breach_time` and `wave_speed_kmh` are **assumptions**. Keep them in this file so they can be corrected without code changes. Commit `data: add 2023 replay scenario`.

### 2c. Backend `services/replay.py` (pure functions, like the risk engine)
- `build_frames(villages, risk_points, hourly, scenario) -> list[Frame]`, one frame per hour from `2023-10-03T00:00` to `2023-10-04T12:00` (37 frames).
- For each hour: rain_24h / rain_72h from the trailing window of the replay rainfall (needs the earlier days, which is why data starts 1 Oct).
- Gauges: normal level until the wave arrives; wave arrival at a gauge = `lake_breach_time + gauge.river_km / wave_speed_kmh`. From arrival on, the level = `danger + peak_level_above_danger_m`.
- Score every village with the **existing** `compute_risk`. Do not copy or fork the risk formula.
- Per village summary: `first_high_at`, `first_severe_at`, `wave_arrival_at` (villages on the river only), and `lead_time_minutes = wave_arrival_at − first_high_at` (null when not applicable or when negative; say so).
- Tests (`tests/test_replay.py`): 37 frames; wave arrival times increase downstream; upstream/off-river villages are unaffected by the surge; Chungthang reaches Severe no later than its wave arrival; lead time is computed correctly for a small hand-made case. Commit `backend: 2023 replay service` + `backend: replay tests`.

### 2d. Endpoint
`GET /api/replay/2023` → `{ note, assumptions: {...scenario}, frames: [{time, villages: [{village_id, score, level}]}], summary: [{village_id, name, first_high_at, first_severe_at, wave_arrival_at, lead_time_minutes}] }`. Compute once and cache in memory. Add to the API tests. Commit `backend: replay endpoint`.

### 2e. Frontend
- Dashboard header: a **"Replay Oct 2023"** toggle. In replay mode:
  - the map colours come from the current frame instead of live risk; polling of live risk pauses
  - a bottom timeline bar: play/pause, slider over the 37 hours, current time shown as "4 Oct 2023, 01:00", speed 1 frame per 0.8 s (respect `prefers-reduced-motion`: no autoplay)
  - a persistent amber banner: **"Reconstruction of 3–4 Oct 2023 using historical rainfall and an assumed flood-wave speed. Not official data."**
  - a side-panel table: village · first High · wave arrival · lead time, sorted downstream
  - an "Exit replay" button returns to live mode
- Reuse `RiskMap`, `LevelBadge` and `lib/risk.ts`; add only what is needed (e.g. a `ReplayBar` component and one hook).
- Commits: `frontend: replay API types and client`, `frontend: replay timeline bar`, `frontend: replay mode on dashboard`.

### 2f. Report the result
In the task report, print the summary table and one sentence I can put on a slide, e.g. *"In our reconstruction, TeestaGuard flags Singtam as High about X hours before the flood wave arrives."* Use the real numbers from the endpoint; if lead times are null or negative, say that plainly instead.

---

## TASK 3 — CAP alert export (fits the government system)

**Goal:** every alert can be exported in **Common Alerting Protocol (CAP) 1.2**, the international standard for public warnings that India's national integrated alert system (NDMA's SACHET) is built on. Our pitch then reads "TeestaGuard feeds the national alert system" rather than "TeestaGuard replaces it".

1. `services/cap.py`: `alert_to_cap(alert, villages) -> str` using only `xml.etree.ElementTree`.
   - Root `<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">` with `identifier` (`teestaguard-<id>`), `sender` (`teestaguard@example.invalid`, with a code comment saying it must be replaced by the issuing authority's ID), `sent` (ISO 8601 with +05:30 offset), `status` = `Exercise` (prototype, never `Actual`), `msgType` = `Alert`, `scope` = `Public`.
   - Three `<info>` blocks, `language` `en-IN`, `hi-IN`, `ne-IN`, each with `category` `Met` (flood/landslide) or `Geo`, `event`, `urgency` `Immediate`, `severity` mapped (Severe→Extreme, High→Severe, Moderate→Moderate, Low→Minor), `certainty` `Likely`, `headline`, `description` (that language's message), `instruction`, `contact` `112`.
   - One `<area>` per village: `areaDesc` = village + district, `circle` = `"lat,lng 3"` (3 km radius).
2. `GET /api/alerts/{id}/cap.xml` → `application/cap+xml`, 404 if missing.
3. Tests: XML parses; namespace correct; 3 info blocks with the right languages; one area per village; status is `Exercise`; Hindi/Nepali text survives UTF-8 round-trip.
4. Frontend: a "CAP" download link on each row of the alert log.
5. Commits: `backend: CAP 1.2 export service`, `backend: CAP endpoint and tests`, `frontend: CAP download link`.

---

## TASK 4 — Citizen app works offline and installs like an app (PWA)

**Goal:** network coverage in North Sikkim is poor, so the citizen app must open and show the last known risk, the alert and the shelters with no signal. **No new dependencies:** write the service worker by hand.

1. `frontend/public/manifest.webmanifest`: name "TeestaGuard", short_name "TeestaGuard", `start_url` `/citizen`, `display` `standalone`, theme `#0F2A2E`, background `#F5F6F1`, icons 192 and 512 PNG (generate simple teal water-drop PNGs from the existing `favicon.svg`; commit the PNGs).
2. `frontend/public/sw.js`:
   - cache the app shell on install (index.html, built assets as fetched)
   - API `GET` requests: network-first, fall back to cache (only `/api/risk/at`, `/api/alerts/active`, `/api/shelters/nearest`, `/api/villages`)
   - never cache `POST`, admin routes or `/uploads`
   - versioned cache name; delete old caches on activate
3. Register the worker in `main.tsx` only in production builds, so it can't break `npm run dev`.
4. Citizen page:
   - show "Offline — showing information saved at <time>" when served from cache (use `navigator.onLine` + a response header or a timestamp you store)
   - "I'm safe" / "Need help" while offline: save to a small queue in `localStorage` (inside try/catch), show "Saved — will send when you're back online", and send automatically on the `online` event. Each queued item is sent exactly once.
   - Strings in en/hi/ne in `i18n/strings.ts`.
5. Test what can be tested (the queue logic as a small pure function with a quick test, or a node assert script if there's no frontend test runner; don't add a test framework just for this).
6. Commits: `frontend: web app manifest and icons`, `frontend: offline service worker`, `frontend: offline banner and queued check-ins`.

---

## TASK 5 — Validation kit and translation review (docs only, for humans)

**Goal:** materials I take to Mangan DDMA, residents and teammates, so the social impact and teamwork claims rest on real feedback.

1. `docs/validation/ddma-feedback-request.md`: a one-page, polite letter to the District Disaster Management Authority, Mangan, from "[Team Name], students of Sikkim Manipal Institute of Technology". It explains the prototype in 4 lines, requests a 20-minute demo and written feedback, and lists 5 specific questions (usefulness, alert language, data they'd share, what's missing, pilot interest). It must make no claims of any endorsement.
2. `docs/validation/resident-survey.md`: a 10-question survey (current warning sources, phone type, preferred language, whether they'd use "I'm safe", shelter knowledge…) in **English and Nepali side by side**, plus a short consent line. Mark at the top: "Nepali text: native-speaker review pending".
3. `docs/validation/results-template.md`: tables for recording responses and a summary section, with no data filled in.
4. `docs/TRANSLATION_REVIEW.md`: a checklist of every Hindi/Nepali string with file path and key (`backend/app/i18n/reasons.json`, `backend/app/i18n/alerts.json`, `frontend/src/i18n/strings.ts`, CAP headlines) and columns: English · current text · reviewer's correction · reviewed by. Generate the rows from the actual files.
5. Commits: `docs: DDMA feedback request`, `docs: resident survey`, `docs: validation results template`, `docs: translation review checklist`.

---

## TASK 6 — Check village and shelter coordinates (optional, only if network works)

1. `scripts/check_coordinates.py`: for each village, query OpenStreetMap Nominatim (`https://nominatim.openstreetmap.org/search?q=<name>, Sikkim, India&format=json&limit=1`), **1 request per second**, header `User-Agent: TeestaGuard-hackathon (github.com/arkabera2004/Hack4SocialCause)`.
2. Print a table: village · our lat/lng · OSM lat/lng · distance km. **Do not change any data automatically.**
3. For each village > 3 km off, propose the corrected coordinates in the report. I will confirm before you update `villages.json`. After I confirm, update the file, run all tests (the replay and surge tests may need their expectations re-checked, so fix real breakages honestly), commit `data: correct village coordinates from OpenStreetMap`.
4. If Nominatim is unreachable, mark the task PARTIAL and skip it.
Commit the script: `scripts: coordinate check against OpenStreetMap`.

---

## TASK 7 — Screenshots, README and demo script

1. **Screenshots** (`docs/screenshots/`) with Playwright. You may run `npx playwright` for this step, but do NOT add it to `package.json`. The capture script lives in `scripts/` and runs both servers locally in offline weather mode:
   - `dashboard.png` 1440×900: after a surge at Chungthang, a Severe village selected
   - `replay.png` 1440×900: replay mode at about 4 Oct 01:00, banner visible
   - `alert-nepali.png`: composer open on the नेपाली tab
   - `citizen-mobile.png` 390×844: Nepali, alert banner, safe/help buttons
   - `citizen-offline.png` 390×844: offline banner shown
   Reset the demo afterwards. Compress the PNGs so each is under ~400 KB. If Playwright can't run, write `docs/screenshots/README.md` listing exactly which shots I should take manually, and mark PARTIAL.
2. **README** (edit, don't rewrite the parts that are fine):
   - at the very top under the title: **Live demo** (dashboard link, citizen app link, API docs link) using the URLs I give you. If I haven't given them yet, put `[LIVE_DASHBOARD_URL]`-style placeholders and list them in the report.
   - `dashboard.png` right under the links
   - new section **"Replay: the night of 3–4 October 2023"** with `replay.png`, the summary table from the real endpoint output, the assumptions, and the reconstruction disclaimer
   - new section **"Works with the national alert system (CAP 1.2)"**, 3–4 lines + example request
   - new section **"Works offline"**, 3 lines + `citizen-offline.png`
   - update the API table, the tests count (run and use the real number), Limitations (add: replay is a reconstruction; ERA5 rainfall is coarse; wave speed and breach time are assumptions) and Roadmap (field validation status: "requested", not "done", until it is)
   - a **Validation** section linking `docs/validation/` and stating honestly what has and hasn't happened yet
3. **`docs/DEMO_SCRIPT.md`**: update to a 4-minute script that includes replay mode (the strongest moment: play the timeline, point at the lead-time table), CAP download and offline mode.
4. Update `ARCHITECTURE.md` (add replay service, CAP export, service worker to the Mermaid diagrams) and `DATA.md` (add the two replay files with source, licence, accuracy).
5. Commits: `docs: screenshots`, `docs: README live demo and screenshots`, `docs: replay, CAP and offline sections`, `docs: updated demo script`, `docs: architecture and data updates`.

---

## TASK 8 — Final verification and release

1. Fresh clone into a temp folder; follow README Quick start exactly; fix README or code until it works.
2. `pytest -q` (all pass), `npm run lint`, `npm run build`.
3. With both servers running, smoke-test with `curl`: health, risk, replay, surge (with token), create alert, fetch its `cap.xml`, check-in, reset.
4. Check every link in README/ARCHITECTURE/DATA/DEPLOY/docs resolves (repo files exist; external URLs return 200, or report the ones you couldn't check).
5. grep the repo for every claim in README and confirm the feature exists in code; remove any claim that doesn't.
6. Confirm no secrets in the tree or recent history (`git log -p -5 | grep -iE "token|secret|password"` and review the hits).
7. Tag: `git tag -a v0.2.0 -m "National round: replay, CAP export, offline, live demo"` and `git push origin v0.2.0`.
8. **Final report:**
   - all commits made in this prompt (one line each)
   - test count; lint/build result
   - live URLs (or what's still pending on my side)
   - the replay headline sentence and summary table, for my slides
   - every remaining placeholder (`[Team Name]`, `[LIVE_..._URL]`, AI %, translation review), with file and line
   - my to-do list: deploy steps if not done, send DDMA letter, run survey, Nepali review, record the demo video, update the deck
