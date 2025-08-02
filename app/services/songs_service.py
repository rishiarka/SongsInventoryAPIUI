"""Service layer for songs business logic."""

import logging
from typing import Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import Song
from app.schemas.songs import SongCreate, SongUpdate, SongSearchParams

logger = logging.getLogger(__name__)


class SongsService:
    """Service class for songs business logic."""
    
    def __init__(self, session: AsyncSession) -> None:
        """Initialize the service with a database session."""
        self.session = session
    
    async def create_song(self, song_data: SongCreate) -> Song:
        """Create a new song."""
        try:
            song = Song(**song_data.model_dump())
            self.session.add(song)
            await self.session.commit()
            await self.session.refresh(song)
            
            logger.info(f"Created song: {song.title} by {song.artist}")
            return song
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Failed to create song: {e}")
            raise
    
    async def get_song_by_id(self, song_id: int) -> Optional[Song]:
        """Get a song by ID."""
        try:
            result = await self.session.execute(
                select(Song).where(Song.id == song_id)
            )
            song = result.scalar_one_or_none()
            
            if song:
                logger.debug(f"Retrieved song: {song.title} by {song.artist}")
            else:
                logger.debug(f"Song not found with ID: {song_id}")
            
            return song
        except Exception as e:
            logger.error(f"Failed to get song by ID {song_id}: {e}")
            raise
    
    async def get_songs(
        self, 
        skip: int = 0, 
        limit: int = 20,
        search_params: Optional[SongSearchParams] = None
    ) -> tuple[list[Song], int]:
        """Get songs with pagination and filtering."""
        try:
            # Build the base query
            query = select(Song)
            count_query = select(func.count(Song.id))
            
            # Apply search filters
            if search_params:
                conditions = []
                
                # Text search
                if search_params.query:
                    search_term = f"%{search_params.query.lower()}%"
                    conditions.append(
                        or_(
                            Song.title.ilike(search_term),
                            Song.artist.ilike(search_term),
                            Song.album.ilike(search_term),
                            Song.genre.ilike(search_term)
                        )
                    )
                
                # Specific filters
                if search_params.artist:
                    conditions.append(Song.artist.ilike(f"%{search_params.artist}%"))
                
                if search_params.genre:
                    conditions.append(Song.genre.ilike(f"%{search_params.genre}%"))
                
                if search_params.album:
                    conditions.append(Song.album.ilike(f"%{search_params.album}%"))
                
                if search_params.release_year_min:
                    conditions.append(Song.release_year >= search_params.release_year_min)
                
                if search_params.release_year_max:
                    conditions.append(Song.release_year <= search_params.release_year_max)
                
                # Apply conditions
                if conditions:
                    query = query.where(and_(*conditions))
                    count_query = count_query.where(and_(*conditions))
                
                # Apply sorting
                sort_field = getattr(Song, search_params.sort_by, Song.created_at)
                if search_params.sort_order.lower() == "desc":
                    query = query.order_by(sort_field.desc())
                else:
                    query = query.order_by(sort_field.asc())
            
            # Get total count
            count_result = await self.session.execute(count_query)
            total = count_result.scalar()
            
            # Apply pagination
            query = query.offset(skip).limit(limit)
            
            # Execute query
            result = await self.session.execute(query)
            songs = result.scalars().all()
            
            logger.debug(f"Retrieved {len(songs)} songs (total: {total})")
            return songs, total
            
        except Exception as e:
            logger.error(f"Failed to get songs: {e}")
            raise
    
    async def update_song(self, song_id: int, song_data: SongUpdate) -> Optional[Song]:
        """Update an existing song."""
        try:
            # Get the song
            song = await self.get_song_by_id(song_id)
            if not song:
                return None
            
            # Update only provided fields
            update_data = song_data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(song, field, value)
            
            await self.session.commit()
            await self.session.refresh(song)
            
            logger.info(f"Updated song: {song.title} by {song.artist}")
            return song
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Failed to update song {song_id}: {e}")
            raise
    
    async def delete_song(self, song_id: int) -> bool:
        """Delete a song."""
        try:
            song = await self.get_song_by_id(song_id)
            if not song:
                return False
            
            await self.session.delete(song)
            await self.session.commit()
            
            logger.info(f"Deleted song: {song.title} by {song.artist}")
            return True
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Failed to delete song {song_id}: {e}")
            raise
    
    async def get_song_stats(self) -> dict:
        """Get song statistics."""
        try:
            # Total songs
            total_songs_result = await self.session.execute(select(func.count(Song.id)))
            total_songs = total_songs_result.scalar()
            
            # Unique artists
            artists_result = await self.session.execute(
                select(func.count(func.distinct(Song.artist)))
            )
            total_artists = artists_result.scalar()
            
            # Unique albums
            albums_result = await self.session.execute(
                select(func.count(func.distinct(Song.album)))
            )
            total_albums = albums_result.scalar()
            
            # Unique genres
            genres_result = await self.session.execute(
                select(func.count(func.distinct(Song.genre)))
            )
            total_genres = genres_result.scalar()
            
            # Average and total duration
            duration_result = await self.session.execute(
                select(
                    func.avg(Song.duration_seconds),
                    func.sum(Song.duration_seconds)
                )
            )
            avg_duration, total_duration = duration_result.first()
            
            # Songs by genre
            genre_stats_result = await self.session.execute(
                select(Song.genre, func.count(Song.id))
                .where(Song.genre.isnot(None))
                .group_by(Song.genre)
                .order_by(func.count(Song.id).desc())
            )
            songs_by_genre = dict(genre_stats_result.all())
            
            # Songs by year
            year_stats_result = await self.session.execute(
                select(Song.release_year, func.count(Song.id))
                .where(Song.release_year.isnot(None))
                .group_by(Song.release_year)
                .order_by(Song.release_year.desc())
            )
            songs_by_year = dict(year_stats_result.all())
            
            stats = {
                "total_songs": total_songs,
                "total_artists": total_artists,
                "total_albums": total_albums,
                "total_genres": total_genres,
                "average_duration": float(avg_duration) if avg_duration else None,
                "total_duration": int(total_duration) if total_duration else None,
                "songs_by_genre": songs_by_genre,
                "songs_by_year": songs_by_year,
            }
            
            logger.debug(f"Retrieved song statistics: {total_songs} songs")
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get song statistics: {e}")
            raise
    
    async def search_songs(self, query: str, limit: int = 20) -> list[Song]:
        """Search songs by text query."""
        try:
            search_term = f"%{query.lower()}%"
            
            result = await self.session.execute(
                select(Song)
                .where(
                    or_(
                        Song.title.ilike(search_term),
                        Song.artist.ilike(search_term),
                        Song.album.ilike(search_term),
                        Song.genre.ilike(search_term)
                    )
                )
                .order_by(Song.title.asc())
                .limit(limit)
            )
            
            songs = result.scalars().all()
            logger.debug(f"Search '{query}' returned {len(songs)} results")
            return songs
            
        except Exception as e:
            logger.error(f"Failed to search songs: {e}")
            raise 