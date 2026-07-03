# Promptsmith

AI Prompt Engineering Studio — build, version, run, and compare prompts across multiple LLM providers.

## Overview

Promptsmith is a full-stack web application for prompt engineering workflows. Create structured prompts with `{{variable}}` placeholders, save versioned prompt history, and run prompts against Groq, Google Gemini, and Cohere models with side-by-side comparison and scoring.

## Features

- **Prompt Builder** — System and human prompt editors with live variable detection, substitution preview, and versioned saves
- **Variable system** — `{{variable_name}}` syntax with validation, deduplication, and test-value inputs
- **Version history** — Append-only prompt versions stored in SQLite
- **Model Runner** — LangGraph-orchestrated parallel execution across LLM providers (backend)
- **Comparison & scoring** — Automated relevance, clarity, and completeness scoring (backend)
- **REST API** — FastAPI endpoints for prompts and runs

## Tech Stack

| Layer | Technologies |
|-------|--------------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Zustand, Axios, React Router, Recharts |
| Backend | FastAPI, SQLAlchemy, aiosqlite, Pydantic, LangGraph, LangChain |
| LLM Providers | Groq, Google Gemini, Cohere |
| Database | SQLite |
| Tooling | Docker, docker-compose |

## Installation

### Prerequisites

- Node.js 20+
- Python 3.11+
- npm

### Clone and install dependencies

```bash
git clone https://github.com/<username>/promptsmith.git
cd promptsmith

# Root dev tooling (concurrently)
npm install

# Frontend
cd frontend && npm install && cd ..

# Backend
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
cd ..
```

## Environment Variables

Copy the example env file and add your API keys:

```bash
cp backend/.env.example backend/.env
```

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Groq API key | — |
| `GEMINI_API_KEY` | Google Gemini API key | — |
| `COHERE_API_KEY` | Cohere API key | — |
| `DATABASE_URL` | SQLAlchemy async database URL | `sqlite+aiosqlite:///./data/promptsmith.db` |
| `ALLOWED_ORIGIN` | CORS allowed origin | `http://localhost:5173` |
| `GROQ_MODEL` | Groq model ID | `llama-3.1-8b-instant` |
| `GEMINI_MODEL` | Gemini model ID | `gemini-2.5-flash-lite` |
| `COHERE_MODEL` | Cohere model ID | `command-r7b-12-2024` |

> **Never commit `backend/.env`.** It is excluded via `.gitignore`.

## Running the Frontend

```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

## Running the Backend

```bash
cd backend
# Activate your virtual environment first
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Running Both (Development)

From the project root:

```bash
npm run dev
```

This starts the Vite dev server and FastAPI backend concurrently.

## Running with Docker

```bash
# Ensure backend/.env exists with your API keys
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | [http://localhost:5173](http://localhost:5173) |
| API | [http://localhost:8000](http://localhost:8000) |

SQLite data is persisted in the `./data` directory via a Docker volume.

## Validation Scripts

```bash
# Prompt Builder QA
python backend/validate_prompt_builder_qa.py

# Prompt CRUD
python backend/validate_prompts.py

# LangGraph / runs pipeline
python backend/validate.py
```

## Screenshots

<!-- Add screenshots here after capturing the UI -->
| Builder | Library | Stats |
|---------|---------|-------|
| _Coming soon_ | _Coming soon_ | _Coming soon_ |

## License

MIT License — see [LICENSE](LICENSE) for details.

## Future Roadmap

- [ ] Library page — browse, load, and delete saved prompts
- [ ] Version history UI — view and restore previous prompt versions
- [ ] Model Runner UI — execute prompts across providers from the browser
- [ ] Comparison dashboard — side-by-side output and score charts
- [ ] Export panel — export prompts and results (JSON, Markdown)
- [ ] Zustand stores — `promptStore`, `runStore`, `uiStore`
- [ ] Automated frontend test suite (Vitest)
- [ ] CI/CD pipeline with GitHub Actions
