[![CI](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml)

# Hello Agent (Bioinformatics LLM Agent)

Modular bioinformatics agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`), verified by automated GitHub Actions CI and an evaluation benchmark.

## Architecture

```mermaid
flowchart LR
    U[User Prompt] --> A[Gemini Agent]
    A --> T1[PubMed Entrez]
    A --> T2[UniProtKB API]
    A --> T3[Biomedical RAG]
    T1 -- Auto-index --> KB[(Local KB JSON)]
    KB --> T3
```

## Evaluation Results

| Phase | Module | Tasks | Score | Status |
| :--- | :--- | :---: | :---: | :--- |
| **Phase 0** | Core Agent, `uv`, CI | — | — | Complete |
| **Phase 1** | Literature & Databases (PubMed, UniProt, RAG) | 5 | 100% (5/5) | Complete |
| **Phase 2** | Genomics & Transcriptomics | — | — | Planned |

## Setup & Run
1. **Clone the repository:**
   ```bash
   git clone https://github.com/mDannie/hello-agent.git
   cd hello-agent
   ```
2. **Install dependencies:**
   ```bash
   uv sync
   ```
3. **Configure environment variables:**
   Copy `.env.example` to `.env` in the project root and add your credentials:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ENTREZ_EMAIL=your_email_here
   ```
4. **Run the agent, tests, and evals:**
   ```bash
   uv run hello-agent
   uv run pytest
   uv run python evals/run_evals.py --mock
   ```
