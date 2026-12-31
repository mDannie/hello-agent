import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def get_system_status() -> str:
    """A simple mock tool the agent can call."""
    return "All systems operational."

def run_agent(prompt: str, use_live: bool = True) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not use_live:
        return f"Mock Agent Response to: '{prompt}' | Status: {get_system_status()}"

    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={"tools": [get_system_status]},
    )
    return response.text

def main() -> None:
    print(run_agent("Check the system status and say hello."))

if __name__ == "__main__":
    main()
