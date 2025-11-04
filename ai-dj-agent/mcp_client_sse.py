"""
MCP Client using SSE/HTTP transport (bypasses stdio bug)
"""
import os
from typing import Dict, Any, List
from mcp import ClientSession
from mcp.client.sse import sse_client


class MCPClientSSE:
    """
    Client for interacting with the AI DJ MCP server over HTTP/SSE
    """

    def __init__(self, server_url: str):
        self.server_url = server_url
        self.session: ClientSession | None = None
        self.sse_context = None

    async def connect(self):
        """Initialize connection to MCP server via SSE"""
        # Create SSE client context
        self.sse_context = sse_client(self.server_url)
        self.read, self.write = await self.sse_context.__aenter__()

        # Initialize session
        self.session = ClientSession(self.read, self.write)
        await self.session.initialize()

    async def disconnect(self):
        """Close connection to MCP server"""
        if self.sse_context:
            await self.sse_context.__aexit__(None, None, None)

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
_mcp_client: MCPClientSSE | None = None


def get_mcp_client_sse() -> MCPClientSSE:
    """Get or create singleton MCP client (SSE transport)"""
    global _mcp_client
    if _mcp_client is None:
        server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000/sse")
        _mcp_client = MCPClientSSE(server_url)
    return _mcp_client
