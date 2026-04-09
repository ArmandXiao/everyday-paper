"""
Collections API routes
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import CollectionCreate, CollectionResponse, CollectionUpdate
from ..services.collection import CollectionService
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED)
async def add_to_collection(
    collection_data: CollectionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Add a paper to user's collection
    """
    collection_service = CollectionService()

    collection = await collection_service.add_to_collection(
        db=db,
        user_id=current_user.id,
        paper_id=collection_data.paper_id,
        tags=collection_data.tags,
        notes=collection_data.notes,
        rating=collection_data.rating,
        is_favorite=collection_data.is_favorite
    )

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to add paper to collection"
        )

    logger.info(f"Paper {collection_data.paper_id} added to collection by user {current_user.username}")
    return collection


@router.get("/", response_model=List[CollectionResponse])
async def get_user_collections(
    favorites_only: bool = Query(False, description="Show only favorite papers"),
    tags: List[str] = Query(None, description="Filter by tags"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's paper collection
    """
    collection_service = CollectionService()

    collections = await collection_service.get_user_collections(
        db=db,
        user_id=current_user.id,
        favorites_only=favorites_only,
        tags=tags,
        page=page,
        limit=limit
    )

    return collections


@router.get("/{collection_id}", response_model=CollectionResponse)
async def get_collection_item(
    collection_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific collection item
    """
    collection_service = CollectionService()

    collection = await collection_service.get_collection_by_id(
        db=db,
        collection_id=collection_id,
        user_id=current_user.id
    )

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection item not found"
        )

    return collection


@router.put("/{collection_id}", response_model=CollectionResponse)
async def update_collection_item(
    collection_id: int,
    collection_update: CollectionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a collection item
    """
    collection_service = CollectionService()

    collection = await collection_service.update_collection(
        db=db,
        collection_id=collection_id,
        user_id=current_user.id,
        tags=collection_update.tags,
        notes=collection_update.notes,
        rating=collection_update.rating,
        is_favorite=collection_update.is_favorite
    )

    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection item not found or update failed"
        )

    logger.info(f"Collection item {collection_id} updated by user {current_user.username}")
    return collection


@router.delete("/{collection_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_collection(
    collection_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a paper from user's collection
    """
    collection_service = CollectionService()

    success = await collection_service.remove_from_collection(
        db=db,
        collection_id=collection_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Collection item not found or removal failed"
        )

    logger.info(f"Collection item {collection_id} removed by user {current_user.username}")


@router.get("/tags/list")
async def get_user_tags(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all tags used by the user
    """
    collection_service = CollectionService()

    tags = await collection_service.get_user_tags(
        db=db,
        user_id=current_user.id
    )

    return {"tags": tags}