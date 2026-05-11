"""Query and retrieval API routes"""

import time
from uuid import uuid4
from fastapi import APIRouter, HTTPException, status
from pageindex_ai.schemas.query_schema import (
    QueryRequestSchema,
    QueryResponseSchema,
    RetrievalNodeSchema,
    AuditTrailSchema,
)
from pageindex_ai.models.storage import tree_store, query_result_store
from pageindex_ai.services.retrieval import TreeNavigator, ContextBuilder
from pageindex_ai.services.answer_generation import AnswerGenerator, CitationGenerator
from pageindex_ai.services.audit import AuditLogger
from pageindex_ai.utils.helpers import count_tokens_estimate

router = APIRouter(prefix="/query", tags=["query"])

# Global audit logger
audit_logger = AuditLogger()


@router.post("/ask", response_model=QueryResponseSchema)
async def ask_question(request: QueryRequestSchema):
    """Ask a question about a document"""
    try:
        start_time = time.time()
        query_id = f"query_{uuid4().hex[:12]}"

        # Get tree
        tree = tree_store.get_tree(request.document_id)
        if not tree:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found or tree not generated",
            )

        # Start audit
        audit_logger.start_query_audit(query_id, request.question, request.document_id)

        # Navigate tree
        navigator = TreeNavigator()
        selected_nodes, reasoning, confidence = navigator.find_relevant_nodes(
            request.question, tree, context_size=request.context_size
        )

        # Log retrieval
        selected_node_ids = [node.node_id for node in selected_nodes]
        retrieval_tokens = count_tokens_estimate(reasoning)
        audit_logger.log_retrieval_stage(
            query_id, selected_node_ids, reasoning, confidence, retrieval_tokens
        )

        # Build context
        context = ContextBuilder.build_context(selected_nodes)

        # Generate answer
        generator = AnswerGenerator()
        answer, citations, answer_tokens = generator.generate_answer(
            request.question, context, selected_nodes
        )

        # Log answer generation
        audit_logger.log_answer_generation_stage(
            query_id, answer, citations, answer_tokens
        )

        # Build response
        response_time_ms = (time.time() - start_time) * 1000
        audit_logger.set_response_time(query_id, response_time_ms)

        total_tokens = retrieval_tokens + answer_tokens

        # Build retrieved nodes response
        retrieved_nodes = [
            RetrievalNodeSchema(
                node_id=node.node_id,
                title=node.title,
                relevance_score=confidence,
                content_preview=node.text_content[:200],
                page_range=f"{node.page_start}-{node.page_end}",
            )
            for node in selected_nodes
        ]

        # Build audit trail if requested
        audit_trail = None
        if request.include_audit_trail:
            audit_data = audit_logger.get_audit_trail(query_id)
            audit_trail = AuditTrailSchema(
                tree_navigation_reasoning=reasoning,
                selected_nodes=selected_node_ids,
                retrieval_confidence=confidence,
                llm_tokens_used=retrieval_tokens,
            )

        return QueryResponseSchema(
            query_id=query_id,
            question=request.question,
            answer=answer,
            retrieved_nodes=retrieved_nodes,
            citations=citations,
            audit_trail=audit_trail,
            total_tokens=total_tokens,
            response_time_ms=response_time_ms,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query failed: {str(e)}",
        )


@router.get("/{query_id}/audit")
async def get_query_audit(query_id: str):
    """Get audit trail for a query"""
    audit_trail = audit_logger.get_audit_trail(query_id)
    if not audit_trail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Query not found",
        )
    return audit_trail


@router.get("/{query_id}/explanation")
async def get_query_explanation(query_id: str):
    """Get human-readable explanation for a query"""
    explanation = audit_logger.get_explanation(query_id)
    return {"explanation": explanation}
