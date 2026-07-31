# AI Agent Factory v2 — FastAPI + SQLAlchemy + MySQL

A backend system (AI Agent Factory v2) built with **FastAPI**, **SQLAlchemy** (configured for **MySQL**), **Pydantic v2**, **LangChain/LangGraph**, **ChromaDB** for vector store/RAG, Server-Sent Events (SSE) telemetry, and WebSockets for Human-In-The-Loop (HITL) execution.

---

## 🚀 Quickstart & Setup

### 1. Requirements & Dependencies
Ensure Python 3.10+ is installed. Install all required dependencies:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env` or edit `.env` directly to configure your MySQL connection credentials:

```ini
# Application Settings
APP_NAME="AI Agent Factory v2"
DEBUG=True
API_V1_STR="/api/v1"

# MySQL Database Credentials (Configure your original credentials here)
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=ai_agent_factory
DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/ai_agent_factory

# Security / JWT Configuration
JWT_SECRET=super_secret_jwt_key_change_me_in_production_123456789
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# LLM / OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Local Storage Paths
DATA_ROOT=./data
CHROMA_PERSIST_DIR=./data/chroma_db
```

### 3. Run Database Initialization & Server

Start the FastAPI application using Uvicorn:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Upon application startup, SQLAlchemy automatically creates all database tables (`users`, `projects`, `documents`, `patterns`, `workflow_runs`, `project_tasks`, `token_usages`) in your MySQL database and seeds canonical agentic design patterns into the Knowledge Base.

---

## 📖 API Documentation & Swagger UI

Once the server is running, explore and test the endpoints via Swagger UI:
- **Interactive Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc UI**: `http://127.0.0.1:8000/redoc`
- **Health Check**: `http://127.0.0.1:8000/health`

---

## 🛠️ Architecture & Core Components

1. **Authentication (`/api/v1/auth`)**:
   - `POST /register`: Register user account.
   - `POST /login`: Generate JWT access token.
   - `GET /me`: Get authenticated user profile.

2. **Project Management (`/api/v1/projects`)**:
   - Project lifecycle (`draft` → `ready` → `running` → `archived`).

3. **Document Ingestion & RAG (`/api/v1/projects/{project_id}/documents`)**:
   - Upload PDF, DOCX, TXT, or MD documents.
   - Automatic sha256 hash checking, heading-aware chunking, and ChromaDB vector indexing.

4. **Agentic Pattern KB (`/api/v1/patterns`)**:
   - Pre-seeded canonical patterns (ReAct, Reflection, Planner-Executor, Multi-Agent Debate, Router, RAG, Tool-Use, Hierarchical, Critic-Refine, Map-Reduce).

5. **Workflows (`/api/v1/projects/{project_id}/workflows`)**:
   - **Workflow 1 (Requirements Gathering)**: `POST /requirements`
   - **Workflow 2 (Combined Planning)**: `POST /planning`
   - **Workflow 3 (Code Generation)**: `POST /codegen`
   - **Token & Cost Tracking**: `GET /runs/{run_id}/usage`

6. **Telemetry & HITL Channels**:
   - **SSE Telemetry**: `GET /api/v1/runs/{run_id}/events`
   - **HITL WebSocket**: `ws://127.0.0.1:8000/api/v1/runs/{run_id}/hitl`

---

## 🧪 Testing

Run tests using Pytest:

```bash
pytest
```
