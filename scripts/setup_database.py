#!/usr/bin/env python3
"""Database setup script for the Songs Inventory Management System."""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config import get_database_settings
from app.database.connection import get_db_manager
from app.database.models import Base

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def create_database() -> bool:
    """Create the database if it doesn't exist."""
    import pymysql
    
    settings = get_database_settings()
    
    try:
        # Connect to MySQL server (without specifying database)
        connection = pymysql.connect(
            host=settings.host,
            port=settings.port,
            user=settings.user,
            password=settings.password,
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{settings.name}`")
            logger.info(f"Database '{settings.name}' created or already exists")
        
        connection.close()
        return True
        
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        return False


async def create_tables() -> bool:
    """Create all database tables."""
    try:
        db_manager = get_db_manager()
        
        # Test connection first
        if not await db_manager.test_connection():
            logger.error("Database connection test failed")
            return False
        
        # Create tables
        await db_manager.create_tables()
        logger.info("Database tables created successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to create tables: {e}")
        return False


async def verify_setup() -> bool:
    """Verify that the database setup is correct."""
    try:
        db_manager = get_db_manager()
        
        # Test connection
        if not await db_manager.test_connection():
            logger.error("Database connection verification failed")
            return False
        
        # Check if tables exist by trying to query them
        async with db_manager.async_session_factory() as session:
            from sqlalchemy import text
            result = await session.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result.fetchall()]
            
            if "songs" not in tables:
                logger.error("Songs table not found")
                return False
            
            logger.info(f"Found tables: {', '.join(tables)}")
            return True
            
    except Exception as e:
        logger.error(f"Database verification failed: {e}")
        return False


async def main() -> None:
    """Main setup function."""
    logger.info("Starting database setup...")
    
    # Step 1: Create database
    logger.info("Step 1: Creating database...")
    if not await create_database():
        logger.error("Database creation failed")
        sys.exit(1)
    
    # Step 2: Create tables
    logger.info("Step 2: Creating tables...")
    if not await create_tables():
        logger.error("Table creation failed")
        sys.exit(1)
    
    # Step 3: Verify setup
    logger.info("Step 3: Verifying setup...")
    if not await verify_setup():
        logger.error("Setup verification failed")
        sys.exit(1)
    
    logger.info("✅ Database setup completed successfully!")
    logger.info("You can now run the application with: make run-all")


if __name__ == "__main__":
    asyncio.run(main()) 