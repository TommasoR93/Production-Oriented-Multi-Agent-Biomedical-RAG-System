from llama_index.vector_stores.chroma import ChromaVectorStore
from app.storage.chromadb import Chroma_Vector_Store

def test_chroma_vector_store_init():
    chroma_vector_store = Chroma_Vector_Store(client_path="/test", collection_name="collection_test")

    assert chroma_vector_store.client_path == "/test"
    assert chroma_vector_store.collection_name == "collection_test"

def test_create_vector_store():
    chroma_vector_store = Chroma_Vector_Store(client_path="/test", collection_name="collection_test")
    test_vector_store = chroma_vector_store.create_vector_store()

    assert isinstance(test_vector_store, ChromaVectorStore)
    assert test_vector_store.client.name == "collection_test"
  


