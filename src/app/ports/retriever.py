from typing import Protocol
from app.models.domain import Evidence

class Retriever(Protocol):
    """"Abstraction over retriever"""
    def retrieve(self, query: str, top_k : int = 5) -> list[Evidence]:
        ...
        