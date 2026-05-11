"""Answer generation service"""

from typing import List, Optional, Tuple
from pageindex_ai.models.core_models import TreeNode
from pageindex_ai.services.llm.client import LLMClient
from pageindex_ai.services.llm.prompts import (
    ANSWER_GENERATION_SYSTEM_PROMPT,
    get_answer_generation_prompt,
)
from pageindex_ai.core.exceptions import PageIndexException


class AnswerGenerator:
    """Generates grounded answers from context"""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def generate_answer(
        self, question: str, context: str, context_nodes: List[TreeNode]
    ) -> Tuple[str, List[str], int]:
        """
        Generate answer from context
        Returns: (answer, citations, tokens_used)
        """
        try:
            # Generate answer
            prompt = get_answer_generation_prompt(question, context)

            result = self.llm_client.call(
                prompt,
                system_prompt=ANSWER_GENERATION_SYSTEM_PROMPT,
                max_tokens=1000,
            )

            answer = result["response"].strip()
            tokens_used = result["total_tokens"]

            # Generate citations
            citations = self._generate_citations(context_nodes)

            return answer, citations, tokens_used

        except Exception as e:
            raise PageIndexException(f"Answer generation failed: {str(e)}")

    def _generate_citations(self, nodes: List[TreeNode]) -> List[str]:
        """Generate citations for retrieved nodes"""
        citations = []

        for node in nodes:
            citation = f"[Source: Section {node.node_id} - {node.title}, Pages {node.page_start}-{node.page_end}]"
            citations.append(citation)

        return citations


class CitationGenerator:
    """Generates proper citations"""

    @staticmethod
    def format_citation(node: TreeNode) -> str:
        """Format citation for a node"""
        return f"Section {node.node_id}: {node.title} (Pages {node.page_start}-{node.page_end})"

    @staticmethod
    def build_citations_list(nodes: List[TreeNode]) -> List[str]:
        """Build list of citations from nodes"""
        return [CitationGenerator.format_citation(node) for node in nodes]


class HallucinationChecker:
    """Checks if answer contains hallucinations"""

    @staticmethod
    def check_grounding(
        answer: str, context: str, llm_client: Optional[LLMClient] = None
    ) -> Tuple[bool, float]:
        """
        Check if answer is grounded in context
        Returns: (is_grounded, confidence)
        """
        if llm_client is None:
            llm_client = LLMClient()

        # Simple heuristic check
        answer_lower = answer.lower()
        context_lower = context.lower()

        # Check how much of the answer is in context
        answer_words = set(answer_lower.split())
        context_words = set(context_lower.split())

        overlap = len(answer_words & context_words) / len(answer_words) if answer_words else 0

        # If overlap is high, likely grounded
        is_grounded = overlap > 0.5

        return is_grounded, overlap
