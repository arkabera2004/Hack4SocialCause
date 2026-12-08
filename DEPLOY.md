# Deploying TeestaGuard to Vercel

Two separate Vercel projects from the same GitHub repo: one for the backend (FastAPI,
repo root), one for the frontend (`frontend/`). Deploy the backend first — the
frontend needs its URL, and the backend needs the frontend's URL back for CORS.

## 1. Backend project

1. On [vercel.com](https://vercel.com), **Add New → Project**, import
   `arkabera2004/Hack4SocialCause`.
2. **Root Directory**: leave as the repo root (do not set it to `backend/` — the
   existing `vercel.json` at the repo root already points at
   `backend/api/index.py`).
3. Environment variables:
   | Key | Value |
   |---|---|
   | `WEATHER_MODE` | `live` |
   | `ADMIN_TOKEN` | choose a value — this gates alerts and admin actions |
   | `CORS_ORIGINS` | leave blank for now; you'll set this after step 2 |
   | `DATABASE_URL` | optional — see "Persistence" below |
4. Deploy. Copy the resulting URL (e.g. `https://teestaguard-api.vercel.app`).

## 2. Frontend project

1. **Add New → Project**, import the same repo again.
2. **Root Directory**: `frontend`.
3. Environment variables:
   | Key | Value |
   |---|---|
   | `VITE_API_URL` | the backend URL from step 1 |
   | `VITE_ADMIN_TOKEN` | the same `ADMIN_TOKEN` value you chose above |
4. Deploy. Copy the resulting URL (e.g. `https://teestaguard.vercel.app`).

## 3. Close the loop: CORS

1. Back in the **backend** project → Settings → Environment Variables, set
   `CORS_ORIGINS` to the frontend URL from step 2 (e.g.
   `https://teestaguard.vercel.app`). Comma-separate if you have more than one
   origin (e.g. a Vercel preview URL too).
2. Redeploy the backend project (Deployments → ⋯ → Redeploy) so it picks up the new
   env var.

## Persistence

Without `DATABASE_URL`, the backend falls back to SQLite under `/tmp`, which is wiped
on every cold start — every judge who opens the demo after an idle period sees it
reset to the seeded sample data. `DATABASE_URL` is already supported (Postgres via
`psycopg`); a free instance from [Neon](https://neon.tech) or
[Supabase](https://supabase.com) gives you persistent demo data across cold starts.
Paste its connection string into `DATABASE_URL` on the backend project and redeploy.

## Smoke test (do this in the browser after both are deployed)

1. Open `<backend-url>/api/health` — expect `{"status": "ok", ...}`.
2. Open `<frontend-url>` — the dashboard loads with villages on the map.
3. Click "Simulate surge" — risk colours change on the map.
4. Open the alert composer, preview an alert in all three languages, send it — it
   appears in the activity feed.
5. Open `<frontend-url>/citizen`, submit an "I'm safe" check-in — it appears on the
   dashboard's activity feed.
6. Use the admin "Reset demo" control to put the data back to its seeded state.

## Honest note on the admin token

`VITE_ADMIN_TOKEN` is bundled into the frontend's JavaScript, so it's visible to
anyone who opens dev tools. That's an acceptable shortcut for this demo, where every
"alert sent" and "SMS" is simulated in-app rather than actually dispatched — nothing
real is at risk from someone copying the token. A real deployment needs a proper login
instead of a shared bearer token in an env var.
