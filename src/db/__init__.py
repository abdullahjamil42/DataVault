"""MongoDB database connection and operations module."""

from contextlib import asynccontextmanager
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from beanie import init_beanie

from src.utils.config import get_config
from src.utils.logging import get_logger

logger = get_logger(__name__)

# Database client
client: Optional[AsyncIOMotorClient] = None
database: Optional[AsyncIOMotorDatabase] = None


async def init_db() -> None:
    """Initialize MongoDB connection."""
    global client, database
    
    config = get_config()
    mongodb_url = config.database.url
    db_name = config.database.database
    
    # Create MongoDB client
    client = AsyncIOMotorClient(mongodb_url)
    database = client[db_name]
    
    # Import all document models
    from src.api.models import (
        Dataset,
        CurationJob,
        TrendReport,
        QualityCheck,
        APIUsageLog,
        LLMCallLog,
        Conversation,
    )
    
    # Initialize Beanie with document models
    await init_beanie(
        database=database,
        document_models=[
            Dataset,
            CurationJob,
            TrendReport,
            QualityCheck,
            APIUsageLog,
            LLMCallLog,
            Conversation,
        ]
    )
    
    logger.info("MongoDB connection initialized", database=db_name, url=mongodb_url.split("@")[-1])


async def get_db() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance."""
    if database is None:
        await init_db()
    return database


async def close_db() -> None:
    """Close MongoDB connection."""
    global client, database
    
    if client is not None:
        client.close()
        client = None
        database = None
        logger.info("MongoDB connection closed")


async def check_db_health() -> bool:
    """Check database connection health."""
    try:
        if client is None:
            await init_db()
        
        # Ping the database
        await client.admin.command('ping')
        
        logger.debug("MongoDB health check passed")
        return True
    except Exception as e:
        logger.error("MongoDB health check failed", error=str(e))
        return False


@asynccontextmanager
async def transaction():
    """Context manager for database transactions (MongoDB sessions)."""
    db = await get_db()
    async with await client.start_session() as session:
        async with session.start_transaction():
            try:
                yield session
            except Exception as e:
                logger.error("Transaction failed", error=str(e))
                raise
