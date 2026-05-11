"""Document management API routes"""

import os
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from pageindex_ai.schemas.document_schema import DocumentResponseSchema
from pageindex_ai.models.core_models import Document
from pageindex_ai.models.storage import document_store, tree_store
from pageindex_ai.services.document_processor import DocumentParser
from pageindex_ai.services.reasoning_tree import TreeBuilder
from pageindex_ai.config.settings import settings
from pageindex_ai.utils.helpers import ensure_directories_exist
import shutil

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponseSchema)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required",
            )

        file_ext = file.filename.split(".")[-1].lower()
        if file_ext not in settings.SUPPORTED_FORMATS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format. Supported: {', '.join(settings.SUPPORTED_FORMATS)}",
            )

        # Ensure storage directories exist
        ensure_directories_exist()

        # Create document record
        document_id = f"doc_{uuid4().hex[:12]}"
        file_path = os.path.join(settings.UPLOADED_FILES_DIR, f"{document_id}.{file_ext}")

        # Save file
        with open(file_path, "wb") as f:
            contents = await file.read()
            f.write(contents)

        # Create document
        doc = Document(
            document_id=document_id,
            file_name=file.filename,
            file_path=file_path,
            file_size=len(contents),
        )
        doc.set_status("uploaded")

        # Store document
        document_store.add_document(doc)

        return DocumentResponseSchema(**doc.to_dict())

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}",
        )


@router.post("/process/{document_id}")
async def process_document(document_id: str):
    """Process uploaded document and generate reasoning tree"""
    try:
        # Get document
        doc = document_store.get_document(document_id)
        if not doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found",
            )

        doc.set_status("processing")

        # Parse document
        text_content, page_count = DocumentParser.parse_file(doc.file_path)
        doc.parsed_text = text_content
        doc.page_count = page_count
        doc.set_status("generating_tree")

        # Generate tree
        tree_builder = TreeBuilder()
        tree = tree_builder.build_tree(document_id, text_content, page_count)
        doc.tree = tree

        # Store tree
        tree_store.add_tree(tree)

        doc.set_status("completed")
        return {
            "document_id": document_id,
            "status": "completed",
            "page_count": page_count,
            "total_nodes": len(tree.get_all_nodes()),
            "tree_depth": tree.get_tree_depth(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing failed: {str(e)}",
        )


@router.get("/{document_id}", response_model=DocumentResponseSchema)
async def get_document(document_id: str):
    """Get document information"""
    doc = document_store.get_document(document_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    return DocumentResponseSchema(**doc.to_dict())


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete document"""
    doc = document_store.get_document(document_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Delete file
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)

    # Delete from stores
    document_store.delete_document(document_id)
    tree_store.delete_tree(document_id)

    return {"message": "Document deleted"}


@router.get("/")
async def list_documents():
    """List all documents"""
    documents = document_store.list_documents()
    return {
        "documents": [doc.to_dict() for doc in documents],
        "total": len(documents),
    }
