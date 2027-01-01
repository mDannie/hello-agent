[![CI](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/mDannie/hello-agent/actions/workflows/ci.yml)

# Hello Agent (Bioinformatics LLM Agent)

Modular bioinformatics agent built with Python, `uv`, and the Google GenAI SDK (`gemini-3.5-flash-lite`), verified by automated GitHub Actions CI and an evaluation benchmark.

## Demo

> *Demo GIF coming soon — record a terminal session running `uv run hello-agent` and embed `![Demo](assets/demo.gif)` here.*

## Architecture

```mermaid
flowchart TB
    U[User Prompt] --> ORCH{Multi-Agent Orchestrator<br/><i>Later: Planner • Analyst • Critic</i>}
    ORCH --> A[Phase 0: Gemini Core Agent<br/><i>Strict Tool-Grounding • uv • CI</i>]

    subgraph P1 [Phase 1: Literature & Databases]
        T1[PubMed Entrez]
        T2[UniProtKB API]
        T3[Biomedical RAG]
        KB[(Self-Updating KB JSON)]
        T1 -- Auto-index --> KB
        KB --> T3
    end

    subgraph P2 [Phase 2: Genomics & Transcriptomics]
        T4[Sequence Analysis]
        T5[Differential Expression]
        T6[TCGA Subtype Classifier]
    end

    subgraph P3 [Phase 3: Proteins & Structure]
        T7[AlphaFold DB Lookup]
        T8[ESM Protein Embeddings]
    end

    subgraph P4 [Phase 4: Drug Discovery]
        T9[RDKit Descriptors]
        T10[ChEMBL Bioactivity]
        T11[ADMET Prediction]
    end

    subgraph P5 [Phase 5: Synthetic Biology]
        T12[CRISPR Guide Design]
        T13[PCR Primer Design]
    end

    subgraph P6 [Phase 6: Quantum Module]
        T14[VQE Solver: H₂ & LiH]
        T15[Quantum Kernel Classifier]
        T16[Classical ML Baseline]
        T15 <-- Honest Benchmark --> T16
    end

    subgraph FUT [Later Extensions]
        T17[Single-Cell Scanpy]
        T18[Metagenomics Profiling]
    end

    A --> P1
    A --> P2
    A --> P3
    A --> P4
    A --> P5
    A --> P6
    A -. Planned .-> FUT

    P1 & P2 & P3 & P4 & P5 & P6 --> R[Grounded Scientific Response<br/><i>+ Eval Suite & Kaggle Notebooks</i>]
```

## Evaluation Results

| Phase | Module | Tools Included | Eval Tasks | Score | Status |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Phase 0** | Core Agent, `uv`, CI | System status, strict grounding prompt | 1 | 100% (1/1) | Complete |
| **Phase 1** | Literature & Databases | PubMed Entrez, UniProtKB, Self-Updating RAG | 5 | 100% (5/5) | Complete |
| **Phase 2** | Genomics & Transcriptomics | Sequence analysis, Differential expression, TCGA classifier | 4 | 100% (4/4) | Complete |
| **Phase 3** | Proteins & Structure | AlphaFold DB lookup, ESM embeddings | 3 | 0% (0/3) | Planned |
| **Phase 4** | Drug Discovery | RDKit, ChEMBL, ADMET property prediction | 3 | 0% (0/3) | Planned |
| **Phase 5** | Synthetic Biology | CRISPR guide design, Primer design | 3 | 0% (0/3) | Planned |
| **Phase 6** | Quantum Module | VQE ($H_2$, $LiH$) & Quantum Kernel vs. Classical Baseline | 3 | 0% (0/3) | Planned |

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
