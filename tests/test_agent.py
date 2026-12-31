from hello_agent import run_agent

def test_hello_agent():
    result = run_agent("Ping", use_live=False)
    assert "Ping" in result or "operational" in result.lower()
