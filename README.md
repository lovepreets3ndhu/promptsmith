# Promptsmith

**AI Prompt Engineering Studio** — build, version, run, compare, and export prompts across multiple LLM providers.

Promptsmith is a full-stack web application for authoring system and human prompts with `{{variable}}` placeholders, saving versioned prompts, running them against Groq, Gemini, and Cohere models, comparing outputs side-by-side with auto-scoring via DeepEval GEval, and exporting ready-to-use code snippets. The backend uses FastAPI with SQLAlchemy on SQLite; the frontend uses React with Vite. Output quality is scored using cross-model judging so a provider never evaluates its own output. Built with Cursor AI.

---

## Features

### Builder (`BuilderPage`)

The main workspace for prompt engineering. Composes prompt editing, version history, export, model execution, and output comparison on a single page. Loads an existing prompt when `promptId` is present in the URL search params.

### Library (`LibraryPage`)

Displays saved prompts via the `Library` component. Supports search by name, category filtering, and navigation back to the builder with a selected prompt.

### Stats (`StatsPage`)

Placeholder page that currently renders a heading only.

### PromptBuilder (`components/PromptBuilder/`)

Manages prompt name, category, system/human prompt text, variable detection, variable value inputs, save/create/version badge, and validation messages. Persists variable test values in `sessionStorage` and notifies parent state via `onStateChange`.

### ModelRunner (`components/ModelRunner/`)

`ModelSelector` toggles Groq, Gemini, and Cohere execution with temperature and max-tokens controls. `RunButton` triggers execution. `OutputCard` displays per-model output text, response time, manual star rating, auto score, judge model label, copy, loading skeleton, and error states.

### Comparison (`components/Comparison/`)

`SideBySide` renders output cards for selected models, shows run metadata, and displays a winner badge for the highest auto-scored output.

### VersionHistory (`components/VersionHistory/`)

`VersionList` lists saved versions with tags, restore actions, and stable tagging. `VersionDiff` shows line-by-line diffs between two versions (red for removed, green for added).

### ExportPanel (`components/ExportPanel/`)

`CodeSnippet` fetches Python, TypeScript, and curl snippets from the API, with tab switching, copy, and download.

### Library (`components/Library/`)

Fetches all prompts from the API, supports search and category filter, shows empty states, and opens prompts in the builder.

### Navbar (`components/Navbar/`)

