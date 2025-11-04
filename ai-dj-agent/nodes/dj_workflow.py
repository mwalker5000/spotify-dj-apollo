"""
DJ Workflow Nodes - Create personalized playlists using GraphQL client
"""
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Any
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
from state import DJAgentState
from graphql_client import get_graphql_client
import os

# Global event loop for async operations
_loop = None


def _get_or_create_event_loop():
    """Get or create a persistent event loop for async operations"""
    global _loop
    if _loop is None or _loop.is_closed():
        _loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_loop)
    return _loop


def _track_api_call(state: DJAgentState, tool: str, params: dict):
    """Helper to track API calls in state"""
    if "api_calls_made" not in state:
        state["api_calls_made"] = []
    state["api_calls_made"].append(
        {
            "tool": tool,
            "timestamp": datetime.now().isoformat(),
            "params": params,
        }
    )


async def _analyze_user_taste_async(state: DJAgentState) -> DJAgentState:
    """
    Step 1: Analyze user's music taste using GraphQL API
    """
    # Get GraphQL client
    client = get_graphql_client()

    # Call GraphQL API - reduced to 10 to avoid rate limiting
    result = await client.analyze_user_music_taste(limit=10, time_range="MEDIUM_TERM")

    # Track API call
    _track_api_call(state, "analyze_user_music_taste", {"limit": 10, "time_range": "MEDIUM_TERM"})

    # Update state (result is already a dict from GraphQL client)
    state["top_genres"] = result.get("topGenres", [])
    state["top_tracks"] = result.get("topTracks", [])
    state["top_artists"] = result.get("topArtists", [])
    state["recommended_genre"] = result.get("recommendation", "")

    # Add message
    genre_list = ", ".join(state["top_genres"][:5])
    state["messages"].append(
        AIMessage(
            content=f"🎵 Yo, I've been digging through your library!\n\n"
            f"**Your Top Vibes**: {genre_list}\n"
            f"**Artists You're Rocking**: {', '.join([a['name'] for a in state['top_artists'][:3]])}\n\n"
            f"Time to cook up some **{state['recommended_genre']}** heat! 🔥"
        )
    )

    state["current_phase"] = "discovering"
    state["next_action"] = "discover_tracks"

    return state


def analyze_user_taste(state: DJAgentState) -> DJAgentState:
    """Synchronous wrapper for analyze_user_taste"""
    loop = _get_or_create_event_loop()
    return loop.run_until_complete(_analyze_user_taste_async(state))


async def _discover_tracks_async(state: DJAgentState) -> DJAgentState:
    """
    Step 2: Discover tracks based on approved genre
    """
    # Get genre (either from recommendation or user override)
    genre = state.get("user_feedback") or state.get("recommended_genre", "pop")

    # Get GraphQL client
    client = get_graphql_client()

    # Call GraphQL API - reduced to 20 tracks to avoid rate limiting
    result = await client.discover_tracks_by_genre(genre=genre, limit=20)

    # Track API call
    _track_api_call(state, "discover_tracks_by_genre", {"genre": genre, "limit": 50})

    # Update state
    state["discovered_tracks"] = result.get("tracks", [])

    # Add message
    state["messages"].append(
        AIMessage(
            content=f"🔍 Yo! Just discovered {len(state['discovered_tracks'])} absolute {genre} bangers!\n\n"
            f"Now let me blend these with your classics for the perfect mix..."
        )
    )

    state["current_phase"] = "curating"
    state["next_action"] = "curate_playlist"

    return state


def discover_tracks(state: DJAgentState) -> DJAgentState:
    """Synchronous wrapper for discover_tracks"""
    loop = _get_or_create_event_loop()
    return loop.run_until_complete(_discover_tracks_async(state))


def curate_playlist(state: DJAgentState) -> DJAgentState:
    """
    Step 3: Curate balanced playlist (30% familiar, 70% new)
    """
    top_tracks = state.get("top_tracks", [])
    discovered_tracks = state.get("discovered_tracks", [])

    # Create balanced mix
    # 30% familiar (from top tracks)
    familiar_count = min(15, len(top_tracks))
    familiar = top_tracks[:familiar_count]

    # 70% new discoveries
    new_count = min(35, len(discovered_tracks))
    new_discoveries = discovered_tracks[:new_count]

    # Combine
    curated = familiar + new_discoveries

    state["curated_tracklist"] = curated

    # Format preview
    preview_tracks = curated[:5]
    preview_text = "\n".join(
        [
            f"{i+1}. {t['name']} - {', '.join([a['name'] for a in t['artists']])}"
            for i, t in enumerate(preview_tracks)
        ]
    )

    state["messages"].append(
        AIMessage(
            content=f"🎧 Yo! Just dropped a fresh mix with {len(curated)} tracks!\n\n"
            f"**The Vibe**: {familiar_count} of your classics + {new_count} fire new discoveries\n\n"
            f"**Here's a taste** (first 5 bangers):\n{preview_text}\n\n"
            f"Let me find the perfect spot to drop these tracks..."
        )
    )

    state["current_phase"] = "selecting_playlist"
    state["next_action"] = "select_playlist"

    return state


