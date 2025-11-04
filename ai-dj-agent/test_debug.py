"""
Debug test to isolate the MCP connection issue
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("Environment check:")
print(f"  SPOTIFY_ACCESS_TOKEN: {os.getenv('SPOTIFY_ACCESS_TOKEN')[:20]}..." if os.getenv('SPOTIFY_ACCESS_TOKEN') else "  SPOTIFY_ACCESS_TOKEN: NOT SET")
print(f"  MCP_SERVER_PATH: {os.getenv('MCP_SERVER_PATH')}")
print(f"  GRAPHQL_ENDPOINT: {os.getenv('GRAPHQL_ENDPOINT')}")
print()


async def test_mcp_connection():
    """Test MCP client connection with timeout"""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    print("Creating server parameters...")
    env = dict(os.environ)
    server_params = StdioServerParameters(
        command="node",
        args=[os.getenv('MCP_SERVER_PATH')],
        env=env,
    )

    print("Starting stdio client...")
    stdio_context = stdio_client(server_params)
    read, write = await stdio_context.__aenter__()

    print("Creating session...")
    session = ClientSession(read, write)

    print("Initializing session (this is where it might hang)...")
    try:
        # Add a timeout to see if it hangs
        await asyncio.wait_for(session.initialize(), timeout=5.0)
        print("✓ Session initialized successfully!")

        # Try listing tools
        print("\nListing tools...")
        tools_result = await session.list_tools()
        print(f"✓ Found {len(tools_result.tools)} tools:")
        for tool in tools_result.tools:
            print(f"  - {tool.name}")

    except asyncio.TimeoutError:
        print("✗ Session initialization timed out after 5 seconds")
        print("This suggests the MCP server is not responding to the initialize request")
    except Exception as e:
        print(f"✗ Error: {e}")
    finally:
        await stdio_context.__aexit__(None, None, None)


if __name__ == "__main__":
    asyncio.run(test_mcp_connection())