Top navigation links to Builder, Library, and Stats with active-link styling via `react-router-dom` `NavLink`.

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | `react@^18.3.1` | UI framework (`App.tsx`, pages, components) |
| **Frontend** | `react-dom@^18.3.1` | React DOM rendering (`main.tsx`) |
| **Frontend** | `react-router-dom@^6.28.0` | Client-side routing (`App.tsx`, `Library`, `BuilderPage`) |
| **Frontend** | `axios@^1.7.9` | HTTP client (`apiClient.ts`, all services) |
| **Frontend** | `zustand@^5.0.2` | Run state management (`runStore.ts`) |
| **Frontend** | `lucide-react@^0.469.0` | Icons (e.g. `Save`, `Copy`, `Star` in components) |
| **Frontend** | `recharts@^2.15.0` | Listed in `package.json`; not imported in `frontend/src/` |
| **Frontend** | `typescript@^5.7.2` | TypeScript compilation |
| **Frontend** | `vite@^6.0.5` | Dev server and build tool |
| **Frontend** | `@vitejs/plugin-react@^4.3.4` | Vite React plugin |
| **Frontend** | `tailwindcss@^3.4.17` | Utility CSS classes |
| **Frontend** | `postcss@^8.4.49` | CSS processing |
| **Frontend** | `autoprefixer@^10.4.20` | CSS vendor prefixes |
| **Frontend** | `@types/react@^18.3.18` | React type definitions |
| **Frontend** | `@types/react-dom@^18.3.5` | React DOM type definitions |
| **Backend** | `fastapi` | HTTP API framework (`main.py`, routers) |
| **Backend** | `uvicorn[standard]` | ASGI server (`package.json` api script, `Dockerfile`) |
| **Backend** | `sqlalchemy` | ORM (`models/database.py`) |
| **Backend** | `aiosqlite` | Async SQLite driver (`DATABASE_URL` in `database.py`) |
| **Backend** | `groq` | Groq judge LLM in `scorer_service.py`; LangChain Groq via `langchain-groq` in `llm_factory.py` |
| **Backend** | `google-generativeai` | Gemini judge LLM in `scorer_service.py`; LangChain Gemini via `langchain-google-genai` in `llm_factory.py` |
| **Backend** | `cohere` | Listed in requirements; LangChain Cohere via `langchain-cohere` in `llm_factory.py` |
| **Backend** | `python-dotenv` | Environment variable loading (`main.py`, `database.py`) |
| **Backend** | `pydantic` | Request/response schemas (`schemas/`) |
| **Backend** | `httpx` | HTTP client (dependency) |
| **Backend** | `sse-starlette` | SSE support (dependency) |
| **Backend** | `langchain-core`, `langgraph`, `langchain-groq`, `langchain-google-genai`, `langchain-cohere` | LangGraph run orchestration and provider LLM wrappers (`graph/`, `llm_factory.py`, providers) |
| **Backend** | `deepeval` | GEval scoring metrics (`scorer_service.py`) |
| **Backend** | `pytest`, `pytest-asyncio`, `pytest-mock`, `pytest-cov` | Backend test suite (`backend/tests/`, `pytest.ini`) |
| **Database** | SQLite via `sqlite+aiosqlite` | Default `DATABASE_URL` in `models/database.py` |
| **Dev** | `concurrently@^9.1.2` | Runs frontend and API together (root `package.json`) |
| **Dev** | `@playwright/test@^1.49.1` | E2E tests (`playwright.config.ts`) |
| **Deployment** | Docker (`python:3.11-slim` API image, `node:20-slim` frontend image) | `backend/Dockerfile`, `docker-compose.yml` |

---

## Frontend Architecture

### Pages

| Page File | Route | Description |
|-----------|-------|-------------|
| `BuilderPage.tsx` | `/builder` | Prompt builder, version history, export, model runner, and output comparison |
| `LibraryPage.tsx` | `/library` | Prompt library with search and category filter |
| `StatsPage.tsx` | `/stats` | Placeholder stats page (heading only) |

`App.tsx` also defines `/` as a redirect to `/builder`.

### Component Tree

```
App (src/App.tsx)
├── Navbar (components/Navbar)
├── BuilderPage (pages/BuilderPage.tsx)
│   ├── PromptBuilder (components/PromptBuilder)
│   │   ├── PromptEditor (PromptEditor.tsx)
│   │   └── VariablePanel (VariablePanel.tsx)
│   ├── VersionList (components/VersionHistory/VersionList.tsx)
│   ├── VersionDiff (components/VersionHistory/VersionDiff.tsx)
│   ├── CodeSnippet (components/ExportPanel/CodeSnippet.tsx)
│   ├── ModelSelector (components/ModelRunner/ModelSelector.tsx)
│   ├── RunButton (components/ModelRunner/RunButton.tsx)
│   └── SideBySide (components/Comparison/SideBySide.tsx)
│       └── OutputCard (components/ModelRunner/OutputCard.tsx)
├── LibraryPage (pages/LibraryPage.tsx)
│   └── Library (components/Library)
└── StatsPage (pages/StatsPage.tsx)
```

### State Management

| Store Name | State Variables | Key Actions |
|------------|-----------------|-------------|
| `runStore` (`useRunStore`) | `currentRun`, `outputs`, `isRunning`, `error`, `runCount`, `runningModels`, `outputErrors` | `executeRun`, `updateOutputScore`, `setOutputError`, `clearRun` |

Prompt builder state (`promptId`, `versionId`, prompts, variable values) is managed in `PromptBuilder` and `BuilderPage` via React `useState`, not a Zustand store.

