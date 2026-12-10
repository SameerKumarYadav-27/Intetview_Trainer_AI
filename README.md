# Interview Trainer AI

> An intelligent, AI-powered career preparation platform built with **Python + Streamlit**, powered by **IBM watsonx Orchestrate**.

---

## Overview

Interview Trainer AI is a full-stack web application that helps students and job seekers prepare for technical interviews, improve their resumes, practice aptitude questions, receive personalised career roadmaps, and evaluate their interview performance — all powered by IBM watsonx Orchestrate's AI tools.

---

## Features

| Feature | IBM watsonx Tool |
|---|---|
| Technical Interview Preparation | QUESTION GENERATOR |
| Career Roadmap Generator | TRAINING ROADMAP GENERATOR |
| Aptitude Training (Quant / Logical / Verbal) | APTITUDE TRAINER |
| Interview Performance Evaluation | INTERVIEW EVALUATOR |
| AI Resume Builder | RESUME BUILDER |
| Resume ATS Analyzer | RESUME ANALYZER |
| Performance & History Dashboard | Persistent SQLite |

---

## Project Structure

```
interview_trainer_ai/
│
├── app.py                      # Main Streamlit entry point
├── config.py                   # Environment & configuration management
├── database.py                 # SQLite persistence layer
├── watsonx_client.py           # IBM watsonx Orchestrate REST client
├── ui_components.py            # Reusable UI components & global CSS
│
├── pages/
│   ├── auth.py                 # Login & Sign-Up page
│   ├── dashboard.py            # Main dashboard
│   ├── technical_interview.py  # Technical Interview Prep
│   ├── career_roadmap.py       # Career Roadmap Generator
│   ├── aptitude_training.py    # Aptitude Training
│   ├── interview_evaluation.py # Interview Evaluation
│   ├── resume_builder.py       # Resume Builder
│   ├── resume_analyzer.py      # Resume Analyzer
│   └── performance_history.py  # Performance & History
│
├── requirements.txt
├── .env.example                # Environment variables template
├── gitignore.txt               # Rename to .gitignore before committing
└── README.md
```

---

## Prerequisites

- **Python 3.10+**
- An **IBM Cloud account** with:
  - watsonx.ai project
  - IBM watsonx Orchestrate instance with the following tools configured:
    - QUESTION GENERATOR
    - TRAINING ROADMAP GENERATOR
    - APTITUDE TRAINER
    - INTERVIEW EVALUATOR
    - RESUME BUILDER
    - RESUME ANALYZER

---

## Installation

### 1. Clone or download the project

```bash
git clone https://github.com/your-repo/interview-trainer-ai.git
cd interview-trainer-ai
```

### 2. Create a virtual environment

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` in a text editor and fill in your IBM credentials:

```dotenv
IBM_CLOUD_API_KEY=your-ibm-cloud-api-key
IBM_CLOUD_PROJECT_ID=your-project-id
IBM_CLOUD_REGION_URL=https://eu-gb.ml.cloud.ibm.com
WATSONX_ORCHESTRATE_API_KEY=your-orchestrate-api-key
WATSONX_ORCHESTRATE_URL=https://api.eu-gb.watson-orchestrate.cloud.ibm.com/instances/46b632f5-cdc3-40ec-a6a3-f14648188e93
ORCHESTRATION_ID=69968fef5859412b87204532db756990_46b632f5-cdc3-40ec-a6a3-f14648188e93
AGENT_ID=04ca0c4f-ef19-4d5d-a97e-afb968212545
```

---

## Running the Application

```bash
streamlit run app.py
```

The application will start and open automatically at `http://localhost:8501`.

---

## First Use

1. Navigate to `http://localhost:8501`
2. Click **Create Account** and register with your email and password
3. After logging in, you will see the **Dashboard**
4. Use the sidebar to navigate to any feature

---

## IBM watsonx Orchestrate Setup

### Authentication Flow

The application uses IBM Cloud IAM authentication:

1. Your `WATSONX_ORCHESTRATE_API_KEY` is exchanged for an IAM bearer token at `https://iam.cloud.ibm.com/identity/token`
2. The bearer token is used to authenticate all requests to the Orchestrate agent chat endpoint
3. Tokens are automatically refreshed before expiry (5-minute buffer)

### Chat Endpoint Pattern

