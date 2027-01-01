import re

import requests

ALPHAFOLD_API = "https://alphafold.ebi.ac.uk/api/prediction"
ACCESSION_RE = re.compile(
    r"[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}"
)


def _plddt_band(score: float) -> str:
    """Translate a mean pLDDT value into the standard AlphaFold confidence band."""
    if score >= 90:
        return "very high confidence"
    if score >= 70:
        return "confident"
    if score >= 50:
        return "low confidence"
    return "very low confidence (likely disordered)"


def get_alphafold_structure(uniprot_accession: str) -> str:
    """Look up the AlphaFold DB predicted structure for a UniProt accession (for example P04637) and report mean pLDDT confidence, model version and download links."""
    accession = uniprot_accession.strip().upper()
    if not ACCESSION_RE.fullmatch(accession):
        return (
            f"Error: '{uniprot_accession}' is not a valid UniProt accession. "
            "Look up the accession with the UniProt tool first."
        )

    try:
        response = requests.get(f"{ALPHAFOLD_API}/{accession}", timeout=20)
        if response.status_code == 404:
            return f"No AlphaFold prediction found for UniProt accession {accession}."
        response.raise_for_status()

        entries = response.json()
        if isinstance(entries, dict):
            entries = [entries] if entries else []
        if not entries:
            return f"No AlphaFold prediction found for UniProt accession {accession}."

        entry = entries[0]
        lines = [
            f"AlphaFold Entry: {entry.get('entryId', 'N/A')}",
            f"UniProt Accession: {entry.get('uniprotAccession', accession)}",
            f"Gene: {entry.get('gene', 'N/A')}",
            f"Protein: {entry.get('uniprotDescription', 'N/A')}",
            f"Organism: {entry.get('organismScientificName', 'N/A')}",
            f"Model version: {entry.get('latestVersion', 'N/A')}",
        ]
        mean_plddt = entry.get("globalMetricValue")
        if isinstance(mean_plddt, (int, float)):
            lines.append(f"Mean pLDDT: {mean_plddt:.1f} ({_plddt_band(mean_plddt)})")
        else:
            lines.append("Mean pLDDT: not reported")
        for label, key in (("PDB file", "pdbUrl"), ("mmCIF file", "cifUrl")):
            if entry.get(key):
                lines.append(f"{label}: {entry[key]}")
        return "\n".join(lines)
    except Exception as e:
        return f"AlphaFold lookup failed: {e}"