### Service Layer

| Service File | Method Name | HTTP Method | Endpoint URL |
|--------------|-------------|-------------|--------------|
| `promptService.ts` | `createPrompt` | POST | `/prompts` |
| `promptService.ts` | `getPrompt` | GET | `/prompts/{promptId}` |
| `promptService.ts` | `saveVersion` | PUT | `/prompts/{promptId}/versions` |
| `promptService.ts` | `getVersions` | GET | `/prompts/{promptId}/versions` |
| `promptService.ts` | `getAllPrompts` | GET | `/prompts` |
| `promptService.ts` | `deletePrompt` | DELETE | `/prompts/{promptId}` |
| `promptService.ts` | `updateVersionTag` | PATCH | `/prompts/{promptId}/versions/{versionId}/tag` |
| `runService.ts` | `executeRun` | POST | `/runs` |
| `runService.ts` | `getRuns` | GET | `/runs/{promptId}` |
| `runService.ts` | `updateScore` | PATCH | `/outputs/{outputId}/score` |
| `exportService.ts` | `fetchSnippets` | POST | `/export/snippet` |

All requests use `apiClient` with `baseURL: "/api"`.

### Routing

| Path | Component | Purpose |
|------|-----------|---------|
| `/` | `Navigate` → `/builder` | Redirect to builder |
| `/builder` | `BuilderPage` | Prompt engineering workspace |
| `/library` | `LibraryPage` | Browse and open saved prompts |
| `/stats` | `StatsPage` | Stats placeholder |

### Variable Detection Logic

- **Regex:** `/\{\{(\w+)\}\}/g` in `frontend/src/utils/variables.ts`; valid names must match `/^[A-Za-z_]\w*$/`.
- **When it runs:** On every system/human prompt change via `handleSystemChange` / `handleHumanChange` in `PromptEditor.tsx`, and again in a `useEffect` when `systemPrompt` or `humanPrompt` changes.
- **Where values are stored:** `variableValues` state in `PromptBuilder` (`components/PromptBuilder/index.tsx`), persisted to `sessionStorage` under key `promptsmith:var-values:{promptId|draft}`. Passed to `BuilderPage` via `onStateChange` as part of `PromptBuilderState`.
- **Substitution:** Client-side preview via `substituteVariables()` in `PromptBuilder`. Server-side substitution before model calls uses `resolve_variables()` in `backend/services/database.py` during run execution.

### TypeScript Interfaces

| Interface | Purpose |
|-----------|---------|
| `ScoreBreakdown` | Auto-score breakdown (`relevance`, `clarity`, `completeness`, optional `judge_model`) |
| `Prompt` | Prompt metadata (id, name, category, description, timestamps) |
| `PromptVersion` | Versioned prompt content and variables |
| `Run` | A prompt execution record |
| `Output` | Per-model run output with scores and timing |
| `ModelConfig` | Model toggle configuration shape |
| `PromptApiResponse` | Snake_case API prompt response |
| `PromptVersionApiResponse` | Snake_case API version response |
| `CreatePromptApiResponse` | Create prompt API wrapper |
| `PromptDetailApiResponse` | Prompt with latest version |
| `SaveVersionApiResponse` | Save version API wrapper |
| `ValidationErrorItem` | Single validation error |
| `ValidationErrorResponse` | List of validation errors |
| `CreatePromptPayload` | Create prompt request body |
| `SaveVersionPayload` | Save version request body |
| `ExecuteRunPayload` | Run execution request body |
| `OutputApiResponse` | Snake_case output response |
| `CreateRunApiResponse` | Run creation response |
| `RunOutputApiResponse` | Output within run history |
| `RunApiResponse` | Run with nested outputs |
| `PromptBuilderState` | Builder page prompt state snapshot |
| `ExportSnippetPayload` | Export snippet request body |
| `ExportSnippetResponse` | Export snippet response (python, typescript, curl) |
| `ExportSnippets` | CamelCase export snippets |

