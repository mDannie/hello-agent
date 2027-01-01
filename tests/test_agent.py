from evals.run_evals import evaluate
from hello_agent.agent import run_agent


def test_hello_agent():
    result = run_agent("Ping", use_live=False)
    assert "Ping" in result or "operational" in result.lower()


def test_eval_pipeline_mock():
    score = evaluate(use_live=False)
    assert score == 100.0
