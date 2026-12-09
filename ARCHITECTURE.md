# Architecture

## Component diagram

```mermaid
flowchart LR
    OM[Open-Meteo forecast API] -->|live rainfall| WS[Weather service]
    FB[sample-data/rainfall_fallback.json] -->|offline fallback| WS
    GAUGE[Simulated river gauges\nRiskPoint rows] --> RE[Risk engine]
    WS --> RE
    RE --> API[FastAPI REST API]
    ALERTS[Alert service + outbox] --> API
    CAP[CAP 1.2 export\ncap.py] --> API
    REPLAY[Oct 2023 replay service\nreplay.py] --> RE
    REPLAY --> API
    CITIZEN[Citizen service\ncheck-ins, incidents] --> API
    API --> DB[(SQLite locally / Postgres in production)]
    API --> DASH[Authority dashboard\nReact /]
    API --> CAPP[Citizen app\nReact /citizen]
    SW[Service worker\nsw.js] -.cache-first offline.-> CAPP
```

## Sequence diagram — core demo flow

```mermaid
sequenceDiagram
    participant Officer
    participant Dashboard
    participant API as FastAPI
    participant Engine as Risk engine
    participant Resident
    participant Citizen as Citizen app

    Officer->>Dashboard: Simulate surge at Chungthang gauge
    Dashboard->>API: POST /api/admin/simulate-surge
    API->>Engine: recompute risk for all villages
    Engine-->>API: scores, levels, reasons
    API-->>Dashboard: updated risk list
    Dashboard-->>Officer: map animates downstream (red)
    Officer->>Dashboard: Preview + send alert
    Dashboard->>API: POST /api/alerts
    API-->>API: render EN/HI/NE, write outbox rows
    Resident->>Citizen: open /citizen
    Citizen->>API: GET /api/alerts/active
    API-->>Citizen: alert banner in resident's language
    Resident->>Citizen: tap "I'm safe"
    Citizen->>API: POST /api/checkins
    API-->>Dashboard: check-in visible in Activity feed
```

## Module map

**Backend** (`backend/app/`)
- `main.py` — app wiring: CORS, routers, static uploads, startup seeding
- `config.py` — settings from environment/`.env`
- `db.py`, `models.py` — SQLAlchemy engine/session and ORM models
- `schemas.py` — Pydantic request/response models
- `security.py` — admin-token dependency
- `seed.py` — loads `sample-data/*.json` into an empty database
- `services/geo.py` — haversine distance, nearest-N lookups
- `services/weather.py` — live Open-Meteo fetch with cache and offline fallback
- `services/risk_engine.py` — pure, deterministic risk scoring and reasons
- `services/alerts.py` — alert message rendering (EN/HI/NE)
- `services/replay.py` — October 2023 replay: hourly frames and lead-time summary through the same risk engine
- `services/cap.py` — CAP 1.2 XML export for an alert
- `routers/*.py` — HTTP endpoints, one module per resource group

**Frontend** (`frontend/src/`)
- `api/` — typed fetch client mirroring the backend schemas
- `hooks/` — polling, language-preference and replay-playback hooks
- `i18n/strings.ts` — citizen-app UI strings in EN/HI/NE
- `lib/` — risk-level colors, number/distance formatting, geo helpers, offline check-in queue
- `components/` — map, panels, composer, feed, demo controls, replay timeline bar
- `pages/Dashboard.tsx`, `pages/Citizen.tsx` — the two user-facing apps
- `public/sw.js` — hand-written service worker: app-shell cache + network-first-with-fallback for a fixed list of read-only API calls
- `public/manifest.webmanifest` — installable PWA manifest for the citizen app

## Key design decisions

- **Pure-function risk engine.** `risk_engine.py` takes plain data in and returns a score, level and reasons — no DB or HTTP inside. This makes it trivially unit-testable and lets the README show the exact formula without hand-waving.
- **Offline fallback everywhere.** Weather falls back to bundled sample data on any network failure or `WEATHER_MODE=offline`. The demo never breaks because of a flaky connection or jury wifi.
- **SQLite for local dev, Postgres (Neon) in production.** Zero setup for a fresh clone; the deployed backend points `DATABASE_URL` at a managed Postgres instance so demo state (alerts, check-ins, incidents, gauge levels) survives across serverless invocations — all access goes through SQLAlchemy, so no application code changed, just the connection string.
- **Polling, not websockets.** Simpler to build, test and reason about, and works on the poor mobile networks disaster responders actually have.
- **Reasons rendered in three languages from the backend.** One source of truth for "why this score" and alert text, so the dashboard (English) and citizen app (EN/HI/NE) never drift apart.
- **No login system.** The jury's priorities rank "runs first time from a fresh clone" and "demo never breaks" above anything else; an admin-token header is enough to gate write actions in a prototype.

## Scaling path

- Add PostGIS to the production Postgres instance for proper spatial queries at scale.
- Replace simulated gauges and lake levels with real state sensor feeds.
- Replace the simulated outbox with a real SMS gateway and CAP-format alerts.
- Add new river basins/states as new sample-data files, not new code.
- Containerise the backend and frontend for a real deployment.