---

## Architecture Overview

The browser loads the React SPA served by Vite. API calls go to `/api/*`, proxied by Vite to the FastAPI backend (`VITE_API_PROXY_TARGET`, default `http://localhost:8000`). FastAPI routers handle HTTP and delegate to services. Prompts, versions, runs, and outputs are persisted in SQLite via SQLAlchemy async sessions. Run execution flows through a LangGraph compiled graph (`dependencies.py`, `graph/`) that invokes provider classes (`providers/groq_provider.py`, `gemini_provider.py`, `cohere_provider.py`). After outputs are generated, `routers/runs.py` calls `scorer_service.score_output()` which uses DeepEval GEval with cross-model judges.

### System Architecture

```mermaid
graph LR
    Browser["Browser React SPA"]
    subgraph Frontend["frontend"]
        Pages["pages"]
        Services["services"]
        RunStore["runStore"]
    end
    subgraph API["backend FastAPI"]
        Routers["routers"]
        Graph["LangGraph"]
        SvcPrompts["prompts service"]
        SvcDatabase["database service"]
        SvcScorer["scorer service"]
        LLMFactory["llm factory"]
        Providers["providers"]
    end
    SQLite[("SQLite")]
    GroqAPI["Groq API"]
    GeminiAPI["Gemini API"]
    CohereAPI["Cohere API"]
    DeepEval["DeepEval GEval"]
    Browser --> Pages
    Pages --> Services
    Pages --> RunStore
    RunStore --> Services
    Services -->|HTTP /api| Routers
    Routers --> SvcPrompts
    Routers --> Graph
    Routers --> SvcDatabase
    Routers --> SvcScorer
    SvcPrompts --> SQLite
    Graph --> Providers
    Graph --> SvcDatabase
    SvcDatabase --> SQLite
    Providers --> LLMFactory
    LLMFactory --> GroqAPI
    LLMFactory --> GeminiAPI
    LLMFactory --> CohereAPI
    SvcScorer --> DeepEval
    SvcScorer --> GroqAPI
    SvcScorer --> GeminiAPI
```

### Prompt Execution Flow

```mermaid
sequenceDiagram
    actor User
    participant RunButton
    participant BuilderPage
    participant RunStore
    participant RunService
    participant FastAPI
    participant Graph
    participant Providers
    participant ExtAPI
    participant Scorer
    participant DB
    User->>RunButton: Click Run Prompt
    RunButton->>BuilderPage: handleRun
    BuilderPage->>RunStore: executeRun
    RunStore->>RunService: executeRun
    RunService->>FastAPI: POST /api/runs
    FastAPI->>Graph: invoke_run_graph
    Graph->>Graph: resolve variables
    par Parallel models
        Graph->>Providers: GroqProvider.run
        Providers->>ExtAPI: Groq API
        ExtAPI-->>Providers: output
    and
        Graph->>Providers: GeminiProvider.run
        Providers->>ExtAPI: Gemini API
        ExtAPI-->>Providers: output
    and
        Graph->>Providers: CohereProvider.run
        Providers->>ExtAPI: Cohere API
        ExtAPI-->>Providers: output
    end
    Graph->>DB: persist run and outputs
    Graph-->>FastAPI: run_id and outputs
    loop Each output
        FastAPI->>Scorer: score_output DeepEval
        Scorer->>ExtAPI: judge API
        ExtAPI-->>Scorer: scores
    end
    FastAPI-->>RunService: JSON response
    RunService-->>RunStore: outputs
    RunStore-->>BuilderPage: state update
    BuilderPage->>User: SideBySide OutputCards
```

### Component Dependencies

