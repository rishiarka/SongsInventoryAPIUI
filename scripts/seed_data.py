#!/usr/bin/env python3
"""Seed data script for the Songs Inventory Management System."""

import asyncio
import logging
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database.connection import get_db_manager
from app.database.models import Song
from app.schemas.songs import SongCreate

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Sample songs data
SAMPLE_SONGS = [
    {
        "title": "Bohemian Rhapsody",
        "artist": "Queen",
        "album": "A Night at the Opera",
        "genre": "Rock",
        "release_year": 1975,
        "duration_seconds": 354,
    },
    {
        "title": "Hotel California",
        "artist": "Eagles",
        "album": "Hotel California",
        "genre": "Rock",
        "release_year": 1976,
        "duration_seconds": 391,
    },
    {
        "title": "Imagine",
        "artist": "John Lennon",
        "album": "Imagine",
        "genre": "Rock",
        "release_year": 1971,
        "duration_seconds": 183,
    },
    {
        "title": "Billie Jean",
        "artist": "Michael Jackson",
        "album": "Thriller",
        "genre": "Pop",
        "release_year": 1982,
        "duration_seconds": 294,
    },
    {
        "title": "Stairway to Heaven",
        "artist": "Led Zeppelin",
        "album": "Led Zeppelin IV",
        "genre": "Rock",
        "release_year": 1971,
        "duration_seconds": 482,
    },
    {
        "title": "Like a Rolling Stone",
        "artist": "Bob Dylan",
        "album": "Highway 61 Revisited",
        "genre": "Folk Rock",
        "release_year": 1965,
        "duration_seconds": 369,
    },
    {
        "title": "Smells Like Teen Spirit",
        "artist": "Nirvana",
        "album": "Nevermind",
        "genre": "Grunge",
        "release_year": 1991,
        "duration_seconds": 301,
    },
    {
        "title": "Johnny B. Goode",
        "artist": "Chuck Berry",
        "album": "Chuck Berry Is on Top",
        "genre": "Rock and Roll",
        "release_year": 1958,
        "duration_seconds": 161,
    },
    {
        "title": "Good Vibrations",
        "artist": "The Beach Boys",
        "album": "Smiley Smile",
        "genre": "Pop",
        "release_year": 1966,
        "duration_seconds": 215,
    },
    {
        "title": "Respect",
        "artist": "Aretha Franklin",
        "album": "I Never Loved a Man the Way I Love You",
        "genre": "Soul",
        "release_year": 1967,
        "duration_seconds": 147,
    },
    {
        "title": "What's Going On",
        "artist": "Marvin Gaye",
        "album": "What's Going On",
        "genre": "Soul",
        "release_year": 1971,
        "duration_seconds": 234,
    },
    {
        "title": "Superstition",
        "artist": "Stevie Wonder",
        "album": "Talking Book",
        "genre": "Funk",
        "release_year": 1972,
        "duration_seconds": 267,
    },
    {
        "title": "I Want to Hold Your Hand",
        "artist": "The Beatles",
        "album": "Meet the Beatles!",
        "genre": "Pop",
        "release_year": 1963,
        "duration_seconds": 143,
    },
    {
        "title": "My Generation",
        "artist": "The Who",
        "album": "My Generation",
        "genre": "Rock",
        "release_year": 1965,
        "duration_seconds": 223,
    },
    {
        "title": "A Change Is Gonna Come",
        "artist": "Sam Cooke",
        "album": "Ain't That Good News",
        "genre": "Soul",
        "release_year": 1964,
        "duration_seconds": 191,
    },
]


async def seed_database() -> bool:
    """Seed the database with sample songs."""
    try:
        db_manager = get_db_manager()
        
        # Test connection first
        if not await db_manager.test_connection():
            logger.error("Database connection test failed")
            return False
        
        # Check if songs already exist
        async with db_manager.async_session_factory() as session:
            from sqlalchemy import select, func
            count_result = await session.execute(select(func.count(Song.id)))
            existing_count = count_result.scalar()
            
            if existing_count > 0:
                logger.info(f"Database already contains {existing_count} songs. Skipping seed.")
                return True
        
        # Add sample songs
        async with db_manager.async_session_factory() as session:
            for song_data in SAMPLE_SONGS:
                song = Song(**song_data)
                session.add(song)
            
            await session.commit()
            logger.info(f"Added {len(SAMPLE_SONGS)} sample songs to the database")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to seed database: {e}")
        return False


async def verify_seed() -> bool:
    """Verify that the seed data was added correctly."""
    try:
        db_manager = get_db_manager()
        
        async with db_manager.async_session_factory() as session:
            from sqlalchemy import select, func
            count_result = await session.execute(select(func.count(Song.id)))
            total_songs = count_result.scalar()
            
            if total_songs >= len(SAMPLE_SONGS):
                logger.info(f"✅ Database contains {total_songs} songs")
                return True
            else:
                logger.error(f"Expected at least {len(SAMPLE_SONGS)} songs, found {total_songs}")
                return False
                
    except Exception as e:
        logger.error(f"Failed to verify seed data: {e}")
        return False


async def main() -> None:
    """Main seed function."""
    logger.info("Starting database seeding...")
    
    # Step 1: Seed database
    logger.info("Step 1: Adding sample songs...")
    if not await seed_database():
        logger.error("Database seeding failed")
        sys.exit(1)
    
    # Step 2: Verify seed
    logger.info("Step 2: Verifying seed data...")
    if not await verify_seed():
        logger.error("Seed verification failed")
        sys.exit(1)
    
    logger.info("✅ Database seeding completed successfully!")
    logger.info("Sample songs are now available in the application")


if __name__ == "__main__":
    asyncio.run(main()) 