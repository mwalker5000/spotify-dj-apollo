"""
Python wrapper for the TypeScript MCP tools
"""
import json
import subprocess
from typing import Dict, Any, List
import logging
from pathlib import Path

class TypeScriptMCPTools:
    """Wrapper for executing TypeScript MCP tools"""
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        # Get the path to the built TypeScript tools
        self.mcp_dir = Path(__file__).parent.parent / "ai-dj-mcp"
        self.scripts_dir = self.mcp_dir / "scripts"
        
        if not (self.mcp_dir / "build").exists():
            raise RuntimeError("MCP tools not built. Run 'npm run build' in ai-dj-mcp directory")
        if not self.scripts_dir.exists():
            raise RuntimeError("MCP tool scripts not found in ai-dj-mcp/scripts directory")

    async def _run_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Run a TypeScript tool using node"""
        try:
            # Create the execution context with auth and args
            context = {
                "auth": {
                    "spotify_token": self.config["spotify_access_token"],
                    "graphql_endpoint": self.config["graphql_endpoint"]
                },
                "args": kwargs
            }
            
            # Write context to a temporary file
            context_file = self.mcp_dir / "tmp_context.json"
            with open(context_file, "w") as f:
                json.dump(context, f)
            
            # Run the tool script using node
            cmd = [
                "node",
                str(self.scripts_dir / f"{tool_name}.js"),
                str(context_file)
            ]
            
            logging.debug(f"Running TypeScript tool: {tool_name}")
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Parse and return the result
            try:
                return json.loads(proc.stdout)
            except json.JSONDecodeError:
                logging.error(f"Failed to parse tool output: {proc.stdout}")
                logging.error(f"Tool stderr: {proc.stderr}")
                raise
            
        except subprocess.CalledProcessError as e:
            logging.error(f"Tool execution failed: {e.stderr}")
            raise RuntimeError(f"MCP tool {tool_name} failed: {e.stderr}")
        finally:
            # Cleanup
            if context_file.exists():
                context_file.unlink()

    async def analyze_user_music_taste(
        self,
        limit: int = 20,
        time_range: str = "MEDIUM_TERM"
    ) -> Dict[str, Any]:
        """Analyze user's music taste"""
        return await self._run_tool(
            "analyzeUserMusicTaste",
            limit=limit,
            time_range=time_range
        )

    async def discover_tracks_by_genre(
        self,
        genre: str,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Discover tracks by genre"""
        return await self._run_tool(
            "discoverTracksByGenre",
            genre=genre,
            limit=limit
        )

    async def get_user_playlists_with_preview(
        self,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Get user's playlists with preview"""
        return await self._run_tool(
            "getUserPlaylistsWithPreview",
            limit=limit
        )

    async def create_playlist_from_tracks(
        self,
        playlist_id: str,
        track_uris: List[str]
    ) -> Dict[str, Any]:
        """Create or update a playlist with tracks"""
        return await self._run_tool(
            "createPlaylistFromTracks",
            playlist_id=playlist_id,
            track_uris=track_uris
        )