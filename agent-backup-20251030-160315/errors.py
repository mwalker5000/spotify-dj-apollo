"""
Error handling for the Spotify DJ agent
"""
from typing import Optional, Dict, Any

class DJAgentError(Exception):
    """Base exception for DJ agent errors"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.details = details or {}

class MCPToolError(DJAgentError):
    """Raised when an MCP tool call fails"""
    pass

class SpotifyAuthError(DJAgentError):
    """Raised when there are Spotify authentication issues"""
    pass

class LLMError(DJAgentError):
    """Raised when LLM operations fail"""
    pass

class StateError(DJAgentError):
    """Raised when there are issues with state management"""
    pass

def handle_mcp_error(error: Exception, context: str) -> MCPToolError:
    """Convert MCP-related errors to MCPToolError with context"""
    if "unauthorized" in str(error).lower():
        return SpotifyAuthError(
            f"Spotify authentication failed during {context}",
            {"original_error": str(error)}
        )
    return MCPToolError(
        f"MCP tool error during {context}: {str(error)}",
        {"original_error": str(error)}
    )

def handle_llm_error(error: Exception, context: str) -> LLMError:
    """Convert LLM-related errors to LLMError with context"""
    return LLMError(
        f"LLM error during {context}: {str(error)}",
        {"original_error": str(error)}
    )

def validate_state(state: Dict[str, Any], required_keys: list[str], context: str) -> None:
    """Validate that required keys exist in state"""
    missing = [key for key in required_keys if key not in state or state[key] is None]
    if missing:
        raise StateError(
            f"Missing required state during {context}: {', '.join(missing)}",
            {"missing_keys": missing}
        )