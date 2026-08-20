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

The full system prompt, tool schema, and conversation design are documented in
`vapi-config.md`.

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
- **No appointment scheduling, multi-language switching, or call transcript storage:**
  none of these bonus features were implemented given the time constraint; the core
  required flow was prioritized end-to-end first.

## Next Steps (if continuing beyond this assessment)

- Add a second Vapi tool (`update_patient`) so returning callers can update their
  information live during the call rather than deferring to staff.
- Add automated tests (pytest) for the API layer's validation edge cases.
- Add a persistent volume / managed Postgres to remove any dependency on the container
  filesystem for data durability across redeploys.
- Add basic rate limiting and API-key auth to the REST endpoints.
- Store call transcripts linked to the patient record for audit purposes.
