from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class DocumentUploadSchema(BaseModel):
    """Schema for document upload request"""
    
    file_name: str = Field(..., description="Name of the uploaded file")
    file_size: int = Field(..., description="Size of file in bytes")


class DocumentResponseSchema(BaseModel):
    """Schema for document response"""
    
    document_id: str = Field(..., description="Unique document identifier")
    file_name: str = Field(..., description="Name of the document")
    file_path: str = Field(..., description="Storage path of the document")
    status: str = Field(..., description="Processing status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    page_count: Optional[int] = Field(None, description="Number of pages")
    tree_generated: bool = Field(False, description="Whether reasoning tree was generated")

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "doc_123",
                "file_name": "policy.pdf",
                "file_path": "/storage/uploaded_files/doc_123.pdf",
                "status": "processed",
                "created_at": "2026-05-10T10:30:00Z",
                "updated_at": "2026-05-10T10:35:00Z",
                "page_count": 25,
                "tree_generated": True
            }
        }
