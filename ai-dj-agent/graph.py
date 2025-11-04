"""
LangGraph definition for AI DJ Agent
"""
from typing import Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from state import DJAgentState
from nodes import (
    route_request,
    should_route_to_metrics,
    generate_metrics_report,
    analyze_user_taste,
    discover_tracks,
    curate_playlist,
    select_playlist,
    add_tracks_to_playlist,
)


def create_graph():
    """
    Create the AI DJ agent graph

    Flow:
    1. Router decides: metrics_report or dj_workflow
    2. Metrics: Calculate and report GraphQL savings → END
    3. DJ: analyze → discover → curate → select → add → END
    """

    # Create graph
    graph = StateGraph(DJAgentState)

    # ===== Add Nodes =====

    # Router
    graph.add_node("router", route_request)

    # Metrics reporter
    graph.add_node("metrics_report", generate_metrics_report)

    # DJ workflow nodes
    graph.add_node("analyze_taste", analyze_user_taste)
    graph.add_node("discover_tracks", discover_tracks)
    graph.add_node("curate_playlist", curate_playlist)
    graph.add_node("select_playlist", select_playlist)
    graph.add_node("add_tracks", add_tracks_to_playlist)

    # ===== Add Edges =====

    # Start at router
    graph.set_entry_point("router")

    # Router conditional edge
    graph.add_conditional_edges(
        "router",
        should_route_to_metrics,
        {
            "metrics": "metrics_report",
            "dj": "analyze_taste",
        },
    )

    # Metrics flow: report → END
    graph.add_edge("metrics_report", END)

    # DJ workflow flow (automatic, no human approval)
    # analyze_taste → discover_tracks
    graph.add_edge("analyze_taste", "discover_tracks")

    # discover_tracks → curate_playlist
    graph.add_edge("discover_tracks", "curate_playlist")

    # curate_playlist → select_playlist
    graph.add_edge("curate_playlist", "select_playlist")

    # select_playlist → add_tracks
    graph.add_edge("select_playlist", "add_tracks")

    # add_tracks → END
    graph.add_edge("add_tracks", END)

    # Compile without interrupts
    app = graph.compile()

    return app


# Create the compiled graph
dj_agent_graph = create_graph()
