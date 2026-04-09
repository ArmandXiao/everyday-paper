from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, ConfigDict


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_superuser: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


# Topic Schemas
class TopicBase(BaseModel):
    name: str
    description: Optional[str] = None
    keywords: Optional[List[str]] = None
    is_active: bool = True


class TopicCreate(TopicBase):
    pass


class TopicUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[List[str]] = None
    is_active: Optional[bool] = None


class TopicResponse(TopicBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


# Paper Schemas
class PaperBase(BaseModel):
    arxiv_id: str
    title: str
    abstract: str
    authors: List[str]
    categories: List[str]
    published_date: Optional[datetime] = None
    updated_date: Optional[datetime] = None
    pdf_url: Optional[str] = None
    doi: Optional[str] = None
    comment: Optional[str] = None


class PaperCreate(PaperBase):
    pass


class PaperUpdate(BaseModel):
    title: Optional[str] = None
    abstract: Optional[str] = None
    summary: Optional[str] = None
    key_points: Optional[List[str]] = None
    methodology: Optional[str] = None
    significance: Optional[str] = None
    relevance_score: Optional[int] = None


class PaperResponse(PaperBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    summary: Optional[str] = None
    key_points: Optional[List[str]] = None
    methodology: Optional[str] = None
    significance: Optional[str] = None
    relevance_score: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class PaperSummary(BaseModel):
    """Simplified paper info for lists"""
    id: int
    arxiv_id: str
    title: str
    authors: List[str]
    published_date: Optional[datetime] = None
    relevance_score: Optional[int] = None
    is_collected: bool = False


# Collection Schemas
class CollectionBase(BaseModel):
    paper_id: int
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    rating: Optional[int] = None
    is_favorite: bool = False


class CollectionCreate(CollectionBase):
    pass


class CollectionUpdate(BaseModel):
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    rating: Optional[int] = None
    is_favorite: Optional[bool] = None


class CollectionResponse(CollectionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    paper: PaperSummary
    created_at: datetime
    updated_at: Optional[datetime] = None


# Weekly Report Schemas
class WeeklyReportBase(BaseModel):
    title: str
    week_start_date: datetime
    week_end_date: datetime
    summary: Optional[str] = None
    trending_topics: Optional[List[str]] = None
    notable_papers: Optional[List[dict]] = None
    insights: Optional[str] = None
    recommendations: Optional[str] = None


class WeeklyReportResponse(WeeklyReportBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    total_papers: int
    papers_by_category: Optional[dict] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


# Authentication Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


# Search and Filter Schemas
class PaperSearchParams(BaseModel):
    query: Optional[str] = None
    categories: Optional[List[str]] = None
    authors: Optional[List[str]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_relevance: Optional[int] = None
    topic_id: Optional[int] = None
    page: int = 1
    limit: int = 20


class PaperSearchResponse(BaseModel):
    papers: List[PaperSummary]
    total: int
    page: int
    limit: int
    has_next: bool


# Task Log Schemas
class TaskLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_name: str
    status: str
    message: Optional[str] = None
    duration_seconds: Optional[int] = None
    papers_processed: int
    papers_added: int
    errors_count: int
    started_at: datetime
    finished_at: Optional[datetime] = None


# Statistics Schemas
class UserStats(BaseModel):
    total_papers: int
    collected_papers: int
    active_topics: int
    weekly_reports: int
    favorite_papers: int


class SystemStats(BaseModel):
    total_users: int
    total_papers: int
    total_topics: int
    papers_this_week: int
    last_fetch: Optional[datetime] = None