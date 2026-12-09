# TeestaGuard — last-mile flood and glacial-lake-outburst warning for Sikkim's Teesta valley

Hack for Social Cause 2027 · Theme: Disaster Mitigation & Resilience · State: Sikkim

**Live demo:** [Dashboard](https://teestaguard-app.vercel.app) · [Citizen app](https://teestaguard-app.vercel.app/citizen) · [API docs](https://teestaguard-api.vercel.app/docs)

![Dashboard screenshot](docs/screenshots/dashboard.png)

## The problem

On the night of 3–4 October 2023, South Lhonak glacial lake in North Sikkim burst. The flood destroyed the 1,200 MW Teesta III dam at Chungthang and ran down the Teesta into West Bengal. The Government of Sikkim reported 46 deaths, 77+ missing and 88,400 people affected ([source](https://iee.psu.edu/news/blog/glacier-lake-outburst-floods-loss-life-and-infrastructure)). The lake's early-warning system was still being installed at the time ([source](https://gulfnews.com/world/asia/india/early-warning-system-for-indias-flooded-glacial-lake-was-delayed-by-a-year-1.1697025573287)). Sikkim now monitors its 16 high-risk glacial lakes with sensors ([source](https://eastmojo.com/sikkim/2026/08/31/sikkim-monitoring-16-high-risk-glacial-lakes-offers-glof-expertise-to-nepal/)), but the last mile is still missing: raw sensor data is not turned into a risk level per village, alerts must reach people in Nepali/Hindi within minutes, and responders cannot see who is safe.

## What TeestaGuard does

**Authority dashboard**
- Village risk map, colour-coded and labelled Low → Severe
- Plain-language reasons behind every score
- One-click alerts, previewed in English, Hindi and Nepali
- Live feed of citizen check-ins and incident reports
- "Simulate surge" demo control that shows risk propagating downstream in real time

**Citizen app**
- My risk, in my language (English/Hindi/Nepali)
- "I'm safe" / "I need help" check-in
- Nearest three shelters with directions
- Report flooding, landslide or a blocked road, with a photo

## How the risk score works

Each village's score (0–100) is a weighted sum of four components, each also 0–100:

| Component | Weight | Fed by |
|---|---|---|
| Rain | 30% | 24h and 72h rainfall forecast |
| River | 30% | Nearest downstream gauge level vs. danger level, with surge propagation from any gauge over its danger level |
| Glacial lake (GLOF) | 20% | Distance downstream of South Lhonak lake |
| Landslide | 20% | Slope class + nearby landslide zones, scaled by rainfall |

**Imminent-flood override:** if the river component reaches 60+, the score is raised to at least 85% of the river component — a flood surge can't be diluted away by otherwise-calm rain or slope numbers.

**Levels:** Low (score < 30) · Moderate (30–54) · High (55–74) · Severe (75+).

This is a transparent, deterministic formula — no AI model decides risk. See [`backend/app/services/risk_engine.py`](backend/app/services/risk_engine.py).

## Quick start

Prerequisites: Python 3.11+, Node 18+.

**Backend**

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

**Frontend** (in a second terminal)

```bash
cd frontend
npm install
cp .env.example .env            # Windows: copy .env.example .env
npm run dev
```

- Dashboard: http://localhost:5173
- Citizen app: http://localhost:5173/citizen
- API docs: http://localhost:8000/docs
- Default admin token for the demo is `change-me-demo` (see `backend/.env.example`) — never use this in a real deployment.

## Demo in 2 minutes

1. Open the dashboard, click Chungthang on the map.
2. Open **Demo controls** → **Simulate surge** — watch risk travel downstream village by village.
3. Click **New alert**, preview the message in English, Hindi and Nepali, then **Send alert**.
4. Open `/citizen`, choose a downstream village — the alert banner shows in that resident's language.
5. Tap **I'm safe** — it appears in the dashboard's Activity feed within 5 seconds.
6. Report an incident with a photo from the citizen app — it appears with a thumbnail on the dashboard.
7. Open **Demo controls** → **Reset demo**.

## Replay: the night of 3–4 October 2023

![Replay mode screenshot](docs/screenshots/replay.png)

A "Replay Oct 2023" mode on the dashboard runs the real risk engine against historical
hourly rainfall for 3–4 October 2023 (Open-Meteo's ERA5 archive) and a scripted
flood-wave model, hour by hour, with a scrubbable timeline. It is a **reconstruction**,
not a record of what the system actually showed that night — TeestaGuard didn't exist
yet — and it is labelled as such everywhere in the UI.

Assumptions, kept in [`sample-data/replay_2023_scenario.json`](sample-data/replay_2023_scenario.json)
so they can be corrected without a code change: lake breach at 00:30 IST, flood wave
speed 25 km/h, peak gauge level 3.0 m above danger.

Villages downstream of the Dikchu gauge show a genuine lead time — the existing
surge-propagation logic in the risk engine flags them from an *upstream* gauge
crossing danger, before their own local wave arrives:

| Village | First High | Wave arrival | Lead time |
|---|---|---|---|
| Dikchu | 4 Oct, 04:00 | 4 Oct, 04:54 | 54 min |
| Singtam | 4 Oct, 04:00 | 4 Oct, 05:54 | 1h 54m |
| Rangpo | 4 Oct, 05:00 | 4 Oct, 06:30 | 1h 30m |
| Melli | 4 Oct, 05:00 | 4 Oct, 07:06 | 2h 6m |
| Teesta Bazar (WB) | 4 Oct, 05:00 | 4 Oct, 07:30 | 2h 30m |

Villages at or just downstream of the Chungthang gauge itself show no lead time
(`null`) — their own gauge crosses danger in the same hourly frame as their wave
arrival, so there is no genuine early-warning gap to report for those, and we don't
round that away. See [`backend/app/services/replay.py`](backend/app/services/replay.py).

## Works with the national alert system (CAP 1.2)

Every alert can be exported as [Common Alerting Protocol](https://en.wikipedia.org/wiki/Common_Alerting_Protocol)
1.2 XML — the standard India's national alert system (NDMA's SACHET) is built on.
TeestaGuard doesn't replace that system; it can feed into it. Each export has one
`<info>` block per language (en-IN/hi-IN/ne-IN) and one `<area>` per affected village,
and `status` is always `Exercise`, never `Actual`, since this is a prototype:

```
GET /api/alerts/{id}/cap.xml
```

See [`backend/app/services/cap.py`](backend/app/services/cap.py). The `sender` field is
a placeholder that a real deployment must replace with the issuing authority's own CAP
sender ID.

## Works offline

![Citizen app offline screenshot](docs/screenshots/citizen-offline.png)

Network coverage in North Sikkim is poor. The citizen app is a small installable PWA
with a hand-written service worker: it caches the app shell and the last-known risk,
active alert and nearest shelters, and shows "Offline — showing information saved at
&lt;time&gt;" when serving from that cache. "I'm safe" / "I need help" taps made while
offline are queued in `localStorage` and sent automatically, exactly once, the moment
the device comes back online.

## Architecture

```mermaid
flowchart LR
    OM[Open-Meteo] --> WS[Weather service]
    FB[Sample rainfall] --> WS
    WS --> RE[Risk engine]
    RE --> API[FastAPI]
    API --> DB[(SQLite locally / Postgres in production)]
    API --> DASH[React dashboard]
    API --> CAPP[React citizen app]
```

Full diagrams and design decisions: [`ARCHITECTURE.md`](ARCHITECTURE.md).

## API overview

All endpoints are prefixed `/api`; admin routes require header `X-Admin-Token`.

| Method & path | Purpose |
|---|---|
| `GET /api/health` | Service + weather-source status |
| `GET /api/villages` | List all villages |
| `GET /api/riskpoints` | Glacial lake, gauges, landslide zones |
| `GET /api/shelters`, `/api/shelters/nearest` | Shelters, nearest-N by location |
| `GET /api/risk`, `/api/risk/{village_id}`, `/api/risk/at` | Risk list, detail, nearest-village-to-a-point |
| `GET /api/alerts/preview` | Rendered alert preview (not persisted) |
| `POST /api/alerts` (admin) | Send an alert |
| `GET /api/alerts`, `/api/alerts/active` | Alert history, active alerts for a village |
| `POST /api/checkins`, `GET /api/checkins` | Citizen check-ins |
| `POST /api/incidents`, `GET /api/incidents` | Citizen incident reports (photo upload) |
| `POST /api/admin/simulate-surge`, `POST /api/admin/reset` (admin) | Demo controls |
| `GET /api/stats` | Dashboard KPI aggregates |
| `GET /api/replay/2023` | October 2023 replay: frames, assumptions, per-village summary |
| `GET /api/alerts/{id}/cap.xml` | CAP 1.2 XML export of a sent alert |

Full request/response shapes: http://localhost:8000/docs once the backend is running.

## Tests

```bash
cd backend && pytest -q
```

44 tests, all passing, run against a temporary SQLite database with `WEATHER_MODE=offline` (no network required). They cover geo math, every risk-engine threshold and the Chungthang surge worked example, alert rendering and outbox behaviour, every API endpoint, upload validation (valid PNG accepted, fake/oversize files rejected), the Vercel `/tmp` storage switch, the October 2023 replay service, and the CAP 1.2 export.

## Data and sources

Full table: [`DATA.md`](DATA.md). In short: village, gauge, shelter and rainfall-fallback data is approximate sample data prepared by the team for this prototype; live rainfall comes from Open-Meteo when available.

## Limitations (honest)

- Sample village data is approximate; gauge readings are simulated, not live sensor feeds.
- SMS sending is simulated (an in-database outbox) — no real SMS gateway is wired up.
- The admin token is a demo stand-in for real authentication, and is visible in the deployed frontend's JS bundle — acceptable for this demo, not for a real deployment.
- Uploaded incident photos are written to local disk (`UPLOAD_DIR`); on the serverless deployment this storage is ephemeral even though the database is now persistent — a real deployment should move uploads to object storage (e.g. Vercel Blob).
- The October 2023 replay is a **reconstruction**: ERA5 rainfall from Open-Meteo's historical archive is coarse (~25 km grid) for mountain valleys, and the flood-wave breach time and speed are assumptions kept in `sample-data/replay_2023_scenario.json`, not measured values.
- The CAP 1.2 export's `headline`/`event` text is English-only in all three language `<info>` blocks today — only the alert body is actually translated (see `docs/TRANSLATION_REVIEW.md`).
- Hindi and Nepali text awaits native-speaker review (see `frontend/src/i18n/strings.ts` and `docs/TRANSLATION_REVIEW.md`).
- This is a hackathon prototype, not a replacement for official warnings from SSDMA, IMD or CWC.

## Validation

We are seeking real feedback before claiming this is validated — see
[`docs/validation/`](docs/validation/):
- A feedback request has been drafted for the District Disaster Management Authority,
  Mangan ([`ddma-feedback-request.md`](docs/validation/ddma-feedback-request.md)) —
  **not yet sent**.
- A 10-question resident survey, English and Nepali side by side, is ready to run
  ([`resident-survey.md`](docs/validation/resident-survey.md)) — **not yet run**.
- [`results-template.md`](docs/validation/results-template.md) is the empty template
  for whatever comes back from both.

Until those happen, treat this as an unvalidated student prototype, not a
field-tested tool.

## Roadmap

- **Nov 2026** — validation with district disaster officials and real gauge data: **requested, not yet done** (see Validation above).
- **Dec 2026–Jan 2027** — real SMS gateway, Nepali voice alerts, Mangan district pilot plan.
- **Later** — extend to other Himalayan states.

## Team

| Name | Institution | Role |
|---|---|---|
| [Team Name] | — | — |
| Arka Bera | Sikkim Manipal Institute of Technology | Team Lead — backend, risk engine, architecture |
| [Member 2] | — | — |
| [Member 3] | — | — |

## AI tool use

This project was built with substantial AI assistance from Claude Code, under team direction and review — see [`AI_DISCLOSURE.md`](AI_DISCLOSURE.md) for the full breakdown.

## Licence

MIT — see [`LICENSE`](LICENSE).
