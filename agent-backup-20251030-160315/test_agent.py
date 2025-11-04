"""
Test script for the Spotify DJ agent
"""
import asyncio
import json
import logging
from agent.main import run_dj_agent
from agent.config import config

async def test_full_workflow():
    """Test the complete DJ agent workflow"""
    logging.info("Starting DJ agent test workflow")
    
    # Use mock Spotify token for testing
    test_config = config.copy()
    test_config["spotify_access_token"] = "test_token"
    
    try:
        # Configure test state
        test_config = {
            "spotify_access_token": config["spotify_access_token"],
            "graphql_endpoint": config["graphql_endpoint"]
        }
        
        logging.info("Running DJ agent with config:", test_config)
        final_state = await run_dj_agent(test_config)
        
        if final_state.get("error"):
            error = final_state["error"]
            if isinstance(error.get("details"), dict):
                original_error = error["details"].get("original_error", "")
                if "access token expired" in str(original_error).lower():
                    logging.error("""
Spotify access token has expired. To fix this:

1. Go to https://developer.spotify.com/dashboard
2. Select your application
3. Click "Settings" -> "User Management"
4. Generate a new access token
5. Update SPOTIFY_ACCESS_TOKEN in your .env file

Note: Spotify access tokens expire after 1 hour.
""")
                    raise RuntimeError("Spotify access token expired")
            raise RuntimeError(f"Agent error: {error['message']}")
        
        # Check if we got user taste analysis
        assert final_state.get("user_taste") is not None, "No user taste analysis in final state"
        logging.info("✓ User taste analysis completed")
        
        # Check if we got genre suggestions
        assert final_state.get("genre_suggestion") is not None, "No genre suggestion in final state"
        logging.info("✓ Genre suggestion completed")
        logging.info(f"Suggested genre: {final_state['genre_suggestion']['primary']}")
        
        # Check if we got track selection
        assert final_state.get("track_selection") is not None, "No track selection in final state"
        assert len(final_state["track_selection"]["familiar"]) > 0, "No familiar tracks selected"
        assert len(final_state["track_selection"]["discovery"]) > 0, "No discovery tracks selected"
        logging.info("✓ Track selection completed")
        logging.info(f"Selected {len(final_state['track_selection']['familiar'])} familiar tracks")
        logging.info(f"Selected {len(final_state['track_selection']['discovery'])} discovery tracks")
        
        # Check if we created a playlist
        assert final_state.get("created_playlist") is not None, "No playlist created"
        logging.info("✓ Playlist creation completed")
        logging.info(f"Created playlist: {final_state['created_playlist']['name']}")
        
        # Print final state for inspection
        logging.info("\nFinal state:")
        print(json.dumps(final_state, indent=2))
        
        logging.info("All tests passed successfully! ✨")
        
    except AssertionError as e:
        logging.error(f"Test failed: {str(e)}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
        raise

if __name__ == "__main__":
    asyncio.run(test_full_workflow())