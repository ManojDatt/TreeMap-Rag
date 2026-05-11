from pydantic import BaseModel, Field
from typing import List, Optional


class QueryRequestSchema(BaseModel):
    """Schema for query request"""
    
    question: str = Field(..., description="User question", min_length=1)
    document_id: str = Field(..., description="Document to query")
    context_size: int = Field(5, description="Number of nodes to retrieve", ge=1, le=20)
    include_audit_trail: bool = Field(True, description="Include reasoning audit trail")


class RetrievalNodeSchema(BaseModel):
    """Schema for retrieved nodes in response"""
    
    node_id: str = Field(..., description="Node identifier")
    title: str = Field(..., description="Node title")
    relevance_score: float = Field(..., description="Relevance score (0-1)")
    content_preview: str = Field(..., description="Preview of node content")
    page_range: str = Field(..., description="Page range (e.g., '10-15')")


class AuditTrailSchema(BaseModel):
    """Audit trail showing reasoning process"""
    
    tree_navigation_reasoning: str = Field(..., description="Why these nodes were selected")
    selected_nodes: List[str] = Field(..., description="List of selected node IDs")
    retrieval_confidence: float = Field(..., description="Overall confidence (0-1)")
    llm_tokens_used: int = Field(..., description="Tokens used in navigation")


class QueryResponseSchema(BaseModel):
    """Schema for query response"""
    
    query_id: str = Field(..., description="Unique query identifier")
    question: str = Field(..., description="Original question")
    answer: str = Field(..., description="Generated answer grounded in document")
    retrieved_nodes: List[RetrievalNodeSchema] = Field(..., description="Retrieved relevant nodes")
    citations: List[str] = Field(..., description="Citations with node IDs and pages")
    audit_trail: Optional[AuditTrailSchema] = Field(None, description="Reasoning audit trail")
    total_tokens: int = Field(..., description="Total tokens used")
    response_time_ms: float = Field(..., description="Response time in milliseconds")

    class Config:
        json_schema_extra = {
            "example": {
                "query_id": "query_456",
                "question": "What are the penalties for workplace harassment?",
                "answer": "According to the Sexual Harassment Policy (Section 4.2), penalties include suspension, termination, and potential legal action.",
                "retrieved_nodes": [
                    {
                        "node_id": "2.3.1",
                        "title": "Sexual Harassment Policy",
                        "relevance_score": 0.95,
                        "content_preview": "Defines workplace harassment rules and penalties...",
                        "page_range": "23-25"
                    }
                ],
                "citations": ["Section 2.3.1 - Pages 23-25"],
                "audit_trail": {
                    "tree_navigation_reasoning": "Query explicitly asks about penalties, Sexual Harassment Policy section discusses penalties in detail",
                    "selected_nodes": ["2.3.1"],
                    "retrieval_confidence": 0.95,
                    "llm_tokens_used": 450
                },
                "total_tokens": 1200,
                "response_time_ms": 3500.0
            }
        }
