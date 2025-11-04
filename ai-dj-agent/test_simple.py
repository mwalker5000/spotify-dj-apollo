"""
Simple test without GraphQL dependency
"""
import os
print("Testing environment variables...")
print(f"SPOTIFY_ACCESS_TOKEN set: {bool(os.getenv('SPOTIFY_ACCESS_TOKEN'))}")
print(f"MCP_SERVER_PATH: {os.getenv('MCP_SERVER_PATH')}")
print(f"GRAPHQL_ENDPOINT: {os.getenv('GRAPHQL_ENDPOINT')}")

# Test that we can import asyncio and run basic async code
import asyncio

async def test_async():
    print("Async test passed!")
    return "success"

result = asyncio.run(test_async())
print(f"Result: {result}")
