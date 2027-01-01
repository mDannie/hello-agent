import pytest

from hello_agent.tools import literature


@pytest.fixture(autouse=True)
def isolated_kb(tmp_path, monkeypatch):
    monkeypatch.setattr(literature, "KB_PATH", tmp_path / "kb.json")
    monkeypatch.setenv("ENTREZ_EMAIL", "test@example.com")