async def _select_playlist_async(state: DJAgentState) -> DJAgentState:
    """
    Step 4: Get user's playlists for selection
    """
    # Get GraphQL client
    client = get_graphql_client()

    # Call GraphQL API - reduced to 10 playlists to avoid rate limiting
    result = await client.get_user_playlists_with_preview(limit=10)

    # Track API call
    _track_api_call(state, "get_user_playlists_with_preview", {"limit": 10})

    # Update state
    state["available_playlists"] = result.get("playlists", [])

    # Automatically select the first playlist
    if state["available_playlists"]:
        selected_playlist = state["available_playlists"][0]
        state["target_playlist_id"] = selected_playlist["id"]
        
        state["messages"].append(
            AIMessage(
                content=f"📋 Perfect spot! Dropping these into **{selected_playlist['name']}** ({selected_playlist['totalTracks']} tracks already there)\n\n"
                f"Loading up the decks..."
            )
        )
    else:
        state["messages"].append(
            AIMessage(
                content=f"❌ Yo, looks like you don't have any playlists yet. Create one first and hit me back!"
            )
        )

    state["current_phase"] = "adding_tracks"
    state["next_action"] = "add_tracks"

    return state


def select_playlist(state: DJAgentState) -> DJAgentState:
    """Synchronous wrapper for select_playlist"""
    loop = _get_or_create_event_loop()
    return loop.run_until_complete(_select_playlist_async(state))


async def _add_tracks_to_playlist_async(state: DJAgentState) -> DJAgentState:
    """
    Step 5: Add curated tracks to selected playlist
    """
    # Get playlist ID from user selection
    playlist_id = state.get("target_playlist_id")

    if not playlist_id:
        state["messages"].append(
            AIMessage(content="❌ No playlist selected. Please select a playlist first.")
        )
        state["next_action"] = "select_playlist"
        return state

    # Get track URIs
    curated_tracks = state.get("curated_tracklist", [])
    track_uris = [track["uri"] for track in curated_tracks]

    # Get GraphQL client
    client = get_graphql_client()

    # Call GraphQL API
    result = await client.create_playlist_from_tracks(
        playlist_id=playlist_id, track_uris=track_uris
    )

    # Track API call
    _track_api_call(state, "create_playlist_from_tracks", {"playlist_id": playlist_id, "track_count": len(track_uris)})

    # Update state
    state["result"] = result

    # Add message
    state["messages"].append(
        AIMessage(
            content=f"✅ Boom! Just dropped {result.get('tracksAdded', 0)} tracks into **{result.get('playlist', {}).get('name', 'your playlist')}**\n\n"
            f"🎉 Your custom set is ready to bump! Press play and vibe out!\n\n"
            f"Curious about the tech magic behind this? Ask me to show you those GraphQL savings! 🚀"
        )
    )

    state["current_phase"] = "done"
    state["next_action"] = "end"

    return state


def add_tracks_to_playlist(state: DJAgentState) -> DJAgentState:
    """Synchronous wrapper for add_tracks_to_playlist"""
    loop = _get_or_create_event_loop()
    return loop.run_until_complete(_add_tracks_to_playlist_async(state))


def handle_human_feedback(state: DJAgentState) -> DJAgentState:
    """
    Handle human feedback and route to next step
    """
    current_phase = state.get("current_phase", "")
    user_feedback = state.get("user_feedback", "")

    if current_phase == "awaiting_genre_approval":
        # Check if user wants different genre
        if user_feedback and user_feedback.lower() not in ["yes", "ok", "sure", "sounds good"]:
            # User provided different genre
            state["recommended_genre"] = user_feedback
            state["messages"].append(
                AIMessage(content=f"Great! I'll find tracks in the {user_feedback} genre.")
            )

        state["next_action"] = "discover_tracks"

    elif current_phase == "awaiting_playlist_approval":
        if "no" in user_feedback.lower():
            state["messages"].append(
                AIMessage(content="No problem! Let me know what you'd like to change.")
            )
            state["next_action"] = "end"
        else:
            state["next_action"] = "select_playlist"

    elif current_phase == "awaiting_playlist_selection":
        # Parse playlist selection
        playlists = state.get("available_playlists", [])

        # Try to match by number or name
        try:
            idx = int(user_feedback) - 1
            if 0 <= idx < len(playlists):
                state["target_playlist_id"] = playlists[idx]["id"]
        except ValueError:
            # Try to match by name
            for p in playlists:
                if user_feedback.lower() in p["name"].lower():
                    state["target_playlist_id"] = p["id"]
                    break

        if state.get("target_playlist_id"):
            state["next_action"] = "add_tracks"
        else:
            state["messages"].append(
                AIMessage(content="I couldn't find that playlist. Please try again.")
            )
            state["next_action"] = "select_playlist"

    state["needs_approval"] = False
    return state
