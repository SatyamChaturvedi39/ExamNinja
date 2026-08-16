# ExamNinja

A web-based exam proctoring system that combines real-time face recognition with anti-cheat measures to maintain academic integrity during online tests.

---

## Features

- **Proctored exams** — live webcam monitoring via WebSocket streams frames to the server every 3 seconds for face verification
- **Anti-cheat layer** — blocks tab switching, right-click, keyboard shortcuts (DevTools, F12); auto-submits after 15 minutes
- **Auto-ban system** — repeated violations or face mismatches trigger a timed student ban
- **Question engine** — multiple-choice exams pulled from MongoDB; each student can only attempt each test once
- **Invigilator dashboard** — teachers get a live table showing every student's submission status, ban flag, and score
- **Session security** — browser back-button is trapped; sessions are invalidated on logout or violation

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python · Flask 3.0 · Flask-SocketIO |
| Database | MongoDB Atlas (PyMongo) |
| Face Recognition | InsightFace · OpenCV · scikit-learn |
| Frontend | HTML5 · CSS3 · Vanilla JavaScript · Socket.IO |

---

## Try the Demo

> **Note:** The demo requires a webcam. Face recognition will run but won't match demo users — the proctoring display is still fully functional.

| Role | Register Number | Password | Test Code |
|---|---|---|---|
| Student | `DEMO001` | `demo123` | `DEMO` |
| Student | `DEMO002` | `demo123` | `DEMO` |
| Teacher | `DEMOTEACHER` | `demo123` |

These credentials are pre-seeded via `website/populate_db.py`.

---

## Getting Started

**Requirements:** Python 3.11+, a MongoDB Atlas account, a working webcam.

```bash
git clone https://github.com/SatyamChaturvedi39/ExamNinja.git
cd ExamNinja

python -m venv venv
# Windows: venv\Scripts\activate  |  Mac/Linux: source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env        # then fill in MONGO_URI with your Atlas connection string

python website/populate_db.py   # seeds demo users + DEMO question set

python main.py                  # starts on http://localhost:5100
```

> First startup downloads the InsightFace `buffalo_s` model (~100 MB). Subsequent starts use the cached model.

For deployment instructions see [DEPLOYMENT.md](DEPLOYMENT.md).

---

## Project Structure

```
ExamNinja/
├── main.py                  # Entry point — Flask + SocketIO on port 5100
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variable template
├── DEPLOYMENT.md            # Step-by-step guide for deploying on Render
└── website/
    ├── __init__.py          # App factory
    ├── auth.py              # Login / logout / ban routes
    ├── views.py             # Test, rules, score, invigilator routes
    ├── models.py            # MongoDB data access layer
    ├── recognition.py       # Face recognition blueprint
    ├── populate_db.py       # One-time seeder (demo users + questions)
    ├── create_embeddings.py # One-time utility to generate face embeddings
    ├── embeddings.pkl       # Pre-computed face embeddings (runtime)
    ├── static/styles.css    # All page styles
    ├── static/images/       # Logo, illustrations, icons
    └── templates/           # Jinja2 HTML templates (login, rules, test, score, invigilator)
```
