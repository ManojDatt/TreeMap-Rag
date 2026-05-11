"""Main FastAPI application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pageindex_ai.config.settings import settings
from pageindex_ai.utils.helpers import ensure_directories_exist
from pageindex_ai.api.routes import documents, query, health
from pageindex_ai.api.routes.trees import router as trees_router

# Ensure storage directories exist
ensure_directories_exist()

# Create app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="Custom PageIndex-like Reasoning Tree RAG System for intelligent document analysis",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(documents.router)
app.include_router(query.router)
app.include_router(trees_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=settings.DEBUG)
