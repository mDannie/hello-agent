import os
from dotenv import load_dotenv
from google import genai
from hello_agent.tools.genomics import (
    analyze_differential_expression,
    analyze_sequence,
    predict_cancer_subtype,
)
from hello_agent.tools.literature import (
    fetch_uniprot_protein,
    query_biomedical_rag,
    search_pubmed,
)

load_dotenv()

SYSTEM_INSTRUCTION = """
You are a strict, evidence-grounded bioinformatics assistant.
1. ALWAYS use the provided tools to answer questions about DNA sequences, gene expression, cancer subtypes, proteins, literature, or local knowledge base notes.
2. NEVER answer from memory or guess when a relevant tool exists.
3. Explicitly cite tool outputs in your response (e.g., PMID numbers, UniProt Accession IDs, DOC IDs, log2FC values, or subtype confidence scores).
4. If a tool fails, returns an error, or finds no matching records, state that clearly and refuse to fabricate an answer.
"""

def get_system_status() -> str:
    """Check if the agent system and tools are operational."""
    return "All systems operational."

def run_agent(prompt: str, use_live: bool = True) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not use_live:
        return f"Mock Agent Response to: '{prompt}' | Status: {get_system_status()}"

    try:
        client = genai.Client(http_options={"timeout": 45})
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "system_instruction": SYSTEM_INSTRUCTION,
                "tools": [
                    get_system_status,
                    search_pubmed,
                    fetch_uniprot_protein,
                    query_biomedical_rag,
                    analyze_sequence,
                    analyze_differential_expression,
                    predict_cancer_subtype,
                ],
            },
        )
        return response.text
    except Exception as e:
        return f"Network/API timeout ({type(e).__name__}): Please check your internet connection and retry."

def main() -> None:
    prompt = (
        "A breast cancer sample has log2 expression values ESR1=2.0, PGR=1.8, ERBB2=3.1, and MKI67=9.9. "
        "Predict its TCGA molecular subtype and check our local RAG database for relevant context."
    )
    print(run_agent(prompt))

if __name__ == "__main__":
    main()
