"""
Paper management service
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..claude import ClaudeCliService
from ..models import Paper, Topic, TopicPaper, User, Collection
from ..schemas import PaperCreate, PaperSearchParams

logger = logging.getLogger(__name__)


class PaperService:
    """Service for managing papers"""

    def __init__(self):
        self.claude_service = ClaudeCliService()

    async def create_paper(
        self,
        db: AsyncSession,
        paper_data: PaperCreate,
        generate_summary: bool = True
    ) -> Optional[Paper]:
        """
        Create a new paper with optional AI-generated summary

        Args:
            db: Database session
            paper_data: Paper data
            generate_summary: Whether to generate AI summary

        Returns:
            Created paper or None if failed
        """
        try:
            # Check if paper already exists
            stmt = select(Paper).where(Paper.arxiv_id == paper_data.arxiv_id)
            result = await db.execute(stmt)
            existing_paper = result.scalar_one_or_none()

            if existing_paper:
                logger.info(f"Paper already exists: {paper_data.arxiv_id}")
                return existing_paper

            # Create paper
            paper = Paper(**paper_data.model_dump())

            # Generate AI summary if requested
            if generate_summary:
                try:
                    summary_data = await self.claude_service.summarize_paper(
                        title=paper_data.title,
                        abstract=paper_data.abstract,
                        authors=paper_data.authors,
                        categories=paper_data.categories
                    )

                    paper.summary = summary_data.get('summary')
                    paper.key_points = summary_data.get('key_points', [])
                    paper.methodology = summary_data.get('methodology')
                    paper.significance = summary_data.get('significance')
                    paper.relevance_score = summary_data.get('relevance_score', 5)

                    logger.info(f"Generated summary for paper: {paper_data.arxiv_id}")

                except Exception as e:
                    logger.warning(f"Failed to generate summary for {paper_data.arxiv_id}: {e}")
                    # Continue without summary

            db.add(paper)
            await db.commit()
            await db.refresh(paper)

            logger.info(f"Paper created: {paper_data.arxiv_id}")
            return paper

        except Exception as e:
            logger.error(f"Error creating paper {paper_data.arxiv_id}: {e}")
            await db.rollback()
            return None

    async def search_papers(
        self,
        db: AsyncSession,
        params: PaperSearchParams,
        user_id: Optional[int] = None
    ) -> Tuple[List[Paper], int]:
        """
        Search papers with filtering and pagination

        Args:
            db: Database session
            params: Search parameters
            user_id: Optional user ID to include collection status

        Returns:
            Tuple of (papers, total_count)
        """
        try:
            # Build base query
            stmt = select(Paper)

            # Apply filters
            conditions = []

            # Text search in title and abstract
            if params.query:
                search_term = f"%{params.query}%"
                conditions.append(
                    or_(
                        Paper.title.ilike(search_term),
                        Paper.abstract.ilike(search_term),
                        Paper.summary.ilike(search_term)
                    )
                )

            # Category filter
            if params.categories:
                conditions.append(
                    Paper.categories.op('&&')(params.categories)  # PostgreSQL array overlap
                )

            # Author filter
            if params.authors:
                author_conditions = []
                for author in params.authors:
                    author_term = f"%{author}%"
                    author_conditions.append(
                        func.array_to_string(Paper.authors, ' ').ilike(author_term)
                    )
                conditions.append(or_(*author_conditions))

            # Date range filter
            if params.date_from:
                conditions.append(Paper.published_date >= params.date_from)
            if params.date_to:
                conditions.append(Paper.published_date <= params.date_to)

            # Relevance score filter
            if params.min_relevance:
                conditions.append(Paper.relevance_score >= params.min_relevance)

            # Topic filter
            if params.topic_id:
                stmt = stmt.join(TopicPaper).where(TopicPaper.topic_id == params.topic_id)

            # Apply all conditions
            if conditions:
                stmt = stmt.where(and_(*conditions))

            # Get total count
            count_stmt = select(func.count()).select_from(stmt.subquery())
            count_result = await db.execute(count_stmt)
            total = count_result.scalar()

            # Apply ordering, pagination
            stmt = stmt.order_by(Paper.published_date.desc())
            stmt = stmt.offset((params.page - 1) * params.limit).limit(params.limit)

            # Execute query
            result = await db.execute(stmt)
            papers = result.scalars().all()

            logger.info(f"Found {total} papers matching search criteria")
            return papers, total

        except Exception as e:
            logger.error(f"Error searching papers: {e}")
            return [], 0

    async def get_paper_by_id(
        self,
        db: AsyncSession,
        paper_id: int,
        user_id: Optional[int] = None
    ) -> Optional[Paper]:
        """
        Get a paper by ID with optional collection info

        Args:
            db: Database session
            paper_id: Paper ID
            user_id: Optional user ID to include collection status

        Returns:
            Paper object or None if not found
        """
        try:
            stmt = select(Paper).where(Paper.id == paper_id)
            result = await db.execute(stmt)
            paper = result.scalar_one_or_none()

            if paper and user_id:
                # Check if paper is in user's collection
                collection_stmt = select(Collection).where(
                    and_(
                        Collection.user_id == user_id,
                        Collection.paper_id == paper_id
                    )
                )
                collection_result = await db.execute(collection_stmt)
                collection = collection_result.scalar_one_or_none()

                # Add collection info to paper object
                paper.is_collected = collection is not None
                if collection:
                    paper.collection = collection

            return paper

        except Exception as e:
            logger.error(f"Error getting paper {paper_id}: {e}")
            return None

    async def get_papers_for_topic(
        self,
        db: AsyncSession,
        topic_id: int,
        limit: int = 50
    ) -> List[Paper]:
        """
        Get papers associated with a topic

        Args:
            db: Database session
            topic_id: Topic ID
            limit: Maximum number of papers

        Returns:
            List of papers
        """
        try:
            stmt = (
                select(Paper)
                .join(TopicPaper)
                .where(TopicPaper.topic_id == topic_id)
                .order_by(TopicPaper.relevance_score.desc(), Paper.published_date.desc())
                .limit(limit)
            )

            result = await db.execute(stmt)
            papers = result.scalars().all()

            logger.info(f"Retrieved {len(papers)} papers for topic {topic_id}")
            return papers

        except Exception as e:
            logger.error(f"Error getting papers for topic {topic_id}: {e}")
            return []

    async def associate_paper_with_topic(
        self,
        db: AsyncSession,
        paper_id: int,
        topic_id: int,
        relevance_score: Optional[int] = None
    ) -> bool:
        """
        Associate a paper with a topic

        Args:
            db: Database session
            paper_id: Paper ID
            topic_id: Topic ID
            relevance_score: Optional relevance score

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if association already exists
            stmt = select(TopicPaper).where(
                and_(
                    TopicPaper.paper_id == paper_id,
                    TopicPaper.topic_id == topic_id
                )
            )
            result = await db.execute(stmt)
            existing = result.scalar_one_or_none()

            if existing:
                logger.info(f"Paper {paper_id} already associated with topic {topic_id}")
                return True

            # Create association
            topic_paper = TopicPaper(
                paper_id=paper_id,
                topic_id=topic_id,
                relevance_score=relevance_score or 5
            )

            db.add(topic_paper)
            await db.commit()

            logger.info(f"Associated paper {paper_id} with topic {topic_id}")
            return True

        except Exception as e:
            logger.error(f"Error associating paper {paper_id} with topic {topic_id}: {e}")
            await db.rollback()
            return False

    async def update_paper_summary(
        self,
        db: AsyncSession,
        paper_id: int,
        force_regenerate: bool = False
    ) -> bool:
        """
        Update or regenerate paper summary using Claude CLI

        Args:
            db: Database session
            paper_id: Paper ID
            force_regenerate: Whether to regenerate even if summary exists

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get paper
            stmt = select(Paper).where(Paper.id == paper_id)
            result = await db.execute(stmt)
            paper = result.scalar_one_or_none()

            if not paper:
                logger.warning(f"Paper not found: {paper_id}")
                return False

            # Check if summary exists and we're not forcing regeneration
            if paper.summary and not force_regenerate:
                logger.info(f"Paper {paper_id} already has summary")
                return True

            # Generate new summary
            summary_data = await self.claude_service.summarize_paper(
                title=paper.title,
                abstract=paper.abstract,
                authors=paper.authors,
                categories=paper.categories
            )

            # Update paper
            paper.summary = summary_data.get('summary')
            paper.key_points = summary_data.get('key_points', [])
            paper.methodology = summary_data.get('methodology')
            paper.significance = summary_data.get('significance')
            paper.relevance_score = summary_data.get('relevance_score', paper.relevance_score or 5)

            await db.commit()

            logger.info(f"Updated summary for paper {paper_id}")
            return True

        except Exception as e:
            logger.error(f"Error updating summary for paper {paper_id}: {e}")
            await db.rollback()
            return False

    async def get_trending_papers(
        self,
        db: AsyncSession,
        days: int = 7,
        limit: int = 10
    ) -> List[Paper]:
        """
        Get trending papers based on collections and relevance scores

        Args:
            db: Database session
            days: Number of days to look back
            limit: Maximum number of papers

        Returns:
            List of trending papers
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)

            # Subquery to count collections per paper
            collection_counts = (
                select(
                    Collection.paper_id,
                    func.count(Collection.id).label('collection_count')
                )
                .where(Collection.created_at >= cutoff_date)
                .group_by(Collection.paper_id)
                .subquery()
            )

            # Main query
            stmt = (
                select(Paper)
                .outerjoin(collection_counts, Paper.id == collection_counts.c.paper_id)
                .where(Paper.published_date >= cutoff_date)
                .order_by(
                    func.coalesce(collection_counts.c.collection_count, 0).desc(),
                    Paper.relevance_score.desc(),
                    Paper.published_date.desc()
                )
                .limit(limit)
            )

            result = await db.execute(stmt)
            papers = result.scalars().all()

            logger.info(f"Retrieved {len(papers)} trending papers")
            return papers

        except Exception as e:
            logger.error(f"Error getting trending papers: {e}")
            return []