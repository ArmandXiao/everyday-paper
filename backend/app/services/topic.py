"""
Topic management service
"""

from __future__ import annotations

import logging
from typing import List, Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..claude import ClaudeCliService
from ..models import Topic, User, Paper, TopicPaper
from ..schemas import TopicCreate, TopicUpdate

logger = logging.getLogger(__name__)


class TopicService:
    """Service for managing research topics"""

    def __init__(self):
        self.claude_service = ClaudeCliService()

    async def create_topic(
        self,
        db: AsyncSession,
        topic_data: TopicCreate,
        owner_id: int
    ) -> Optional[Topic]:
        """
        Create a new research topic with AI-generated keywords

        Args:
            db: Database session
            topic_data: Topic data
            owner_id: Owner user ID

        Returns:
            Created topic or None if failed
        """
        try:
            # Generate keywords if not provided
            keywords = topic_data.keywords
            if not keywords and topic_data.name:
                try:
                    keywords = await self.claude_service.generate_keywords(
                        topic=topic_data.name,
                        num_keywords=7
                    )
                    logger.info(f"Generated keywords for topic '{topic_data.name}': {keywords}")
                except Exception as e:
                    logger.warning(f"Failed to generate keywords for topic '{topic_data.name}': {e}")
                    keywords = []

            # Create topic
            topic = Topic(
                name=topic_data.name,
                description=topic_data.description,
                keywords=keywords,
                is_active=topic_data.is_active,
                owner_id=owner_id
            )

            db.add(topic)
            await db.commit()
            await db.refresh(topic)

            logger.info(f"Topic created: {topic.name} (ID: {topic.id})")
            return topic

        except Exception as e:
            logger.error(f"Error creating topic '{topic_data.name}': {e}")
            await db.rollback()
            return None

    async def get_user_topics(
        self,
        db: AsyncSession,
        user_id: int,
        include_inactive: bool = False
    ) -> List[Topic]:
        """
        Get all topics for a user

        Args:
            db: Database session
            user_id: User ID
            include_inactive: Whether to include inactive topics

        Returns:
            List of user's topics
        """
        try:
            stmt = select(Topic).where(Topic.owner_id == user_id)

            if not include_inactive:
                stmt = stmt.where(Topic.is_active == True)

            stmt = stmt.order_by(Topic.created_at.desc())

            result = await db.execute(stmt)
            topics = result.scalars().all()

            logger.info(f"Retrieved {len(topics)} topics for user {user_id}")
            return topics

        except Exception as e:
            logger.error(f"Error getting topics for user {user_id}: {e}")
            return []

    async def get_topic_by_id(
        self,
        db: AsyncSession,
        topic_id: int,
        user_id: Optional[int] = None
    ) -> Optional[Topic]:
        """
        Get a topic by ID with optional ownership check

        Args:
            db: Database session
            topic_id: Topic ID
            user_id: Optional user ID for ownership check

        Returns:
            Topic object or None if not found/not authorized
        """
        try:
            stmt = select(Topic).where(Topic.id == topic_id)

            if user_id:
                stmt = stmt.where(Topic.owner_id == user_id)

            result = await db.execute(stmt)
            topic = result.scalar_one_or_none()

            return topic

        except Exception as e:
            logger.error(f"Error getting topic {topic_id}: {e}")
            return None

    async def update_topic(
        self,
        db: AsyncSession,
        topic_id: int,
        topic_update: TopicUpdate,
        user_id: int
    ) -> Optional[Topic]:
        """
        Update a topic

        Args:
            db: Database session
            topic_id: Topic ID
            topic_update: Update data
            user_id: User ID for ownership check

        Returns:
            Updated topic or None if failed/not authorized
        """
        try:
            # Get topic with ownership check
            topic = await self.get_topic_by_id(db, topic_id, user_id)
            if not topic:
                logger.warning(f"Topic {topic_id} not found or not owned by user {user_id}")
                return None

            # Update fields
            update_data = topic_update.model_dump(exclude_unset=True)

            # Regenerate keywords if name changed
            if 'name' in update_data and update_data['name'] != topic.name:
                try:
                    new_keywords = await self.claude_service.generate_keywords(
                        topic=update_data['name'],
                        num_keywords=7
                    )
                    update_data['keywords'] = new_keywords
                    logger.info(f"Regenerated keywords for renamed topic: {new_keywords}")
                except Exception as e:
                    logger.warning(f"Failed to regenerate keywords: {e}")

            # Apply updates
            for field, value in update_data.items():
                setattr(topic, field, value)

            await db.commit()
            await db.refresh(topic)

            logger.info(f"Topic {topic_id} updated successfully")
            return topic

        except Exception as e:
            logger.error(f"Error updating topic {topic_id}: {e}")
            await db.rollback()
            return None

    async def delete_topic(
        self,
        db: AsyncSession,
        topic_id: int,
        user_id: int
    ) -> bool:
        """
        Delete a topic and its associations

        Args:
            db: Database session
            topic_id: Topic ID
            user_id: User ID for ownership check

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get topic with ownership check
            topic = await self.get_topic_by_id(db, topic_id, user_id)
            if not topic:
                logger.warning(f"Topic {topic_id} not found or not owned by user {user_id}")
                return False

            # Delete topic-paper associations first
            await db.execute(
                TopicPaper.__table__.delete().where(TopicPaper.topic_id == topic_id)
            )

            # Delete topic
            await db.delete(topic)
            await db.commit()

            logger.info(f"Topic {topic_id} deleted successfully")
            return True

        except Exception as e:
            logger.error(f"Error deleting topic {topic_id}: {e}")
            await db.rollback()
            return False

    async def regenerate_keywords(
        self,
        db: AsyncSession,
        topic_id: int,
        user_id: int,
        num_keywords: int = 7
    ) -> Optional[List[str]]:
        """
        Regenerate keywords for a topic

        Args:
            db: Database session
            topic_id: Topic ID
            user_id: User ID for ownership check
            num_keywords: Number of keywords to generate

        Returns:
            New keywords list or None if failed
        """
        try:
            # Get topic with ownership check
            topic = await self.get_topic_by_id(db, topic_id, user_id)
            if not topic:
                logger.warning(f"Topic {topic_id} not found or not owned by user {user_id}")
                return None

            # Generate new keywords
            keywords = await self.claude_service.generate_keywords(
                topic=topic.name,
                num_keywords=num_keywords
            )

            # Update topic
            topic.keywords = keywords
            await db.commit()

            logger.info(f"Regenerated keywords for topic {topic_id}: {keywords}")
            return keywords

        except Exception as e:
            logger.error(f"Error regenerating keywords for topic {topic_id}: {e}")
            await db.rollback()
            return None

    async def get_topic_stats(
        self,
        db: AsyncSession,
        topic_id: int,
        user_id: int
    ) -> Optional[dict]:
        """
        Get statistics for a topic

        Args:
            db: Database session
            topic_id: Topic ID
            user_id: User ID for ownership check

        Returns:
            Stats dictionary or None if failed
        """
        try:
            # Get topic with ownership check
            topic = await self.get_topic_by_id(db, topic_id, user_id)
            if not topic:
                return None

            # Count associated papers
            stmt = select(func.count(TopicPaper.paper_id)).where(
                TopicPaper.topic_id == topic_id
            )
            result = await db.execute(stmt)
            paper_count = result.scalar()

            # Get average relevance score
            stmt = select(func.avg(TopicPaper.relevance_score)).where(
                TopicPaper.topic_id == topic_id
            )
            result = await db.execute(stmt)
            avg_relevance = result.scalar() or 0

            # Get recent papers count (last 7 days)
            from datetime import datetime, timedelta
            recent_date = datetime.utcnow() - timedelta(days=7)

            stmt = (
                select(func.count(Paper.id))
                .join(TopicPaper)
                .where(
                    and_(
                        TopicPaper.topic_id == topic_id,
                        Paper.published_date >= recent_date
                    )
                )
            )
            result = await db.execute(stmt)
            recent_papers = result.scalar()

            stats = {
                'total_papers': paper_count,
                'average_relevance': round(float(avg_relevance), 2),
                'recent_papers': recent_papers,
                'keywords_count': len(topic.keywords) if topic.keywords else 0
            }

            logger.info(f"Generated stats for topic {topic_id}: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error getting stats for topic {topic_id}: {e}")
            return None