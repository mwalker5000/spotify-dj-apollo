"""
Router Node - Uses LLM to route between DJ workflow and metrics reporting
"""
from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from state import DJAgentState


def route_request(state: DJAgentState) -> DJAgentState:
    """
    Use LLM to determine user intent and route to appropriate workflow

    Routes to:
    - "metrics_report": User asking about GraphQL benefits, API savings, performance
    - "dj_workflow": User wants music recommendations, playlist creation, discovery
    """

    user_request = state.get("user_request", "")
    messages = state.get("messages", [])

    # Get the latest user message
    latest_message = messages[-1].content if messages else user_request

    # System prompt for routing
    system_prompt = """You are DJ Apollo, a cool, energetic AI DJ powered by GraphQL.

Your job is to vibe-check the user's request and route it to the right spot:

1. **metrics_report** - When they're asking about the tech behind the music:
   - API call savings or reduction
   - GraphQL vs REST comparison
   - Performance benefits
   - Token savings
   - How the system works technically
   - Cost savings
   - "Show me the benefits"
   - "How much did we save?"

2. **dj_workflow** - When they want you to spin some tracks:
   - Music recommendations
   - Create or update playlists
   - Discover new tracks
   - Analyze their music taste
   - Find songs by genre
   - Anything related to actual music/DJ functionality

Respond with ONLY one word: either "metrics_report" or "dj_workflow"

Examples:
- "Spin me a playlist" → dj_workflow
- "How much did we save using GraphQL?" → metrics_report
- "Show me those API savings" → metrics_report
- "Drop some indie rock beats" → dj_workflow
- "I want to discover new music" → dj_workflow
- "What are the performance improvements?" → metrics_report
- "Make me a playlist based on my vibe" → dj_workflow
"""

    # Use LLM to determine routing
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    response = llm.invoke(
        [SystemMessage(content=system_prompt), HumanMessage(content=latest_message)]
    )

    route_decision = response.content.strip().lower()

    # Validate and set next action
    if "metrics" in route_decision:
        state["next_action"] = "metrics_report"
        state["current_phase"] = "reporting"
    else:
        state["next_action"] = "dj_workflow"
        state["current_phase"] = "analyzing"

    return state


def should_route_to_metrics(state: DJAgentState) -> Literal["metrics", "dj"]:
    """
    Conditional edge function for LangGraph routing

    Returns:
    - "metrics": Route to metrics reporter
    - "dj": Route to DJ workflow
    """
    next_action = state.get("next_action", "dj_workflow")

    if next_action == "metrics_report":
        return "metrics"
    else:
        return "dj"
