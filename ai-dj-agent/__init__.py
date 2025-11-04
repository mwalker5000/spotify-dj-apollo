"""
AI DJ Agent - LangGraph agent for personalized playlist creation
"""
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from .graph import dj_agent_graph

__all__ = ["dj_agent_graph"]
