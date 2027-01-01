import json
from functools import lru_cache

import numpy as np
from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction
from scipy import stats
from sklearn.ensemble import RandomForestClassifier


def analyze_sequence(sequence: str) -> str:
    """Analyze a DNA sequence for length, GC content, reverse complement, and protein translation."""
    clean_seq = "".join(sequence.strip().upper().split())
    if not clean_seq or not set(clean_seq).issubset({"A", "T", "C", "G", "N"}):
        return "Invalid DNA sequence. Please provide characters from A, T, C, G, or N."

    seq_obj = Seq(clean_seq)
    length = len(seq_obj)
    gc_pct = gc_fraction(seq_obj) * 100
    rev_comp = str(seq_obj.reverse_complement())

    trimmed_len = length - (length % 3)
    translation = str(seq_obj[:trimmed_len].translate(to_stop=False)) if trimmed_len >= 3 else "Too short to translate"

    return (
        f"Sequence Length: {length} bp\n"
        f"GC Content: {gc_pct:.2f}%\n"
        f"Reverse Complement: {rev_comp}\n"
        f"Translation (Frame 1): {translation}"
    )


def analyze_differential_expression(expression_json: str) -> str:
    """Run an unadjusted Welch's t-test differential expression demo (no FDR correction) on JSON data."""
    try:
        data = json.loads(expression_json)
    except json.JSONDecodeError as e:
        return f"Invalid JSON input: {e}"

    results = []
    for gene, groups in data.items():
        tumor = np.array(groups.get("tumor", []), dtype=float)
        normal = np.array(groups.get("normal", []), dtype=float)

        if len(tumor) < 2 or len(normal) < 2:
            results.append(f"{gene}: Insufficient replicates (need >=2 per group).")
            continue

        mean_t = float(np.mean(tumor))
        mean_n = float(np.mean(normal))
        log2_fc = mean_t - mean_n
        _, p_val = stats.ttest_ind(tumor, normal, equal_var=False)

        direction = "UPREGULATED" if log2_fc > 0 else "DOWNREGULATED"
        results.append(
            f"{gene}: {direction} | log2FC={log2_fc:.2f} | "
            f"unadjusted p-value (Welch's t-test demo, no FDR)={float(p_val):.4e}"
        )

    return "\n".join(results) if results else "No gene expression records provided."


@lru_cache(maxsize=1)
def _get_pam50_demo_model() -> RandomForestClassifier:
    """Train and cache a cached PAM50-style demo classifier on synthetic reference distributions."""
    rng = np.random.default_rng(seed=42)
    # Synthetic reference centroids for [ESR1, PGR, ERBB2, MKI67]
    luminal_a = rng.normal(loc=[9.5, 8.5, 4.0, 3.0], scale=0.6, size=(30, 4))
    her2_enriched = rng.normal(loc=[3.5, 3.0, 10.5, 7.5], scale=0.6, size=(30, 4))
    basal_like = rng.normal(loc=[2.0, 1.8, 3.2, 9.8], scale=0.6, size=(30, 4))

    X = np.vstack([luminal_a, her2_enriched, basal_like])
    y = np.array(["Luminal A"] * 30 + ["HER2-enriched"] * 30 + ["Basal-like (TNBC)"] * 30)

    clf = RandomForestClassifier(n_estimators=50, random_state=42)
    clf.fit(X, y)
    return clf


def predict_cancer_subtype(esr1: float, pgr: float, erbb2: float, mki67: float) -> str:
    """Predict molecular breast cancer subtype using a cached PAM50-style demo classifier."""
    clf = _get_pam50_demo_model()
    sample = np.array([[esr1, pgr, erbb2, mki67]], dtype=float)
    pred = clf.predict(sample)[0]
    probs = clf.predict_proba(sample)[0]
    confidence = float(np.max(probs)) * 100

    return (
        f"Predicted Subtype: {pred} (Confidence: {confidence:.1f}%)\n"
        f"Model Note: PAM50-style demo classifier trained on synthetic reference distributions "
        f"(ESR1={esr1}, PGR={pgr}, ERBB2={erbb2}, MKI67={mki67})."
    )
