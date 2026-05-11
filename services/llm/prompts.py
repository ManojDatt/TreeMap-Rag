"""LLM prompts for various stages"""

TREE_BUILDER_SYSTEM_PROMPT = """You are an expert at analyzing document structure and extracting hierarchical information.
Your task is to:
1. Analyze the given document content
2. Identify main sections and subsections
3. Create a hierarchical structure with appropriate titles and summaries
4. Return valid JSON response

Return a JSON object with this exact structure:
{
  "sections": [
    {
      "node_id": "1",
      "title": "Main Section Title",
      "summary": "Brief summary of this section",
      "page_start": 1,
      "page_end": 5,
      "subsections": [
        {
          "node_id": "1.1",
          "title": "Subsection Title",
          "summary": "Brief summary",
          "page_start": 1,
          "page_end": 3,
          "subsections": []
        }
      ]
    }
  ]
}"""

TREE_NAVIGATOR_SYSTEM_PROMPT = """You are an expert at finding relevant information in document hierarchies.
Given a user question and a document tree structure, identify which nodes are most relevant to answer the question.

Consider:
1. The question's key terms and intent
2. The node titles and summaries
3. The hierarchical structure

Return a JSON object with this exact structure:
{
  "selected_nodes": ["1.1", "1.2.3"],
  "reasoning": "These nodes were selected because...",
  "confidence": 0.95
}"""

ANSWER_GENERATION_SYSTEM_PROMPT = """You are an expert at generating accurate answers based on provided document content.
Your task is to:
1. Answer the user's question based ONLY on the provided context
2. Cite the source sections
3. Do not make up information
4. If the answer is not in the context, say so clearly

Always include citations in the format: [Source: Section Name, Pages X-Y]"""


def get_tree_builder_prompt(text_content: str) -> str:
    """Generate tree builder prompt"""
    return f"""Analyze the following document content and create a hierarchical structure:

{text_content[:5000]}  # Limit to 5000 chars to avoid token overflow

Create a structured hierarchy with main sections and subsections. Include page numbers if available."""


def get_tree_navigator_prompt(question: str, tree_structure: str) -> str:
    """Generate tree navigation prompt"""
    return f"""User Question: {question}

Document Tree Structure:
{tree_structure}

Which nodes from this tree are most relevant to answer the question? Consider:
- Direct relevance to the question
- Hierarchical relationships
- Section summaries that match key terms

Select the most relevant nodes (return their node_ids)."""


def get_answer_generation_prompt(question: str, context: str) -> str:
    """Generate answer generation prompt"""
    return f"""Based on the following document content, answer this question:

Question: {question}

Document Content:
{context}

Provide a clear, concise answer that is grounded in the provided content. Include citations."""
