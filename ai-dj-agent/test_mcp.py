"""
Quick test to verify MCP client works
"""
import asyncio
import os
from dotenv import load_dotenv
from mcp_client import get_mcp_client

# Load environment variables from .env file
load_dotenv()


async def test_mcp():
    print("Testing MCP client...")
    print(f"SPOTIFY_ACCESS_TOKEN set: {bool(os.getenv('SPOTIFY_ACCESS_TOKEN'))}")
    print(f"MCP_SERVER_PATH: {os.getenv('MCP_SERVER_PATH')}")

    mcp_server_path = os.getenv(
        "MCP_SERVER_PATH",
        "/Users/mwalker/git/spotify-dj/spotify-showcase/ai-dj-mcp/build/index.js",
    )

    client = get_mcp_client(mcp_server_path)

    print("Connecting to MCP server...")
    await client.connect()

    print("Connected! Calling analyze_user_music_taste...")
    result = await client.analyze_user_music_taste(limit=5)

    print(f"Result: {result}")

    await client.disconnect()
    print("Test complete!")


if __name__ == "__main__":
    asyncio.run(test_mcp())
