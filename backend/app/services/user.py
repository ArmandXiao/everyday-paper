"""
User management service
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import User, Paper, Topic, Collection, WeeklyReport, TopicPaper

logger = logging.getLogger(__name__)


class UserService:
    """Service for user management and statistics"""

    async def get_user_stats(
        self,
        db: AsyncSession,
        user_id: int
    ) -> dict:
        """
        Get statistics for a specific user

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Dictionary with user statistics
        """
        try:
            # Count user's papers (via topics)
            papers_stmt = (
                select(func.count(Paper.id.distinct()))
                .join(TopicPaper)
                .join(Topic)
                .where(Topic.owner_id == user_id)
            )
            papers_result = await db.execute(papers_stmt)
            total_papers = papers_result.scalar() or 0

            # Count collected papers
            collected_stmt = select(func.count(Collection.id)).where(
                Collection.user_id == user_id
            )
            collected_result = await db.execute(collected_stmt)
            collected_papers = collected_result.scalar() or 0

            # Count active topics
            topics_stmt = select(func.count(Topic.id)).where(
                and_(Topic.owner_id == user_id, Topic.is_active == True)
            )
            topics_result = await db.execute(topics_stmt)
            active_topics = topics_result.scalar() or 0

            # Count weekly reports
            reports_stmt = select(func.count(WeeklyReport.id)).where(
                WeeklyReport.user_id == user_id
            )
            reports_result = await db.execute(reports_stmt)
            weekly_reports = reports_result.scalar() or 0

            # Count favorite papers
            favorites_stmt = select(func.count(Collection.id)).where(
                and_(
                    Collection.user_id == user_id,
                    Collection.is_favorite == True
                )
            )
            favorites_result = await db.execute(favorites_stmt)
            favorite_papers = favorites_result.scalar() or 0

            stats = {
                'total_papers': total_papers,
                'collected_papers': collected_papers,
                'active_topics': active_topics,
                'weekly_reports': weekly_reports,
                'favorite_papers': favorite_papers
            }

            logger.info(f"Generated stats for user {user_id}: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error getting stats for user {user_id}: {e}")
            return {
                'total_papers': 0,
                'collected_papers': 0,
                'active_topics': 0,
                'weekly_reports': 0,
                'favorite_papers': 0
            }

    async def get_system_stats(
        self,
        db: AsyncSession
    ) -> dict:
        """
        Get system-wide statistics

        Args:
            db: Database session

        Returns:
            Dictionary with system statistics
        """
        try:
            # Count total users
            users_stmt = select(func.count(User.id))
            users_result = await db.execute(users_stmt)
            total_users = users_result.scalar() or 0

            # Count total papers
            papers_stmt = select(func.count(Paper.id))
            papers_result = await db.execute(papers_stmt)
            total_papers = papers_result.scalar() or 0

            # Count total topics
            topics_stmt = select(func.count(Topic.id))
            topics_result = await db.execute(topics_stmt)
            total_topics = topics_result.scalar() or 0

            # Count papers from this week
            week_start = datetime.utcnow() - timedelta(days=7)
            week_papers_stmt = select(func.count(Paper.id)).where(
                Paper.published_date >= week_start
            )
            week_papers_result = await db.execute(week_papers_stmt)
            papers_this_week = week_papers_result.scalar() or 0

            # Get last paper fetch time (most recent paper created_at)
            last_fetch_stmt = select(func.max(Paper.created_at))
            last_fetch_result = await db.execute(last_fetch_stmt)
            last_fetch = last_fetch_result.scalar()

            stats = {
                'total_users': total_users,
                'total_papers': total_papers,
                'total_topics': total_topics,
                'papers_this_week': papers_this_week,
                'last_fetch': last_fetch
            }

            logger.info(f"Generated system stats: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error getting system stats: {e}")
            return {
                'total_users': 0,
                'total_papers': 0,
                'total_topics': 0,
                'papers_this_week': 0,
                'last_fetch': None
            }