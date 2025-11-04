"""Test script to verify Spotify token works with GraphQL endpoint"""
import asyncio
import os
from graphql_client import SpotifyGraphQLClient
import httpx

async def test_token():
    # Initialize client with token
    token = "BQAJsGB_AXuB2LHoVxHDJ2QAtScntvkistDRSS_N39WEWkJmIGAE6Z19rc92ru-VBGpMrRYIPEpwn2qIlJK2HLDNPUh-ufS06c57R-S7V9F9V5JXIdAjtqoU5nHv3mwEaI97IM0C1t_d-DRGUpbVSF_HdU17_BnBb8kZzt0W4ApcQlaiY3IUBAUfaXjYPEtpWFu0DZ6GArR_W6hWSs3VGEo5CTDxES3EzyFz1bizKd9ufzMuIiTqeIg17jmTk1EoY_KtyxGoU7izrAj48lDbEUFGk8zlkIqPMyqXu-wq4zne9Dy7JgUbJBVq3VfwQaoTJm0_-ZN-YjvwfgOnjghNwBV6oZSmoKd1xvDHnQ"
    endpoint = "http://127.0.0.1:4000"
    
    # First test the token directly with Spotify API
    async with httpx.AsyncClient() as http_client:
        print("\nTesting token directly with Spotify API...")
        try:
            spotify_response = await http_client.get(
                "https://api.spotify.com/v1/me",
                headers={"Authorization": f"Bearer {token}"}
            )
            print(f"Spotify API response status: {spotify_response.status_code}")
            if spotify_response.status_code != 200:
                print("Spotify API response:", spotify_response.json())
        except Exception as e:
            print("Error testing with Spotify API:", str(e))

    # Now test with our GraphQL endpoint
    client = SpotifyGraphQLClient(endpoint, token)
    try:
        query = """
        query TestQuery {
          me {
            profile {
              id
              displayName
            }
          }
        }
        """
        
        print("\nTesting token with GraphQL query...")
        print("Headers being sent:", {
            "Content-Type": "application/json",
            "authorization": f"Bearer {token[:20]}..." # Only show start of token
        })
        
        result = await client._execute_query(query)
        print("Success! User data:", result)
        
    except httpx.HTTPStatusError as e:
        print(f"\nHTTP Error {e.response.status_code}:")
        print("Response headers:", dict(e.response.headers))
        try:
            print("Response body:", e.response.json())
        except:
            print("Response body:", e.response.text)
    except Exception as e:
        print("\nError testing token:", str(e))
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(test_token())

if __name__ == "__main__":
    asyncio.run(test_token())