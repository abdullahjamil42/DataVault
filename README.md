# DataVault: Multi-Agent Dataset Assistant

## Overview

DataVault is a production-ready, multi-agent AI platform for research dataset discovery, curation, and analytics. It features automated trend analysis, semantic search, data cleaning, and a modern API, all orchestrated with Docker and monitored with Prometheus and Grafana.

---

## Features

- **AI Agents**: Trend discovery, catalog management, scraping, cleaning, QA, and export
- **APIs**: 15+ REST endpoints for trends, curation, catalog, and chat
- **Integrations**: Kaggle, GitHub, HuggingFace
- **Semantic Search**: ChromaDB vector store, OpenAI embeddings, RAG chat
- **Monitoring**: Prometheus, Grafana, structured logging
- **Production Ready**: Docker Compose, health checks, retry logic, rate limiting, CI/CD

---

## Architecture

- **FastAPI** backend
- **Celery** for background tasks
- **PostgreSQL** for relational data
- **ChromaDB** for vector search
- **Redis** for caching and messaging
- **MinIO** for object storage
- **Prometheus & Grafana** for observability

---

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/abdullahjamil42/DataVault.git
   cd DataVault
   ```
2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```
3. **Start services**
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```
4. **Access services**
   - API Docs: http://localhost:8000/docs
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3000
   - Flower: http://localhost:5555

---

## Example API Usage

- **Trending datasets:**
  ```bash
  curl http://localhost:8000/api/v1/trends/datasets?limit=10
  ```
- **Semantic search:**
  ```bash
  curl -X POST http://localhost:8000/api/v1/catalog/search/semantic \
    -H "Content-Type: application/json" \
    -d '{"query": "computer vision datasets", "n_results": 5}'
  ```
- **Chat with assistant:**
  ```bash
  curl -X POST http://localhost:8000/api/v1/chat \
    -H "Content-Type: application/json" \
    -d '{"message": "What are good datasets for NLP?"}'
  ```

---

## Testing & Quality

- Run all tests: `pytest tests/ -v`
- Coverage: `pytest tests/ --cov=src --cov-report=html`
- Format: `black src tests`
- Lint: `ruff check src tests`
- Type check: `mypy src`

---

## Customization

- **LLM Provider**: `src/config/default.yaml`
- **Add agents**: `src/agents/`
- **Add integrations**: `src/integrations/`
- **Modify API**: `src/api/routes/`
- **Frontend**: See `frontend/`

---

## Documentation

- [Quick Start](docs/QUICKSTART.md)
- [Project Summary](docs/PROJECT_SUMMARY.md)
- API Docs: http://localhost:8000/docs

---

## License

MIT

---

**Built with:** FastAPI • LangChain • ChromaDB • PostgreSQL • Redis • Celery • Docker • Prometheus • Grafana

