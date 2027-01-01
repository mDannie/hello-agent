from functools import lru_cache

MODEL_NAME = "facebook/esm2_t6_8M_UR50D"
VALID_AMINO_ACIDS = set("ACDEFGHIKLMNPQRSTVWY")


@lru_cache(maxsize=1)
def _load_esm():
    """Load the ESM-2 model once (optional dependency, imported lazily)."""
    from transformers import AutoModel, AutoTokenizer
    from transformers.utils import logging as hf_logging

    hf_logging.set_verbosity_error()

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME, add_pooling_layer=False)
    model.eval()
    return tokenizer, model


def _embed(sequence: str):
    import torch

    tokenizer, model = _load_esm()
    inputs = tokenizer(sequence, return_tensors="pt", truncation=True, max_length=1022)
    with torch.no_grad():
        hidden = model(**inputs).last_hidden_state[0]
    # Drop the start and end tokens, then average over residues.
    return hidden[1:-1].mean(dim=0)


def compare_protein_sequences(sequence_a: str, sequence_b: str) -> str:
    """Compare two protein sequences (single-letter amino acids) using ESM-2 embeddings and report cosine similarity."""
    cleaned = []
    for seq in (sequence_a, sequence_b):
        s = "".join(seq.split()).upper()
        if not s or not set(s) <= VALID_AMINO_ACIDS:
            return "Error: sequences must use only the 20 standard amino-acid letters."
        cleaned.append(s)

    try:
        import torch

        emb_a, emb_b = _embed(cleaned[0]), _embed(cleaned[1])
        similarity = torch.nn.functional.cosine_similarity(emb_a, emb_b, dim=0).item()
    except ImportError:
        return "ESM comparison unavailable: install the optional extra with: uv sync --extra esm"
    except Exception as e:
        return f"Protein comparison failed: {e}"

    return (
        f"ESM-2 ({MODEL_NAME}) embedding cosine similarity: {similarity:.3f}\n"
        f"Lengths: {len(cleaned[0])} aa vs {len(cleaned[1])} aa\n"
        "Note: a similarity score is a rough signal, not proof of shared function."
    )