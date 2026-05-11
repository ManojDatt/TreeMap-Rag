"""Tree viewing API routes"""

from fastapi import APIRouter, HTTPException, status
from pageindex_ai.schemas.tree_schema import TreeResponseSchema, TreeNodeSchema, TreeMetadataSchema
from pageindex_ai.models.storage import tree_store

router = APIRouter(prefix="/trees", tags=["trees"])


@router.get("/{document_id}", response_model=TreeResponseSchema)
async def get_tree(document_id: str):
    """Get reasoning tree for document"""
    tree = tree_store.get_tree(document_id)
    if not tree:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tree not found",
        )

    # Build response
    def node_to_schema(node) -> TreeNodeSchema:
        return TreeNodeSchema(
            node_id=node.node_id,
            parent_id=node.parent_id,
            title=node.title,
            summary=node.summary,
            page_start=node.page_start,
            page_end=node.page_end,
            text_preview=node.text_content[:200],
            children_count=len(node.children),
            keywords=node.keywords,
        )

    root = node_to_schema(tree.root)
    all_nodes = [node_to_schema(node) for node in tree.get_all_nodes()]
    metadata = TreeMetadataSchema(
        total_nodes=len(tree.get_all_nodes()),
        max_depth=tree.get_tree_depth(),
        total_pages=tree.root.page_end,
        generated_at="2026-05-10T10:35:00Z",
    )

    return TreeResponseSchema(
        document_id=document_id,
        root=root,
        metadata=metadata,
        all_nodes=all_nodes,
    )


@router.get("/{document_id}/nodes/{node_id}")
async def get_tree_node(document_id: str, node_id: str):
    """Get specific node from tree"""
    tree = tree_store.get_tree(document_id)
    if not tree:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tree not found",
        )

    node = tree.get_node(node_id)
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found",
        )

    return {
        "node_id": node.node_id,
        "parent_id": node.parent_id,
        "title": node.title,
        "summary": node.summary,
        "page_start": node.page_start,
        "page_end": node.page_end,
        "keywords": node.keywords,
        "children": [
            {"node_id": child.node_id, "title": child.title} for child in node.children
        ],
        "text_content": node.text_content,
    }
