from hello_agent.tools import embeddings


def test_rejects_invalid_characters():
    result = embeddings.compare_protein_sequences("ACD123", "ACDEFG")
    assert result.startswith("Error")


def test_rejects_empty_sequence():
    result = embeddings.compare_protein_sequences("", "ACDEFG")
    assert result.startswith("Error")