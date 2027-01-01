from evals.run_evals import evaluate
from hello_agent import run_agent
from hello_agent.tools.genomics import (
    analyze_differential_expression,
    analyze_sequence,
    predict_cancer_subtype,
)
from hello_agent.tools.literature import query_biomedical_rag

def test_hello_agent():
    result = run_agent("Ping", use_live=False)
    assert "Ping" in result or "operational" in result.lower()

def test_biomedical_rag():
    result = query_biomedical_rag("What role does TP53 play in breast cancer?")
    assert "DOC-001" in result
    assert "triple-negative breast cancer" in result.lower()

def test_analyze_sequence():
    result = analyze_sequence("ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    assert "39 bp" in result
    assert "56.41%" in result

def test_differential_expression():
    payload = '{"ERBB2": {"tumor": [11.2, 11.5, 11.0], "normal": [4.0, 4.2, 4.1]}}'
    result = analyze_differential_expression(payload)
    assert "UPREGULATED" in result

def test_tcga_subtype_prediction():
    result = predict_cancer_subtype(esr1=2.0, pgr=1.8, erbb2=3.1, mki67=9.9)
    assert "Basal-like (TNBC)" in result

def test_eval_pipeline_mock():
    score = evaluate(use_live=False)
    assert score == 100.0