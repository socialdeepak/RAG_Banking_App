# Northstar RM Knowledge Desk

A local Streamlit demonstration of retrieval-augmented generation (RAG) for relationship-manager workflows. The interface searches synthetic banking guides, synthetic customer profiles, and fictional case records, then shows the evidence used for each answer.

> **Demonstration only:** all customer names, account details, workflow cases, rates, and policy content are synthetic. This application is not connected to a bank, customer system, credit bureau, or payment network. Do not enter real customer information or use its output to make lending decisions or promise service outcomes.

## What is included

- PDF, DOCX, CSV, and TXT ingestion from `data/`.
- Recursive text chunking and source metadata.
- OpenAI or Ollama embeddings, with an explicitly labeled feature-hash fallback for offline demonstrations.
- OpenAI or Ollama answer generation.
- Product-scoped retrieval, selectable fictional workbench cases, recent conversation context, and evidence/source review.
- Thirty seeded fictional loan profiles and 22 fictional relationship-manager case scenarios across five product types.
- Remote credit-card fraud lookup from a publicly hosted synthetic CSV loaded with `curl` at app startup and refreshable from the UI.

## Run locally

Use Python 3.11 as the conservative baseline in a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Install and start [Ollama](https://ollama.com/download), then pull the configured models:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Start the app:

```powershell
streamlit run app.py
```

Ollama must be available at `http://localhost:11434` by default. The chat model and embedding model are independently configurable in `.env`. If you use OpenAI instead, set `LLM_PROVIDER=openai`, `EMBEDDING_PROVIDER=openai`, and provide `OPENAI_API_KEY`. Keep `.env` private.

The main header provides an Ollama/OpenAI provider toggle. Chat and embedding model names are configured through `.env`; the OpenAI API key is read only from `.env` and is never displayed or requested in the UI.

### Model configuration

The default local configuration is stored in `.env`:

```dotenv
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
EMBEDDING_PROVIDER=ollama
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
# Optional for a hosted Ollama-compatible endpoint:
# OLLAMA_API_KEY=
```

For OpenAI, configure `OPENAI_API_KEY`, `OPENAI_CHAT_MODEL`, and `OPENAI_EMBEDDING_MODEL` in `.env`, then select OpenAI in the provider toggle. Ollama does not require an API key when it runs locally.

### Offline mode

Without an embedding provider, the app uses deterministic feature-hash vectors so the user interface and ingestion flow can still be explored. These vectors are **not semantic embeddings** and search relevance will be limited. Configure Ollama or OpenAI for meaningful semantic retrieval. The app does not silently represent the fallback as an AI embedding model.

## Project layout

```text
app.py                  Streamlit interface and startup orchestration
ingestion/              PDF, DOCX, CSV, and metadata readers
chunking/               Recursive chunking
embedding/              OpenAI, Ollama, and offline embedding backends
retrieval/              In-memory cosine search and product metadata filters
rag/                    Evidence prompt, answer provider, and source collection
database/               SQLite connection and fictional profile seeding
data/raw/               Synthetic guides, index, and case workbench CSV
```

## Data and source handling

- The sample education pricing PDF is explicitly illustrative; never quote it as a current market rate.
- The selected demo case is inserted into the prompt as additional synthetic evidence and appears in the source list.
- Product scope is an exact metadata filter. “All products” searches the full demo library.
- The local vector store is in-memory and rebuilt when the library changes or the app cache is cleared. SQLite stores only the seeded fictional loan profiles.
- RAG source files are signature-checked on app reruns. File size and modification timestamps detect changed, newly added, or removed documents and trigger a rebuild only when that signature changes. Use **Refresh RAG library** for an immediate rebuild.
- The remote credit-card CSV is refreshed every `REMOTE_DATA_REFRESH_MINUTES` (60 minutes by default) and can be refreshed immediately with **Refresh data**.
- `Architecturediagram.png` maps the running app: Streamlit UI → local and remote ingestion → SQLite seeding and signature-based RAG rebuilds → in-memory cosine retrieval → Ollama/OpenAI answer generation.
- The Credit-card compromise check downloads `credit_card_fraud_drift_2026.csv` with `curl` once when a browser session starts and can refresh it from the UI. Search by `customer_id`, `card_id`, or `transaction_id`. Results show fraud-labeled synthetic transactions only and are not real-time card-security decisions.

## Development

Install optional development tools from `requirements-dev.txt`. Run `pytest -q` and `ruff check .` before sharing code changes.

Use a loan product scope and ask a workflow question to narrow retrieval to the selected product.

## Before any real deployment

This repository is a prototype and is not production banking software. A real deployment would need, at minimum, bank-approved and versioned source content; identity and role-based authorization; per-customer access controls; encrypted managed storage; audit and retention policies; human review and approved disclosures; measured retrieval and answer evaluations; monitoring; dependency and secret management; and security, privacy, and regulatory review. A production vector database, durable ingestion pipeline, and approved model hosting must be selected for the institution's environment.
