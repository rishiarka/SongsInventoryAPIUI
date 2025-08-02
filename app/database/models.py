"""SQLAlchemy models for the Songs Inventory Management System."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Index, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

Base = declarative_base()


class Song(Base):
    """Song model for the songs inventory."""
    
    __tablename__ = "songs"
    
    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Required fields
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    artist: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    
    # Optional fields
    album: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    genre: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    release_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    file_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # Metadata fields
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Indexes for better query performance
    __table_args__ = (
        Index("idx_title_artist", "title", "artist"),
        Index("idx_artist_genre", "artist", "genre"),
        Index("idx_release_year", "release_year"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self) -> str:
        """String representation of the Song model."""
        return f"<Song(id={self.id}, title='{self.title}', artist='{self.artist}')>"
    
    def to_dict(self) -> dict:
        """Convert the model to a dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "genre": self.genre,
            "release_year": self.release_year,
            "duration_seconds": self.duration_seconds,
            "file_path": self.file_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @property
    def duration_formatted(self) -> Optional[str]:
        """Get the duration in a formatted string (MM:SS)."""
        if self.duration_seconds is None:
            return None
        
        minutes = self.duration_seconds // 60
        seconds = self.duration_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    @property
    def is_complete(self) -> bool:
        """Check if the song has all required information."""
        return all([
            self.title,
            self.artist,
            self.album is not None,
            self.genre is not None,
            self.release_year is not None,
            self.duration_seconds is not None,
        ])
    
    @property
    def search_text(self) -> str:
        """Get searchable text for the song."""
        parts = [self.title, self.artist]
        if self.album:
            parts.append(self.album)
        if self.genre:
            parts.append(self.genre)
        return " ".join(parts).lower()


# Import all models to ensure they are registered
__all__ = ["Base", "Song"] 