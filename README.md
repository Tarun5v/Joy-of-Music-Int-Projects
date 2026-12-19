# Carnatic Bingo

A web app built during my internship at The Joy of Music.

Carnatic Bingo turns listening at a Carnatic music concert into a 5x5 bingo game. Each sheet has 24 clues and a multiple-choice question in the C3 square. As you listen, you can record the songs you've heard, match them to the clues and complete a bingo line.

## What you can do

**Students** use their assigned sheets to keep track of concerts and songs. You can edit a song entry, move it to another open square, check your progress and preview your sheet as a PDF. Your progress is saved, so you won't lose your entries when you sign out.

**Administrators** can manage their students, generate boards and assign them by email. You can import students from CSV, assign several sheets at once, filter by teacher or progress, archive older boards and download PDFs. If a clue needs changing, it's editable from the question bank.

## Run locally

You'll need Python 3.10 or newer and Git. Once you've cloned the repository, set up the app from its `bingo-generator` directory.

```bash
git clone https://github.com/Tarun5v/Joy-of-Music-Int-Projects.git
cd Joy-of-Music-Int-Projects/bingo-generator
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m app.setup_db
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000/). If you're testing on your own computer, you can use the local sign-in form without Google OAuth. If you'd like to use Google sign-in, copy `.env.example` to `.env` and follow the configuration steps in the [app guide](bingo-generator/README.md).

## How it's built

| Component | Technology |
| --- | --- |
| Backend | FastAPI, Python |
| Frontend | Jinja2, HTML, CSS, JavaScript |
| Database | SQLite, SQLAlchemy |
| Authentication | Google OAuth 2.0 |
| PDF export | ReportLab |
| Testing | pytest |

Your data stays in SQLite. On a fresh install, the setup script loads 100 clues and 20 multiple-choice questions from the documents in `resources/`. If you're putting the app online, you'll need a Python-capable host with persistent storage.

## Project layout

```text
bingo-generator/
  app/          Python routes, database models and templates
  resources/    Question files and printable sheet template
  tests/        Automated application tests
```

You can run the tests from `bingo-generator/`, with this command.

```bash
.venv/bin/python -m pytest -q
```

Don't commit your `.env` or student database. They'll contain private data and credentials.

## Project status

It's in beta testing. I'm continuing to work on feedback, desktop functionality and mobile usability with my mentor at The Joy of Music.
