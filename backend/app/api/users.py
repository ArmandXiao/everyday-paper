"""
Users API routes
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import User
from ..schemas import UserStats, SystemStats
from ..services.user import UserService
from .auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get statistics for the current user
    """
    user_service = UserService()

    stats = await user_service.get_user_stats(
        db=db,
        user_id=current_user.id
    )

    return stats


@router.get("/stats/system", response_model=SystemStats)
async def get_system_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get system-wide statistics (admin only)
    """
    if not current_user.is_superuser:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    user_service = UserService()

    stats = await user_service.get_system_stats(db=db)

    return stats