"""API middleware and dependencies"""

from fastapi import Depends, HTTPException, status
from pageindex_ai.models.storage import document_store


async def get_document(document_id: str):
    """Get document from store"""
    doc = document_store.get_document(document_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    return doc
