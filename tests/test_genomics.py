from hello_agent.tools.genomics import (
    analyze_differential_expression,
    analyze_sequence,
    predict_cancer_subtype,
)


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
