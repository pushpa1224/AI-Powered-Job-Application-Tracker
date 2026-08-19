# Job Tracker

A Django web app for keeping track of job applications — where you applied, what stage you're at, when the interviews are, and what the job actually asked for. It started as a simple CRUD app and grew a login system, tagging, interview scheduling, and an AI-powered job description analyzer along the way.

## Demo

A short walkthrough of the project is here: [Project Demo (Google Drive)](https://drive.google.com/drive/folders/1W1O2KBybzXEsGSWUYzhVciEpBCT7wYRM?usp=drive_link)

## What it does

Each user has their own private list of applications — nobody can see or edit anyone else's data. For every application you can store:

- Company name, job title, location, salary, and the original job posting URL
- The full job description (needed for the AI analyzer to work)
- Application date and deadline
- Free-form notes and comma-separated tags (e.g. `remote, backend, dream-job`)
- A status that moves through: **Wishlist → Applied → Screening → Interview → Selected / Rejected**

From there you can:

- **Search and filter** the list by job title/company, status, location, or tag
- **Schedule interviews** per application — date/time, type (phone, video, onsite, technical, HR), a meeting link, and notes
- **Run the AI Job Description Analyzer** on any application that has a job description, which returns:
  - a short summary of the role
  - the required skills
  - the required experience level
  - the important technologies/tools mentioned
  - a few interview prep suggestions
- Check the **dashboard** for a quick overview: total applications, a breakdown by status, your 5 most recent applications, and any interviews coming up in the next 7 days

## How the AI part works

The analyzer sends the job description to a language model hosted on [Groq](https://groq.com) (their API has a free tier, no credit card needed) and asks it to respond with structured JSON — summary, skills, experience, technologies, and interview prep tips. That result gets saved on the application itself (`ai_analysis`), so you only need to run it once per job unless you want to re-analyze after editing the description. If no API key is configured, or the request fails for any reason, the page just shows an error message instead of crashing.

## Tech stack

- Django 5.2 (function-based views, no DRF/REST layer — this is a server-rendered app)
- SQLite for the database
- Bootstrap 5 for styling (via CDN, no build step)
- Groq's chat completions API for the AI feature
- `python-dotenv` for loading environment variables from a `.env` file

## Project layout

```
job_tracker/       # Django project settings, root urls
jobs/               # the one app: models, views, forms, admin, AI wrapper
  ai.py             # Groq API calls for the job description analyzer
templates/          # all HTML templates (base layout, jobs/, registration/)
```

## Getting it running locally

You'll need Python 3.11+ installed. From the project root:

```bash
python -m venv .venv
.venv\Scripts\activate          # on macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
```

Copy the example environment file and fill in your own values:

```bash
copy .env.example .env           # on macOS/Linux: cp .env.example .env
```

`.env` needs:

| Variable       | What it's for                                                        |
|----------------|-----------------------------------------------------------------------|
| `SECRET_KEY`   | Django's secret key — any random string works for local dev          |
| `DEBUG`        | `True` while developing                                              |
| `GROQ_API_KEY` | Free API key from [console.groq.com](https://console.groq.com), needed for the AI analyzer to work |
| `GROQ_MODEL`   | Which Groq model to use — defaults to `openai/gpt-oss-20b`            |

Then generate the database tables and start the server:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and register an account.

## A note on the status field

The status choices intentionally follow a specific hiring funnel rather than being free text, so the dashboard's per-status counts stay meaningful: `Wishlist` for jobs you're considering but haven't applied to yet, then `Applied`, `Screening`, `Interview`, and finally `Selected` or `Rejected`.
