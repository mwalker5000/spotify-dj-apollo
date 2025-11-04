"""
Metrics Reporter Node - Calculates GraphQL vs REST API savings
"""
from typing import Dict, Any
from datetime import datetime
from state import DJAgentState
from langchain_core.messages import AIMessage


# Mapping of MCP tools to their REST API equivalent call counts
TOOL_SAVINGS_MAP = {
    "analyze_user_music_taste": {
        "graphql_calls": 1,
        "rest_calls": 22,
        "description": "Fetches top tracks + top artists with all nested genre data",
        "rest_breakdown": [
            "1x GET /me/top/tracks",
            "1x GET /me/top/artists",
            "20x GET /artists/{id} (for genre data on each artist)",
        ],
    },
    "discover_tracks_by_genre": {
        "graphql_calls": 1,
        "rest_calls": 52,
        "description": "Searches tracks and fetches complete metadata for 50 results",
        "rest_breakdown": [
            "1x GET /search?type=track",
            "50x GET /tracks/{id} (detailed track info)",
            "1x GET /artists/{id} per unique artist (varies, ~50 total)",
        ],
    },
    "get_user_playlists_with_preview": {
        "graphql_calls": 1,
        "rest_calls": 11,
        "description": "Fetches playlists with preview of first 3 tracks in each",
        "rest_breakdown": [
            "1x GET /me/playlists",
            "10x GET /playlists/{id}/tracks (for each playlist preview)",
        ],
    },
    "create_playlist_from_tracks": {
        "graphql_calls": 1,
        "rest_calls": 1,
        "description": "Adds tracks to playlist (same for GraphQL and REST)",
        "rest_breakdown": ["1x POST /playlists/{id}/tracks"],
    },
}


def generate_metrics_report(state: DJAgentState) -> DJAgentState:
    """
    Calculate GraphQL vs REST API savings based on api_calls_made

    This node analyzes all MCP tool calls made during the workflow
    and generates a comprehensive report showing the benefits of GraphQL
    """

    api_calls = state.get("api_calls_made", [])

    if not api_calls:
        # No API calls made yet
        report = {
            "total_graphql_calls": 0,
            "total_rest_calls": 0,
            "reduction_factor": 0,
            "token_savings_estimate": "70-80%",
            "breakdown": [],
            "summary": "No API calls have been made yet in this workflow.",
        }
        state["metrics_report"] = report
        state["messages"].append(
            AIMessage(content="No metrics to report yet - no API calls have been made.")
        )
        state["next_action"] = "end"
        return state

    # Calculate totals
    total_graphql = 0
    total_rest = 0
    breakdown = []

    for call in api_calls:
        tool_name = call.get("tool")
        if tool_name in TOOL_SAVINGS_MAP:
            savings = TOOL_SAVINGS_MAP[tool_name]
            total_graphql += savings["graphql_calls"]
            total_rest += savings["rest_calls"]

            breakdown.append(
                {
                    "tool": tool_name,
                    "timestamp": call.get("timestamp", "unknown"),
                    "graphql_calls": savings["graphql_calls"],
                    "rest_calls": savings["rest_calls"],
                    "savings_multiple": f"{savings['rest_calls']}x",
                    "description": savings["description"],
                    "rest_breakdown": savings["rest_breakdown"],
                }
            )

    # Calculate reduction factor
    reduction_factor = total_rest / total_graphql if total_graphql > 0 else 0

    # Build comprehensive report
    report = {
        "total_graphql_calls": total_graphql,
        "total_rest_calls": total_rest,
        "reduction_factor": f"{reduction_factor:.1f}x",
        "calls_saved": total_rest - total_graphql,
        "token_savings_estimate": "70-80%",
        "breakdown": breakdown,
        "summary": f"🎯 GraphQL API Savings Report\n\n"
        f"This workflow made {total_graphql} GraphQL calls instead of {total_rest} REST calls.\n"
        f"That's a {reduction_factor:.1f}x reduction in API calls!\n\n"
        f"💾 Estimated token savings: 70-80% (GraphQL returns only requested fields)\n"
        f"⚡ Estimated latency reduction: ~{reduction_factor:.0f}x fewer round trips\n",
        "generated_at": datetime.now().isoformat(),
    }

    # Format message with DJ Apollo personality - SHORT and punchy!
    total_saved = report['calls_saved']
    
    message = (
        f"🚀 Yo! Check out the tech magic!\n\n"
        f"Just did the whole thing with **{total_graphql} GraphQL calls** instead of {total_rest} boring REST calls.\n\n"
        f"**That's {reduction_factor:.0f}x fewer API hits!** Saved you {total_saved} unnecessary requests.\n\n"
        f"💨 Faster, leaner, and way more efficient. GraphQL is the real MVP here! 🎯"
    )

    state["metrics_report"] = report
    state["messages"].append(AIMessage(content=message))
    state["current_phase"] = "done"
    state["next_action"] = "end"

    return state

