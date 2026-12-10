import pytest
from unittest.mock import Mock
from llama_index.core.schema import TextNode, NodeWithScore
from llama_index.retrievers.bm25 import BM25Retriever
from app.models.domain import Evidence
from app.adapters.retrieval.retriever import Keyword_retriever, Semantic_Retriver, HybridRetriever

@pytest.fixture
def sample_evidence():
    return Evidence(
        chunk_id="50",
        pmid="12345678",
        title="Biomedical RAG Systems",
        text="Retrieval augmented generation in medicine.",
        score=0.5,
        source="pubmed"
    )

import pytest
from llama_index.core.schema import TextNode, BaseNode


@pytest.fixture
def sample_nodes() -> list[BaseNode]:
    return [
        TextNode(
            id_="50",
            text="Retrieval augmented generation in medicine.",
            metadata={
                "pmid": "12345678",
                "title": "Biomedical RAG Systems",
                "journal": "Journal of Biomedical Informatics",
                "publication_year": 2024,
                "doi": "10.1000/example",
                "source": "pubmed"
            },
            excluded_embed_metadata_keys=[
                "authors",
                "journal",
                "publication_year",
                "source"
            ],
            excluded_llm_metadata_keys=[
                "authors",
                "journal",
                "publication_year",
                "source"
            ]
        )
    ]

def test_keyword_retriever(sample_nodes, sample_evidence, monkeypatch):
    bm25_result = NodeWithScore(
        node=sample_nodes[0],
        score=0.5
    )

    mock_retriever = Mock()
    mock_retriever.retrieve.return_value = [bm25_result]
    monkeypatch.setattr(BM25Retriever, "from_defaults", Mock(return_value=mock_retriever))

    retriever = Keyword_retriever(sample_nodes)
    results = retriever.retrieve("medicine", top_k=3)

    assert results == [sample_evidence]    
    mock_retriever.retrieve.assert_called_once_with("medicine")

def test_semantic_retriever(sample_nodes, sample_evidence):
    semantic_result = NodeWithScore(
        node=sample_nodes[0],
        score=0.5
    )

    mock_index = Mock()
    mock_index.as_retriever.return_value.retrieve.return_value = [semantic_result]

    retriever = Semantic_Retriver(index=mock_index)
    results = retriever.retrieve("medicine")

    assert results == [sample_evidence]
    mock_index.as_retriever.return_value.retrieve.assert_called_once_with("medicine")

def test_hybrid_retriever(sample_evidence):

    mock_keyword_retriever = Mock()
    mock_semantic_retriever = Mock()

    mock_keyword_retriever.retrieve.return_value = [sample_evidence]
    mock_semantic_retriever.retrieve.return_value = [sample_evidence]

    retriever = HybridRetriever(mock_keyword_retriever, mock_semantic_retriever)
    results = retriever.retrieve("medicine", top_k=3)

    assert results == [sample_evidence]
    assert len(results) == 1



