"""
Scheduled tasks for paper fetching and processing

This module handles automated paper fetching from arXiv and other scheduled operations.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..claude import ClaudeCliService
from ..database import AsyncSessionLocal
from ..models import TaskLog, Topic, Paper, TopicPaper
from ..schemas import PaperCreate
from ..services.arxiv import ArxivService
from ..services.paper import PaperService
from ..services.report import ReportService
from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class TaskManager:
    """Manager for scheduled tasks"""

    def __init__(self):
        self.arxiv_service = ArxivService()
        self.paper_service = PaperService()
        self.claude_service = ClaudeCliService()
        self.report_service = ReportService()

    async def fetch_daily_papers(self) -> dict:
        """
        Fetch and process daily papers from arXiv

        Returns:
            Dictionary with task results
        """
        task_start = datetime.utcnow()
        papers_processed = 0
        papers_added = 0
        errors_count = 0
        error_messages = []

        logger.info("Starting daily paper fetch task")

        async with AsyncSessionLocal() as db:
            try:
                # Get all active topics
                active_topics = await self._get_active_topics(db)
                if not active_topics:
                    logger.warning("No active topics found for paper fetching")
                    return self._create_task_result(
                        task_start, "success", "No active topics",
                        papers_processed, papers_added, errors_count
                    )

                # Fetch papers for each topic
                all_new_papers = []
                for topic in active_topics:
                    try:
                        topic_papers = await self._fetch_papers_for_topic(db, topic)
                        all_new_papers.extend(topic_papers)
                        papers_processed += len(topic_papers)

                        # Associate papers with topic
                        for paper in topic_papers:
                            await self.paper_service.associate_paper_with_topic(
                                db=db,
                                paper_id=paper.id,
                                topic_id=topic.id,
                                relevance_score=paper.relevance_score
                            )

                        # Small delay between topics to avoid rate limiting
                        await asyncio.sleep(1)

                    except Exception as e:
                        logger.error(f"Error processing topic {topic.name}: {e}")
                        errors_count += 1
                        error_messages.append(f"Topic {topic.name}: {str(e)}")

                papers_added = len(set(paper.id for paper in all_new_papers))

                # Log task completion
                message = f"Processed {papers_processed} papers, added {papers_added} new papers"
                if error_messages:
                    message += f". Errors: {'; '.join(error_messages[:3])}"

                await self._log_task(
                    db, "daily_paper_fetch", "success", message,
                    task_start, papers_processed, papers_added, errors_count
                )

                logger.info(f"Daily paper fetch completed: {message}")

                return self._create_task_result(
                    task_start, "success", message,
                    papers_processed, papers_added, errors_count
                )

            except Exception as e:
                logger.error(f"Daily paper fetch failed: {e}")
                error_message = f"Task failed: {str(e)}"

                await self._log_task(
                    db, "daily_paper_fetch", "failed", error_message,
                    task_start, papers_processed, papers_added, errors_count + 1
                )

                return self._create_task_result(
                    task_start, "failed", error_message,
                    papers_processed, papers_added, errors_count + 1
                )

    async def generate_weekly_reports(self) -> dict:
        """
        Generate weekly reports for all users

        Returns:
            Dictionary with task results
        """
        task_start = datetime.utcnow()
        reports_generated = 0
        errors_count = 0

        logger.info("Starting weekly report generation task")

        async with AsyncSessionLocal() as db:
            try:
                # Get all active users (simplified - you might want to add user activity logic)
                from sqlalchemy import select
                from ..models import User

                stmt = select(User).where(User.is_active == True)
                result = await db.execute(stmt)
                active_users = result.scalars().all()

                # Calculate last week's date range
                today = datetime.utcnow().date()
                days_since_monday = today.weekday()
                last_monday = today - timedelta(days=days_since_monday + 7)
                week_start = datetime.combine(last_monday, datetime.min.time())

                # Generate reports for each user
                for user in active_users:
                    try:
                        report = await self.report_service.generate_weekly_report(
                            db=db,
                            user_id=user.id,
                            week_start_date=week_start
                        )

                        if report:
                            reports_generated += 1
                            logger.info(f"Generated weekly report for user {user.username}")
                        else:
                            logger.info(f"No report generated for user {user.username} (no data)")

                    except Exception as e:
                        logger.error(f"Error generating report for user {user.username}: {e}")
                        errors_count += 1

                message = f"Generated {reports_generated} weekly reports for {len(active_users)} users"
                if errors_count > 0:
                    message += f" with {errors_count} errors"

                await self._log_task(
                    db, "weekly_report_generation", "success", message,
                    task_start, len(active_users), reports_generated, errors_count
                )

                logger.info(f"Weekly report generation completed: {message}")

                return self._create_task_result(
                    task_start, "success", message,
                    len(active_users), reports_generated, errors_count
                )

            except Exception as e:
                logger.error(f"Weekly report generation failed: {e}")
                error_message = f"Task failed: {str(e)}"

                await self._log_task(
                    db, "weekly_report_generation", "failed", error_message,
                    task_start, 0, 0, errors_count + 1
                )

                return self._create_task_result(
                    task_start, "failed", error_message,
                    0, 0, errors_count + 1
                )

    async def _get_active_topics(self, db: AsyncSession) -> List[Topic]:
        """Get all active topics from database"""
        from sqlalchemy import select

        stmt = select(Topic).where(Topic.is_active == True)
        result = await db.execute(stmt)
        return result.scalars().all()

    async def _fetch_papers_for_topic(self, db: AsyncSession, topic: Topic) -> List[Paper]:
        """Fetch new papers for a specific topic"""
        try:
            # Use topic keywords if available, otherwise use topic name
            keywords = topic.keywords if topic.keywords else [topic.name]

            # Fetch papers from yesterday to avoid missing papers
            date_from = datetime.utcnow() - timedelta(days=1)

            # Search arXiv
            paper_data_list = await self.arxiv_service.search_papers(
                keywords=keywords,
                max_results=50,  # Limit per topic
                date_from=date_from
            )

            new_papers = []
            for paper_data in paper_data_list:
                # Convert to PaperCreate schema
                paper_create = PaperCreate(**paper_data)

                # Create paper with AI summary
                paper = await self.paper_service.create_paper(
                    db=db,
                    paper_data=paper_create,
                    generate_summary=True
                )

                if paper:
                    new_papers.append(paper)

            logger.info(f"Fetched {len(new_papers)} papers for topic: {topic.name}")
            return new_papers

        except Exception as e:
            logger.error(f"Error fetching papers for topic {topic.name}: {e}")
            return []

    async def _log_task(
        self,
        db: AsyncSession,
        task_name: str,
        status: str,
        message: str,
        started_at: datetime,
        papers_processed: int = 0,
        papers_added: int = 0,
        errors_count: int = 0
    ):
        """Log task execution"""
        try:
            finished_at = datetime.utcnow()
            duration = int((finished_at - started_at).total_seconds())

            task_log = TaskLog(
                task_name=task_name,
                status=status,
                message=message,
                started_at=started_at,
                finished_at=finished_at,
                duration_seconds=duration,
                papers_processed=papers_processed,
                papers_added=papers_added,
                errors_count=errors_count
            )

            db.add(task_log)
            await db.commit()

        except Exception as e:
            logger.error(f"Error logging task {task_name}: {e}")

    def _create_task_result(
        self,
        started_at: datetime,
        status: str,
        message: str,
        papers_processed: int = 0,
        papers_added: int = 0,
        errors_count: int = 0
    ) -> dict:
        """Create standardized task result"""
        finished_at = datetime.utcnow()
        duration = (finished_at - started_at).total_seconds()

        return {
            'status': status,
            'message': message,
            'started_at': started_at.isoformat(),
            'finished_at': finished_at.isoformat(),
            'duration_seconds': int(duration),
            'papers_processed': papers_processed,
            'papers_added': papers_added,
            'errors_count': errors_count
        }