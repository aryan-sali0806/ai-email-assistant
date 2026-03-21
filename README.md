# AI Email Coordination Assistant

An autonomous AI-powered email agent that acts as a digital executive assistant. It monitors a dedicated inbox, understands what people are asking, and takes action — scheduling meetings, coordinating availability across multiple participants, creating Google Calendar events, and summarising email threads — all without any human intervention.

---

## What It Does

- Monitors an inbox every 2 minutes using the Gmail API
- Classifies incoming emails using the Gemini AI API (scheduling request / availability reply / update request / irrelevant)
- Extracts natural language time slots using `dateparser` and normalises timezones with `pytz`
- Computes overlapping availability across all participants
- Creates Google Calendar events and sends invites automatically
- Summarises ongoing email threads when asked for an update
- Sends all replies from a dedicated assistant email address with a mandatory AI disclaimer
- Prevents duplicate calendar entries using SQLite session tracking
- Provides a human override dashboard via Streamlit

---

## Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.10+ |
| AI Model | Google Gemini API |
| Email I/O | Gmail API (read + send) |
| Calendar | Google Calendar API |
| Time Parsing | `dateparser` + `pytz` |
| Scheduler | APScheduler |
| Database | SQLite |
| Dashboard | Streamlit |
| Auth | OAuth2 via `google-auth` |

---

## Project Structure

```
ai-email-assistant/
│
├── main.py                  # Entry point — starts the polling loop
├── email_reader.py          # Fetches unread emails via Gmail API
├── intent_classifier.py     # Sends email to Gemini, returns intent JSON
├── time_parser.py           # Extracts time slots, normalises to UTC
├── overlap_engine.py        # Computes common availability across participants
├── calendar_manager.py      # Creates Google Calendar events and sends invites
├── thread_summarizer.py     # Fetches thread and generates summary via Gemini
├── email_sender.py          # Sends all outbound emails with AI disclaimer
├── contact_finder.py        # Looks up participant emails for a meeting
├── database.py              # SQLite session and scheduling state management
├── dashboard.py             # Streamlit admin UI with human override
│
├── credentials/
│   ├── credentials.json     # Google OAuth2 credentials (not committed)
│   └── token.json           # OAuth2 token (auto-generated, not committed)
│
├── requirements.txt
├── .env                     # API keys and config (not committed)
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ai-email-assistant.git
cd ai-email-assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up Google Cloud

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project
3. Enable **Gmail API** and **Google Calendar API**
4. Create OAuth2 credentials (Desktop App)
5. Download `credentials.json` and place it in the `credentials/` folder

### 4. Set up Gemini API

1. Go to [Google AI Studio](https://aistudio.google.com)
2. Generate an API key
3. Add it to your `.env` file:

```
GEMINI_API_KEY=your_api_key_here
ASSISTANT_EMAIL=assistant@yourdomain.com
```

### 5. Run the assistant

```bash
python main.py
```

### 6. Run the dashboard (optional)

```bash
streamlit run dashboard.py
```

---

## How It Works

```
New email arrives
       ↓
Email Monitor (Gmail API — polls every 2 min)
       ↓
Intent Classifier (Gemini AI)
       ↓
 ┌─────┬──────────────┬──────────────┬──────────┐
 ↓     ↓              ↓              ↓          ↓
Scheduling  Availability   Update      Irrelevant
Request     Reply          Request
 ↓          ↓              ↓          ↓
Contact     Time Parser    Thread      Log +
Finder      + Overlap      Summarizer  Decline
            Engine
 ↓          ↓              ↓
Ask parts.  Calendar       Email
for avail.  Manager        Sender
            ↓
            Send invite
            + confirm
```

---

## The Four Intent Types

| Intent | What it means | What the agent does |
|---|---|---|
| Scheduling request | Someone wants a meeting arranged | Emails all participants asking for availability |
| Availability reply | Someone sharing when they are free | Parses time slots, checks for overlap, books if ready |
| Update request | Someone asking for a thread summary | Reads full thread, generates summary, replies |
| Irrelevant | Unrelated email | Logs it, sends polite decline |

---

## Key Features

- **Natural language time parsing** — understands "Thursday after 2pm" or "anytime next week morning"
- **Multi-timezone support** — normalises all slots to UTC before comparison
- **N-participant overlap detection** — finds common free windows across any number of people
- **Self-healing scheduling** — if no overlap exists, automatically emails participants requesting more availability
- **Thread intelligence** — reads full email chains and responds with concise summaries
- **Duplicate prevention** — checks SQLite before creating any calendar event
- **Mandatory AI disclaimer** — appended to every single outbound email
- **Human override** — admin can approve or reject actions via the Streamlit dashboard

---

## Requirements

```
google-auth
google-auth-oauthlib
google-api-python-client
google-generativeai
dateparser
pytz
apscheduler
streamlit
python-dotenv
sqlite3
```

Install all at once:

```bash
pip install -r requirements.txt
```

---

## Security Notes

- OAuth2 tokens are stored locally and never transmitted
- `credentials.json` and `token.json` are excluded from version control via `.gitignore`
- API keys are stored in `.env` and never hardcoded
- All email processing happens locally — no third-party servers beyond Google and Gemini

---

## AI Disclaimer

All outbound emails sent by this assistant include the following footer:

> *"This message was sent by an experimental AI email assistant. It was not written or reviewed by a human before sending."*

---

## Bonus Features Implemented

- [x] Multi-timezone support
- [x] Clarification emails when no overlap found
- [x] Human override via Streamlit dashboard
- [x] Duplicate meeting prevention
- [ ] Priority-based scheduling (VIP participants) — planned
- [ ] Memory of preferred working hours — planned
- [ ] Historical pattern-based optimal time suggestions — planned

---

## References

- Gmail API — https://developers.google.com/gmail/api
- Google Calendar API — https://developers.google.com/calendar/api
- Gemini API — https://ai.google.dev/gemini-api/docs
- dateparser — https://dateparser.readthedocs.io
- APScheduler — https://apscheduler.readthedocs.io
- Vaswani et al. (2017) — Attention Is All You Need — https://arxiv.org/abs/1706.03762

---

## Team

Built as part of a student hackathon project.

> *"The innovation is the autonomous agentic workflow — the system monitors emails, manages multiple concurrent scheduling sessions, computes availability overlaps algorithmically, handles edge cases, and takes real-world calendar actions without any human intervention."*
