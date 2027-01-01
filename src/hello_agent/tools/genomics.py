from Bio.Seq import Seq
from Bio.SeqUtils import gc_fraction

def analyze_sequence(seq: str) -> str:
    """Analyze a DNA sequence using Biopython: returns length, GC content (%), reverse complement, mRNA, and translated protein sequence."""
    cleaned = "".join(seq.split()).upper()
    if not cleaned:
        return "Error: Empty sequence provided."

    valid_bases = set("ATGCN")
    invalid = set(cleaned) - valid_bases
    if invalid:
        return f"Error: Invalid DNA bases found: {', '.join(sorted(invalid))}. Only A, T, G, C, and N are allowed."

    dna = Seq(cleaned)
    length = len(dna)
    gc_pct = round(gc_fraction(dna) * 100, 2)
    rev_comp = str(dna.reverse_complement())
    mrna = str(dna.transcribe())

    # Trim to nearest codon multiple for clean translation
    trimmed_len = length - (length % 3)
    protein = str(dna[:trimmed_len].translate()) if trimmed_len >= 3 else "Sequence too short (<3 bp) to translate."

    return (
        f"Length: {length} bp\n"
        f"GC Content: {gc_pct}%\n"
        f"Reverse Complement: {rev_comp}\n"
        f"mRNA Transcript: {mrna}\n"
        f"Translated Protein: {protein}"
    )
