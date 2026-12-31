import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def get_system_status() -> str:
    """A simple mock tool the agent can call."""
    return "All systems operational."

def run_agent(prompt: str) -> str:
    if not os.getenv("GEMINI_API_KEY"):
        return f"Mock Agent Response to: '{prompt}' | Status: {get_system_status()}"

    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"tools": [get_system_status]},
    )
    return response.text

def main() -> None:
    print(run_agent("Check the system status and say hello."))

if __name__ == "__main__":
    main()
