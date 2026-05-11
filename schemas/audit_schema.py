from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class LLMPromptSchema(BaseModel):
    """LLM prompt used in processing"""
    
    stage: str = Field(..., description="Stage name (tree_search, answer_generation, etc.)")
    prompt: str = Field(..., description="The prompt sent to LLM")
    response: str = Field(..., description="LLM response")
    tokens_input: int = Field(..., description="Input tokens")
    tokens_output: int = Field(..., description="Output tokens")


class AuditTrailSchema(BaseModel):
    """Complete audit trail for a query"""
    
    query_id: str = Field(..., description="Query identifier")
    document_id: str = Field(..., description="Document identifier")
    question: str = Field(..., description="Original question")
    timestamp: datetime = Field(..., description="Query timestamp")
    
    # Retrieval stage
    tree_navigation_stage: dict = Field(..., description="Tree navigation details")
    selected_node_ids: List[str] = Field(..., description="Selected node IDs")
    
    # Answer generation stage
    answer_generation_stage: dict = Field(..., description="Answer generation details")
    
    # All prompts used
    all_prompts: List[LLMPromptSchema] = Field(..., description="All prompts used")
    
    # Final metrics
    total_tokens: int = Field(..., description="Total tokens used")
    response_time_seconds: float = Field(..., description="Total response time")
