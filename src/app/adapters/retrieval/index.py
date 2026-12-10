import os
from llama_index.core.ingestion import IngestionPipeline
from llama_index.core.node_parser import TokenTextSplitter
from llama_index.core import Document as LlamaDocument, VectorStoreIndex
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
from app.models.domain import Document

class Index():
    def __init__(self, documents : list[Document], vector_store : ChromaVectorStore) -> None:
        self.documents = documents
        self.text_splitter = TokenTextSplitter(chunk_size=512, chunk_overlap=50, separator=" ")
        self.embed_model = OpenAIEmbedding(model="text-embedding-3-small", api_key = os.getenv("OPENAI_API_KEY"))
        self.llama_documents = self.llama_index_documents()
        self.vector_store = vector_store

    def llama_index_documents(self) -> list[LlamaDocument]:
        llama_documents = []

        for doc in self.documents:
            llama_documents.append(
                LlamaDocument(
                    id_ = str(doc.pmid),
                    text = f"{doc.title}\n\n{doc.abstract or ''}",
                    metadata = {
                        "pmid": doc.pmid,
                        "title": doc.title,
                        "journal": doc.journal,
                        "publication_year": doc.publication_year,
                        "doi": doc.doi,
                        "source": doc.source
                    },
                    excluded_embed_metadata_keys = {
                        "authors",
                        "journal",
                        "publication_year",
                        "source"
                    },
                    excluded_llm_metadata_keys = [
                        "authors", 
                        "journal",
                        "publication_year",
                        "source"
                    ]
                )
        )
        return llama_documents

    def ingestion_pipeline(self):
        pipeline = IngestionPipeline(
            transformations=[self.text_splitter, self.embed_model],
            vector_store=self.vector_store
            )

        nodes = pipeline.run(documents=self.llama_documents)
        return nodes

    def index(self) -> VectorStoreIndex:
        index = VectorStoreIndex.from_vector_store(self.vector_store)
        return index