```
{WATSONX_ORCHESTRATE_URL}/v1/orchestration/{ORCHESTRATION_ID}/agents/{AGENT_ID}/chat
```

### Obtaining Your Credentials

1. Log in to [IBM Cloud](https://cloud.ibm.com)
2. Navigate to **watsonx Orchestrate** in your services
3. Open your instance and locate:
   - **Instance URL** → `WATSONX_ORCHESTRATE_URL`
   - **Orchestration ID** → `ORCHESTRATION_ID`
   - **Agent ID** → `AGENT_ID`
4. Create an API key under **Administration → Access (IAM) → API keys**

---

## Security Notes

- **Local authentication**: This application uses SQLite with SHA-256 + per-user salt password hashing. It is suitable for development and demos. For production, integrate a managed identity provider such as IBM App ID, Auth0, or Okta.
- **Credentials**: All credentials are loaded from environment variables. Never commit `.env` to version control.
- **Database**: The SQLite database (`interview_trainer.db`) contains user data. Ensure it is not publicly accessible.
- **HTTPS**: For production deployment, place the application behind a reverse proxy (e.g. nginx) with TLS/SSL.

---

## PDF Export Setup (Optional)

To enable in-browser PDF generation for the Resume Builder, install one of:

```bash
# Option 1: weasyprint (requires system libaries on some platforms)
pip install weasyprint

# Option 2: reportlab
pip install reportlab
```

Then uncomment the relevant line in `requirements.txt` and implement the export function in `pages/resume_builder.py`.

---

## Configuration Options

| Variable | Description | Default |
|---|---|---|
| `IBM_CLOUD_API_KEY` | IBM Cloud API key | Required |
| `IBM_CLOUD_PROJECT_ID` | watsonx project ID | Required |
| `IBM_CLOUD_REGION_URL` | watsonx.ai region endpoint | `https://eu-gb.ml.cloud.ibm.com` |
| `WATSONX_ORCHESTRATE_API_KEY` | Orchestrate instance API key | Required |
| `WATSONX_ORCHESTRATE_URL` | Orchestrate instance base URL | See `.env.example` |
| `ORCHESTRATION_ID` | Orchestration identifier | See `.env.example` |
| `AGENT_ID` | AI agent identifier | See `.env.example` |
| `DB_PATH` | SQLite database file path | `interview_trainer.db` |
| `LOG_LEVEL` | Python logging level | `INFO` |

---

## Known Limitations & Honest Status

| Feature | Status | Notes |
|---|---|---|
| IBM watsonx Orchestrate AI calls | ✅ Implemented | Requires valid credentials |
| IAM token authentication | ✅ Implemented | Auto-refreshed |
| Local user authentication | ✅ Working | SQLite-based, not production-grade |
| Persistent database | ✅ Working | SQLite WAL mode |
| PDF resume export | ⚠️ Manual | Auto-export requires optional `weasyprint`/`reportlab` install |
| File upload (PDF/DOCX/TXT) | ✅ Working | Requires `pypdf` and `python-docx` |
| Production deployment | ⚠️ Not configured | Needs HTTPS reverse proxy + managed auth |

---

## Troubleshooting

### "watsonx Orchestrate is not fully configured"
Set `WATSONX_ORCHESTRATE_API_KEY` in your `.env` file and restart.

### "Failed to obtain IAM token"
Verify that `WATSONX_ORCHESTRATE_API_KEY` or `IBM_CLOUD_API_KEY` is correct and has the necessary IAM permissions.

### "Orchestrate API returned HTTP 404"
The endpoint URL, orchestration ID, or agent ID may be incorrect. Verify all three in your Orchestrate instance dashboard.

### PDF extraction returns empty text
Scanned PDFs (images) cannot be extracted without OCR. Use text-based PDFs or convert to TXT first.

### Application won't start (database error)
Ensure the working directory is writable. The application creates `interview_trainer.db` in the current directory.

---

## Development

### Running with debug logging

```bash
LOG_LEVEL=DEBUG streamlit run app.py
```

### Database location

By default, `interview_trainer.db` is created in the directory where `streamlit run app.py` is executed. Set `DB_PATH` to an absolute path to control the location.

---

## Licence

MIT Licence — see `LICENCE` for details.


## Streamlit.app link
https://interview-trainer-ai.streamlit.app/

AUTHOR 
SAMEER KUMAR YADAV
