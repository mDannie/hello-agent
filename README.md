[![CI](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml)

# Hello Agent (Bioinformatics LLM Agent)

A modular AI agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`), complete with automated GitHub Actions CI.

## Implemented Modules
- **Phase 0:** Project structure, `uv` environment, `README.md`, and GitHub Actions CI.
- **Phase 1 (Literature & Databases):** PubMed literature search (`Biopython Entrez`), UniProtKB protein lookup, and local Biomedical RAG retrieval.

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
   Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ENTREZ_EMAIL=your_email_here

   ```
4. **Run the agent & tests:**
   ```bash
   uv run hello-agent
   uv run pytest
   ```
