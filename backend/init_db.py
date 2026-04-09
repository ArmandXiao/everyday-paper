"""
Database initialization script

This script creates a superuser and sample data for testing.
"""

import asyncio
import logging
from datetime import datetime

from app.database import AsyncSessionLocal
from app.services.auth import AuthService
from app.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


async def create_superuser():
    """Create a superuser account"""
    async with AsyncSessionLocal() as db:
        try:
            # Create superuser
            user = await AuthService.create_user(
                db=db,
                email="admin@example.com",
                username="admin",
                password="admin123",
                full_name="System Administrator",
                is_superuser=True
            )

            if user:
                logger.info(f"Superuser created: {user.username}")
            else:
                logger.info("Superuser already exists")

        except Exception as e:
            logger.error(f"Failed to create superuser: {e}")


async def create_sample_topics():
    """Create sample research topics"""
    async with AsyncSessionLocal() as db:
        from app.models import User, Topic
        from sqlalchemy import select

        try:
            # Get admin user
            stmt = select(User).where(User.username == "admin")
            result = await db.execute(stmt)
            admin_user = result.scalar_one_or_none()

            if not admin_user:
                logger.error("Admin user not found")
                return

            # Sample topics
            sample_topics = [
                {
                    "name": "机器学习",
                    "description": "机器学习算法、深度学习、神经网络等相关研究",
                    "keywords": ["machine learning", "deep learning", "neural networks", "AI", "artificial intelligence"]
                },
                {
                    "name": "自然语言处理",
                    "description": "文本处理、语言模型、对话系统等NLP相关技术",
                    "keywords": ["natural language processing", "NLP", "language models", "transformers", "BERT", "GPT"]
                },
                {
                    "name": "计算机视觉",
                    "description": "图像识别、目标检测、图像生成等计算机视觉技术",
                    "keywords": ["computer vision", "image recognition", "object detection", "CNN", "image generation"]
                }
            ]

            for topic_data in sample_topics:
                # Check if topic exists
                stmt = select(Topic).where(
                    Topic.name == topic_data["name"],
                    Topic.owner_id == admin_user.id
                )
                result = await db.execute(stmt)
                existing_topic = result.scalar_one_or_none()

                if not existing_topic:
                    topic = Topic(
                        name=topic_data["name"],
                        description=topic_data["description"],
                        keywords=topic_data["keywords"],
                        owner_id=admin_user.id
                    )
                    db.add(topic)
                    logger.info(f"Sample topic created: {topic_data['name']}")

            await db.commit()
            logger.info("Sample topics created successfully")

        except Exception as e:
            logger.error(f"Failed to create sample topics: {e}")
            await db.rollback()


async def main():
    """Main initialization function"""
    logger.info("Initializing database...")

    # Wait a bit for database to be ready
    await asyncio.sleep(2)

    await create_superuser()
    await create_sample_topics()

    logger.info("Database initialization completed")


if __name__ == "__main__":
    asyncio.run(main())