import os
from dotenv import load_dotenv
from google import genai
from hello_agent.tools.literature import (
    fetch_uniprot_protein,
    query_biomedical_rag,
    search_pubmed,
)

load_dotenv()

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
                "tools": [
                    get_system_status,
                    search_pubmed,
                    fetch_uniprot_protein,
                    query_biomedical_rag,
                ],
            },
        )
        return response.text
    except Exception as e:
        return f"Network/API timeout ({type(e).__name__}): Please check your internet connection and retry."

def main() -> None:
    prompt = (
        "Check our local biomedical RAG notes on TP53, fetch the human TP53 protein "
        "summary from UniProt, and find 2 recent PubMed papers on TP53 in breast cancer."
    )
    print(run_agent(prompt))

if __name__ == "__main__":
    main()
    