```mermaid
graph TD
    App["App.tsx"]
    Navbar["Navbar"]
    BuilderPage["BuilderPage"]
    LibraryPage["LibraryPage"]
    StatsPage["StatsPage"]
    PromptBuilder["PromptBuilder"]
    PromptEditor["PromptEditor"]
    VariablePanel["VariablePanel"]
    VersionList["VersionList"]
    VersionDiff["VersionDiff"]
    CodeSnippet["CodeSnippet"]
    ModelSelector["ModelSelector"]
    RunButton["RunButton"]
    SideBySide["SideBySide"]
    OutputCard["OutputCard"]
    Library["Library"]
    App --> Navbar
    App --> BuilderPage
    App --> LibraryPage
    App --> StatsPage
    BuilderPage --> PromptBuilder
    BuilderPage --> VersionList
    BuilderPage --> VersionDiff
    BuilderPage --> CodeSnippet
    BuilderPage --> ModelSelector
    BuilderPage --> RunButton
    BuilderPage --> SideBySide
    PromptBuilder --> PromptEditor
    PromptBuilder --> VariablePanel
    SideBySide --> OutputCard
    LibraryPage --> Library
```

### Database Schema

```mermaid
erDiagram
    PROMPTS {
        string id PK
        string name
        string category
        text description
        datetime created_at
        datetime updated_at
    }
    PROMPT_VERSIONS {
        string id PK
        string prompt_id FK
        int version_number
        string tag
        text system_prompt
        text human_prompt
        json variables
        datetime created_at
    }
    RUNS {
        string id PK
        string prompt_id FK
        string version_id FK
        json variable_values
        json models_used
        datetime created_at
    }
    OUTPUTS {
        string id PK
        string run_id FK
        string model_name
        text output_text
        int response_time_ms
        float manual_score
        float auto_score
        json score_breakdown
        datetime created_at
    }
    PROMPTS ||--o{ PROMPT_VERSIONS : has
    PROMPTS ||--o{ RUNS : has
    PROMPT_VERSIONS ||--o{ RUNS : version_of
    RUNS ||--o{ OUTPUTS : produces
```

---

## Free API Keys Setup

API keys are read from environment variables:

| Service | Env Variable | Read In | Default Model (env override) |
|---------|--------------|---------|------------------------------|
| Groq | `GROQ_API_KEY` | `scorer_service.py` (`GroqJudgeModel`), `llm_factory.py` (`ChatGroq`) | `GROQ_MODEL=llama-3.1-8b-instant` |
| Gemini | `GEMINI_API_KEY` | `scorer_service.py` (`GeminiJudgeModel`), `llm_factory.py` (`ChatGoogleGenerativeAI`) | `GEMINI_MODEL=gemini-2.5-flash-lite` |
| Cohere | `COHERE_API_KEY` | `llm_factory.py` (`ChatCohere`) | `COHERE_MODEL=command-r7b-12-2024` |

Judge models used for scoring (separate from run models):

| Constant | Value | File |
|----------|-------|------|
| `GROQ_JUDGE_MODEL` | `llama3-70b-8192` | `scorer_service.py` |
| `GEMINI_JUDGE_MODEL` | `gemini-1.5-flash` | `scorer_service.py` |

Free tier rate limits are not documented in the codebase. Verify current limits with each provider's documentation.

`.env` structure from `backend/.env.example`:

```env
GROQ_API_KEY=
GEMINI_API_KEY=
COHERE_API_KEY=
DATABASE_URL=sqlite+aiosqlite:///./data/promptsmith.db
ALLOWED_ORIGIN=http://localhost:5173

# Production model IDs (override as needed)
# Groq: https://console.groq.com/docs/models
GROQ_MODEL=llama-3.1-8b-instant
# Gemini: https://ai.google.dev/gemini-api/docs/models
GEMINI_MODEL=gemini-2.5-flash-lite
# Cohere: https://docs.cohere.com/docs/models
COHERE_MODEL=command-r7b-12-2024
```

---

## Prerequisites

| Requirement | Source |
|-------------|--------|
| Python 3.11 | `backend/Dockerfile` (`FROM python:3.11-slim`) |
| Node.js 20 | `docker-compose.yml` (`node:20-slim` for frontend service) |
| npm | Frontend and root `package.json` scripts |
| Docker & Docker Compose | `docker-compose.yml` (optional, for containerized setup) |
| API keys | `GROQ_API_KEY`, `GEMINI_API_KEY`, `COHERE_API_KEY` in `backend/.env` |

