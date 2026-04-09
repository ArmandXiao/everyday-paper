"""
Topics API routes
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import TopicCreate, TopicResponse, TopicUpdate
from ..services.topic import TopicService
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
async def create_topic(
    topic_data: TopicCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new research topic
    """
    topic_service = TopicService()

    topic = await topic_service.create_topic(
        db=db,
        topic_data=topic_data,
        owner_id=current_user.id
    )

    if not topic:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create topic"
        )

    logger.info(f"Topic created: {topic.name} by user {current_user.username}")
    return topic


@router.get("/", response_model=List[TopicResponse])
async def get_user_topics(
    include_inactive: bool = Query(False, description="Include inactive topics"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all topics for the current user
    """
    topic_service = TopicService()

    topics = await topic_service.get_user_topics(
        db=db,
        user_id=current_user.id,
        include_inactive=include_inactive
    )

    return topics


@router.get("/{topic_id}", response_model=TopicResponse)
async def get_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific topic by ID
    """
    topic_service = TopicService()

    topic = await topic_service.get_topic_by_id(
        db=db,
        topic_id=topic_id,
        user_id=current_user.id
    )

    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )

    return topic


@router.put("/{topic_id}", response_model=TopicResponse)
async def update_topic(
    topic_id: int,
    topic_update: TopicUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a topic
    """
    topic_service = TopicService()

    topic = await topic_service.update_topic(
        db=db,
        topic_id=topic_id,
        topic_update=topic_update,
        user_id=current_user.id
    )

    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found or update failed"
        )

    logger.info(f"Topic updated: {topic.name} by user {current_user.username}")
    return topic


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topic(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a topic
    """
    topic_service = TopicService()

    success = await topic_service.delete_topic(
        db=db,
        topic_id=topic_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found or deletion failed"
        )

    logger.info(f"Topic deleted: ID {topic_id} by user {current_user.username}")


@router.post("/{topic_id}/regenerate-keywords")
async def regenerate_keywords(
    topic_id: int,
    num_keywords: int = Query(7, ge=3, le=15, description="Number of keywords to generate"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Regenerate keywords for a topic using Claude CLI
    """
    topic_service = TopicService()

    keywords = await topic_service.regenerate_keywords(
        db=db,
        topic_id=topic_id,
        user_id=current_user.id,
        num_keywords=num_keywords
    )

    if keywords is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found or keyword generation failed"
        )

    logger.info(f"Keywords regenerated for topic {topic_id}")
    return {"keywords": keywords}


@router.get("/{topic_id}/stats")
async def get_topic_stats(
    topic_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get statistics for a topic
    """
    topic_service = TopicService()

    stats = await topic_service.get_topic_stats(
        db=db,
        topic_id=topic_id,
        user_id=current_user.id
    )

    if stats is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )

    return stats