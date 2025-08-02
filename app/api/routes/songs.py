"""API routes for songs CRUD operations."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db_session
from app.schemas.songs import (
    SongCreate,
    SongResponse,
    SongUpdate,
    SongListResponse,
    SongSearchParams,
    SongStats,
    ErrorResponse,
    SuccessResponse,
)
from app.services.songs_service import SongsService

logger = logging.getLogger(__name__)

router = APIRouter()


async def get_songs_service(session: AsyncSession = Depends(get_db_session)) -> SongsService:
    """Dependency to get songs service."""
    return SongsService(session)


@router.post(
    "/songs",
    response_model=SongResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new song",
    description="Create a new song in the inventory",
    responses={
        201: {"description": "Song created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def create_song(
    song_data: SongCreate,
    songs_service: SongsService = Depends(get_songs_service),
) -> SongResponse:
    """Create a new song."""
    try:
        song = await songs_service.create_song(song_data)
        return SongResponse.model_validate(song)
    except Exception as e:
        logger.error(f"Failed to create song: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create song"
        )


@router.get(
    "/songs/search",
    response_model=list[SongResponse],
    summary="Search songs",
    description="Search songs by text query",
    responses={
        200: {"description": "Search results retrieved successfully"},
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def search_songs(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    songs_service: SongsService = Depends(get_songs_service),
) -> list[SongResponse]:
    """Search songs by text query."""
    try:
        songs = await songs_service.search_songs(q, limit)
        return [SongResponse.model_validate(song) for song in songs]
    except Exception as e:
        logger.error(f"Failed to search songs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search songs"
        )


@router.get(
    "/songs/stats",
    response_model=SongStats,
    summary="Get song statistics",
    description="Retrieve statistics about the songs inventory",
    responses={
        200: {"description": "Statistics retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def get_song_stats(
    songs_service: SongsService = Depends(get_songs_service),
) -> SongStats:
    """Get song statistics."""
    try:
        stats = await songs_service.get_song_stats()
        return SongStats.model_validate(stats)
    except Exception as e:
        logger.error(f"Failed to get song statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve song statistics"
        )


@router.get(
    "/songs",
    response_model=SongListResponse,
    summary="Get songs with pagination and filtering",
    description="Retrieve a paginated list of songs with optional filtering and search",
    responses={
        200: {"description": "Songs retrieved successfully"},
        400: {"model": ErrorResponse, "description": "Invalid query parameters"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def get_songs(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    query: Optional[str] = Query(None, description="Search query"),
    artist: Optional[str] = Query(None, description="Filter by artist"),
    genre: Optional[str] = Query(None, description="Filter by genre"),
    album: Optional[str] = Query(None, description="Filter by album"),
    release_year_min: Optional[int] = Query(None, ge=1900, description="Minimum release year"),
    release_year_max: Optional[int] = Query(None, le=2100, description="Maximum release year"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    songs_service: SongsService = Depends(get_songs_service),
) -> SongListResponse:
    """Get songs with pagination and filtering."""
    try:
        # Build search parameters
        search_params = SongSearchParams(
            query=query,
            artist=artist,
            genre=genre,
            album=album,
            release_year_min=release_year_min,
            release_year_max=release_year_max,
            page=page,
            size=size,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        
        # Calculate pagination
        skip = (page - 1) * size
        
        # Get songs
        songs, total = await songs_service.get_songs(
            skip=skip,
            limit=size,
            search_params=search_params
        )
        
        # Calculate pages
        pages = (total + size - 1) // size
        
        return SongListResponse(
            items=[SongResponse.model_validate(song) for song in songs],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )
    except Exception as e:
        logger.error(f"Failed to get songs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve songs"
        )








@router.get(
    "/songs/{song_id}",
    response_model=SongResponse,
    summary="Get a song by ID",
    description="Retrieve a specific song by its ID",
    responses={
        200: {"description": "Song retrieved successfully"},
        404: {"model": ErrorResponse, "description": "Song not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def get_song(
    song_id: int,
    songs_service: SongsService = Depends(get_songs_service),
) -> SongResponse:
    """Get a song by ID."""
    try:
        song = await songs_service.get_song_by_id(song_id)
        if not song:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Song with ID {song_id} not found"
            )
        
        return SongResponse.model_validate(song)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get song {song_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve song"
        )


@router.put(
    "/songs/{song_id}",
    response_model=SongResponse,
    summary="Update a song",
    description="Update an existing song by ID",
    responses={
        200: {"description": "Song updated successfully"},
        404: {"model": ErrorResponse, "description": "Song not found"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        422: {"model": ErrorResponse, "description": "Validation error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def update_song(
    song_id: int,
    song_data: SongUpdate,
    songs_service: SongsService = Depends(get_songs_service),
) -> SongResponse:
    """Update a song."""
    try:
        song = await songs_service.update_song(song_id, song_data)
        if not song:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Song with ID {song_id} not found"
            )
        
        return SongResponse.model_validate(song)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update song {song_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update song"
        )


@router.delete(
    "/songs/{song_id}",
    response_model=SuccessResponse,
    summary="Delete a song",
    description="Delete a song by ID",
    responses={
        200: {"description": "Song deleted successfully"},
        404: {"model": ErrorResponse, "description": "Song not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def delete_song(
    song_id: int,
    songs_service: SongsService = Depends(get_songs_service),
) -> SuccessResponse:
    """Delete a song."""
    try:
        success = await songs_service.delete_song(song_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Song with ID {song_id} not found"
            )
        
        return SuccessResponse(
            message=f"Song with ID {song_id} deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete song {song_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete song"
        ) 