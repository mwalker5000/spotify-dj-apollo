"""
State definition for the AI DJ Agent
"""
from typing import TypedDict, Optional, List, Dict, Annotated
from langgraph.graph import add_messages
from langchain_core.messages import BaseMessage


class DJAgentState(TypedDict):
    """
    State for the AI DJ agent that creates personalized playlists
    and reports on GraphQL API savings
    """

    # Chat history
    messages: Annotated[List[BaseMessage], add_messages]

    # Current user request
    user_request: str

    # ===== DJ Workflow State =====

    # Analysis phase (from analyze_user_music_taste)
    top_genres: Optional[List[str]]
    top_tracks: Optional[List[Dict]]
    top_artists: Optional[List[Dict]]
    recommended_genre: Optional[str]

    # Discovery phase (from discover_tracks_by_genre)
    discovered_tracks: Optional[List[Dict]]

    # Curation phase
    curated_tracklist: Optional[List[Dict]]

    # Playlist phase (from get_user_playlists_with_preview)
    available_playlists: Optional[List[Dict]]
    target_playlist_id: Optional[str]

    # Final result (from create_playlist_from_tracks)
    result: Optional[Dict]

    # ===== Metrics Tracking =====

    # Track every MCP tool call made during the workflow
    api_calls_made: List[Dict]  # [{tool: str, timestamp: str, params: dict}]

    # Generated metrics report (GraphQL vs REST comparison)
    metrics_report: Optional[Dict]

    # ===== Control Flow =====

    # Current phase of execution
    current_phase: str  # "routing" | "analyzing" | "discovering" | "curating" | "creating" | "reporting" | "done"

    # Next action to take
    next_action: str  # "dj_workflow" | "metrics_report" | "human_approval" | "end"

    # Human-in-the-loop approval needed
    needs_approval: bool

    # User feedback during approval
    user_feedback: Optional[str]
