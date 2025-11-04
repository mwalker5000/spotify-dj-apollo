"""
MCP Client for connecting to the AI DJ MCP server
"""
import asyncio
import os
from typing import Dict, Any, List
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClient:
    """
    Client for interacting with the AI DJ MCP server
    """

    def __init__(self, server_script_path: str):
        self.server_script_path = server_script_path
        self.session: ClientSession | None = None

    async def connect(self):
        """Initialize connection to MCP server"""
        # Pass environment variables to the MCP server
        # Need to include PATH and other system vars for node to work
        env = dict(os.environ)  # Start with current environment

        # Only add SPOTIFY_ACCESS_TOKEN if it exists (don't pass empty string)
        token = os.getenv("SPOTIFY_ACCESS_TOKEN")
        if token:
            env["SPOTIFY_ACCESS_TOKEN"] = token

        # Set GraphQL endpoint
        env["GRAPHQL_ENDPOINT"] = os.getenv("GRAPHQL_ENDPOINT", "http://127.0.0.1:4000")

        server_params = StdioServerParameters(
            command="node",
            args=[self.server_script_path],
            env=env,
        )

        # Create stdio client context
        self.stdio_context = stdio_client(server_params)
        self.read, self.write = await self.stdio_context.__aenter__()

        # Initialize session
        self.session = ClientSession(self.read, self.write)
        await self.session.initialize()

    async def disconnect(self):
        """Close connection to MCP server"""
        if self.stdio_context:
            await self.stdio_context.__aexit__(None, None, None)

    async def analyze_user_music_taste(
        self, limit: int = 20, time_range: str = "MEDIUM_TERM"
    ) -> Dict[str, Any]:
        """
        Call analyze_user_music_taste MCP tool

        Returns user's top genres, tracks, and artists
        """
        if not self.session:
            raise RuntimeError("MCP client not connected")

        result = await self.session.call_tool(
            "analyze_user_music_taste",
            arguments={"limit": limit, "time_range": time_range},
        )

        return result.content[0].text if result.content else {}

    async def discover_tracks_by_genre(
        self, genre: str, limit: int = 50
    ) -> Dict[str, Any]:
        """
        Call discover_tracks_by_genre MCP tool

        Returns tracks matching the specified genre
        """
        if not self.session:
            raise RuntimeError("MCP client not connected")

        result = await self.session.call_tool(
            "discover_tracks_by_genre", arguments={"genre": genre, "limit": limit}
        )

        return result.content[0].text if result.content else {}

    async def get_user_playlists_with_preview(self, limit: int = 50) -> Dict[str, Any]:
        """
        Call get_user_playlists_with_preview MCP tool

        Returns user's playlists with track previews
        """
        if not self.session:
            raise RuntimeError("MCP client not connected")

        result = await self.session.call_tool(
            "get_user_playlists_with_preview", arguments={"limit": limit}
        )

        return result.content[0].text if result.content else {}

    async def create_playlist_from_tracks(
        self, playlist_id: str, track_uris: List[str]
    ) -> Dict[str, Any]:
        """
        Call create_playlist_from_tracks MCP tool

        Adds tracks to the specified playlist
        """
        if not self.session:
            raise RuntimeError("MCP client not connected")

        result = await self.session.call_tool(
            "create_playlist_from_tracks",
            arguments={"playlist_id": playlist_id, "track_uris": track_uris},
        )

        return result.content[0].text if result.content else {}


# Singleton instance
_mcp_client: MCPClient | None = None


def get_mcp_client(server_script_path: str) -> MCPClient:
    """Get or create singleton MCP client"""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient(server_script_path)
    return _mcp_client
