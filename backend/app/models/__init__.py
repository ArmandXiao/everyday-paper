from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base


class User(Base):
    """User model for authentication and personalization"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    topics = relationship("Topic", back_populates="owner")
    collections = relationship("Collection", back_populates="user")
    reports = relationship("WeeklyReport", back_populates="user")


class Topic(Base):
    """Research topics that users are interested in"""
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text)
    keywords = Column(JSON)  # Store generated keywords as JSON array
    is_active = Column(Boolean, default=True)

    # Foreign keys
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="topics")
    papers = relationship("Paper", secondary="topic_papers", back_populates="topics")


class Paper(Base):
    """Academic papers from arXiv"""
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    arxiv_id = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    abstract = Column(Text, nullable=False)
    authors = Column(JSON)  # Store authors as JSON array
    categories = Column(JSON)  # Store categories as JSON array
    published_date = Column(DateTime(timezone=True))
    updated_date = Column(DateTime(timezone=True))

    # AI-generated content
    summary = Column(Text)  # Chinese summary
    key_points = Column(JSON)  # Key points as JSON array
    methodology = Column(Text)  # Research methodology
    significance = Column(Text)  # Academic significance
    relevance_score = Column(Integer)  # 1-10 relevance score

    # Paper metadata
    pdf_url = Column(String)
    doi = Column(String)
    comment = Column(Text)  # arXiv comments

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    topics = relationship("Topic", secondary="topic_papers", back_populates="papers")
    collections = relationship("Collection", back_populates="paper")


class TopicPaper(Base):
    """Association table for topics and papers"""
    __tablename__ = "topic_papers"

    topic_id = Column(Integer, ForeignKey("topics.id"), primary_key=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), primary_key=True)
    relevance_score = Column(Integer)  # How relevant is this paper to the topic

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Collection(Base):
    """User's personal paper collections"""
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)

    # Collection metadata
    tags = Column(JSON)  # User-defined tags as JSON array
    notes = Column(Text)  # Personal notes about the paper
    rating = Column(Integer)  # User rating 1-5
    is_favorite = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="collections")
    paper = relationship("Paper", back_populates="collections")


class WeeklyReport(Base):
    """Generated weekly reports for users"""
    __tablename__ = "weekly_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Report metadata
    title = Column(String, nullable=False)
    week_start_date = Column(DateTime(timezone=True), nullable=False)
    week_end_date = Column(DateTime(timezone=True), nullable=False)

    # Report content
    summary = Column(Text)  # Weekly overview
    trending_topics = Column(JSON)  # Hot topics as JSON array
    notable_papers = Column(JSON)  # Recommended papers as JSON
    insights = Column(Text)  # Research insights
    recommendations = Column(Text)  # Next week recommendations

    # Statistics
    total_papers = Column(Integer, default=0)
    papers_by_category = Column(JSON)  # Category distribution

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="reports")


class TaskLog(Base):
    """Log for scheduled tasks and operations"""
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String, nullable=False, index=True)
    status = Column(String, nullable=False)  # success, failed, running
    message = Column(Text)  # Task output or error message
    duration_seconds = Column(Integer)  # Task duration

    # Task metadata
    papers_processed = Column(Integer, default=0)
    papers_added = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)

    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=False)
    finished_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())