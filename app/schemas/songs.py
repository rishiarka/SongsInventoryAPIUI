"""Pydantic schemas for song data validation and API responses."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator


class SongBase(BaseModel):
    """Base schema for song data."""
    
    title: str = Field(..., min_length=1, max_length=255, description="Song title")
    artist: str = Field(..., min_length=1, max_length=255, description="Artist name")
    album: Optional[str] = Field(None, max_length=255, description="Album name")
    genre: Optional[str] = Field(None, max_length=100, description="Music genre")
    release_year: Optional[int] = Field(
        None, 
        ge=1900, 
        le=2100, 
        description="Release year"
    )
    duration_seconds: Optional[int] = Field(
        None, 
        ge=0, 
        le=36000,  # 10 hours max
        description="Duration in seconds"
    )
    file_path: Optional[str] = Field(
        None, 
        max_length=500, 
        description="File path to the song"
    )
    
    @validator("title", "artist")
    def validate_required_fields(cls, v: str) -> str:
        """Validate that required fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()
    
    @validator("release_year")
    def validate_release_year(cls, v: Optional[int]) -> Optional[int]:
        """Validate release year is reasonable."""
        if v is not None and (v < 1900 or v > 2100):
            raise ValueError("Release year must be between 1900 and 2100")
        return v
    
    @validator("duration_seconds")
    def validate_duration(cls, v: Optional[int]) -> Optional[int]:
        """Validate duration is reasonable."""
        if v is not None and (v < 0 or v > 36000):
            raise ValueError("Duration must be between 0 and 36000 seconds")
        return v


class SongCreate(SongBase):
    """Schema for creating a new song."""
    pass


class SongUpdate(BaseModel):
    """Schema for updating an existing song."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    artist: Optional[str] = Field(None, min_length=1, max_length=255)
    album: Optional[str] = Field(None, max_length=255)
    genre: Optional[str] = Field(None, max_length=100)
    release_year: Optional[int] = Field(None, ge=1900, le=2100)
    duration_seconds: Optional[int] = Field(None, ge=0, le=36000)
    file_path: Optional[str] = Field(None, max_length=500)
    
    @validator("title", "artist")
    def validate_required_fields(cls, v: Optional[str]) -> Optional[str]:
        """Validate that required fields are not empty if provided."""
        if v is not None and not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip() if v else v


class SongResponse(SongBase):
    """Schema for song response."""
    
    id: int = Field(..., description="Song ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SongListResponse(BaseModel):
    """Schema for paginated song list response."""
    
    items: list[SongResponse] = Field(..., description="List of songs")
    total: int = Field(..., description="Total number of songs")
    page: int = Field(..., description="Current page number")
    size: int = Field(..., description="Page size")
    pages: int = Field(..., description="Total number of pages")
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True


class SongSearchParams(BaseModel):
    """Schema for song search parameters."""
    
    query: Optional[str] = Field(None, description="Search query")
    artist: Optional[str] = Field(None, description="Filter by artist")
    genre: Optional[str] = Field(None, description="Filter by genre")
    album: Optional[str] = Field(None, description="Filter by album")
    release_year_min: Optional[int] = Field(None, ge=1900, description="Minimum release year")
    release_year_max: Optional[int] = Field(None, le=2100, description="Maximum release year")
    page: int = Field(1, ge=1, description="Page number")
    size: int = Field(20, ge=1, le=100, description="Page size")
    sort_by: str = Field("created_at", description="Sort field")
    sort_order: str = Field("desc", pattern="^(asc|desc)$", description="Sort order")


class SongStats(BaseModel):
    """Schema for song statistics."""
    
    total_songs: int = Field(..., description="Total number of songs")
    total_artists: int = Field(..., description="Total number of unique artists")
    total_albums: int = Field(..., description="Total number of unique albums")
    total_genres: int = Field(..., description="Total number of unique genres")
    average_duration: Optional[float] = Field(None, description="Average duration in seconds")
    total_duration: Optional[int] = Field(None, description="Total duration in seconds")
    songs_by_genre: dict[str, int] = Field(..., description="Song count by genre")
    songs_by_year: dict[int, int] = Field(..., description="Song count by release year")
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True


# Response models for API documentation
class ErrorResponse(BaseModel):
    """Schema for error responses."""
    
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Error details")
    status_code: int = Field(..., description="HTTP status code")


class SuccessResponse(BaseModel):
    """Schema for success responses."""
    
    message: str = Field(..., description="Success message")
    data: Optional[dict] = Field(None, description="Response data") 