[![CI](https://github.com)](https://github.com)

# Hello Agent (Bioinformatics LLM Agent)

Modular bioinformatics agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`), verified by automated GitHub Actions CI and an evaluation benchmark.

## Demo

> *Demo GIF coming soon — record a terminal session running `uv run hello-agent` and embed `![Demo](assets/demo.gif)` here.*

## Architecture

```mermaid
flowchart LR
    U[User Prompt] --> A[Gemini Agent<br/>Strict Tool-Grounding]

    subgraph P1 [Phase 1: Literature & Databases]
        T1[PubMed Entrez]
        T2[UniProtKB API]
        T3[Biomedical RAG]
        KB[(Local KB JSON)]
        T1 -- Auto-index --> KB
        KB --> T3
    end

    subgraph P2 [Phase 2: Genomics & Transcriptomics]
        T4[Sequence Analysis]
        T5[Differential Expression]
        T6[TCGA Subtype Classifier]
    end

    subgraph P3_6 [Phases 3–6: Planned Modules]
        T7[Proteins: AlphaFold / ESM]
        T8[Drug Discovery: RDKit / ChEMBL]
        T9[SynBio: CRISPR / Primers]
        T10[Quantum: Qiskit / PennyLane]
    end

    A --> P1
    A --> P2
    A -. Planned .-> P3_6
```

## Evaluation Results

| Phase | Module | Tools Included | Eval Tasks | Score | Status |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Phase 0** | Core Agent, `uv`, CI | System status, strict grounding prompt | — | — | Complete |
| **Phase 1** | Literature & Databases | PubMed Entrez, UniProtKB, Self-Updating RAG | 5 | 100% (5/5) | Complete |
| **Phase 2** | Genomics & Transcriptomics | Sequence analysis, Differential expression, TCGA classifier | 4 | 100% (4/4) | In Progress |
| **Phase 3** | Proteins & Structure | AlphaFold DB lookup, ESM embeddings | — | — | Planned |
| **Phase 4** | Drug Discovery | RDKit, ChEMBL, ADMET property prediction | — | — | Planned |
| **Phase 5** | Synthetic Biology | CRISPR guide design, Primer design | — | — | Planned |
| **Phase 6** | Quantum Module | VQE ($H_2$, $LiH$) & Quantum Kernel vs. Classical Baseline | — | — | Planned |

## Setup & Run
1. **Clone the repository:**
   ```bash
   git clone https://github.com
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
