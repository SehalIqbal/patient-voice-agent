# Patient Registration Voice AI Agent

A voice-based AI agent that answers phone calls, conversationally collects patient
demographic information, persists it to a database, and exposes it through a REST API.

## Live Demo

- **Phone number:** +1 (913) 225-9757
- **API base URL:** https://patient-voice-agent-production-1272.up.railway.app
- **Dashboard:** https://patient-voice-agent-production-1272.up.railway.app/dashboard
- **Repository:** https://github.com/SehalIqbal/patient-voice-agent

## Architecture

```
Phone Call (Caller)
     |
     v
Vapi (Telephony + STT/TTS + LLM orchestration)
     |
     | tool call: register_patient
     v
FastAPI backend (/agent/register)  <-->  SQLite database
     |
     v
REST API (/patients, /patients/:id, etc.)
     |
     v
Dashboard (reads GET /patients)
```

**Separation of concerns:**
- **Telephony + conversation** is handled entirely by Vapi (phone number, speech-to-text,
  text-to-speech, turn-taking, interruption handling). No custom STT/TTS code was written,
  per the assessment's own guidance that this isn't what's being evaluated.
- **Conversation logic** lives in the Vapi assistant's system prompt (see
  `vapi-config.md` in this repo), which governs field collection order, confirmation,
  error re-prompting, and correction handling.
- **Data persistence and validation** is handled entirely server-side in the FastAPI
  backend, independent of whatever the voice agent already validated conversationally.
- **The REST API** (`/patients` endpoints) is fully independent of the voice agent — it
  can be queried directly with any HTTP client and doesn't know or care that a phone call
  was involved.

## Tech Stack & Justification

| Layer | Choice | Why |
|---|---|---|
| Telephony + Voice AI | Vapi | Free $10 trial credit, fastest path to a working phone number + LLM-driven conversation without building STT/TTS from scratch |
| LLM | GPT-4.1 (via Vapi) | Good balance of latency and reasoning quality for a real-time phone conversation with structured tool calling |
| Backend | FastAPI (Python) | Async-friendly, built-in request validation via Pydantic, fast to iterate on under time pressure |
| Database | SQLite | Zero setup, file-based, fully sufficient for this scale; swappable for Postgres via a single `DATABASE_URL` env var change with no code changes |
| Hosting | Railway | Docker-based deploy directly from GitHub, persistent always-on service (no cold-start risk during a live phone call, unlike free-tier platforms that sleep) |

## Data Model

The `patients` table matches the spec's demographic dataset exactly:

**Required:** first_name, last_name, date_of_birth, sex, phone_number, address_line_1,
city, state, zip_code
**Optional:** email, address_line_2, insurance_provider, insurance_member_id,
preferred_language, emergency_contact_name, emergency_contact_phone
**Auto-generated:** patient_id (UUID), created_at, updated_at
**Soft delete:** deleted_at (nullable timestamp; records are never hard-deleted)

## REST API

All endpoints return the envelope `{ "data": ..., "error": null }`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/patients` | List patients. Filter with `?last_name=`, `?date_of_birth=`, `?phone_number=` |
| GET | `/patients/{id}` | Retrieve one patient by UUID |
| POST | `/patients` | Create a patient |
| PUT | `/patients/{id}` | Partial update |
| DELETE | `/patients/{id}` | Soft delete (sets `deleted_at`, record is retained) |
| POST | `/agent/register` | Voice-agent-facing endpoint used by the Vapi tool call (see below) |
| POST | `/vapi/webhook` | Receives Vapi's end-of-call-report event and links the call transcript to the matching patient record (bonus feature, see below) |
| GET | `/dashboard` | HTML dashboard: live patient list, phone CTA, and an in-browser call widget |
| GET | `/docs` | Auto-generated interactive API documentation (FastAPI/Swagger UI) |
| GET | `/` | Friendly root response pointing to the above |

Server-side validation is enforced independently of the voice agent for every field
(name character rules, DOB not in the future, valid US state, ZIP format, 10-digit phone
numbers, etc.) — see `app/schemas.py`.

## Voice Agent Integration

The `/agent/register` endpoint is the bridge between the phone call and the database.
It's intentionally separate from the plain `/patients` REST endpoint because Vapi's
server-tool protocol wraps function-call arguments in its own webhook envelope
(`message.toolCalls[0].function.arguments`) and expects a specific response shape back
(`{"results": [{"toolCallId": ..., "result": {...}}]}`). This endpoint unwraps the
request, validates and saves the patient exactly like the REST endpoint would, and wraps
the response back into the format Vapi's assistant can read and speak back to the caller.
A fallback path also accepts a flat JSON body directly, for manual testing with curl.

**Duplicate detection (bonus):** before creating a new record, this endpoint checks for
an existing patient by phone number. If found, it returns `existing_patient: true` along
with the existing patient's name, and the assistant's system prompt instructs it to ask
the caller whether they'd like to update their information instead.

**Call transcript storage (bonus):** the phone number's Server URL is configured to send
Vapi's `end-of-call-report` event to `/vapi/webhook` after every call. This handler
extracts the full transcript and the caller's phone number, matches it to the most
recently created patient with that number, and stores the transcript on that record —
so every patient's registration call can be reviewed after the fact. The endpoint is
defensive about payload shape, since Vapi's transcript field location has varied across
versions (falls back to reconstructing the transcript from `artifact.messages` if a flat
`transcript` field isn't present).

The full system prompt, tool schema, and conversation design are documented in
`vapi-config.md`.

## Dashboard

`GET /dashboard` serves a self-contained HTML page (styled as "Sunrise Family Clinic")
with:
- A banner noting this was built for the CareCloud Voice AI Agent assessment
- The phone number as a click-to-call link
- An embedded "Talk to the Agent" button using Vapi's Web SDK, so the same assistant can
  be reached directly in-browser as a fallback if the phone line is unreachable from a
  given network (this came up during development — see Known Limitations)
- A live, searchable table of all registered patients, reading directly from `GET /patients`
- Footer with developer contact info

## Conversation Design Highlights

- Required fields are collected in natural clusters (name, then DOB/sex, then address)
  rather than a rigid one-field-at-a-time interrogation.
- Optional fields (email, insurance, emergency contact, preferred language) are offered
  once as a group rather than asked individually, per the spec's guidance.
- Invalid input (e.g., a DOB in the future, a malformed phone number) triggers a
  re-prompt for only that field, not a full restart.
- All collected information is read back to the caller for explicit confirmation before
  the tool call fires.
- Mid-conversation corrections (e.g., "actually my last name is spelled differently") are
  handled by updating just the corrected field and re-confirming, without restarting.
- If the save fails, the caller is told directly and offered a retry rather than being
  left in silence.

## Setup Instructions (running locally)

```bash
git clone https://github.com/SehalIqbal/patient-voice-agent.git
cd patient-voice-agent
pip install -r requirements.txt
python seed.py                 # optional: adds 2 demo patients
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

