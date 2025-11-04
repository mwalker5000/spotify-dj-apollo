"""
Direct GraphQL client for calling Spotify subgraph
Bypasses the MCP layer since MCP stdio has initialization issues
"""
import os
import httpx
from typing import Dict, Any, List


class SpotifyGraphQLClient:
    """Direct GraphQL client for Spotify API"""

    def __init__(self, endpoint: str, token: str):
        self.endpoint = endpoint
        self.token = token
        self.client = httpx.AsyncClient()

    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()

    async def _execute_query(self, query: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a GraphQL query"""
        headers = {
            "Content-Type": "application/json",
            "authorization": f"Bearer {self.token}",
        }

        response = await self.client.post(
            self.endpoint,
            json={"query": query, "variables": variables or {}},
            headers=headers,
        )
        
        # Try to get the response body for better error messages
        try:
            result = response.json()
        except Exception:
            response.raise_for_status()
            raise
        
        # Check for HTTP errors with GraphQL error details
        if response.status_code >= 400:
            error_msg = f"HTTP {response.status_code}: {result.get('errors', result)}"
            raise Exception(error_msg)

        if "errors" in result:
            raise Exception(f"GraphQL errors: {result['errors']}")

        return result["data"]

    async def analyze_user_music_taste(
        self, limit: int = 20, time_range: str = "MEDIUM_TERM"
    ) -> Dict[str, Any]:
        """
        Analyze user's music taste by fetching top tracks and artists

        Returns user's top genres, tracks, and artists
        """
        query = """
        query AnalyzeUserMusicTaste($limit: Int!, $timeRange: TimeRange!) {
          me {
            topTracks(limit: $limit, timeRange: $timeRange) {
              edges {
                node {
                  id
                  name
                  uri
                  artists {
                    id
                    name
                    genres
                  }
                }
              }
            }
            topArtists(limit: $limit, timeRange: $timeRange) {
              edges {
                node {
                  id
                  name
                  genres
                }
              }
            }
          }
        }
        """

        variables = {"limit": limit, "timeRange": time_range}
        data = await self._execute_query(query, variables)

        # Extract and process data
        top_tracks = [edge["node"] for edge in data["me"]["topTracks"]["edges"]]
        top_artists = [edge["node"] for edge in data["me"]["topArtists"]["edges"]]

        # Aggregate genres
        all_genres = []
        for track in top_tracks:
            for artist in track["artists"]:
                all_genres.extend(artist.get("genres", []))
        for artist in top_artists:
            all_genres.extend(artist.get("genres", []))

        # Count genre frequency
        genre_counts = {}
        for genre in all_genres:
            genre_counts[genre] = genre_counts.get(genre, 0) + 1

        # Get top genres
        top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)
        top_genres = [genre for genre, _ in top_genres[:10]]

        # Recommend a genre
        recommended_genre = top_genres[0] if top_genres else "pop"

        return {
            "topGenres": top_genres,
            "topTracks": top_tracks,
            "topArtists": top_artists,
            "recommendation": recommended_genre,
        }

    async def discover_tracks_by_genre(
        self, genre: str, limit: int = 50
    ) -> Dict[str, Any]:
        """
        Search for tracks in a specific genre

        Returns tracks matching the specified genre
        """
        query = """
        query DiscoverTracksByGenre($query: String!, $limit: Int!) {
          search(q: $query, type: [TRACK], limit: $limit) {
            tracks {
              edges {
                node {
                  id
                  name
                  uri
                  artists {
                    id
                    name
                    genres
                  }
                  album {
                    id
                    name
                    images {
                      url
                    }
                  }
                }
              }
            }
          }
        }
        """

        # Search for the genre
        variables = {"query": f"genre:{genre}", "limit": limit}
        data = await self._execute_query(query, variables)

        tracks = [edge["node"] for edge in data["search"]["tracks"]["edges"]]

        return {"tracks": tracks}

    async def get_user_playlists_with_preview(self, limit: int = 50) -> Dict[str, Any]:
        """
        Get user's playlists with track previews

        Returns user's playlists
        """
        query = """
        query GetUserPlaylistsWithPreview($limit: Int!) {
          me {
            playlists(limit: $limit) {
              edges {
                node {
                  id
                  name
                  tracks(limit: 1) {
                    pageInfo {
                      total
                    }
                  }
                }
              }
            }
          }
        }
        """

        variables = {"limit": limit}
        data = await self._execute_query(query, variables)

        playlists = []
        for edge in data["me"]["playlists"]["edges"]:
            playlist = edge["node"]
            
            playlists.append({
                "id": playlist["id"],
                "name": playlist["name"],
                "totalTracks": playlist["tracks"]["pageInfo"]["total"],
                "previewTracks": [],  # Skip preview tracks to avoid null ID issues
            })

        return {"playlists": playlists}

    async def create_playlist_from_tracks(
        self, playlist_id: str, track_uris: List[str]
    ) -> Dict[str, Any]:
        """
        Add tracks to a playlist

        Returns the updated playlist info
        """
        mutation = """
        mutation AddTracksToPlaylist($playlistId: ID!, $uris: [String!]!) {
          addItemsToPlaylist(input: { playlistId: $playlistId, uris: $uris }) {
            playlist {
              id
              name
            }
          }
        }
        """

        variables = {"playlistId": playlist_id, "uris": track_uris}
        data = await self._execute_query(mutation, variables)

        return {
            "playlist": data["addItemsToPlaylist"]["playlist"],
            "tracksAdded": len(track_uris),
        }


# Singleton instance
_graphql_client: SpotifyGraphQLClient | None = None


def get_graphql_client() -> SpotifyGraphQLClient:
    """Get or create singleton GraphQL client"""
    global _graphql_client
    if _graphql_client is None:
        endpoint = os.getenv("GRAPHQL_ENDPOINT", "http://127.0.0.1:4000")
        token = os.getenv("SPOTIFY_ACCESS_TOKEN")
        if not token:
            raise ValueError("SPOTIFY_ACCESS_TOKEN environment variable is required")
        _graphql_client = SpotifyGraphQLClient(endpoint, token)
    return _graphql_client
