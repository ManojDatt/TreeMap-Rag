""
"""Health check routes"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "PageIndex AI - Reasoning Tree RAG",
        "version": "1.0.0",
    }


@router.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "PageIndex AI - Custom Reasoning Tree RAG System",
        "version": "1.0.0",
        "docs": "/docs",
    }
