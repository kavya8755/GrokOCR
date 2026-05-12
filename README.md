# GrokOCR Intelligence Suite

Production-grade multimodal enterprise AI platform for OCR, multimodal document understanding, RAG, conversational AI, speech-to-text, and role-based enterprise agents (banking/finance/insurance/consulting/enterprise ops).

## What’s in this repo

This is a Kubernetes-ready monorepo with:

- **Backend (FastAPI microservices)**: API Gateway, Auth/RBAC, Documents, OCR, Multimodal Understanding, RAG, Chat (WebSocket + streaming), Speech (Whisper), Agent Orchestrator (LangGraph), Admin APIs.
- **Data**: PostgreSQL (system of record), Redis (sessions/memory/rate-limit), Qdrant (vector DB).
- **Async pipeline**: Celery workers for document processing and ingestion.
- **LLMs**:
  - **Grok API** as the primary conversational/reasoning model (streaming + tool-calling-ready).
  - **Qwen 3-VL** served via **vLLM** for multimodal reasoning on pages/images.
- **OCR**: olmOCR primary, with PaddleOCR and Tesseract fallbacks.
- **Frontend**: Next.js + TypeScript + Tailwind + shadcn/ui (Admin dashboard + role assistants).
- **Observability**: OpenTelemetry + Prometheus + Grafana + centralized logs.
- **Infra**: Docker Compose for local dev; Kubernetes manifests; Terraform skeleton; GitHub Actions CI.

## Quickstart (local dev)

### 1) Prereqs

- Docker Desktop
- Node.js 20+
- Python 3.11+

### 2) Configure environment

Copy env template and set keys:

```bash
cp .env.example .env
```

Required:
- `GROK_API_KEY`
- `GROK_BASE_URL` (OpenAI-compatible endpoint if applicable for your Grok gateway)

### 3) Run infra + services

```bash
docker compose up --build
```

Services:
- API Gateway: `http://localhost:8080`
- Auth: `http://localhost:8001`
- Chat: `http://localhost:8002`
- Docs: `http://localhost:8003`
- OCR: `http://localhost:8004`
- RAG: `http://localhost:8005`
- Speech: `http://localhost:8006`
- Agents: `http://localhost:8007`
- Qdrant: `http://localhost:6333`
- Postgres: `localhost:5432`
- Redis: `localhost:6379`

### 4) Open the web app

```bash
cd apps/web
npm install
npm run dev
```

Web: `http://localhost:3000`

## Architecture overview

### Service boundaries

- **api-gateway**: public entrypoint; request routing; rate limiting; auth token verification.
- **auth-service**: JWT issuance, RBAC, tenant/user management, audit trails.
- **doc-service**: uploads, storage, metadata, pipeline state machine.
- **ocr-service**: preprocessing + OCR execution; produces raw text + layout + per-page artifacts.
- **mm-service**: Qwen 3-VL reasoning on pages (tables/forms/invoices/handwriting/layout).
- **rag-service**: ingestion, chunking, embeddings, hybrid retrieval, reranking, citations.
- **chat-service**: streaming chat over WebSocket; tool calling; agent routing; memory/state.
- **speech-service**: Whisper large-v3 STT (batch and streaming).
- **agents-service**: enterprise agent framework (HR/IT/Treasury/Credit/Investment/Sales/Compliance).

### Data model (high level)

- PostgreSQL: tenants, users, roles, permissions, documents, pages, ocr_results, extractions, conversations, messages, tool_calls, audits.
- Redis: session state, conversation summaries, short-term memory, rate-limit counters, Celery broker/backing.
- Qdrant: document/page chunks embeddings + metadata for retrieval + citations.

## Docs

- API docs: each service exposes `/docs` (OpenAPI/Swagger) when running.
- Deployment: see `infra/k8s/` and `infra/terraform/`.

## Security

- JWT + RBAC middleware
- audit logging
- encryption-at-rest hooks (pluggable) + secure object storage abstraction
- secrets via env + Terraform/K8s secret templates

---

This repo is designed to be extended: plug in your enterprise identity provider (OIDC/SAML), object storage (S3/GCS/Azure), and on-prem GPU inference nodes for vLLM/Qwen and Whisper.

