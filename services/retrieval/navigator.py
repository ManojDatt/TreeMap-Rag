"""Retrieval and tree navigation services"""

from typing import List, Tuple, Optional
from pageindex_ai.models.core_models import ReasoningTree, TreeNode
from pageindex_ai.services.llm.client import LLMClient
from pageindex_ai.services.llm.prompts import (
    TREE_NAVIGATOR_SYSTEM_PROMPT,
    get_tree_navigator_prompt,
)
from pageindex_ai.core.exceptions import RetrievalException


class TreeNavigator:
    """Navigates reasoning tree to find relevant sections"""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def find_relevant_nodes(
        self,
        question: str,
        tree: ReasoningTree,
        context_size: int = 5,
    ) -> Tuple[List[TreeNode], str, float]:
        """
        Find relevant nodes for a question
        Returns: (selected_nodes, reasoning, confidence)
        """
        try:
            # Generate tree structure summary
            tree_structure = self._build_tree_summary(tree)

            # Use LLM to select nodes
            prompt = get_tree_navigator_prompt(question, tree_structure)

            result = self.llm_client.extract_json(prompt)

            # Extract selected node IDs
            selected_node_ids = result.get("selected_nodes", [])
            reasoning = result.get("reasoning", "")
            confidence = result.get("confidence", 0.5)

            # Retrieve actual nodes
            selected_nodes = []
            for node_id in selected_node_ids[:context_size]:
                node = tree.get_node(node_id)
                if node:
                    selected_nodes.append(node)

            # If no nodes found, use fallback
            if not selected_nodes:
                selected_nodes = [tree.root]

            return selected_nodes, reasoning, confidence

        except Exception as e:
            raise RetrievalException(f"Tree navigation failed: {str(e)}")

    def _build_tree_summary(self, tree: ReasoningTree) -> str:
        """Build a summary of tree structure for LLM"""
        summary_lines = []
        summary_lines.append("Document Tree Structure:")
        summary_lines.append("=" * 50)

        def traverse(node: TreeNode, depth: int = 0):
            indent = "  " * depth
            summary_lines.append(f"{indent}- [{node.node_id}] {node.title}")
            summary_lines.append(f"{indent}  Summary: {node.summary}")
            summary_lines.append(f"{indent}  Pages: {node.page_start}-{node.page_end}")
            for child in node.children:
                traverse(child, depth + 1)

        traverse(tree.root)
        return "\n".join(summary_lines)


class ContextBuilder:
    """Builds context from selected nodes for answer generation"""

    @staticmethod
    def build_context(nodes: List[TreeNode]) -> str:
        """Build combined context from selected nodes"""
        context_parts = []

        for node in nodes:
            context_parts.append(f"Section [{node.node_id}]: {node.title}")
            context_parts.append(f"(Pages {node.page_start}-{node.page_end})")
            context_parts.append(node.text_content)
            context_parts.append("-" * 50)

        return "\n".join(context_parts)

    @staticmethod
    def build_retrieval_trail(
        nodes: List[TreeNode], confidence: float, reasoning: str
    ) -> dict:
        """Build retrieval trail for audit"""
        return {
            "selected_nodes": [node.node_id for node in nodes],
            "node_titles": [node.title for node in nodes],
            "reasoning": reasoning,
            "confidence": confidence,
            "page_ranges": [f"{node.page_start}-{node.page_end}" for node in nodes],
        }


class RelevanceScorer:
    """Scores relevance of nodes to a question"""

    @staticmethod
    def score_node(question: str, node: TreeNode) -> float:
        """Simple relevance scoring (can be enhanced)"""
        question_lower = question.lower()
        title_lower = node.title.lower()
        summary_lower = node.summary.lower()

        score = 0.0

        # Check for keyword matches
        question_words = set(question_lower.split())
        title_words = set(title_lower.split())
        summary_words = set(summary_lower.split())

        matches = question_words & (title_words | summary_words)
        score += len(matches) * 0.2

        # Bonus for being root
        if node.parent_id is None:
            score += 0.1

        return min(score, 1.0)  # Cap at 1.0
