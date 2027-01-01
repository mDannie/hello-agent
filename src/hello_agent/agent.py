import functools
import logging
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from hello_agent.tools.embeddings import compare_protein_sequences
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
from hello_agent.tools.proteins import get_alphafold_structure

load_dotenv()
logging.getLogger("google_genai").setLevel(logging.ERROR)

SYSTEM_INSTRUCTION = """
You are a strict, evidence-grounded bioinformatics assistant.
1. ALWAYS use the provided tools to answer questions about DNA sequences, gene expression, cancer subtypes, proteins, protein structures, protein sequence embeddings, literature, or local knowledge base notes.
2. NEVER answer from memory or guess when a relevant tool exists.
3. Explicitly cite tool outputs using their exact labels (e.g., PMID, UniProt Accession IDs, DOC IDs, exact string `log2FC`, pLDDT scores, cosine similarity scores, and subtype names/confidence scores). Do not convert `log2FC` into LaTeX math formatting.
4. If a tool fails, returns an error, or finds no matching records, state that clearly and refuse to fabricate an answer.
5. For protein structure questions: if given a gene or protein name, first find its UniProt accession with the UniProt tool; if already given a candidate UniProt accession, call the AlphaFold tool directly with it.
6. Format responses in clean, concise plain text using simple numbered sections and hyphen bullets?do not use raw markdown asterisks (**), hashtags (###), or backticks.
"""


def get_system_status() -> str:
    """Check if the agent system and tools are operational."""
    return "All systems operational."


MODEL = "gemini-3.5-flash-lite"
TOOL_CALLS: list[str] = []


def _tracked(fn):
    """Wrap a tool so every call is recorded; lets evals verify the agent really used it."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        TOOL_CALLS.append(fn.__name__)
        return fn(*args, **kwargs)

    return wrapper


TOOLS = [
    _tracked(fn)
    for fn in (
        get_system_status,
        search_pubmed,
        fetch_uniprot_protein,
        query_biomedical_rag,
        analyze_sequence,
        analyze_differential_expression,
        predict_cancer_subtype,
        get_alphafold_structure,
        compare_protein_sequences,
    )
]




def format_clean(text: str) -> str:
    """Strip raw markdown symbols so terminal and script outputs render cleanly."""
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = text.replace("**", "").replace("`", "")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def run_agent(prompt: str, use_live: bool = True) -> str:
    if not use_live:
        return f"Mock Agent Response to: '{prompt}' | Status: {get_system_status()}"

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "ERROR: GEMINI_API_KEY is not set. Add it to your .env file."

    last_error = ""
    for attempt in range(3):
        try:
            client = genai.Client(api_key=api_key, http_options={"timeout": 60_000})
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    thinking_config=types.ThinkingConfig(thinking_level="MEDIUM"),
                    tools=TOOLS,
                ),
            )
            return format_clean(response.text) if response.text else "Empty response from model."
        except Exception as e:
            last_error = f"ERROR ({type(e).__name__}): {e}"
            if attempt < 2:
                time.sleep(2)
    return last_error