---

## Local Development Setup

Root `package.json` scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `concurrently "npm run start" "npm run api"` | Run frontend and API together |
| `start` | `cd frontend && npm run dev` | Start Vite dev server |
| `api` | `cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000` | Start FastAPI with reload |
| `test:e2e` | `playwright test` | Run Playwright E2E tests |

### Steps

1. Install frontend dependencies:

```bash
cd frontend
npm install
```

2. Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

3. Copy environment file and add API keys:

```bash
cp backend/.env.example backend/.env
```

4. Start both services from the project root:

```bash
npm run dev
```

- Frontend: Vite dev server (default port `5173` per `playwright.config.ts` and `ALLOWED_ORIGIN`)
- API: `http://0.0.0.0:8000` per root `package.json` `api` script
- Vite proxies `/api` to `VITE_API_PROXY_TARGET` (default `http://localhost:8000` per `vite.config.ts`)

### Docker Compose

From `docker-compose.yml`:

| Service | Image / Build | Ports | Volumes |
|---------|---------------|-------|---------|
| `api` | `build: ./backend` | `8000:8000` | `./data:/app/data` |
| `frontend` | `node:20-slim` | `5173:5173` | `./frontend:/app`, `/app/node_modules` |

```bash
docker compose up
```

Frontend `VITE_API_PROXY_TARGET` is set to `http://api:8000` inside Docker.

---

## API Reference

All routers are mounted under `/api` in `main.py`.

### Health

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| GET | `/api/health` | Health check | — | `{"status": "ok"}` |

### Prompts (`routers/prompts.py`, prefix `/prompts`)

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| POST | `/api/prompts` | Create prompt with version 1 | `CreatePromptRequest` | `CreatePromptResponse` (201) |
| GET | `/api/prompts` | List all prompts | — | `list[PromptResponse]` |
| GET | `/api/prompts/{prompt_id}` | Get prompt with latest version | — | `PromptDetailResponse` |
| GET | `/api/prompts/{prompt_id}/versions` | List versions for a prompt | — | `list[PromptVersionResponse]` |
| PUT | `/api/prompts/{prompt_id}/versions` | Save new version | `SaveVersionRequest` | `SaveVersionResponse` |
| PATCH | `/api/prompts/{prompt_id}/versions/{version_id}/tag` | Update version tag | `UpdateVersionTagRequest` | `PromptVersionResponse` |
| DELETE | `/api/prompts/{prompt_id}` | Delete prompt | — | 204 No Content |

**Example create request:**

```json
{
  "name": "Support Bot",
  "category": "support",
  "description": "",
  "system_prompt": "You are a {{role}} assistant.",
  "human_prompt": "Help {{customer}} with {{issue}}."
}
```

### Runs (`routers/runs.py`, prefix `/runs`)

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| POST | `/api/runs` | Execute prompt against selected models | `CreateRunRequest` | `CreateRunResponse` |
| GET | `/api/runs/{prompt_id}` | List runs for a prompt | — | `list[RunListItem]` |

**Example run request:**

```json
{
  "prompt_id": "uuid",
  "version_id": "uuid",
  "system_prompt": "You are a helpful assistant.",
  "human_prompt": "Say hello.",
  "variable_values": {},
  "models": ["groq"],
  "temperature": 0.7,
  "max_tokens": 1024
}
```

### Outputs (`routers/outputs.py`, prefix `/outputs`)

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| PATCH | `/api/outputs/{output_id}/score` | Set manual score (1–5) | `UpdateScoreRequest` | `UpdateScoreResponse` |

### Export (`routers/export.py`, prefix `/export`)

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| POST | `/api/export/snippet` | Generate code snippets | `ExportSnippetRequest` | `ExportSnippetResponse` |

