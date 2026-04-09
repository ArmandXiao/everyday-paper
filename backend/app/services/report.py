"""
Report generation service
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..claude import ClaudeCliService
from ..models import WeeklyReport, User, Paper, Topic, Collection, TopicPaper

logger = logging.getLogger(__name__)


class ReportService:
    """Service for generating and managing reports"""

    def __init__(self):
        self.claude_service = ClaudeCliService()

    async def generate_weekly_report(
        self,
        db: AsyncSession,
        user_id: int,
        week_start_date: datetime
    ) -> Optional[WeeklyReport]:
        """
        Generate a weekly report for a user

        Args:
            db: Database session
            user_id: User ID
            week_start_date: Start date of the week

        Returns:
            Generated report or None if failed
        """
        try:
            week_end_date = week_start_date + timedelta(days=6)

            # Check if report already exists for this week
            existing_stmt = select(WeeklyReport).where(
                and_(
                    WeeklyReport.user_id == user_id,
                    WeeklyReport.week_start_date == week_start_date
                )
            )
            result = await db.execute(existing_stmt)
            existing_report = result.scalar_one_or_none()

            if existing_report:
                logger.info(f"Weekly report already exists for user {user_id}, week {week_start_date.date()}")
                return existing_report

            # Get user's topics
            user_topics = await self._get_user_topics(db, user_id)

            # Get papers for this week
            papers_data = await self._get_week_papers_data(
                db, user_id, week_start_date, week_end_date
            )

            if not papers_data:
                logger.info(f"No papers found for user {user_id} in week {week_start_date.date()}")
                return None

            # Generate report using Claude CLI
            topic_names = [topic.name for topic in user_topics]
            date_range = f"{week_start_date.date()} to {week_end_date.date()}"

            report_data = await self.claude_service.generate_weekly_report(
                papers=papers_data,
                user_topics=topic_names,
                date_range=date_range
            )

            # Calculate statistics
            stats = await self._calculate_week_stats(db, user_id, week_start_date, week_end_date)

            # Create report
            report = WeeklyReport(
                user_id=user_id,
                title=report_data.get('title', f'学术论文周报 ({date_range})'),
                week_start_date=week_start_date,
                week_end_date=week_end_date,
                summary=report_data.get('summary'),
                trending_topics=report_data.get('trending_topics', []),
                notable_papers=report_data.get('notable_papers', []),
                insights=report_data.get('insights'),
                recommendations=report_data.get('recommendations'),
                total_papers=stats['total_papers'],
                papers_by_category=stats['papers_by_category']
            )

            db.add(report)
            await db.commit()
            await db.refresh(report)

            logger.info(f"Weekly report generated for user {user_id}, week {week_start_date.date()}")
            return report

        except Exception as e:
            logger.error(f"Error generating weekly report for user {user_id}: {e}")
            await db.rollback()
            return None

    async def get_user_reports(
        self,
        db: AsyncSession,
        user_id: int,
        limit: int = 10
    ) -> List[WeeklyReport]:
        """
        Get user's weekly reports

        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of reports

        Returns:
            List of reports
        """
        try:
            stmt = (
                select(WeeklyReport)
                .where(WeeklyReport.user_id == user_id)
                .order_by(WeeklyReport.week_start_date.desc())
                .limit(limit)
            )

            result = await db.execute(stmt)
            reports = result.scalars().all()

            logger.info(f"Retrieved {len(reports)} reports for user {user_id}")
            return reports

        except Exception as e:
            logger.error(f"Error getting reports for user {user_id}: {e}")
            return []

    async def get_report_by_id(
        self,
        db: AsyncSession,
        report_id: int,
        user_id: int
    ) -> Optional[WeeklyReport]:
        """
        Get a specific report by ID

        Args:
            db: Database session
            report_id: Report ID
            user_id: User ID for ownership check

        Returns:
            Report object or None if not found
        """
        try:
            stmt = select(WeeklyReport).where(
                and_(
                    WeeklyReport.id == report_id,
                    WeeklyReport.user_id == user_id
                )
            )

            result = await db.execute(stmt)
            report = result.scalar_one_or_none()

            return report

        except Exception as e:
            logger.error(f"Error getting report {report_id}: {e}")
            return None

    async def _get_user_topics(
        self,
        db: AsyncSession,
        user_id: int
    ) -> List[Topic]:
        """Get active topics for a user"""
        stmt = select(Topic).where(
            and_(
                Topic.owner_id == user_id,
                Topic.is_active == True
            )
        )

        result = await db.execute(stmt)
        return result.scalars().all()

    async def _get_week_papers_data(
        self,
        db: AsyncSession,
        user_id: int,
        week_start: datetime,
        week_end: datetime
    ) -> List[dict]:
        """Get papers data for the week"""
        try:
            # Get papers associated with user's topics from this week
            stmt = (
                select(Paper)
                .join(TopicPaper)
                .join(Topic)
                .where(
                    and_(
                        Topic.owner_id == user_id,
                        Topic.is_active == True,
                        Paper.published_date >= week_start,
                        Paper.published_date <= week_end
                    )
                )
                .distinct()
                .order_by(Paper.relevance_score.desc())
                .limit(50)  # Limit to top 50 papers
            )

            result = await db.execute(stmt)
            papers = result.scalars().all()

            # Convert to dict format for Claude CLI
            papers_data = []
            for paper in papers:
                paper_dict = {
                    'title': paper.title,
                    'abstract': paper.abstract[:200] + '...' if len(paper.abstract) > 200 else paper.abstract,
                    'summary': paper.summary or 'No summary available',
                    'authors': paper.authors,
                    'categories': paper.categories,
                    'relevance_score': paper.relevance_score,
                    'published_date': paper.published_date.isoformat() if paper.published_date else None
                }
                papers_data.append(paper_dict)

            return papers_data

        except Exception as e:
            logger.error(f"Error getting week papers data: {e}")
            return []

    async def _calculate_week_stats(
        self,
        db: AsyncSession,
        user_id: int,
        week_start: datetime,
        week_end: datetime
    ) -> dict:
        """Calculate statistics for the week"""
        try:
            # Count total papers for user topics in this week
            total_stmt = (
                select(func.count(Paper.id.distinct()))
                .join(TopicPaper)
                .join(Topic)
                .where(
                    and_(
                        Topic.owner_id == user_id,
                        Topic.is_active == True,
                        Paper.published_date >= week_start,
                        Paper.published_date <= week_end
                    )
                )
            )

            total_result = await db.execute(total_stmt)
            total_papers = total_result.scalar() or 0

            # Count papers by category
            category_stmt = (
                select(
                    func.unnest(Paper.categories).label('category'),
                    func.count().label('count')
                )
                .join(TopicPaper)
                .join(Topic)
                .where(
                    and_(
                        Topic.owner_id == user_id,
                        Topic.is_active == True,
                        Paper.published_date >= week_start,
                        Paper.published_date <= week_end
                    )
                )
                .group_by('category')
                .order_by(func.count().desc())
                .limit(10)
            )

            category_result = await db.execute(category_stmt)
            category_rows = category_result.all()

            papers_by_category = {}
            for row in category_rows:
                papers_by_category[row.category] = row.count

            return {
                'total_papers': total_papers,
                'papers_by_category': papers_by_category
            }

        except Exception as e:
            logger.error(f"Error calculating week stats: {e}")
            return {
                'total_papers': 0,
                'papers_by_category': {}
            }