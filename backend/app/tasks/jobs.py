"""
APScheduler configuration and job management

This module sets up the APScheduler for automated tasks like daily paper fetching.
"""

from __future__ import annotations

import logging
import pytz
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor

from .scheduler import TaskManager
from ..config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Global scheduler instance
scheduler: Optional[AsyncIOScheduler] = None
task_manager: Optional[TaskManager] = None


def create_scheduler() -> AsyncIOScheduler:
    """Create and configure APScheduler"""

    # Job stores
    jobstores = {
        'default': MemoryJobStore()
    }

    # Executors
    executors = {
        'default': AsyncIOExecutor()
    }

    # Job defaults
    job_defaults = {
        'coalesce': False,
        'max_instances': 1,
        'misfire_grace_time': 3600  # 1 hour grace time
    }

    # Create scheduler
    scheduler = AsyncIOScheduler(
        jobstores=jobstores,
        executors=executors,
        job_defaults=job_defaults,
        timezone=pytz.timezone(settings.timezone)
    )

    return scheduler


async def setup_scheduled_jobs():
    """Set up all scheduled jobs"""
    global scheduler, task_manager

    if not scheduler:
        logger.error("Scheduler not initialized")
        return

    if not task_manager:
        task_manager = TaskManager()

    # Daily paper fetch job - runs at specified hour Beijing time
    scheduler.add_job(
        task_manager.fetch_daily_papers,
        'cron',
        hour=settings.paper_fetch_hour,
        minute=0,
        id='daily_paper_fetch',
        name='Daily Paper Fetch',
        replace_existing=True
    )

    # Weekly report generation - runs on Sunday at 9 AM Beijing time
    scheduler.add_job(
        task_manager.generate_weekly_reports,
        'cron',
        day_of_week=settings.weekly_report_day,
        hour=9,
        minute=0,
        id='weekly_report_generation',
        name='Weekly Report Generation',
        replace_existing=True
    )

    logger.info("Scheduled jobs configured:")
    logger.info(f"- Daily paper fetch: {settings.paper_fetch_hour}:00 {settings.timezone}")
    logger.info(f"- Weekly reports: Sunday 09:00 {settings.timezone}")


async def start_scheduler():
    """Start the scheduler"""
    global scheduler

    try:
        if not scheduler:
            scheduler = create_scheduler()

        await setup_scheduled_jobs()
        scheduler.start()
        logger.info("APScheduler started successfully")

    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}")
        raise


async def shutdown_scheduler():
    """Shutdown the scheduler gracefully"""
    global scheduler

    if scheduler and scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("APScheduler shut down")


def get_scheduler() -> Optional[AsyncIOScheduler]:
    """Get the current scheduler instance"""
    return scheduler


def get_task_manager() -> Optional[TaskManager]:
    """Get the current task manager instance"""
    return task_manager


# Manual task execution functions for testing/admin
async def run_daily_fetch_now():
    """Manually trigger daily paper fetch"""
    global task_manager

    if not task_manager:
        task_manager = TaskManager()

    logger.info("Manual daily paper fetch triggered")
    return await task_manager.fetch_daily_papers()


async def run_weekly_reports_now():
    """Manually trigger weekly report generation"""
    global task_manager

    if not task_manager:
        task_manager = TaskManager()

    logger.info("Manual weekly report generation triggered")
    return await task_manager.generate_weekly_reports()