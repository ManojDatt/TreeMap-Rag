"""In-memory storage for documents and trees (for MVP)"""

from typing import Dict, List, Optional
from datetime import datetime
from .core_models import Document, ReasoningTree


class DocumentStore:
    """In-memory storage for documents"""

    def __init__(self):
        self._documents: Dict[str, Document] = {}

    def add_document(self, document: Document):
        """Add document to store"""
        self._documents[document.document_id] = document

    def get_document(self, document_id: str) -> Optional[Document]:
        """Retrieve document"""
        return self._documents.get(document_id)

    def list_documents(self) -> List[Document]:
        """List all documents"""
        return list(self._documents.values())

    def delete_document(self, document_id: str) -> bool:
        """Delete document"""
        if document_id in self._documents:
            del self._documents[document_id]
            return True
        return False


class TreeStore:
    """In-memory storage for reasoning trees"""

    def __init__(self):
        self._trees: Dict[str, ReasoningTree] = {}

    def add_tree(self, tree: ReasoningTree):
        """Add tree to store"""
        self._trees[tree.document_id] = tree

    def get_tree(self, document_id: str) -> Optional[ReasoningTree]:
        """Retrieve tree"""
        return self._trees.get(document_id)

    def delete_tree(self, document_id: str) -> bool:
        """Delete tree"""
        if document_id in self._trees:
            del self._trees[document_id]
            return True
        return False


class QueryResultStore:
    """In-memory storage for query results"""

    def __init__(self):
        self._results: Dict[str, dict] = {}

    def add_result(self, query_id: str, result: dict):
        """Store query result"""
        self._results[query_id] = result

    def get_result(self, query_id: str) -> Optional[dict]:
        """Retrieve query result"""
        return self._results.get(query_id)


# Global stores (for MVP - would be replaced with DB in production)
document_store = DocumentStore()
tree_store = TreeStore()
query_result_store = QueryResultStore()
