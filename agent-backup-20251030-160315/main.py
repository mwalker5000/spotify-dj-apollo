"""
Main entry point for running the DJ agent with LangGraph Studio visualization.
"""
import warnings
import json
import logging
warnings.filterwarnings("ignore", message="Core Pydantic V1")
from typing import Dict, Any, Annotated
from langgraph.graph import StateGraph, END
from agent.config import config
from pydantic.v1 import BaseModel  # Explicitly use v1 for LangChain compatibility
from typing_extensions import TypedDict

# Set up logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(levelname)s - %(message)s')

class DJState(TypedDict):
    messages: list
    user_taste: Dict[str, Any] | None
    genre_suggestion: Dict[str, Any] | None
    track_selection: Dict[str, Any] | None
    created_playlist: Dict[str, Any] | None
    status: str
    config: Dict[str, Any]  # Configuration including Spotify token and endpoints

# Import after state definition
from agent.agent import (
    analyze_preferences,
    suggest_genre,
    curate_tracks,
    create_playlist
)

def create_dj_graph() -> StateGraph:
    """Create the DJ agent graph"""
    # Create a graph with the DJState type
    graph = StateGraph(DJState)

    # Add nodes
    graph.add_node("analyze", analyze_preferences)
    graph.add_node("suggest", suggest_genre)
    graph.add_node("curate", curate_tracks)
    graph.add_node("create", create_playlist)

    # Add conditional edges with proper routing to END
    def analyze_router(state: DJState) -> str:
        if state["status"] == "error":
            return END
        return "suggest"
    
    def suggest_router(state: DJState) -> str:
        if state["status"] == "error":
            return END
        return "curate" if state["status"] == "genre_approved" else "suggest"
    
    def curate_router(state: DJState) -> str:
        if state["status"] == "error":
            return END
        return "create" if state["status"] == "tracks_curated" else "curate"
    
    def create_router(state: DJState) -> str:
        if state["status"] in ["error", "completed"]:
            return END
        return "create"
    
    # Add conditional edges
    graph.add_conditional_edges("analyze", analyze_router)
    graph.add_conditional_edges("suggest", suggest_router)
    graph.add_conditional_edges("curate", curate_router)
    graph.add_conditional_edges("create", create_router)

    # Set entry point
    graph.set_entry_point("analyze")

    return graph

async def run_dj_agent(agent_config: Dict[str, Any] = None):
    """Run the DJ agent with optional config override"""
    # Use provided config or default
    agent_config = agent_config or config
    logging.info(f"Running agent with config: {agent_config}")

    # Create initial state
    initial_state: DJState = {
        "messages": [],
        "user_taste": None,
        "genre_suggestion": None,
        "track_selection": None,
        "created_playlist": None,
        "status": "starting",
        "config": agent_config
    }

    # Create and run graph
    app = create_dj_graph()
    
    # Compile the graph with async execution
    async_app = app.compile()
    
    # Run the graph asynchronously
    final_state = await async_app.ainvoke(initial_state)
    
    return final_state

if __name__ == "__main__":
    import asyncio
    final_state = asyncio.run(run_dj_agent())
    print("\nFinal state:")
    print(json.dumps(final_state, indent=2))