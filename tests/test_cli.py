from unittest.mock import patch

import pytest

from hello_agent import cli


def test_cli_forwards_prompt(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["hello-agent", "Check", "BRCA1", "AlphaFold"])
    with patch("hello_agent.cli.run_agent", return_value="Mocked BRCA1 pLDDT") as mock_run:
        cli.main()
    mock_run.assert_called_once_with("Check BRCA1 AlphaFold")
    assert "Mocked BRCA1 pLDDT" in capsys.readouterr().out


def test_cli_requires_prompt(monkeypatch):
    monkeypatch.setattr("sys.argv", ["hello-agent"])
    with pytest.raises(SystemExit):
        cli.main()
