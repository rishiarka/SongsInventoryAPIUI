"""Database connection management for the Songs Inventory Management System."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

from app.config import get_database_settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database connection manager with async support."""
    
    def __init__(self) -> None:
        """Initialize the database manager."""
        self.settings = get_database_settings()
        self._engine = None
        self._async_engine = None
        self._session_factory = None
        self._async_session_factory = None
    
    @property
    def engine(self):
        """Get the synchronous SQLAlchemy engine."""
        if self._engine is None:
            self._engine = create_engine(
                self.settings.connection_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=getattr(self.settings, 'debug', False),
            )
        return self._engine
    
    @property
    def async_engine(self):
        """Get the asynchronous SQLAlchemy engine."""
        if self._async_engine is None:
            # Use aiomysql for async operations
            async_url = self.settings.connection_url.replace(
                "mysql+pymysql://", "mysql+aiomysql://"
            )
            self._async_engine = create_async_engine(
                async_url,
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=getattr(self.settings, 'debug', False),
            )
        return self._async_engine
    
    @property
    def session_factory(self):
        """Get the synchronous session factory."""
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                bind=self.engine,
                autocommit=False,
                autoflush=False,
            )
        return self._session_factory
    
    @property
    def async_session_factory(self):
        """Get the asynchronous session factory."""
        if self._async_session_factory is None:
            self._async_session_factory = async_sessionmaker(
                bind=self.async_engine,
                class_=AsyncSession,
                autocommit=False,
                autoflush=False,
            )
        return self._async_session_factory
    
    def get_session(self):
        """Get a synchronous database session."""
        return self.session_factory()
    
    async def get_async_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an asynchronous database session."""
        async with self.async_session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {e}")
                raise
            finally:
                await session.close()
    
    @asynccontextmanager
    async def get_session_context(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an asynchronous database session as a context manager."""
        async with self.async_session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {e}")
                raise
            finally:
                await session.close()
    
    async def test_connection(self) -> bool:
        """Test the database connection."""
        try:
            # Use synchronous connection for testing
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                logger.info("Database connection test successful")
                return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    async def create_tables(self) -> None:
        """Create all database tables."""
        from app.database.models import Base
        
        try:
            # Use synchronous engine for table creation
            Base.metadata.create_all(self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {e}")
            raise
    
    async def drop_tables(self) -> None:
        """Drop all database tables."""
        from app.database.models import Base
        
        try:
            # Use synchronous engine for table dropping
            Base.metadata.drop_all(self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Failed to drop database tables: {e}")
            raise
    
    def close(self) -> None:
        """Close all database connections."""
        if self._engine:
            self._engine.dispose()
        if self._async_engine:
            # Note: async engine disposal is handled by the event loop
            pass
        logger.info("Database connections closed")


# Global database manager instance
db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    return db_manager


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency function for FastAPI to get database session."""
    async for session in db_manager.get_async_session():
        yield session


async def test_database_connection() -> bool:
    """Test the database connection."""
    return await db_manager.test_connection()


async def initialize_database() -> None:
    """Initialize the database (create tables, etc.)."""
    await db_manager.create_tables()


async def cleanup_database() -> None:
    """Clean up database connections."""
    db_manager.close() 