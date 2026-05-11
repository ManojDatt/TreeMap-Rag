"""Data models for PageIndex AI"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import json


class TreeNode:
    """Represents a node in the reasoning tree"""

    def __init__(
        self,
        node_id: str,
        title: str,
        summary: str,
        page_start: int,
        page_end: int,
        text_content: str,
        parent_id: Optional[str] = None,
        keywords: Optional[List[str]] = None,
    ):
        self.node_id = node_id
        self.parent_id = parent_id
        self.title = title
        self.summary = summary
        self.page_start = page_start
        self.page_end = page_end
        self.text_content = text_content
        self.children: List[TreeNode] = []
        self.keywords = keywords or []
        self.depth = self._calculate_depth()

    def _calculate_depth(self) -> int:
        """Calculate tree depth from node_id (e.g., 1.2.3 -> depth 3)"""
        return len(self.node_id.split("."))

    def add_child(self, child: "TreeNode"):
        """Add child node"""
        self.children.append(child)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "node_id": self.node_id,
            "parent_id": self.parent_id,
            "title": self.title,
            "summary": self.summary,
            "page_start": self.page_start,
            "page_end": self.page_end,
            "text_content": self.text_content,
            "keywords": self.keywords,
            "children": [child.to_dict() for child in self.children],
        }

    def to_flat_dict(self) -> Dict[str, Any]:
        """Convert to flat dictionary (for storage)"""
        return {
            "node_id": self.node_id,
            "parent_id": self.parent_id,
            "title": self.title,
            "summary": self.summary,
            "page_start": self.page_start,
            "page_end": self.page_end,
            "text_preview": self.text_content[:200],
            "children_count": len(self.children),
            "keywords": self.keywords,
        }


class ReasoningTree:
    """Represents complete reasoning tree for a document"""

    def __init__(self, document_id: str, root: TreeNode):
        self.document_id = document_id
        self.root = root
        self.nodes_map: Dict[str, TreeNode] = {}
        self._build_nodes_map()

    def _build_nodes_map(self):
        """Build flat map of all nodes for quick lookup"""
        def traverse(node: TreeNode):
            self.nodes_map[node.node_id] = node
            for child in node.children:
                traverse(child)

        traverse(self.root)

    def get_node(self, node_id: str) -> Optional[TreeNode]:
        """Get node by ID"""
        return self.nodes_map.get(node_id)

    def get_all_nodes(self) -> List[TreeNode]:
        """Get all nodes in flat list"""
        return list(self.nodes_map.values())

    def get_tree_depth(self) -> int:
        """Get maximum depth of tree"""
        max_depth = 1

        def traverse(node: TreeNode):
            nonlocal max_depth
            max_depth = max(max_depth, node.depth)
            for child in node.children:
                traverse(child)

        traverse(self.root)
        return max_depth

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "document_id": self.document_id,
            "root": self.root.to_dict(),
            "metadata": {
                "total_nodes": len(self.nodes_map),
                "max_depth": self.get_tree_depth(),
            },
        }

    def to_json(self) -> str:
        """Convert to JSON"""
        return json.dumps(self.to_dict(), indent=2)


class Document:
    """Represents a document being processed"""

    def __init__(
        self,
        document_id: str,
        file_name: str,
        file_path: str,
        file_size: int,
    ):
        self.document_id = document_id
        self.file_name = file_name
        self.file_path = file_path
        self.file_size = file_size
        self.status = "uploaded"  # uploaded -> parsing -> generating_tree -> completed
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.page_count: Optional[int] = None
        self.parsed_text: Optional[str] = None
        self.tree: Optional[ReasoningTree] = None

    def set_status(self, status: str):
        """Update document status"""
        self.status = status
        self.updated_at = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "document_id": self.document_id,
            "file_name": self.file_name,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "page_count": self.page_count,
            "tree_generated": self.tree is not None,
        }


class QueryResult:
    """Represents a query and its result"""

    def __init__(self, query_id: str, document_id: str, question: str):
        self.query_id = query_id
        self.document_id = document_id
        self.question = question
        self.timestamp = datetime.now()
        self.selected_nodes: List[str] = []
        self.answer: Optional[str] = None
        self.total_tokens = 0
        self.response_time_ms = 0.0
        self.audit_trail: Optional[Dict[str, Any]] = None
