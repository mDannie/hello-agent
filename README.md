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
    Agent --> Genomics[Genomics Tools<br/>Biopython · SciPy · 4-Gene Demo RF]
    Agent --> AlphaFold[AlphaFold DB API]
    Agent --> ESM[ESM-2 Comparison<br/>optional extra]
    PubMed -->|Auto-Index| KB[(Local KB JSON)]
    KB --> RAG
```

## Evaluation Results

Evaluated against a 13-task bioinformatics benchmark (`evals/literature_evals.json`, `evals/genomics_evals.json`, and `evals/proteins_evals.json`) on `gemini-3.5-flash-lite` (latest live run **13/13** (2027-01-01); previous run **12/13**; all run logs committed in `evals/results/`

| Benchmark Suite | Eval IDs | Domain / Tools Tested | Live Result (`gemini-3.5-flash-lite`) |
| :--- | :--- | :--- | :---: |
| **Literature & Retrieval** | `EVAL-001` – `EVAL-005` | Keyword Retrieval, UniProt API, PubMed Entrez, Multi-tool | **5 / 5 (100.0%)** |
| **Genomics & Subtyping** | `EVAL-006` – `EVAL-009` | DNA GC/Translation, Differential Expression, 4-Gene Subtype Demo | **4 / 4 (100.0%)** |
| **Proteins & Structure** | `EVAL-010` – `EVAL-012` | AlphaFold lookup, UniProt-to-AlphaFold chaining, invalid accession handling | **3 / 3 (100.0%)** |
| **Protein Embeddings (optional)** | `EVAL-013` | ESM-2 sequence comparison (`--extra esm`) | **1 / 1 (100.0%)** |
| **Total Live Benchmark** | **`EVAL-001` - `EVAL-013`** | **All 8 Bioinformatics Tools** | **13 / 13 (100.0%)** |

*Live evals check both the expected keywords and that the expected tool was actually called. Each run is saved in `evals/results/`. CI runs 5 deterministic offline checks (genomics tools and local retrieval); the 8 network- or optional-extra-dependent evals run live (with `EVAL-013` skipped automatically when `--extra esm` is not installed).*

## Project Roadmap & Status

| Phase | Module | Tasks | Live Score | Status |
| :--- | :--- | :---: | :---: | :--- |
| **Phase 0** | Core Agent, `uv`, `ruff`, CI | — | — | Complete |
| **Phase 1** | Literature & Databases (PubMed, UniProt, Keyword Retrieval) | 5 | **100% (5/5)** | Complete |
| **Phase 2** | Genomics & Transcriptomics (Biopython, Welch's *t*-test, 4-Gene Demo) | 4 | **100% (4/4)** | Complete |
| **Phase 3a** | Proteins & Structure (AlphaFold DB lookup) | 3 | **100% (3/3)** | Complete |
| **Phase 3b** | Protein Sequence Embeddings (Optional ESM-2) | 1 | **100% (1/1)** | Complete |

## Capabilities & Tools

### Genomics Tools (`src/hello_agent/tools/genomics.py`)
* **`analyze_sequence`**: Computes sequence length, GC content (%), reverse complement, and protein translation via Biopython.
* **`analyze_differential_expression`**: Computes `log2FC` and **unadjusted** Welch's *t*-test *p*-values between tumor and normal expression arrays (demo tool without FDR correction).
* **`predict_cancer_subtype`**: **4-gene ER/PR/HER2/Ki67 subtype demo classifier** (`RandomForestClassifier` cached with `@lru_cache`) trained on synthetic centroids for `ESR1`, `PGR`, `ERBB2`, and `MKI67` (`Luminal A`, `HER2-enriched`, `Basal-like (TNBC)`).

### Literature & Knowledge Tools (`src/hello_agent/tools/literature.py`)
* **`search_pubmed`**: Queries live NCBI PubMed via `Bio.Entrez` and indexes retrieved abstracts into a local JSON knowledge base.
* **`fetch_uniprot_protein`**: Queries the live UniProtKB REST API (`rest.uniprot.org/uniprotkb/search`), prioritizing reviewed human (`organism_id:9606`) gene/accession matches.
* **`query_biomedical_rag`**: Performs **keyword-overlap retrieval** across the local JSON knowledge base (`data/biomedical_kb.json`).

### Protein Tools (`src/hello_agent/tools/proteins.py`)
* **`get_alphafold_structure`**: Queries the AlphaFold DB prediction API for a UniProt accession and reports mean pLDDT confidence, model version and download links. Structure files are not downloaded.

### Protein Embedding Tools (`src/hello_agent/tools/embeddings.py`)
* **`compare_protein_sequences`** *(optional `--extra esm`)*: Computes mean-pooled `facebook/esm2_t6_8M_UR50D` embedding cosine similarity between two protein sequences.

#### ESM-2 Cosine Similarity Reference Calibration (`facebook/esm2_t6_8M_UR50D`)
Because mean-pooled protein embeddings compress sequence-level signal, raw cosine similarities sit near `0.90-1.00` even for unrelated or shuffled sequences:

| Comparison Pair | Cosine Similarity | Category |
| :--- | :---: | :--- |
| Orthologs: Human p53 vs. Mouse p53 | **0.993** | Close vertebrate homologs |
| Paralogs: Human HBA1 vs. Human HBB | **0.988** | Globin family paralogs |
| Unrelated: Human p53 vs. Human Insulin | **0.919** | Unrelated proteins |
| Unrelated: Human p53 vs. Human Ubiquitin | **0.787** | Unrelated proteins |
| Unrelated: Human HBB vs. Human Insulin | **0.859** | Unrelated proteins |
| Unrelated: Human HBA1 vs. Ubiquitin | **0.770** | Unrelated proteins |
| Control: Human p53 vs. Shuffled p53 | **0.952** | Composition-matched control |
| Control: Human HBB vs. Shuffled HBB | **0.968** | Composition-matched control |

## Setup & Installation

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/mDannie/hello-agent.git
   cd hello-agent
   uv sync --dev
   # Optional: include --extra esm for local ESM-2 sequence comparison
   # uv sync --dev --extra esm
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

# Run linter, isolated unit tests, and pipeline smoke test
uv run ruff check .
uv run pytest
uv run python evals/run_evals.py --mock

# Run live evaluations against Gemini 3.5 Flash-Lite
uv run python evals/run_evals.py
```

