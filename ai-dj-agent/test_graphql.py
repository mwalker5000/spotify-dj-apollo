"""
Test GraphQL client connection
"""
import asyncio
import os
from dotenv import load_dotenv
import graphql_client

# Load environment variables
load_dotenv()


async def test_graphql():
    print("Testing GraphQL client...")
    print(f"SPOTIFY_ACCESS_TOKEN set: {bool(os.getenv('SPOTIFY_ACCESS_TOKEN'))}")
    print(f"GRAPHQL_ENDPOINT: {os.getenv('GRAPHQL_ENDPOINT')}")
    print()

    # Force reload of client with new token
    graphql_client._graphql_client = None
    client = graphql_client.get_graphql_client()

    print("Calling analyze_user_music_taste...")
    result = await client.analyze_user_music_taste(limit=5, time_range="MEDIUM_TERM")

    print(f"✓ Result received!")
    print(f"\nTop Genres: {result.get('topGenres', [])}")
    print(f"Recommended Genre: {result.get('recommendation', '')}")
    print(f"Number of top tracks: {len(result.get('topTracks', []))}")
    print(f"Number of top artists: {len(result.get('topArtists', []))}")

    await client.close()
    print("\n✓ Test complete!")


if __name__ == "__main__":
    asyncio.run(test_graphql())
