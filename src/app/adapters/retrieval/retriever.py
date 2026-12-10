from llama_index.core import VectorStoreIndex
from llama_index.core.schema import BaseNode
from llama_index.retrievers.bm25 import BM25Retriever
from app.ports.retriever import Retriever

from app.models.domain import Evidence

class Keyword_retriever():
    def __init__(self, nodes: list[BaseNode]):
        self.nodes = nodes

    def retrieve(self, query: str, top_k : int = 5) -> list[Evidence]:
        retriever = BM25Retriever.from_defaults(nodes=self.nodes, similarity_top_k=top_k)
        results = retriever.retrieve(query)

        return [
            Evidence(
                chunk_id=result.node.node_id,
                pmid=result.node.metadata["pmid"],
                title=result.node.metadata["title"],
                text=result.node.get_content(),
                score=result.score,
                source=result.node.metadata["source"],
            )
            for result in results
        ]

class Semantic_Retriver():
    def __init__(self, index: VectorStoreIndex):
        self.index = index

    def retrieve(self, query: str, top_k : int = 5) -> list[Evidence]:
        retriever = self.index.as_retriever(similarity_top_k=top_k)
        results = retriever.retrieve(query)

        return [
            Evidence(
                chunk_id=result.node.node_id,
                pmid=result.node.metadata["pmid"],
                title=result.node.metadata["title"],
                text=result.node.get_content(),
                score=result.score,
                source=result.node.metadata["source"],
            )
            for result in results
        ]

class HybridRetriever():
    def __init__(self, keyword_retriever: Retriever, semantic_retriever: Retriever):
        self.keyword_retriever = keyword_retriever
        self.semantic_retriever = semantic_retriever

    def retrieve(self, query: str, top_k : int = 5) -> list[Evidence]:

        keyword_result = self.keyword_retriever.retrieve(query)
        semantic_result = self.semantic_retriever.retrieve(query)

        resulting_nodes = []
        node_ids_added = set()

        for i in range(max(len(keyword_result), len(semantic_result))):
            if i < len(semantic_result):
                semantic_node = semantic_result[i]
                if semantic_node.chunk_id not in node_ids_added:
                    node_ids_added.add(semantic_node.chunk_id)
                    resulting_nodes.append(semantic_node)

            if i < len(keyword_result):
                keyword_node = keyword_result[i]
                if keyword_node.chunk_id not in node_ids_added:
                    node_ids_added.add(keyword_node.chunk_id)
                    resulting_nodes.append(keyword_node)

        return [
            Evidence(
                chunk_id=result.chunk_id,
                pmid=result.pmid,
                title=result.title,
                text=result.text,
                score=result.score,
                source=result.source,
            )
            for result in resulting_nodes
        ]


