import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore

class Chroma_Vector_Store():
    def __init__(self, client_path: str, collection_name: str) -> ChromaVectorStore:
        self.client_path = client_path
        self.collection_name = collection_name

    def create_vector_store(self):
        chroma_client = chromadb.PersistentClient(path=self.client_path)
        chroma_collection = chroma_client.get_or_create_collection(self.collection_name)
        vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
        return vector_store

