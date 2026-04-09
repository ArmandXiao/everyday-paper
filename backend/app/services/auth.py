"""
Authentication and authorization services
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..config import get_settings
from ..models import User

logger = logging.getLogger(__name__)
settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Service for user authentication and authorization"""

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        """Generate password hash"""
        return pwd_context.hash(password)

    @staticmethod
    async def authenticate_user(
        db: AsyncSession,
        username: str,
        password: str
    ) -> Optional[User]:
        """
        Authenticate user with username/email and password

        Args:
            db: Database session
            username: Username or email
            password: Plain text password

        Returns:
            User object if authentication successful, None otherwise
        """
        try:
            # Try to find user by username or email
            stmt = select(User).where(
                (User.username == username) | (User.email == username)
            )
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()

            if not user:
                logger.warning(f"User not found: {username}")
                return None

            if not user.is_active:
                logger.warning(f"Inactive user attempted login: {username}")
                return None

            if not AuthService.verify_password(password, user.hashed_password):
                logger.warning(f"Invalid password for user: {username}")
                return None

            logger.info(f"User authenticated successfully: {username}")
            return user

        except Exception as e:
            logger.error(f"Error authenticating user {username}: {e}")
            return None

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Create JWT access token

        Args:
            data: Data to encode in token
            expires_delta: Token expiration time

        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.jwt_access_token_expire_minutes
            )

        to_encode.update({"exp": expire})

        encoded_jwt = jwt.encode(
            to_encode,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm
        )

        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Optional[str]:
        """
        Verify JWT token and extract username

        Args:
            token: JWT token to verify

        Returns:
            Username if token is valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm]
            )

            username: str = payload.get("sub")
            if username is None:
                return None

            return username

        except JWTError as e:
            logger.warning(f"JWT verification failed: {e}")
            return None

    @staticmethod
    async def get_current_user(db: AsyncSession, token: str) -> Optional[User]:
        """
        Get current user from JWT token

        Args:
            db: Database session
            token: JWT token

        Returns:
            User object if token is valid, None otherwise
        """
        username = AuthService.verify_token(token)
        if not username:
            return None

        try:
            stmt = select(User).where(User.username == username)
            result = await db.execute(stmt)
            user = result.scalar_one_or_none()

            if not user or not user.is_active:
                return None

            return user

        except Exception as e:
            logger.error(f"Error getting current user: {e}")
            return None

    @staticmethod
    async def create_user(
        db: AsyncSession,
        email: str,
        username: str,
        password: str,
        full_name: Optional[str] = None,
        is_superuser: bool = False
    ) -> Optional[User]:
        """
        Create a new user

        Args:
            db: Database session
            email: User email
            username: Username
            password: Plain text password
            full_name: Full name (optional)
            is_superuser: Whether user is superuser

        Returns:
            Created user object or None if failed
        """
        try:
            # Check if user already exists
            stmt = select(User).where(
                (User.email == email) | (User.username == username)
            )
            result = await db.execute(stmt)
            existing_user = result.scalar_one_or_none()

            if existing_user:
                logger.warning(f"User already exists: {email} or {username}")
                return None

            # Create new user
            hashed_password = AuthService.get_password_hash(password)
            user = User(
                email=email,
                username=username,
                hashed_password=hashed_password,
                full_name=full_name,
                is_superuser=is_superuser
            )

            db.add(user)
            await db.commit()
            await db.refresh(user)

            logger.info(f"User created successfully: {username}")
            return user

        except Exception as e:
            logger.error(f"Error creating user {username}: {e}")
            await db.rollback()
            return None