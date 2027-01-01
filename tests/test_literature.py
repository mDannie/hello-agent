from unittest.mock import MagicMock, patch

import requests

from hello_agent.tools import literature


def test_query_biomedical_rag_default():
    result = literature.query_biomedical_rag("What gene is mutated in triple-negative breast cancer?")
    assert "TP53" in result
    assert "DOC-001" in result


@patch("hello_agent.tools.literature.Entrez.efetch")
@patch("hello_agent.tools.literature.Entrez.esearch")
def test_search_pubmed_mocked(mock_esearch, mock_efetch):
    mock_esearch.return_value = MagicMock()
    mock_efetch.return_value = MagicMock()

    with patch("hello_agent.tools.literature.Entrez.read") as mock_read:
        mock_read.side_effect = [
            {"IdList": ["12345678"]},
            {
                "PubmedArticle": [
                    {
                        "MedlineCitation": {
                            "PMID": "12345678",
                            "Article": {
                                "ArticleTitle": "Sample BRCA1 Study",
                                "Abstract": {"AbstractText": ["BRCA1 repairs double-strand DNA breaks."]},
                            },
                        }
                    }
                ]
            },
        ]
        result = literature.search_pubmed("BRCA1")

    assert "12345678" in result
    assert "Sample BRCA1 Study" in result


def _fake_uniprot_response():
    resp = MagicMock()
    resp.json.return_value = {
        "results": [
            {
                "primaryAccession": "P04637",
                "proteinDescription": {
                    "recommendedName": {"fullName": {"value": "Cellular tumor antigen p53"}}
                },
                "organism": {"scientificName": "Homo sapiens"},
                "comments": [],
            }
        ]
    }
    return resp


@patch("hello_agent.tools.literature.requests.get")
def test_uniprot_accession_query(mock_get):
    mock_get.return_value = _fake_uniprot_response()
    literature.fetch_uniprot_protein("P04637")
    assert mock_get.call_args.kwargs["params"]["query"] == "accession:P04637"


@patch("hello_agent.tools.literature.requests.get")
def test_uniprot_gene_query_is_human_and_reviewed(mock_get):
    mock_get.return_value = _fake_uniprot_response()
    literature.fetch_uniprot_protein("human TP53")
    first_query = mock_get.call_args_list[0].kwargs["params"]["query"]
    assert "organism_id:9606" in first_query
    assert "reviewed:true" in first_query
    assert "human" not in first_query.lower()


@patch("hello_agent.tools.literature.requests.get")
def test_uniprot_falls_back_after_http_error(mock_get):
    bad = MagicMock()
    bad.raise_for_status.side_effect = requests.HTTPError("400 Bad Request")
    mock_get.side_effect = [bad, _fake_uniprot_response()]
    result = literature.fetch_uniprot_protein("TP53")
    assert "P04637" in result