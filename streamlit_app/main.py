"""Main Streamlit application for the Songs Inventory Management System."""

import streamlit as st
import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime
import pandas as pd # Added missing import for pandas

# Page configuration
st.set_page_config(
    page_title="Songs Inventory Management",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling with proper contrast
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: rgba(255, 255, 255, 0.1);
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        color: inherit;
    }
    .song-card {
        background-color: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(255, 255, 255, 0.2);
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        color: inherit;
    }
    .song-card h3 {
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .song-card p {
        color: inherit;
        margin: 0.25rem 0;
    }
    .song-card strong {
        color: #1f77b4;
    }
    .success-message {
        background-color: rgba(40, 167, 69, 0.2);
        color: #28a745;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(40, 167, 69, 0.3);
    }
    .error-message {
        background-color: rgba(220, 53, 69, 0.2);
        color: #dc3545;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(220, 53, 69, 0.3);
    }
    .stButton > button {
        width: 100%;
        border-radius: 0.5rem;
    }
    /* Ensure text is visible in both light and dark themes */
    .stMarkdown, .stText {
        color: inherit;
    }
    /* Improve contrast for data display areas */
    .stDataFrame {
        background-color: rgba(255, 255, 255, 0.05);
        border-radius: 0.5rem;
        padding: 0.5rem;
    }
    /* Style for song list items */
    .song-item {
        background-color: rgba(255, 255, 255, 0.05);
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.2s ease;
    }
    .song-item:hover {
        background-color: rgba(255, 255, 255, 0.1);
        transform: translateY(-1px);
    }
    .song-item.selected {
        background-color: rgba(31, 119, 180, 0.2);
        border-color: #1f77b4;
    }
    /* Improve metric cards visibility */
    .metric-card {
        background-color: rgba(255, 255, 255, 0.1);
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        color: inherit;
        margin-bottom: 1rem;
    }
    /* Better button styling */
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #1565c0;
        transform: translateY(-1px);
    }
    /* Improve form styling */
    .stForm {
        background-color: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    /* Better text contrast */
    .stMarkdown, .stText, .stWrite {
        color: inherit !important;
    }
    /* Improve sidebar styling */
    .css-1d391kg {
        background-color: rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# API configuration
API_BASE_URL = "http://localhost:8000"


def make_api_request(
    method: str, 
    endpoint: str, 
    data: Optional[Dict[str, Any]] = None,
    params: Optional[Dict[str, Any]] = None
) -> Optional[Dict[str, Any]]:
    """Make API request with error handling."""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        
        if method.upper() == "GET":
            response = requests.get(url, params=params)
        elif method.upper() == "POST":
            response = requests.post(url, json=data)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data)
        elif method.upper() == "DELETE":
            response = requests.delete(url)
        else:
            st.error(f"Unsupported HTTP method: {method}")
            return None
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to API server. Please make sure the API is running on http://localhost:8000")
        return None
    except Exception as e:
        st.error(f"❌ Error making API request: {str(e)}")
        return None


def format_duration(seconds: Optional[int]) -> str:
    """Format duration in seconds to MM:SS format."""
    if seconds is None:
        return "Unknown"
    
    minutes = seconds // 60
    remaining_seconds = seconds % 60
    return f"{minutes:02d}:{remaining_seconds:02d}"


def display_song_card(song: Dict[str, Any]) -> None:
    """Display a song in a card format."""
    with st.container():
        st.markdown(f"""
        <div class="song-card">
            <h3>{song['title']}</h3>
            <p><strong>Artist:</strong> {song['artist']}</p>
            <p><strong>Album:</strong> {song.get('album', 'Unknown')}</p>
            <p><strong>Genre:</strong> {song.get('genre', 'Unknown')}</p>
            <p><strong>Year:</strong> {song.get('release_year', 'Unknown')}</p>
            <p><strong>Duration:</strong> {format_duration(song.get('duration_seconds'))}</p>
        </div>
        """, unsafe_allow_html=True)


def main() -> None:
    """Main application function."""
    # Header
    st.markdown('<h1 class="main-header">🎵 Songs Inventory Management</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page",
        ["Dashboard", "View Songs", "Add Song", "Edit Song", "Search Songs", "Statistics"]
    )
    
    # API health check
    health_status = make_api_request("GET", "/health")
    if health_status:
        st.sidebar.success("✅ API Connected")
    else:
        st.sidebar.error("❌ API Disconnected")
    
    # Page routing
    if page == "Dashboard":
        show_dashboard()
    elif page == "View Songs":
        show_view_songs()
    elif page == "Add Song":
        show_add_song()
    elif page == "Edit Song":
        show_edit_song()
    elif page == "Search Songs":
        show_search_songs()
    elif page == "Statistics":
        show_statistics()


def show_dashboard() -> None:
    """Show the dashboard page."""
    st.header("📊 Dashboard")
    
    # Get statistics
    stats = make_api_request("GET", "/api/v1/songs/stats")
    
    if stats:
        # Display key metrics with better styling
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Songs</h3>
                <p style="font-size: 2rem; font-weight: bold; color: #1f77b4;">{stats['total_songs']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Artists</h3>
                <p style="font-size: 2rem; font-weight: bold; color: #1f77b4;">{stats['total_artists']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Albums</h3>
                <p style="font-size: 2rem; font-weight: bold; color: #1f77b4;">{stats['total_albums']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Genres</h3>
                <p style="font-size: 2rem; font-weight: bold; color: #1f77b4;">{stats['total_genres']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Display charts
        col1, col2 = st.columns(2)
        
        with col1:
            if stats['songs_by_genre']:
                st.subheader("Songs by Genre")
                genre_data = stats['songs_by_genre']
                st.bar_chart(genre_data)
        
        with col2:
            if stats['songs_by_year']:
                st.subheader("Songs by Release Year")
                year_data = stats['songs_by_year']
                st.line_chart(year_data)
        
        # Recent songs
        st.subheader("Recent Songs")
        recent_songs = make_api_request("GET", "/api/v1/songs", params={"page": 1, "size": 5})
        
        if recent_songs and recent_songs.get('items'):
            for song in recent_songs['items']:
                display_song_card(song)
        else:
            st.info("No songs found in the inventory.")
    else:
        st.error("Unable to load dashboard data. Please check API connection.")


def show_view_songs() -> None:
    """Show the view songs page."""
    st.header("📋 View Songs")
    
    # Pagination controls
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        page = st.number_input("Page", min_value=1, value=1)
    
    with col2:
        page_size = st.selectbox("Page Size", [10, 20, 50, 100], index=1)
    
    with col3:
        if st.button("Refresh"):
            st.rerun()
    
    # Get songs
    songs_data = make_api_request("GET", "/api/v1/songs", params={
        "page": page,
        "size": page_size
    })
    
    if songs_data and songs_data.get('items'):
        st.write(f"Showing {len(songs_data['items'])} of {songs_data['total']} songs")
        
        for song in songs_data['items']:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                display_song_card(song)
            
            with col2:
                if st.button(f"Edit {song['id']}", key=f"edit_{song['id']}"):
                    st.session_state['edit_song'] = song
                    st.session_state['current_page'] = "Edit Song"
                    st.rerun()
                
                if st.button(f"Delete {song['id']}", key=f"delete_{song['id']}"):
                    if st.button(f"Confirm Delete {song['id']}", key=f"confirm_delete_{song['id']}"):
                        result = make_api_request("DELETE", f"/api/v1/songs/{song['id']}")
                        if result:
                            st.success(f"Song '{song['title']}' deleted successfully!")
                            st.rerun()
        
        # Pagination
        total_pages = songs_data['pages']
        if total_pages > 1:
            st.write(f"Page {page} of {total_pages}")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                if page > 1 and st.button("Previous"):
                    st.session_state['current_page'] = page - 1
                    st.rerun()
            
            with col3:
                if page < total_pages and st.button("Next"):
                    st.session_state['current_page'] = page + 1
                    st.rerun()
    else:
        st.info("No songs found in the inventory.")


def show_add_song() -> None:
    """Show the add song page."""
    st.header("➕ Add New Song")
    
    with st.form("add_song_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Title *", placeholder="Enter song title")
            artist = st.text_input("Artist *", placeholder="Enter artist name")
            album = st.text_input("Album", placeholder="Enter album name")
        
        with col2:
            genre = st.text_input("Genre", placeholder="Enter genre")
            release_year = st.number_input("Release Year", min_value=1900, max_value=2100, value=2024)
            duration_seconds = st.number_input("Duration (seconds)", min_value=0, max_value=36000, value=180)
        
        submitted = st.form_submit_button("Add Song")
        
        if submitted:
            if not title or not artist:
                st.error("Title and Artist are required fields!")
            else:
                song_data = {
                    "title": title,
                    "artist": artist,
                    "album": album if album else None,
                    "genre": genre if genre else None,
                    "release_year": release_year,
                    "duration_seconds": duration_seconds,
                }
                
                result = make_api_request("POST", "/api/v1/songs", data=song_data)
                
                if result:
                    st.success(f"✅ Song '{title}' by {artist} added successfully!")
                    st.balloons()
                else:
                    st.error("❌ Failed to add song. Please try again.")


def show_edit_song() -> None:
    """Show the edit song page."""
    st.header("✏️ Edit Song")
    
    # Check if we have a song to edit
    if 'edit_song' not in st.session_state or not st.session_state['edit_song']:
        st.warning("No song selected for editing. Please go to 'View Songs' and click 'Edit' on a song.")
        return
    
    song = st.session_state['edit_song']
    
    # Display current song info
    st.subheader("Current Song Information")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"""
        <div class="song-card">
            <h3>{song['title']}</h3>
            <p><strong>Artist:</strong> {song['artist']}</p>
            <p><strong>Album:</strong> {song.get('album', 'Unknown')}</p>
            <p><strong>Genre:</strong> {song.get('genre', 'Unknown')}</p>
            <p><strong>Year:</strong> {song.get('release_year', 'Unknown')}</p>
            <p><strong>Duration:</strong> {format_duration(song.get('duration_seconds'))}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if st.button("Cancel Edit", type="secondary"):
            del st.session_state['edit_song']
            st.rerun()
    
    # Edit form
    st.subheader("Edit Song Details")
    with st.form("edit_song_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Title *", value=song['title'], placeholder="Enter song title")
            artist = st.text_input("Artist *", value=song['artist'], placeholder="Enter artist name")
            album = st.text_input("Album", value=song.get('album', ''), placeholder="Enter album name")
        
        with col2:
            genre = st.text_input("Genre", value=song.get('genre', ''), placeholder="Enter genre")
            release_year = st.number_input("Release Year", min_value=1900, max_value=2100, value=song.get('release_year', 2024))
            duration_seconds = st.number_input("Duration (seconds)", min_value=0, max_value=36000, value=song.get('duration_seconds', 180))
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            submitted = st.form_submit_button("Update Song")
        
        with col2:
            if st.form_submit_button("Cancel", type="secondary"):
                del st.session_state['edit_song']
                st.rerun()
        
        with col3:
            if st.form_submit_button("Delete Song", type="secondary"):
                # Handle delete
                result = make_api_request("DELETE", f"/api/v1/songs/{song['id']}")
                if result:
                    st.success(f"Song '{song['title']}' deleted successfully!")
                    del st.session_state['edit_song']
                    st.rerun()
                else:
                    st.error("Failed to delete song.")
        
        if submitted:
            if not title or not artist:
                st.error("Title and Artist are required fields!")
            else:
                song_data = {
                    "title": title,
                    "artist": artist,
                    "album": album if album else None,
                    "genre": genre if genre else None,
                    "release_year": release_year,
                    "duration_seconds": duration_seconds,
                }
                
                result = make_api_request("PUT", f"/api/v1/songs/{song['id']}", data=song_data)
                
                if result:
                    st.success(f"✅ Song '{title}' updated successfully!")
                    del st.session_state['edit_song']
                    st.balloons()
                else:
                    st.error("❌ Failed to update song. Please try again.")


def show_search_songs() -> None:
    """Show the search songs page."""
    st.header("🔍 Search Songs")
    
    # Search form
    with st.form("search_form"):
        search_query = st.text_input("Search Query", placeholder="Enter search terms...")
        col1, col2 = st.columns(2)
        
        with col1:
            artist_filter = st.text_input("Filter by Artist", placeholder="Artist name")
            genre_filter = st.text_input("Filter by Genre", placeholder="Genre")
        
        with col2:
            album_filter = st.text_input("Filter by Album", placeholder="Album name")
            year_min = st.number_input("Min Year", min_value=1900, max_value=2100, value=1900)
            year_max = st.number_input("Max Year", min_value=1900, max_value=2100, value=2100)
        
        search_submitted = st.form_submit_button("Search")
    
    if search_submitted and search_query:
        # Build search parameters
        params = {
            "query": search_query,
            "page": 1,
            "size": 50
        }
        
        if artist_filter:
            params["artist"] = artist_filter
        if genre_filter:
            params["genre"] = genre_filter
        if album_filter:
            params["album"] = album_filter
        if year_min > 1900:
            params["release_year_min"] = year_min
        if year_max < 2100:
            params["release_year_max"] = year_max
        
        results = make_api_request("GET", "/api/v1/songs", params=params)
        
        if results and results.get('items'):
            st.write(f"Found {len(results['items'])} songs matching your search")
            
            for song in results['items']:
                display_song_card(song)
        else:
            st.info("No songs found matching your search criteria.")
    elif search_submitted:
        st.warning("Please enter a search query.")


def show_statistics() -> None:
    """Show the statistics page."""
    st.header("📈 Statistics")
    
    stats = make_api_request("GET", "/api/v1/songs/stats")
    
    if stats:
        # Detailed statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Overview")
            st.metric("Total Songs", stats['total_songs'])
            st.metric("Total Artists", stats['total_artists'])
            st.metric("Total Albums", stats['total_albums'])
            st.metric("Total Genres", stats['total_genres'])
            
            if stats['average_duration']:
                avg_minutes = stats['average_duration'] / 60
                st.metric("Average Duration", f"{avg_minutes:.1f} minutes")
            
            if stats['total_duration']:
                total_hours = stats['total_duration'] / 3600
                st.metric("Total Duration", f"{total_hours:.1f} hours")
        
        with col2:
            st.subheader("Top Genres")
            if stats['songs_by_genre']:
                genre_data = dict(sorted(stats['songs_by_genre'].items(), key=lambda x: x[1], reverse=True)[:10])
                st.bar_chart(genre_data)
        
        # Year distribution
        st.subheader("Songs by Release Year")
        if stats['songs_by_year']:
            year_data = dict(sorted(stats['songs_by_year'].items()))
            st.line_chart(year_data)
        
        # Raw data tables
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Genre Distribution")
            if stats['songs_by_genre']:
                genre_df = pd.DataFrame(list(stats['songs_by_genre'].items()), columns=['Genre', 'Count'])
                st.dataframe(genre_df, use_container_width=True)
        
        with col2:
            st.subheader("Year Distribution")
            if stats['songs_by_year']:
                year_df = pd.DataFrame(list(stats['songs_by_year'].items()), columns=['Year', 'Count'])
                st.dataframe(year_df, use_container_width=True)
    else:
        st.error("Unable to load statistics. Please check API connection.")


if __name__ == "__main__":
    main() 