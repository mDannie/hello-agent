import functools
import json

import numpy as np
from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction
from scipy import stats
from sklearn.ensemble import RandomForestClassifier


def analyze_sequence(seq: str) -> str:
    """Analyze a DNA sequence: compute length, GC content (%), reverse complement, and protein translation."""
    cleaned = seq.strip().upper()
    if not cleaned:
        return "Error: Empty DNA sequence provided."

    valid_bases = set("ATCGN")
    if not set(cleaned).issubset(valid_bases):
        return (
            f"Error: Invalid characters in DNA sequence '{cleaned}'. "
            "Allowed bases: A, T, C, G, N."
        )

    dna_seq = Seq(cleaned)
    length = len(dna_seq)
    gc_percent = round(gc_fraction(dna_seq) * 100, 2)
    rev_comp = str(dna_seq.reverse_complement())

    trimmed_len = length - (length % 3)
    protein = (
        str(dna_seq[:trimmed_len].translate())
        if trimmed_len >= 3
        else "Sequence too short (<3 bp) for translation."
    )

    return (
        f"Sequence Length: {length} bp\n"
        f"GC Content: {gc_percent}%\n"
        f"Reverse Complement: {rev_comp}\n"
        f"Translation: {protein}"
    )


def analyze_differential_expression(expression_json: str) -> str:
    """Compute log2FC and unadjusted Welch's t-test p-value between tumor and normal expression arrays (demo tool)."""
    try:
        data = json.loads(expression_json)
        results = []
        for gene, groups in data.items():
            tumor = np.array(groups["tumor"], dtype=float)
            normal = np.array(groups["normal"], dtype=float)

            mean_tumor = np.mean(tumor) + 1e-6
            mean_normal = np.mean(normal) + 1e-6
            log2_fc = round(float(np.log2(mean_tumor / mean_normal)), 3)
            _, p_val = stats.ttest_ind(tumor, normal, equal_var=False)
            p_val_fmt = round(float(p_val), 5)

            status = "UNCHANGED"
            if abs(log2_fc) >= 1.0 and p_val_fmt < 0.05:
                status = "UPREGULATED" if log2_fc > 0 else "DOWNREGULATED"

            results.append(
                f"{gene}: log2FC={log2_fc}, unadjusted_p={p_val_fmt} ({status})"
            )

        return "\n".join(results) if results else "No gene expression data provided."
    except Exception as e:
        return f"Differential expression analysis failed: {e}"


@functools.lru_cache(maxsize=1)
def _get_pam50_demo_model() -> RandomForestClassifier:
    """Train and cache a lightweight PAM50-style demo classifier on synthetic centroids [ESR1, PGR, ERBB2, MKI67]."""
    rng = np.random.default_rng(42)
    luminal_a = rng.normal(loc=[9.5, 8.8, 4.2, 3.1], scale=0.6, size=(30, 4))
    her2_enriched = rng.normal(loc=[3.5, 2.8, 11.2, 7.5], scale=0.6, size=(30, 4))
    basal_like = rng.normal(loc=[2.1, 1.9, 3.0, 9.8], scale=0.6, size=(30, 4))

    X = np.vstack([luminal_a, her2_enriched, basal_like])
    y = ["Luminal A"] * 30 + ["HER2-enriched"] * 30 + ["Basal-like (TNBC)"] * 30

    clf = RandomForestClassifier(n_estimators=50, random_state=42)
    clf.fit(X, y)
    return clf


def predict_cancer_subtype(esr1: float, pgr: float, erbb2: float, mki67: float) -> str:
    """Predict breast cancer molecular subtype using a PAM50-style demo classifier from log2 expression of ESR1, PGR, ERBB2, and MKI67."""
    try:
        clf = _get_pam50_demo_model()
        sample = np.array([[esr1, pgr, erbb2, mki67]], dtype=float)
        pred = clf.predict(sample)[0]
        probs = clf.predict_proba(sample)[0]
        confidence = round(float(np.max(probs)) * 100, 1)

        return (
            f"Predicted Subtype (PAM50-style demo): {pred} (Confidence: {confidence}%)\n"
            f"Input Biomarkers (log2 expr): ESR1={esr1}, PGR={pgr}, ERBB2={erbb2}, MKI67={mki67}"
        )
    except Exception as e:
        return f"Subtype prediction failed: {e}"
