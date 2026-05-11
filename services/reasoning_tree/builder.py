"""Reasoning tree builder service"""

import json
from typing import List, Optional, Tuple
from pageindex_ai.models.core_models import TreeNode, ReasoningTree
from pageindex_ai.services.llm.client import LLMClient
from pageindex_ai.services.llm.prompts import (
    TREE_BUILDER_SYSTEM_PROMPT,
    get_tree_builder_prompt,
)
from pageindex_ai.utils.helpers import (
    extract_keywords,
    clean_text,
    split_into_sections,
)
from pageindex_ai.core.exceptions import TreeGenerationException


class TreeBuilder:
    """Builds reasoning tree from document content"""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def build_tree(
        self, document_id: str, text_content: str, page_count: Optional[int] = None
    ) -> ReasoningTree:
        """
        Build reasoning tree from document text
        """
        try:
            # Step 1: Use LLM to detect structure
            tree_structure = self._generate_tree_structure(text_content)

            # Step 2: Build tree nodes
            root = self._build_nodes_recursive(
                tree_structure["sections"],
                text_content,
                page_count or 1,
            )

            # Step 3: Create ReasoningTree
            reasoning_tree = ReasoningTree(document_id, root)

            return reasoning_tree

        except Exception as e:
            raise TreeGenerationException(f"Tree building failed: {str(e)}")

    def _generate_tree_structure(self, text_content: str) -> dict:
        """Use LLM to generate hierarchical structure"""
        prompt = get_tree_builder_prompt(text_content)

        result = self.llm_client.extract_json(prompt)

        return result

    def _build_nodes_recursive(
        self,
        sections: List[dict],
        full_text: str,
        page_count: int,
        parent_id: Optional[str] = None,
    ) -> TreeNode:
        """Recursively build tree nodes"""

        if not sections:
            # Create a default root node
            return TreeNode(
                node_id="1",
                parent_id=None,
                title="Document Root",
                summary="Root node of document tree",
                page_start=1,
                page_end=page_count,
                text_content=full_text[:500],
            )

        # Build root node from first section
        root_section = sections[0]
        root = TreeNode(
            node_id=root_section.get("node_id", "1"),
            parent_id=parent_id,
            title=root_section.get("title", "Document"),
            summary=root_section.get("summary", ""),
            page_start=root_section.get("page_start", 1),
            page_end=root_section.get("page_end", page_count),
            text_content=self._extract_section_text(
                full_text, root_section.get("title", "")
            ),
        )

        # Extract keywords
        root.keywords = extract_keywords(root.text_content, top_k=5)

        # Build children
        if "subsections" in root_section and root_section["subsections"]:
            for subsection in root_section["subsections"]:
                child = self._build_subsection_node(
                    subsection, full_text, root.node_id
                )
                root.add_child(child)

        return root

    def _build_subsection_node(
        self, subsection: dict, full_text: str, parent_id: str
    ) -> TreeNode:
        """Build a subsection node"""
        node = TreeNode(
            node_id=subsection.get("node_id", f"{parent_id}.1"),
            parent_id=parent_id,
            title=subsection.get("title", "Subsection"),
            summary=subsection.get("summary", ""),
            page_start=subsection.get("page_start", 1),
            page_end=subsection.get("page_end", 10),
            text_content=self._extract_section_text(
                full_text, subsection.get("title", "")
            ),
        )

        # Extract keywords
        node.keywords = extract_keywords(node.text_content, top_k=3)

        # Recursively add children
        if "subsections" in subsection and subsection["subsections"]:
            for subsubsection in subsection["subsections"]:
                child = self._build_subsection_node(subsubsection, full_text, node.node_id)
                node.add_child(child)

        return node

    def _extract_section_text(self, full_text: str, section_title: str) -> str:
        """Extract text for a section"""
        # Simple heuristic: find the section in the full text
        title_index = full_text.find(section_title)
        if title_index == -1:
            return ""

        # Get text after the title until next section or end
        start = title_index
        # Look for next title-like pattern or end of text
        remaining_text = full_text[start + len(section_title):]
        end = len(remaining_text)

        # Limit to a reasonable size
        max_section_length = 2000
        text = remaining_text[:max_section_length]

        return clean_text(text)
