"""
Admin API routes for task management
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..tasks import run_daily_fetch_now, run_weekly_reports_now
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/tasks/fetch-papers")
async def trigger_paper_fetch(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually trigger daily paper fetch (admin only)
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        result = await run_daily_fetch_now()
        logger.info(f"Manual paper fetch triggered by {current_user.username}")
        return result

    except Exception as e:
        logger.error(f"Manual paper fetch failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Paper fetch failed: {str(e)}"
        )


@router.post("/tasks/generate-reports")
async def trigger_report_generation(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually trigger weekly report generation (admin only)
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    try:
        result = await run_weekly_reports_now()
        logger.info(f"Manual report generation triggered by {current_user.username}")
        return result

    except Exception as e:
        logger.error(f"Manual report generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}"
        )


@router.get("/tasks/status")
async def get_task_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get scheduler and task status (admin only)
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    from ..tasks.jobs import get_scheduler

    scheduler = get_scheduler()

    if not scheduler:
        return {
            "scheduler_running": False,
            "jobs": []
        }

    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
            "trigger": str(job.trigger)
        })

    return {
        "scheduler_running": scheduler.running,
        "jobs": jobs
    }