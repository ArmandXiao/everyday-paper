"""
Papers API routes
"""

from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import (
    PaperResponse,
    PaperSearchParams,
    PaperSearchResponse,
    PaperSummary
)
from ..services.paper import PaperService
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/search", response_model=PaperSearchResponse)
async def search_papers(
    query: Optional[str] = Query(None, description="Search query"),
    categories: Optional[List[str]] = Query(None, description="Paper categories"),
    authors: Optional[List[str]] = Query(None, description="Author names"),
    min_relevance: Optional[int] = Query(None, ge=1, le=10, description="Minimum relevance score"),
    topic_id: Optional[int] = Query(None, description="Topic ID filter"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Search papers with filtering and pagination
    """
    paper_service = PaperService()

    search_params = PaperSearchParams(
        query=query,
        categories=categories,
        authors=authors,
        min_relevance=min_relevance,
        topic_id=topic_id,
        page=page,
        limit=limit
    )

    papers, total = await paper_service.search_papers(
        db=db,
        params=search_params,
        user_id=current_user.id
    )

    # Convert to summary format
    paper_summaries = []
    for paper in papers:
        summary = PaperSummary(
            id=paper.id,
            arxiv_id=paper.arxiv_id,
            title=paper.title,
            authors=paper.authors,
            published_date=paper.published_date,
            relevance_score=paper.relevance_score,
            is_collected=getattr(paper, 'is_collected', False)
        )
        paper_summaries.append(summary)

    return PaperSearchResponse(
        papers=paper_summaries,
        total=total,
        page=page,
        limit=limit,
        has_next=(page * limit) < total
    )


@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific paper by ID
    """
    paper_service = PaperService()

    paper = await paper_service.get_paper_by_id(
        db=db,
        paper_id=paper_id,
        user_id=current_user.id
    )

    if not paper:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found"
        )

    return paper


@router.get("/topic/{topic_id}", response_model=List[PaperSummary])
async def get_papers_by_topic(
    topic_id: int,
    limit: int = Query(50, ge=1, le=100, description="Maximum number of papers"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get papers associated with a specific topic
    """
    paper_service = PaperService()

    papers = await paper_service.get_papers_for_topic(
        db=db,
        topic_id=topic_id,
        limit=limit
    )

    # Convert to summary format
    paper_summaries = []
    for paper in papers:
        summary = PaperSummary(
            id=paper.id,
            arxiv_id=paper.arxiv_id,
            title=paper.title,
            authors=paper.authors,
            published_date=paper.published_date,
            relevance_score=paper.relevance_score
        )
        paper_summaries.append(summary)

    return paper_summaries


@router.get("/trending", response_model=List[PaperSummary])
async def get_trending_papers(
    days: int = Query(7, ge=1, le=30, description="Number of days to look back"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of papers"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get trending papers based on collections and relevance
    """
    paper_service = PaperService()

    papers = await paper_service.get_trending_papers(
        db=db,
        days=days,
        limit=limit
    )

    # Convert to summary format
    paper_summaries = []
    for paper in papers:
        summary = PaperSummary(
            id=paper.id,
            arxiv_id=paper.arxiv_id,
            title=paper.title,
            authors=paper.authors,
            published_date=paper.published_date,
            relevance_score=paper.relevance_score
        )
        paper_summaries.append(summary)

    return paper_summaries


@router.post("/{paper_id}/regenerate-summary")
async def regenerate_paper_summary(
    paper_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Regenerate AI summary for a paper
    """
    paper_service = PaperService()

    success = await paper_service.update_paper_summary(
        db=db,
        paper_id=paper_id,
        force_regenerate=True
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paper not found or summary generation failed"
        )

    return {"message": "Summary regenerated successfully"}