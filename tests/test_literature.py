from unittest.mock import MagicMock, patch

from hello_agent.tools import literature


def test_biomedical_rag(tmp_path, monkeypatch):
    monkeypatch.setattr(literature, "KB_PATH", tmp_path / "test_kb.json")
    result = literature.query_biomedical_rag("What role does TP53 play in breast cancer?")
    assert "DOC-001" in result
    assert "triple-negative breast cancer" in result.lower()


@patch("hello_agent.tools.literature.requests.get")
def test_fetch_uniprot_mocked(mock_get):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "results": [
            {
                "primaryAccession": "P04637",
                "proteinDescription": {
                    "recommendedName": {"fullName": {"value": "Cellular tumor antigen p53"}}
                },
                "organism": {"scientificName": "Homo sapiens"},
                "comments": [
                    {
                        "commentType": "FUNCTION",
                        "texts": [{"value": "Acts as a tumor suppressor."}],
                    }
                ],
            }
        ]
    }
    mock_get.return_value = mock_resp

    result = literature.fetch_uniprot_protein("TP53")
    assert "P04637" in result
    assert "Homo sapiens" in result


@patch("hello_agent.tools.literature.Entrez.efetch")
@patch("hello_agent.tools.literature.Entrez.esearch")
@patch("hello_agent.tools.literature.Entrez.read")
def test_search_pubmed_mocked(mock_read, mock_esearch, mock_efetch, tmp_path, monkeypatch):
    monkeypatch.setenv("ENTREZ_EMAIL", "test@example.com")
    monkeypatch.setattr(literature, "KB_PATH", tmp_path / "test_kb.json")

    mock_read.side_effect = [
        {"IdList": ["12345678"]},
        {
            "PubmedArticle": [
                {
                    "MedlineCitation": {
                        "PMID": "12345678",
                        "Article": {
                            "ArticleTitle": "TP53 in Breast Cancer",
                            "Abstract": {
                                "AbstractText": ["TP53 mutations are common in TNBC."]
                            },
                        },
                    }
                }
            ]
        },
    ]

    result = literature.search_pubmed("TP53 breast cancer", max_results=1)
    assert "12345678" in result
    assert "TP53 in Breast Cancer" in result

