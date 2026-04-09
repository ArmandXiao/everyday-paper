"""
Collection management service
"""

from __future__ import annotations

import logging
from typing import List, Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models import Collection, Paper, User
from ..schemas import PaperSummary

logger = logging.getLogger(__name__)


class CollectionService:
    """Service for managing user paper collections"""

    async def add_to_collection(
        self,
        db: AsyncSession,
        user_id: int,
        paper_id: int,
        tags: Optional[List[str]] = None,
        notes: Optional[str] = None,
        rating: Optional[int] = None,
        is_favorite: bool = False
    ) -> Optional[Collection]:
        """
        Add a paper to user's collection

        Args:
            db: Database session
            user_id: User ID
            paper_id: Paper ID
            tags: Optional tags
            notes: Optional notes
            rating: Optional rating (1-5)
            is_favorite: Whether to mark as favorite

        Returns:
            Collection object or None if failed
        """
        try:
            # Check if already in collection
            stmt = select(Collection).where(
                and_(
                    Collection.user_id == user_id,
                    Collection.paper_id == paper_id
                )
            )
            result = await db.execute(stmt)
            existing = result.scalar_one_or_none()

            if existing:
                logger.info(f"Paper {paper_id} already in user {user_id} collection")
                return existing

            # Check if paper exists
            paper_stmt = select(Paper).where(Paper.id == paper_id)
            paper_result = await db.execute(paper_stmt)
            paper = paper_result.scalar_one_or_none()

            if not paper:
                logger.warning(f"Paper {paper_id} not found")
                return None

            # Create collection entry
            collection = Collection(
                user_id=user_id,
                paper_id=paper_id,
                tags=tags or [],
                notes=notes,
                rating=rating,
                is_favorite=is_favorite
            )

            db.add(collection)
            await db.commit()
            await db.refresh(collection, ['paper'])

            logger.info(f"Paper {paper_id} added to collection for user {user_id}")
            return collection

        except Exception as e:
            logger.error(f"Error adding paper {paper_id} to collection for user {user_id}: {e}")
            await db.rollback()
            return None

    async def get_user_collections(
        self,
        db: AsyncSession,
        user_id: int,
        favorites_only: bool = False,
        tags: Optional[List[str]] = None,
        page: int = 1,
        limit: int = 20
    ) -> List[Collection]:
        """
        Get user's collection with filtering

        Args:
            db: Database session
            user_id: User ID
            favorites_only: Show only favorites
            tags: Filter by tags
            page: Page number
            limit: Items per page

        Returns:
            List of collection entries
        """
        try:
            stmt = (
                select(Collection)
                .options(selectinload(Collection.paper))
                .where(Collection.user_id == user_id)
            )

            # Apply filters
            if favorites_only:
                stmt = stmt.where(Collection.is_favorite == True)

            if tags:
                # PostgreSQL array contains operation
                for tag in tags:
                    stmt = stmt.where(Collection.tags.contains([tag]))

            # Apply ordering and pagination
            stmt = (
                stmt
                .order_by(Collection.created_at.desc())
                .offset((page - 1) * limit)
                .limit(limit)
            )

            result = await db.execute(stmt)
            collections = result.scalars().all()

            logger.info(f"Retrieved {len(collections)} collection items for user {user_id}")
            return collections

        except Exception as e:
            logger.error(f"Error getting collections for user {user_id}: {e}")
            return []

    async def get_collection_by_id(
        self,
        db: AsyncSession,
        collection_id: int,
        user_id: int
    ) -> Optional[Collection]:
        """
        Get a specific collection entry

        Args:
            db: Database session
            collection_id: Collection ID
            user_id: User ID for ownership check

        Returns:
            Collection object or None if not found
        """
        try:
            stmt = (
                select(Collection)
                .options(selectinload(Collection.paper))
                .where(
                    and_(
                        Collection.id == collection_id,
                        Collection.user_id == user_id
                    )
                )
            )

            result = await db.execute(stmt)
            collection = result.scalar_one_or_none()

            return collection

        except Exception as e:
            logger.error(f"Error getting collection {collection_id}: {e}")
            return None

    async def update_collection(
        self,
        db: AsyncSession,
        collection_id: int,
        user_id: int,
        tags: Optional[List[str]] = None,
        notes: Optional[str] = None,
        rating: Optional[int] = None,
        is_favorite: Optional[bool] = None
    ) -> Optional[Collection]:
        """
        Update a collection entry

        Args:
            db: Database session
            collection_id: Collection ID
            user_id: User ID for ownership check
            tags: New tags
            notes: New notes
            rating: New rating
            is_favorite: New favorite status

        Returns:
            Updated collection or None if failed
        """
        try:
            collection = await self.get_collection_by_id(db, collection_id, user_id)

            if not collection:
                logger.warning(f"Collection {collection_id} not found for user {user_id}")
                return None

            # Update fields
            if tags is not None:
                collection.tags = tags
            if notes is not None:
                collection.notes = notes
            if rating is not None:
                collection.rating = rating
            if is_favorite is not None:
                collection.is_favorite = is_favorite

            await db.commit()
            await db.refresh(collection)

            logger.info(f"Collection {collection_id} updated for user {user_id}")
            return collection

        except Exception as e:
            logger.error(f"Error updating collection {collection_id}: {e}")
            await db.rollback()
            return None

    async def remove_from_collection(
        self,
        db: AsyncSession,
        collection_id: int,
        user_id: int
    ) -> bool:
        """
        Remove a paper from collection

        Args:
            db: Database session
            collection_id: Collection ID
            user_id: User ID for ownership check

        Returns:
            True if successful, False otherwise
        """
        try:
            collection = await self.get_collection_by_id(db, collection_id, user_id)

            if not collection:
                logger.warning(f"Collection {collection_id} not found for user {user_id}")
                return False

            await db.delete(collection)
            await db.commit()

            logger.info(f"Collection {collection_id} removed for user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Error removing collection {collection_id}: {e}")
            await db.rollback()
            return False

    async def get_user_tags(
        self,
        db: AsyncSession,
        user_id: int
    ) -> List[str]:
        """
        Get all tags used by a user

        Args:
            db: Database session
            user_id: User ID

        Returns:
            List of unique tags
        """
        try:
            # This query gets all tag arrays and flattens them
            stmt = select(Collection.tags).where(
                and_(
                    Collection.user_id == user_id,
                    Collection.tags.isnot(None)
                )
            )

            result = await db.execute(stmt)
            tag_arrays = result.scalars().all()

            # Flatten and deduplicate
            all_tags = set()
            for tag_array in tag_arrays:
                if tag_array:
                    all_tags.update(tag_array)

            sorted_tags = sorted(list(all_tags))

            logger.info(f"Retrieved {len(sorted_tags)} unique tags for user {user_id}")
            return sorted_tags

        except Exception as e:
            logger.error(f"Error getting tags for user {user_id}: {e}")
            return []

    async def is_paper_collected(
        self,
        db: AsyncSession,
        user_id: int,
        paper_id: int
    ) -> bool:
        """
        Check if a paper is in user's collection

        Args:
            db: Database session
            user_id: User ID
            paper_id: Paper ID

        Returns:
            True if collected, False otherwise
        """
        try:
            stmt = select(Collection.id).where(
                and_(
                    Collection.user_id == user_id,
                    Collection.paper_id == paper_id
                )
            )

            result = await db.execute(stmt)
            collection_id = result.scalar_one_or_none()

            return collection_id is not None

        except Exception as e:
            logger.error(f"Error checking collection status for paper {paper_id}: {e}")
            return False