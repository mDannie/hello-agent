# hello-agent

A tool-grounded bioinformatics AI agent built with Python, `uv`, Biopython, scikit-learn, and the Google GenAI SDK (`gemini-3.5-flash-lite`).

![Demo](assets/demo.gif)

## Live Evaluation Results

| Eval Suite | Cases | Live Score (`gemini-3.5-flash-lite`) | Offline Mock Check |
| :--- | :---: | :---: | :---: |
| Genomics & Literature (`evals/run_evals.py`) | 9 | **9/9 (100.0%)** | **9/9 (100.0%)** |

## Roadmap & Status

| Phase | Scope | Status |
| :--- | :--- | :---: |
| **Phase 0** | Repo structure, `uv` setup, CLI, unit tests, GitHub Actions CI | Complete |
| **Phase 1** | Live PubMed search, UniProtKB REST lookup, self-updating local keyword KB | Complete |
| **Phase 2** | DNA sequence analysis, unadjusted Welch's t-test DE demo, PAM50-style subtype demo classifier | Complete |
| **Phase 3** | PDB/mmCIF 3D protein structure parsing & secondary structure analysis | Planned |

## Quickstart

1. **Install dependencies:**
   ```bash
   uv sync --all-extras --dev
   ```
2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Add GEMINI_API_KEY and ENTREZ_EMAIL to .env
   ```
3. **Run the interactive CLI:**
   ```bash
   uv run hello-agent
   ```
4. **Run tests & evaluations:**
   ```bash
   uv run pytest
   uv run python evals/run_evals.py
   ```
