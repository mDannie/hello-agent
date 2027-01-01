import pytest

from hello_agent.tools import literature


@pytest.fixture(autouse=True)
def isolated_kb(tmp_path, monkeypatch):
    kb_file = tmp_path / "kb.json"
    monkeypatch.setattr(literature, "KB_PATH", kb_file)
    monkeypatch.setenv("BIOMEDICAL_KB_PATH", str(kb_file))
    monkeypatch.setenv("ENTREZ_EMAIL", "test@example.com")