### Test (`routers/test.py`, prefix `/test`)

| Method | Endpoint | Description | Request | Response |
|--------|----------|-------------|---------|----------|
| DELETE | `/api/test/reset` | Truncate all tables (only when `ENVIRONMENT=test`) | — | 204 No Content |

---

## Data Model

### Table: `prompts`

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `id` | String(36) | No (PK) | UUID default |
| `name` | String(255) | No | Prompt name |
| `category` | String(100) | No | Category (default `""`) |
| `description` | Text | No | Description (default `""`) |
| `created_at` | DateTime(timezone) | No | Server default `now()` |
| `updated_at` | DateTime(timezone) | No | Server default `now()`, on update |

### Table: `prompt_versions`

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `id` | String(36) | No (PK) | UUID default |
| `prompt_id` | String(36) | No | FK → `prompts.id` ON DELETE CASCADE |
| `version_number` | Integer | No | Version number |
| `tag` | String(100) | No | Tag (default `""`) |
| `system_prompt` | Text | No | System prompt text |
| `human_prompt` | Text | No | Human prompt text |
| `variables` | JSON | No | List of variable names |
| `created_at` | DateTime(timezone) | No | Server default `now()` |

### Table: `runs`

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `id` | String(36) | No (PK) | UUID default |
| `prompt_id` | String(36) | No | FK → `prompts.id` ON DELETE CASCADE |
| `version_id` | String(36) | No | FK → `prompt_versions.id` ON DELETE CASCADE |
| `variable_values` | JSON | No | Variable substitution map |
| `models_used` | JSON | No | List of model keys |
| `created_at` | DateTime(timezone) | No | Server default `now()` |

### Table: `outputs`

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `id` | String(36) | No (PK) | UUID default |
| `run_id` | String(36) | No | FK → `runs.id` ON DELETE CASCADE |
| `model_name` | String(100) | No | Provider key |
| `output_text` | Text | No | Model response text |
| `response_time_ms` | Integer | No | Response time in ms |
| `manual_score` | Float | Yes | User rating 1–5 |
| `auto_score` | Float | Yes | GEval overall score |
| `score_breakdown` | JSON | Yes | Relevance/clarity/completeness breakdown |
| `created_at` | DateTime(timezone) | No | Server default `now()` |

**Relationships:** `prompt_versions.prompt_id` → `prompts.id`; `runs.prompt_id` → `prompts.id`; `runs.version_id` → `prompt_versions.id`; `outputs.run_id` → `runs.id`. All foreign keys use `ON DELETE CASCADE`.

---

## Scoring System

Scoring is implemented in `backend/services/scorer_service.py`.

- **GEval** is imported from `deepeval.metrics` and used to measure three criteria against an `LLMTestCase` built from the combined system + human prompt (input) and model output (actual output).
- **Criteria** (defined as string constants in code):
  - **Relevance** — how directly the output addresses the prompt intent
  - **Clarity** — how clear and well-organized the output is
  - **Completeness** — whether the output covers all requested aspects
- **Score calculation:** Each GEval metric score is normalized to 0–10 via `_normalize_score(raw * 10.0)`. Overall score is the arithmetic mean of relevance, clarity, and completeness.
- **Cross-model judging:** `select_judge()` ensures a provider never scores its own output (docstring: *"Pick a cross-model judge so a provider never scores its own output."*).

| Output Model | Judge Model | Judge Implementation |
|--------------|-------------|----------------------|
| `groq` | `gemini-1.5-flash` | `GeminiJudgeModel` |
| `gemini` | `llama3-70b-8192` | `GroqJudgeModel` |
| `cohere` | `llama3-70b-8192` | `GroqJudgeModel` |
| (other / default) | `gemini-1.5-flash` | `GeminiJudgeModel` |

---

## Running Tests

### Backend

Configuration in `backend/pytest.ini`:

```ini
asyncio_mode = auto
testpaths = tests
addopts =
    --cov=services
    --cov=routers
    --cov-report=term-missing
    --cov-fail-under=100
```

