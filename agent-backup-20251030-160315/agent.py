"""
Agent functions for the Spotify DJ LangGraph agent.
"""
import logging
from typing import TypedDict, Dict, Any, cast
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END
from agent.mcp_tools import MCPTools
from agent.errors import (
    DJAgentError,
    LLMError,
    StateError,
    validate_state,
    handle_llm_error
)

class DJState(TypedDict):
    messages: list
    user_taste: Dict[str, Any] | None
    genre_suggestion: Dict[str, Any] | None
    track_selection: Dict[str, Any] | None
    created_playlist: Dict[str, Any] | None
    status: str
    config: Dict[str, Any]  # Add config to state for MCP tools

# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4-1106-preview",
    temperature=0.7
)

# Prompts
GENRE_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a knowledgeable music curator analyzing a user's listening history.
    Based on their top tracks and artists, suggest a genre direction that would:
    1. Build on their existing taste
    2. Introduce new but related music
    3. Create an engaging playlist experience"""),
    ("user", """User's music taste data:
    {taste_data}
    
    Suggest a genre direction and explain why it would work well.""")
])

TRACK_CURATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a DJ creating a balanced playlist that mixes familiar and new tracks.
    Select tracks that:
    1. Start with some familiar artists (30%)
    2. Introduce new discoveries (70%)
    3. Maintain consistent energy and flow
    4. Create a cohesive musical journey"""),
    ("user", """Available tracks:
    
    Familiar tracks: {familiar_tracks}
    Discovered tracks: {discovered_tracks}
    
    Select and arrange tracks for the playlist.""")
])

async def analyze_preferences(state: DJState) -> DJState:
    """Analyze user's music preferences using MCP tools"""
    logging.info("Starting music taste analysis...")
    logging.info(f"Initial state: {state}")
    try:
        validate_state(state, ["config"], "analyze_preferences")
        
        mcp = MCPTools(state["config"])
        taste_data = await mcp.analyze_taste(limit=50)
        logging.info(f"Found {len(taste_data['topTracks'])} top tracks and {len(taste_data['topArtists'])} top artists")
        
        new_state = {
            **state,
            "user_taste": taste_data,
            "status": "analyzed"
        }
        logging.info(f"Updated state: {new_state}")
        return new_state
    except DJAgentError as e:
        return {
            **state,
            "error": {"message": str(e), "details": e.details},
            "status": "error"
        }

async def suggest_genre(state: DJState) -> DJState:
    """Generate genre suggestions based on analysis"""
    logging.info("Generating genre suggestions based on user taste...")
    try:
        validate_state(state, ["user_taste"], "suggest_genre")
        
        # Generate genre suggestion using LLM
        try:
            response = await llm.ainvoke(
                GENRE_ANALYSIS_PROMPT.format_messages(
                    taste_data=state["user_taste"]
                )
            )
            logging.info("LLM genre analysis completed")
        except Exception as e:
            raise handle_llm_error(e, "genre suggestion")
        
        if not response.content:
            raise LLMError("Empty response from LLM during genre suggestion")
        
        suggestion = {
            "primary": response.content.split("\n")[0],  # First line is primary genre
            "reasoning": "\n".join(response.content.split("\n")[1:])  # Rest is explanation
        }
        
        return {
            **state,
            "genre_suggestion": suggestion,
            "status": "genre_approved"  # In production, would wait for user approval
        }
    except DJAgentError as e:
        return {
            **state,
            "error": {"message": str(e), "details": e.details},
            "status": "error"
        }

async def curate_tracks(state: DJState) -> DJState:
    """Discover and curate tracks using MCP tools"""
    logging.info("Starting track curation...")
    try:
        validate_state(
            state,
            ["config", "user_taste", "genre_suggestion"],
            "curate_tracks"
        )
        
        mcp = MCPTools(state["config"])
        
        # Get new tracks in suggested genre
        logging.info(f"Discovering tracks in genre: {state['genre_suggestion']['primary']}")
        discovered = await mcp.discover_tracks(
            genre=state["genre_suggestion"]["primary"],
            limit=50
        )
        
        # Use LLM to select and arrange tracks
        try:
            response = await llm.ainvoke(
                TRACK_CURATION_PROMPT.format_messages(
                    familiar_tracks=state["user_taste"]["topTracks"],
                    discovered_tracks=discovered["tracks"]
                )
            )
        except Exception as e:
            raise handle_llm_error(e, "track curation")
            
        if not response.content:
            raise LLMError("Empty response from LLM during track curation")
        
        # Parse LLM response to get track selection
        selection = {
            "familiar": state["user_taste"]["topTracks"][:5],  # 30% familiar
            "discovery": discovered["tracks"][:10],  # 70% new
        }
        
        if not selection["familiar"] or not selection["discovery"]:
            raise StateError(
                "Failed to create balanced track selection",
                {"selection": selection}
            )
        
        return {
            **state,
            "track_selection": selection,
            "status": "tracks_curated"
        }
    except DJAgentError as e:
        return {
            **state,
            "error": {"message": str(e), "details": e.details},
            "status": "error"
        }

async def create_playlist(state: DJState) -> DJState:
    """Create playlist using MCP tools"""
    logging.info("Creating playlist with curated tracks...")
    try:
        validate_state(
            state,
            ["config", "track_selection"],
            "create_playlist"
        )
        
        mcp = MCPTools(state["config"])
        
        # First get available playlists
        logging.info("Fetching available playlists...")
        playlists = await mcp.get_playlists(limit=1)
        
        if not playlists["playlists"]:
            raise StateError(
                "No playlists available for adding tracks",
                {"playlists_response": playlists}
            )
            
        playlist_id = playlists["playlists"][0]["id"]
        
        # Combine all track URIs
        try:
            track_uris = (
                [track["uri"] for track in state["track_selection"]["familiar"]] +
                [track["uri"] for track in state["track_selection"]["discovery"]]
            )
        except (KeyError, TypeError) as e:
            raise StateError(
                "Invalid track selection format",
                {"track_selection": state["track_selection"], "error": str(e)}
            )
            
        if not track_uris:
            raise StateError("No tracks selected for playlist")
        
        # Add tracks to playlist
        result = await mcp.create_playlist(
            playlist_id=playlist_id,
            track_uris=track_uris
        )
        
        return {
            **state,
            "created_playlist": result["playlist"],
            "status": "completed"
        }
    except DJAgentError as e:
        return {
            **state,
            "error": {"message": str(e), "details": e.details},
            "status": "error"
        }