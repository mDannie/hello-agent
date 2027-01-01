import json
import os
import re
from pathlib import Path

import requests
from Bio import Entrez

KB_PATH = Path("data/biomedical_kb.json")

DEFAULT_KB = [
    {
        "id": "DOC-001",
        "topic": "TP53 and Breast Cancer",
        "content": (
            "TP53 is the most frequently mutated gene in human breast cancer, "
            "especially in triple-negative breast cancer (TNBC), where somatic "
            "mutations occur in over 80% of cases."
        ),
    }
]


def _resolve_kb_path(kb_path: Path | None = None) -> Path:
    if kb_path is not None:
        return kb_path
    env_path = os.getenv("BIOMEDICAL_KB_PATH")
    return Path(env_path) if env_path else KB_PATH


def _configure_entrez() -> str | None:
    email = os.getenv("ENTREZ_EMAIL")
    if not email:
        return "Error: ENTREZ_EMAIL environment variable is not set."
    Entrez.email = email
    return None


def _load_kb(kb_path: Path | None = None) -> list[dict]:
    target = _resolve_kb_path(kb_path)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(DEFAULT_KB, indent=2), encoding="utf-8")
        return list(DEFAULT_KB)
    return json.loads(target.read_text(encoding="utf-8-sig"))


def _save_to_kb(pmid: str, title: str, abstract: str, kb_path: Path | None = None) -> None:
    target = _resolve_kb_path(kb_path)
    kb = _load_kb(target)
    doc_id = f"PMID-{pmid}"
    if any(doc["id"] == doc_id for doc in kb):
        return
    kb.append({"id": doc_id, "topic": title, "content": abstract})
    target.write_text(json.dumps(kb, indent=2), encoding="utf-8")


def search_pubmed(query: str, max_results: int = 3) -> str:
    """Search live NCBI PubMed for literature and index abstracts into the local keyword knowledge base."""
    err = _configure_entrez()
    if err:
        return err

    try:
        search_handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
        search_results = Entrez.read(search_handle)
        search_handle.close()

        pmids = search_results.get("IdList", [])
        if not pmids:
            return f"No PubMed articles found for query: '{query}'."

        fetch_handle = Entrez.efetch(
            db="pubmed", id=",".join(pmids), rettype="abstract", retmode="xml"
        )
        records = Entrez.read(fetch_handle)
        fetch_handle.close()

        articles = []
        for article in records.get("PubmedArticle", []):
            medline = article["MedlineCitation"]
            pmid = str(medline["PMID"])
            title = str(medline["Article"].get("ArticleTitle", "No title"))
            abstract_list = medline["Article"].get("Abstract", {}).get("AbstractText", [])
            abstract = (
                " ".join(str(part) for part in abstract_list)
                if abstract_list
                else "No abstract available."
            )

            _save_to_kb(pmid, title, abstract)
            articles.append(f"PMID: {pmid} | Title: {title}\nAbstract: {abstract[:350]}...")

        return "\n\n".join(articles)
    except Exception as e:
        return f"PubMed search failed: {e}"


def fetch_uniprot_protein(query: str) -> str:
    """Query the live UniProtKB REST API for a protein, prioritizing reviewed human gene/accession matches."""
    url = "https://rest.uniprot.org/uniprotkb/search"
    cleaned = query.strip()
    is_accession = bool(
        re.fullmatch(
            r"[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}",
            cleaned,
            re.IGNORECASE,
        )
    )

    if is_accession:
        targeted_queries = [f"accession:{cleaned.upper()}"]
    else:
        gene_candidate = re.sub(
            r"\b(human|homo sapiens|protein|gene)\b", "", cleaned, flags=re.IGNORECASE
        ).strip()
        targeted_queries = [
            f"gene_exact:{gene_candidate} AND organism_id:9606 AND reviewed:true",
            f"({cleaned}) AND organism_id:9606 AND reviewed:true",
            cleaned,
        ]

    try:
        results = []
        last_error = None
        for q in targeted_queries:
            try:
                response = requests.get(
                    url,
                    params={"query": q, "format": "json", "size": 1},
                    timeout=15,
                )
                response.raise_for_status()
            except requests.RequestException as exc:
                last_error = exc
                continue
            results = response.json().get("results", [])
            if results:
                break

        if not results:
            if last_error is not None:
                raise last_error
            return f"No UniProt entry found for '{query}'."

        entry = results[0]
        accession = entry.get("primaryAccession", "N/A")
        protein_name = (
            entry.get("proteinDescription", {})
            .get("recommendedName", {})
            .get("fullName", {})
            .get("value", "Unknown protein")
        )
        organism = entry.get("organism", {}).get("scientificName", "Unknown organism")

        function_text = "No functional description available."
        for comment in entry.get("comments", []):
            if comment.get("commentType") == "FUNCTION":
                texts = comment.get("texts", [])
                if texts:
                    function_text = texts[0].get("value", function_text)
                    break

        return (
            f"UniProt Accession: {accession}\n"
            f"Protein: {protein_name}\n"
            f"Organism: {organism}\n"
            f"Function: {function_text}"
        )
    except Exception as e:
        return f"UniProt lookup failed: {e}"


def query_biomedical_rag(question: str) -> str:
    """Search the local biomedical knowledge base via keyword-overlap retrieval."""
    kb = _load_kb()
    keywords = {word.lower().strip("?,.") for word in question.split() if len(word) > 2}
    scored_docs = []

    for doc in kb:
        text = f"{doc['topic']} {doc['content']}".lower()
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scored_docs.append((score, doc))

    if not scored_docs:
        return (
            "No matching documents found in the local knowledge base. "
            "Try searching PubMed first to populate it."
        )

    scored_docs.sort(key=lambda x: x[0], reverse=True)
    top_docs = [
        f"[{doc['id']}] {doc['topic']}: {doc['content'][:400]}"
        for _, doc in scored_docs[:3]
    ]
    return "\n\n".join(top_docs)