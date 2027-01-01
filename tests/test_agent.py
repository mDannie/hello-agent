from evals.run_evals import evaluate


def test_offline_evals_pass():
    """Runs the deterministic offline evals (direct tool calls, no network)."""
    assert evaluate(use_live=False) == 100.0