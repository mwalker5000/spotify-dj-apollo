"""
MCP client and tools setup for the Spotify DJ agent
"""
from typing import Dict, Any, List
import os
import logging
from agent.errors import (
    MCPToolError,
    SpotifyAuthError,
    handle_mcp_error
)

# Use TypeScript MCP tools
USE_TYPESCRIPT = True

if USE_TYPESCRIPT:
    from agent.ts_mcp_tools import TypeScriptMCPTools as ToolsImpl
else:
    # Fallback to mock implementation
    from agent.mock_mcp_tools import (
        analyze_user_music_taste,
        discover_tracks_by_genre,
        get_user_playlists_with_preview,
        create_playlist_from_tracks
    )

class MCPTools:
    def __init__(self, config: Dict[str, Any]):
        logging.info(f"Initializing MCPTools with config: {config}")
        if not config.get("spotify_access_token"):
            raise SpotifyAuthError("No Spotify access token provided in config")
        if not config.get("graphql_endpoint"):
            raise MCPToolError("No GraphQL endpoint provided in config")
            
        self.config = config
        if USE_TYPESCRIPT:
            logging.info("Using TypeScript MCP tools implementation")
            self.tools = ToolsImpl(config)
        else:
            logging.info("Using mock MCP tools implementation")
            self.spotify_token = config["spotify_access_token"]
            self.graphql_endpoint = config["graphql_endpoint"]
    
    async def analyze_taste(self, limit: int = 20, time_range: str = "MEDIUM_TERM") -> Dict[str, Any]:
        """Analyze user's music taste using MCP tool"""
        try:
            if USE_TYPESCRIPT:
                try:
                    return await self.tools.analyze_user_music_taste(
                        limit=limit,
                        time_range=time_range
                    )
                except Exception as e:
                    if "access token expired" in str(e).lower():
                        raise SpotifyAuthError("Spotify access token has expired")
                    raise
                
            if not self.spotify_token:
                raise SpotifyAuthError("Missing Spotify access token")
                
            response = await analyze_user_music_taste(
                spotify_token=self.spotify_token,
                limit=limit,
                time_range=time_range
            )
            
            if not response.get("topTracks") or not response.get("topArtists"):
                raise MCPToolError(
                    "Incomplete taste analysis response",
                    {"response": response}
                )
                
            return response
        except Exception as e:
            raise handle_mcp_error(e, "taste analysis")
    
    async def discover_tracks(self, genre: str, limit: int = 50) -> Dict[str, Any]:
        """Discover tracks in a genre using MCP tool"""
        try:
            if not genre:
                raise ValueError("Genre is required")
                
            if USE_TYPESCRIPT:
                return await self.tools.discover_tracks_by_genre(
                    genre=genre,
                    limit=limit
                )
                
            response = await discover_tracks_by_genre(
                spotify_token=self.spotify_token,
                genre=genre,
                limit=limit
            )
            
            if not response.get("tracks"):
                raise MCPToolError(
                    "No tracks found in discovery response",
                    {"genre": genre, "response": response}
                )
                
            return response
        except Exception as e:
            raise handle_mcp_error(e, f"track discovery for genre {genre}")
    
    async def get_playlists(self, limit: int = 50) -> Dict[str, Any]:
        """Get user's playlists with preview using MCP tool"""
        try:
            if USE_TYPESCRIPT:
                return await self.tools.get_user_playlists_with_preview(
                    limit=limit
                )
                
            response = await get_user_playlists_with_preview(
                spotify_token=self.spotify_token,
                limit=limit
            )
            
            if not response.get("playlists"):
                raise MCPToolError(
                    "No playlists found in response",
                    {"response": response}
                )
                
            return response
        except Exception as e:
            raise handle_mcp_error(e, "playlist retrieval")
    
    async def create_playlist(self, playlist_id: str, track_uris: List[str]) -> Dict[str, Any]:
        """Add tracks to a playlist using MCP tool"""
        try:
            if not playlist_id:
                raise ValueError("Playlist ID is required")
            if not track_uris:
                raise ValueError("At least one track URI is required")
                
            if USE_TYPESCRIPT:
                return await self.tools.create_playlist_from_tracks(
                    playlist_id=playlist_id,
                    track_uris=track_uris
                )
                
            response = await create_playlist_from_tracks(
                spotify_token=self.spotify_token,
                playlist_id=playlist_id,
                track_uris=track_uris
            )
            
            if not response.get("playlist"):
                raise MCPToolError(
                    "Playlist creation/update failed",
                    {"playlist_id": playlist_id, "response": response}
                )
                
            return response
        except Exception as e:
            raise handle_mcp_error(e, f"playlist creation/update for {playlist_id}")