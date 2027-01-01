# Changelog

## v0.3.2
- Cleaned up `pyproject.toml` metadata (`version = "0.3.2"`, real package description, removed personal email from `authors`)
- Moved `pytest` to `dev` dependencies, removed unused `pandas`, and declared direct dependencies (`numpy`, `scipy`)
- Updated `README.md` live benchmark note to report exact run variance (`13/13` latest, `12/13` prior) and added `.gitattributes` for consistent LF line endings

## v0.3.1
- Fixed `hello-agent` CLI entry point (`cli.py`) to forward command-line prompt arguments to `run_agent` instead of running a hardcoded query
- Silenced Hugging Face pooler initialization warning in `embeddings.py` (`add_pooling_layer=False`)
- Updated `README.md` Mermaid diagram, `13/13` benchmark table, and expanded 8-pair ESM-2 cosine similarity calibration table
- Committed latest `13/13` live evaluation run log

## v0.3.0
- Added AlphaFold DB structure metadata & pLDDT confidence lookup tool (`get_alphafold_structure`)
- Added optional ESM-2 (`facebook/esm2_t6_8M_UR50D`) protein sequence embedding comparison tool (`compare_protein_sequences`) under `--extra esm`
- Added mocked unit tests (`test_proteins.py`, `test_embeddings.py`), live evals (`EVAL-010`?`EVAL-013`), and ESM-2 similarity calibration table in `README.md`

## v0.2.0
- Offline evals now call tools directly (real checks instead of a mock string)
- Live evals verify that the expected tool was called; results saved to evals/results/
- UniProt lookup falls back to broader queries when a query errors

## v0.1.4
- Normalize gene queries for human UniProt lookups

## v0.1.0 - v0.1.3
- Phases 0-2: PubMed, UniProt, local keyword retrieval, genomics tools, CI, 9-task eval suite
- Test isolation for the local knowledge base; fail loudly on missing API key