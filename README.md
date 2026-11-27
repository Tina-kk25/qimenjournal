# Qi Men Master's Journal (奇門日誌)

A Flask web application for recording questions, building 9-palace Qi Men charts, documenting interpretations, and reviewing outcomes in English, Russian, and Japanese.

## Project Structure

```text
qimen-masters-journal/
├── app.py
├── requirements.txt
├── runtime.txt
├── render.yaml
├── .env.example
├── .gitignore
├── README.md
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── edit_entry.html
    └── chart_workspace.html
```

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Deploy to GitHub & Render

1. Push this folder to a GitHub repository.
2. In Render, create a new **Blueprint** (or **Web Service**) connected to your repository.
3. Render reads `runtime.txt`, `requirements.txt`, and `render.yaml`, installs dependencies, and starts Gunicorn (`gunicorn app:app`).
4. Note: On Render's free tier, SQLite files reset on redeploys unless `DATABASE_URL` points to a persistent PostgreSQL database.
