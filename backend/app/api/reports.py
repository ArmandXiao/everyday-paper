"""
Reports API routes
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import WeeklyReportResponse
from ..services.report import ReportService
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/weekly", response_model=List[WeeklyReportResponse])
async def get_weekly_reports(
    limit: int = Query(10, ge=1, le=50, description="Maximum number of reports"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's weekly reports
    """
    report_service = ReportService()

    reports = await report_service.get_user_reports(
        db=db,
        user_id=current_user.id,
        limit=limit
    )

    return reports


@router.get("/weekly/{report_id}", response_model=WeeklyReportResponse)
async def get_weekly_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific weekly report
    """
    report_service = ReportService()

    report = await report_service.get_report_by_id(
        db=db,
        report_id=report_id,
        user_id=current_user.id
    )

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )

    return report


@router.post("/weekly/generate")
async def generate_weekly_report(
    week_start: Optional[datetime] = Query(None, description="Week start date (defaults to last week)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a new weekly report for the specified week
    """
    report_service = ReportService()

    # Default to last week if not specified
    if not week_start:
        today = datetime.utcnow().date()
        days_since_monday = today.weekday()
        last_monday = today - timedelta(days=days_since_monday + 7)
        week_start = datetime.combine(last_monday, datetime.min.time())

    report = await report_service.generate_weekly_report(
        db=db,
        user_id=current_user.id,
        week_start_date=week_start
    )

    if not report:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to generate weekly report"
        )

    logger.info(f"Weekly report generated for user {current_user.username}")
    return {"message": "Weekly report generated successfully", "report_id": report.id}