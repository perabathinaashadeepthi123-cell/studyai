# StudyAI — Personalized Learning & Assessment Platform

StudyAI is a full-stack, responsive educational web platform powered by **Python 3**, **SQLite**, and a modern **Vanilla ES6 SPA** with zero external package dependencies required.

## Key Features
- **Student Registration & Login** — Salted PBKDF2-HMAC-SHA256 password hashing, signed JWT auth tokens, role-based access control (`student` / `admin`), and editable profile & learning goals.
- **Student Dashboard** — Real-time KPIs, daily streak, XP points, AI learning insight banner, subject mastery rings, recent quiz scores, weak topics, and activity timeline.
- **Personalized Learning Recommendations** — Adaptive priority engine combining quiz averages, topic-level miss analysis, lesson completion, and difficulty tiers.
- **AI-Powered Doubt Solving** — Multi-turn persistent chat sessions with a built-in hybrid AI engine (curated multi-subject concept KB + lesson-grounded RAG search + safe AST math solver + clickable follow-ups + helpfulness feedback). Optionally upgrades to live **Gemini** or **OpenAI** APIs when env keys are set.
- **Online Quizzes & Assessments** — Timed MCQ quizzes with live countdown timer, question navigator, anti-leak server-side grading, detailed answer review with explanations, and XP rewards.
- **Quiz Scores & Progress Tracking** — Score trend line chart, subject mastery bar chart, topic accuracy breakdown, printable/PDF report, full attempt history review, and student leaderboard.
- **Subject-Wise Learning Materials** — 6 seeded STEM/CS subjects, 18 rich Markdown lessons with code snippets, formulas, key takeaways, search & difficulty filters, bookmarking, and completion tracking.
- **Admin Dashboard** — Platform KPIs, student/user management & role toggles, Subjects CRUD, Materials publisher, Quizzes & Question bank builder, recent attempts, and AI doubt logs.
- **Light & Dark Themes** — Crisp modern UI with full mobile responsiveness and collapsible navigation drawer.

## Default Demo Accounts
| Role | Email | Password |
|---|---|---|
| **Student** | `student@studyai.edu` | `Student@123` |
| **Admin** | `admin@studyai.edu` | `Admin@123` |

*(You can also register new student accounts directly from the app.)*

## How to Start

### Option 1: One-Click Launcher (Windows)
Double-click **`start.bat`** inside `StudyAI_project/`. It automatically launches Python and opens your browser to `http://127.0.0.1:8080`.

### Option 2: Command Line
```powershell
cd StudyAI_project
# Using Anaconda Python (if python is not on PATH):
& "$env:USERPROFILE\anaconda3\python.exe" server.py
# Or standard Python 3.10+:
python server.py
```
Then open **http://127.0.0.1:8080** in your browser.

### Optional: Enable Live Gemini or OpenAI AI Tutor
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
# or:
$env:OPENAI_API_KEY="your-openai-api-key"
python server.py
```
Without an API key, StudyAI runs seamlessly using its built-in **Hybrid Offline Tutor** (no internet required).

### Run Automated End-to-End Tests
```powershell
& "$env:USERPROFILE\anaconda3\python.exe" tests/test_api.py
```

## Project Structure
```text
StudyAI_project/
├── backend/
│   ├── config.py           # Paths, port, secrets, optional LLM env keys
│   ├── database.py         # SQLite WAL schema & connection context manager
│   ├── auth.py             # PBKDF2 hashing, JWT tokens, streaks & XP logging
│   ├── recommendations.py  # Adaptive recommendation & weak-topic engine
│   ├── ai_engine.py        # Hybrid AI doubt solver (KB + RAG + Math + optional LLM)
│   ├── seed_data.py        # Idempotent realistic curriculum & demo accounts
│   └── handlers.py         # Full REST API route handlers & Admin RBAC
├── frontend/
│   ├── index.html          # SPA entry shell
│   ├── css/                # tokens.css, layout.css, components.css
│   └── js/                 # api.js, ui.js, charts.js, app.js + views/*.js
├── tests/
│   └── test_api.py         # Automated 9-suite end-to-end verification
├── data/                   # Auto-created SQLite DB (studyai.db) & secret key
├── server.py               # Multi-threaded HTTP server entry point
└── start.bat               # Windows one-click launcher
```
