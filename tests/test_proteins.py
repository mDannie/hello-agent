from unittest.mock import MagicMock, patch

from hello_agent.tools import proteins


def _fake_response(status=200, payload=None):
    resp = MagicMock()
    resp.status_code = status
    resp.json.return_value = payload if payload is not None else []
    return resp


@patch("hello_agent.tools.proteins.requests.get")
def test_alphafold_success(mock_get):
    mock_get.return_value = _fake_response(
        payload=[
            {
                "entryId": "AF-P04637-F1",
                "uniprotAccession": "P04637",
                "gene": "TP53",
                "uniprotDescription": "Cellular tumor antigen p53",
                "organismScientificName": "Homo sapiens",
                "latestVersion": 6,
                "globalMetricValue": 76.4,
                "pdbUrl": "https://alphafold.ebi.ac.uk/files/AF-P04637-F1-model_v6.pdb",
            }
        ]
    )
    result = proteins.get_alphafold_structure("p04637")
    assert "AF-P04637-F1" in result
    assert "Mean pLDDT: 76.4 (confident)" in result
    assert mock_get.call_args.args[0].endswith("/P04637")


@patch("hello_agent.tools.proteins.requests.get")
def test_alphafold_not_found(mock_get):
    mock_get.return_value = _fake_response(status=404, payload={})
    result = proteins.get_alphafold_structure("P04637")
    assert "No AlphaFold prediction" in result


def test_alphafold_rejects_gene_names():
    result = proteins.get_alphafold_structure("TP53")
    assert result.startswith("Error")


def test_plddt_bands():
    assert proteins._plddt_band(95) == "very high confidence"
    assert proteins._plddt_band(75) == "confident"
    assert proteins._plddt_band(60) == "low confidence"
    assert proteins._plddt_band(30).startswith("very low")