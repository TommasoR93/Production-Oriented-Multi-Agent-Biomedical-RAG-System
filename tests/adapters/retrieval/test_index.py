import pytest
from unittest.mock import Mock
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core import Document as LlamaDocument
from app.models.domain import Document
from app.adapters.retrieval.index import Index

@pytest.fixture
def sample_document():
    return Document(
        pmid="12345678",
        title="Biomedical RAG Systems",
        abstract="Retrieval augmented generation in medicine.",
        authors=["test, test_v1"],
        journal="Medical Journal",
        publication_year=2025,
        doi="10.1000/test",
        source="pubmed"
    )

@pytest.fixture
def vector_store():
    return Mock(spec=ChromaVectorStore)

@pytest.fixture
def index_instance(sample_document, vector_store, monkeypatch):
    monkeypatch.setattr("app.adapters.retrieval.index.OpenAIEmbedding", Mock())
    return Index(
        documents=[sample_document],
        vector_store=vector_store
    )

def test_index_init(index_instance, sample_document, vector_store):
    assert index_instance.documents == [sample_document]
    assert index_instance.vector_store == vector_store

def test_llama_index_documents(index_instance):
    documents = index_instance.llama_index_documents()
    assert len(documents) == 1
    assert isinstance(documents[0], LlamaDocument)

def test_ingestion_pipeline(index_instance, monkeypatch):
        mock_pipeline = Mock()
        mock_pipeline.return_value.run.return_value = [Mock()]
        monkeypatch.setattr("app.adapters.retrieval.index.IngestionPipeline", mock_pipeline)

        nodes = index_instance.ingestion_pipeline()

        assert len(nodes) == 1

def test_index(index_instance, monkeypatch):
     mock_index = Mock()
     monkeypatch.setattr("app.adapters.retrieval.index.VectorStoreIndex", mock_index)

     result = index_instance.index()

     assert result is mock_index.from_vector_store.return_value
     
     