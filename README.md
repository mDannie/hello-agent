# hello-agent

An evidence-grounded bioinformatics AI agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`).

## Benchmark & Evaluation Results

Evaluated against a 9-task bioinformatics benchmark covering DNA sequence analysis, differential expression, molecular subtype prediction, UniProt lookup, PubMed retrieval, and multi-tool orchestration:

| Mode | Model | Score | Status |
| :--- | :--- | :--- | :--- |
| **Live Evaluation** | `gemini-3.5-flash-lite` | **9/9 (100.0%)** | Passing |
| **Mock CI Pipeline** | Offline Mock | **9/9 (100.0%)** | Passing |

## Project Roadmap & Status

* **Phase 0 â€” Project & CI Setup:** Complete (`uv`, `ruff`, `pytest`, GitHub Actions CI)
* **Phase 1 â€” Genomics & Literature Tools:** Complete (Live evals passing at 100%)
* **Phase 2 â€” Multi-Tool Orchestration & Evals:** Complete (Live & mock eval suites passing)

## Capabilities & Tools

### Genomics Tools (`src/hello_agent/tools/genomics.py`)
* **`analyze_sequence`**: Computes sequence length, GC content (%), reverse complement, and 6-frame/trimmed protein translation via Biopython.
* **`analyze_differential_expression`**: Computes $\log_2\text{FC}$ and **unadjusted** Welch's $t$-test $p$-values between tumor and normal expression arrays (demo tool without FDR correction).
* **`predict_cancer_subtype`**: **PAM50-style demo classifier** (`RandomForestClassifier` cached with `@lru_cache`) trained on synthetic centroids for `ESR1`, `PGR`, `ERBB2`, and `MKI67` (`Luminal A`, `HER2-enriched`, `Basal-like (TNBC)`).

### Literature & Knowledge Tools (`src/hello_agent/tools/literature.py`)
* **`search_pubmed`**: Queries live NCBI PubMed via `Bio.Entrez` and indexes retrieved abstracts into a local JSON knowledge base.
* **`fetch_uniprot_protein`**: Queries the live UniProtKB REST API (`https://rest.uniprot.org/uniprotkb/search`) for protein accessions, names, organisms, and functional annotations.
* **`query_biomedical_rag`**: Performs **keyword-overlap retrieval** across the local JSON knowledge base (`data/biomedical_kb.json`).

## Setup & Installation

### 1. Prerequisites
* Python 3.11+
* [`uv`](https://astral.sh) package manager

### 2. Install Dependencies
```bash
uv sync --dev
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and add your credentials (never commit `.env` or personal emails):
```env
GEMINI_API_KEY=your_gemini_api_key_here
ENTREZ_EMAIL=your_email@example.com
```

## Usage

### Run a Single Query via CLI
```bash
uv run hello-agent "What is the UniProt accession and function of TP53?"
```

### Run Linter, Unit Tests, and Evaluations
```bash
# Lint with Ruff
uv run ruff check .

# Run isolated unit tests
uv run pytest

# Run offline mock evaluations (used in CI)
uv run python evals/run_evals.py --mock

# Run live evaluations against Gemini 3.5 Flash-Lite
uv run python evals/run_evals.py
```

