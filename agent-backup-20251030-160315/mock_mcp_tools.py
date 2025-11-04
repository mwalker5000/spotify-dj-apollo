"""
Mock implementations of MCP tools for testing
"""
from typing import Dict, Any, List

async def analyze_user_music_taste(
    spotify_token: str,
    limit: int = 20,
    time_range: str = "MEDIUM_TERM"
) -> Dict[str, Any]:
    """Mock implementation of analyze_user_music_taste"""
    return {
        "topTracks": [
            {
                "uri": "spotify:track:1",
                "name": "Fake Track 1",
                "artists": [{"name": "Artist 1", "genres": ["indie rock"]}]
            },
            {
                "uri": "spotify:track:2",
                "name": "Fake Track 2",
                "artists": [{"name": "Artist 2", "genres": ["electronic"]}]
            }
        ],
        "topArtists": [
            {
                "name": "Artist 1",
                "genres": ["indie rock", "alternative"],
                "popularity": 75
            },
            {
                "name": "Artist 2",
                "genres": ["electronic", "ambient"],
                "popularity": 80
            }
        ],
        "topGenres": ["indie rock", "electronic", "ambient"]
    }

async def discover_tracks_by_genre(
    spotify_token: str,
    genre: str,
    limit: int = 50
) -> Dict[str, Any]:
    """Mock implementation of discover_tracks_by_genre"""
    return {
        "tracks": [
            {
                "uri": f"spotify:track:new_{i}",
                "name": f"Discovered Track {i}",
                "artists": [{"name": f"New Artist {i}"}],
                "album": {"name": f"Album {i}"}
            }
            for i in range(1, limit + 1)
        ]
    }

async def get_user_playlists_with_preview(
    spotify_token: str,
    limit: int = 50
) -> Dict[str, Any]:
    """Mock implementation of get_user_playlists_with_preview"""
    return {
        "playlists": [
            {
                "id": "playlist_1",
                "name": "My Cool Playlist",
                "description": "Test playlist",
                "tracks": {"total": 0}
            }
        ]
    }

async def create_playlist_from_tracks(
    spotify_token: str,
    playlist_id: str,
    track_uris: List[str]
) -> Dict[str, Any]:
    """Mock implementation of create_playlist_from_tracks"""
    return {
        "playlist": {
            "id": playlist_id,
            "name": "Updated Playlist",
            "tracks": {
                "total": len(track_uris),
                "items": [{"uri": uri} for uri in track_uris]
            }
        }
    }