| Test File | Coverage Area |
|-----------|---------------|
| `test_prompts.py` | Prompt CRUD, validation, versioning |
| `test_runs.py` | Run execution, scoring, output patching |
| `test_export.py` | Export snippet generation |
| `test_scorer.py` | GEval scorer, judge selection, normalization |
| `test_routers_unit.py` | Router helper functions |
| `test_services_coverage.py` | Database, export, LLM factory, prompts service |

```bash
cd backend
pytest
```

### Frontend (Playwright)

Config: `playwright.config.ts` at project root. Tests live in `frontend/tests/`.

| Spec File | Test Areas |
|-----------|------------|
| `prompt-builder.spec.ts` | Variable detection, saving, loading prompts |
| `model-runner.spec.ts` | Model selection, run execution, error cards |
| `scoring.spec.ts` | Auto/manual scoring, winner badge |
| `version-history.spec.ts` | Version list, restore, diff, stable tags |
| `export.spec.ts` | Export tabs, copy, download |
| `library.spec.ts` | Library empty state, search, filter, navigation |
| `navigation.spec.ts` | Routes and navbar links |
| `api-interception.spec.ts` | API error and slow-response handling |

```bash
npm run test:e2e
```

E2E setup starts a test FastAPI backend (`ENVIRONMENT=test`, port `8791` via `global-setup.ts`) and Vite dev server on port `5173`. Each test resets the database via `DELETE /api/test/reset`.

---

## Known Limitations

- **No authentication** — No auth, login, or session middleware exists in the frontend or backend.
- **SQLite database** — Default `DATABASE_URL` uses file-based SQLite (`sqlite+aiosqlite:///./data/promptsmith.db`). Not designed for high-concurrency production workloads.
- **Free-tier API dependencies** — Run and scoring features require external Groq, Gemini, and Cohere API keys. Rate limits are provider-defined and not encoded in this project.
- **Stats page** — `StatsPage` renders only a heading; `recharts` is a dependency but not used in `frontend/src/`.
- **Docker Compose** — Two-service setup (`api` + `frontend`) without horizontal scaling or load balancing.
- **Test reset endpoint** — `DELETE /api/test/reset` is only available when `ENVIRONMENT=test`.

---

## Project Structure

```
promptsmith/
├── package.json              — Root scripts (dev, test:e2e) and Playwright dependency
├── playwright.config.ts      — Playwright E2E configuration
├── global-setup.ts           — Starts test FastAPI backend for E2E
├── global-teardown.ts        — Stops test backend process
├── docker-compose.yml        — api + frontend Docker services
├── frontend/
│   ├── package.json          — Frontend dependencies and scripts
│   ├── vite.config.ts        — Vite config with /api proxy
│   ├── src/
│   │   ├── App.tsx           — Router and Navbar
│   │   ├── main.tsx          — React entry point
│   │   ├── pages/            — BuilderPage, LibraryPage, StatsPage
│   │   ├── components/       — UI components by feature area
│   │   ├── services/         — Axios API clients
│   │   ├── stores/           — Zustand runStore
│   │   ├── types/            — TypeScript interfaces
│   │   └── utils/            — variables.ts, diff.ts
│   └── tests/                — Playwright specs, page objects, helpers
└── backend/
    ├── main.py               — FastAPI app, CORS, router mounting
    ├── requirements.txt      — Python dependencies
    ├── Dockerfile            — API container image
    ├── .env.example          — Environment variable template
    ├── models/
    │   └── database.py       — SQLAlchemy models and engine
    ├── routers/              — HTTP route handlers
    ├── schemas/              — Pydantic request/response models
    ├── services/             — Business logic, scoring, export, prompts
    ├── providers/            — Groq, Gemini, Cohere provider classes
    ├── graph/                — LangGraph run orchestration
    ├── dependencies.py       — FastAPI dependencies (compiled graph)
    └── tests/                — Pytest test suite
```
