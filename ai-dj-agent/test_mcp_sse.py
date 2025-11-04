"""
Test MCP client with SSE/HTTP transport
"""
import asyncio
import os
from dotenv import load_dotenv
from mcp_client_sse import get_mcp_client_sse

# Load environment variables
load_dotenv()


async def test_mcp_sse():
    print("Testing MCP client with SSE transport...")
    print(f"SPOTIFY_ACCESS_TOKEN set: {bool(os.getenv('SPOTIFY_ACCESS_TOKEN'))}")
    print(f"MCP_SERVER_URL: {os.getenv('MCP_SERVER_URL', 'http://localhost:8000/sse')}")
    print()

    client = get_mcp_client_sse()

    print("Connecting to MCP server via SSE...")
    await client.connect()
    print("✓ Connected successfully!")

    print("\nCalling analyze_user_music_taste...")
    result = await client.analyze_user_music_taste(limit=5)

    print(f"✓ Result received!")
    print(f"Result preview: {str(result)[:200]}...")

    await client.disconnect()
    print("\n✓ Test complete!")


if __name__ == "__main__":
    asyncio.run(test_mcp_sse())