To connect a voice agent locally during development, expose the local server with
ngrok (`ngrok http 8000`) and point the Vapi tool's Server URL at the resulting HTTPS
URL. For a permanent deployment, see `DEPLOY.md` for Railway/Fly.io instructions.

## Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./patients.db` | Database connection string. Swap for a Postgres URL (e.g. `postgresql://...`) with no code changes to move off SQLite. |

No API keys are required by this backend itself — the Vapi assistant holds its own
LLM/voice provider credentials on Vapi's side, not in this repository.

## Known Limitations & Trade-offs

- **Personal testing of the live phone number from Pakistan:** international calling
  from the developer's personal mobile line was not functional during development
  (confirmed by testing calls to multiple unrelated US numbers, all of which failed
  identically) — this is a limitation of the developer's own phone/carrier plan, unrelated
  to the voice agent, backend, or Vapi's number itself. The full conversational flow
  (field collection, confirmation, correction handling, error re-prompting, and the
  register_patient tool call saving to the live database) was verified working end-to-end
  using Vapi's in-browser test call feature against the same assistant and the same
  production backend. The number (+1 913-225-9757) is live, correctly provisioned, and
  assigned to the assistant; a reviewer calling from a normal phone line is expected to
  connect without issue.
- **SQLite over Postgres:** chosen for zero-setup speed within the time constraint. It's
  fully adequate at this scale; the `DATABASE_URL` abstraction means migrating to
  Postgres later is a one-line change, not a rewrite.
- **No authentication on the REST API:** acceptable for this assessment's scope (the PDF
  explicitly says HIPAA compliance is not required), but a production version would add
  API-key or OAuth protection on the `/patients` endpoints.
- **Single phone line / no call queueing logic:** if two callers dial simultaneously,
  Vapi handles the concurrency, but the backend has no explicit rate limiting — acceptable
  at this scale, would need attention at higher call volume.
- **No live in-call update flow:** if a returning caller wants to update existing
  information, the agent currently tells them the update will be applied by staff shortly
  rather than performing a live `PUT` during the call. A live update tool would be a
  natural next step (see below).
- **No appointment scheduling or multi-language switching:** these two bonus features
  were not implemented given the time constraint; the core required flow, duplicate
  detection, dashboard, and transcript storage were prioritized instead.
- **No persistent volume on Railway:** the database lives on the container's local
  filesystem. It survives normal restarts and sleep, but a fresh deployment (a new
  `git push`) creates a new container and resets it. Once development stabilized, no
  further deploys were made to keep the live data intact for review. A persistent volume
  or managed Postgres (see Next Steps) removes this risk entirely for continued use.
- **Hosting cost:** Railway's free trial credit was exhausted mid-development due to an
  unrelated platform-wide outage that stalled deployments for over an hour; the $5/month
  Hobby plan was purchased to keep the deployment stable and always-on ahead of the
  deadline. Vapi's free trial credit was similarly used up through iterative testing.

## Next Steps (if continuing beyond this assessment)

- Add a second Vapi tool (`update_patient`) so returning callers can update their
  information live during the call rather than deferring to staff.
- Add automated tests (pytest) for the API layer's validation edge cases.
- Add a persistent volume / managed Postgres to remove any dependency on the container
  filesystem for data durability across redeploys.
- Add basic rate limiting and API-key auth to the REST endpoints.
- Add appointment scheduling (mock data) and multi-language conversation switching.