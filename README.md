# Hello Agent (Bioinformatics LLM Agent)

[![CI](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml)

Modular bioinformatics agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`), verified by automated GitHub Actions CI and an evaluation benchmark.

## Architecture

```mermaid
flowchart LR
    Prompt[User Prompt] --> Agent[Gemini Agent<br/>gemini-3.5-flash-lite]
    Agent --> PubMed[PubMed Entrez]
    Agent --> UniProt[UniProtKB REST API]
    Agent --> RAG[Keyword Retrieval]
    Agent --> Genomics[Genomics Tools<br/>Biopython · SciPy · PAM50 Demo RF]
    PubMed -->|Auto-Index| KB[(Local KB JSON)]
    KB --> RAG
```

## Evaluation Results

Evaluated against a 9-task bioinformatics benchmark covering DNA sequence analysis, differential expression, molecular subtype prediction, UniProt lookup, PubMed retrieval, and multi-tool orchestration:

| Mode | Model | Passed | Score | Status |
| :--- | :--- | :---: | :---: | :---: |
| **Live Evaluation** | `gemini-3.5-flash-lite` | **9 / 9** | **100.0%** | Complete |
| **Mock CI Pipeline** | Offline Mock | **9 / 9** | **100.0%** | Complete |

### Breakdown by Evaluation Case

| Eval ID | Category | Expected Evidence | Live Result |
| :--- | :--- | :--- | :---: |
| `EVAL-001` | Keyword Retrieval (`rag`) | `TP53`, `triple-negative` | PASS |
| `EVAL-002` | UniProt Lookup | `P04637` | PASS |
| `EVAL-003` | UniProt Lookup | `P38398`, `Homo sapiens` | PASS |
| `EVAL-004` | PubMed Search | `PMID` | PASS |
| `EVAL-005` | Multi-Tool Orchestration | `TP53`, `P04637` | PASS |
| `EVAL-006` | Sequence Analysis | `39`, `56.41` | PASS |
| `EVAL-007` | Sequence Translation | `ACGCAT`, `MR` | PASS |
| `EVAL-008` | Differential Expression | `UPREGULATED`, `log2FC` | PASS |
| `EVAL-009` | Subtype Classifier | `Basal-like` | PASS |

## Project Roadmap & Status

| Phase | Module | Tasks | Live Score | Status |
| :--- | :--- | :---: | :---: | :--- |
| **Phase 0** | Core Agent, `uv`, `ruff`, CI | — | — | Complete |
| **Phase 1** | Literature & Databases (PubMed, UniProt, Keyword Retrieval) | 5 | **100% (5/5)** | Complete |
| **Phase 2** | Genomics & Transcriptomics (Biopython, Welch's *t*-test, PAM50 Demo) | 4 | **100% (4/4)** | Complete |

## Capabilities & Tools

### Genomics Tools (`src/hello_agent/tools/genomics.py`)
* **`analyze_sequence`**: Computes sequence length, GC content (%), reverse complement, and protein translation via Biopython.
* **`analyze_differential_expression`**: Computes `log2FC` and **unadjusted** Welch's *t*-test *p*-values between tumor and normal expression arrays (demo tool without FDR correction).
* **`predict_cancer_subtype`**: **PAM50-style demo classifier** (`RandomForestClassifier` cached with `@lru_cache`) trained on synthetic centroids for `ESR1`, `PGR`, `ERBB2`, and `MKI67` (`Luminal A`, `HER2-enriched`, `Basal-like (TNBC)`).

### Literature & Knowledge Tools (`src/hello_agent/tools/literature.py`)
* **`search_pubmed`**: Queries live NCBI PubMed via `Bio.Entrez` and indexes retrieved abstracts into a local JSON knowledge base.
* **`fetch_uniprot_protein`**: Queries the live UniProtKB REST API (`rest.uniprot.org/uniprotkb/search`) for protein accessions, names, organisms, and functional annotations.
* **`query_biomedical_rag`**: Performs **keyword-overlap retrieval** across the local JSON knowledge base (`data/biomedical_kb.json`).

## Setup & Installation

1. **Install dependencies:**
   ```bash
   uv sync --dev
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env` and add your keys (never commit `.env` or personal emails):
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ENTREZ_EMAIL=your_email@example.com
   ```

## Usage

```bash
# Run a single query via CLI
uv run hello-agent "What is the UniProt accession and function of TP53?"

# Run linter, isolated unit tests, and offline mock evals
uv run ruff check .
uv run pytest
uv run python evals/run_evals.py --mock

# Run live evaluations against Gemini 3.5 Flash-Lite
uv run python evals/run_evals.py
```
