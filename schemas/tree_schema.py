from pydantic import BaseModel, Field
from typing import List, Optional


class TreeNodeSchema(BaseModel):
    """Schema for a single reasoning tree node"""
    
    node_id: str = Field(..., description="Hierarchical node identifier (e.g., 1.2.3)")
    parent_id: Optional[str] = Field(None, description="Parent node ID")
    title: str = Field(..., description="Section title")
    summary: str = Field(..., description="Semantic summary of section")
    page_start: int = Field(..., description="Starting page number")
    page_end: int = Field(..., description="Ending page number")
    text_preview: Optional[str] = Field(None, description="First 200 chars of content")
    children_count: int = Field(0, description="Number of child nodes")
    keywords: List[str] = Field(default_factory=list, description="Extracted keywords")


class TreeMetadataSchema(BaseModel):
    """Metadata about the tree structure"""
    
    total_nodes: int = Field(..., description="Total nodes in tree")
    max_depth: int = Field(..., description="Maximum depth of tree")
    total_pages: int = Field(..., description="Total pages in document")
    generated_at: str = Field(..., description="Tree generation timestamp")


class TreeResponseSchema(BaseModel):
    """Complete reasoning tree response"""
    
    document_id: str = Field(..., description="Document ID")
    root: TreeNodeSchema = Field(..., description="Root node")
    metadata: TreeMetadataSchema = Field(..., description="Tree metadata")
    all_nodes: List[TreeNodeSchema] = Field(..., description="All tree nodes (flat list)")

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_123",
                "root": {
                    "node_id": "1",
                    "parent_id": None,
                    "title": "HR Policy Document",
                    "summary": "Comprehensive HR policies for the organization",
                    "page_start": 1,
                    "page_end": 50,
                    "text_preview": "This document contains all HR policies...",
                    "children_count": 5,
                    "keywords": ["HR", "Policy", "Employment"]
                },
                "metadata": {
                    "total_nodes": 42,
                    "max_depth": 4,
                    "total_pages": 50,
                    "generated_at": "2026-05-10T10:35:00Z"
                },
                "all_nodes": []
            }
        }
