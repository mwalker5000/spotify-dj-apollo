#!/usr/bin/env python3
import requests
import json
import sys
import time

def test_graphql_connection():
    token = "BQAJsGB_AXuB2LHoVxHDJ2QAtScntvkistDRSS_N39WEWkJmIGAE6Z19rc92ru-VBGpMrRYIPEpwn2qIlJK2HLDNPUh-ufS06c57R-S7V9F9V5JXIdAjtqoU5nHv3mwEaI97IM0C1t_d-DRGUpbVSF_HdU17_BnBb8kZzt0W4ApcQlaiY3IUBAUfaXjYPEtpWFu0DZ6GArR_W6hWSs3VGEo5CTDxES3EzyFz1bizKd9ufzMuIiTqeIg17jmTk1EoY_KtyxGoU7izrAj48lDbEUFGk8zlkIqPMyqXu-wq4zne9Dy7JgUbJBVq3VfwQaoTJm0_-ZN-YjvwfgOnjghNwBV6oZSmoKd1xvDHnQ"
    
    print("\n1. Testing direct Spotify API connection...")
    try:
        spotify_response = requests.get(
            "https://api.spotify.com/v1/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        print(f"Spotify API Status: {spotify_response.status_code}")
        if spotify_response.status_code == 200:
            print("Spotify API Response:", json.dumps(spotify_response.json(), indent=2))
        else:
            print("Error Response:", spotify_response.text)
    except Exception as e:
        print("Error connecting to Spotify API:", str(e))
    
    print("\n2. Testing GraphQL endpoint...")
    graphql_query = """
    query {
        me {
            profile {
                id
                displayName
            }
        }
    }
    """
    
    try:
        graphql_response = requests.post(
            "http://localhost:4000",
            json={"query": graphql_query},
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )
        print(f"GraphQL Status: {graphql_response.status_code}")
        print("GraphQL Response:", json.dumps(graphql_response.json(), indent=2))
    except Exception as e:
        print("Error connecting to GraphQL endpoint:", str(e))

if __name__ == "__main__":
    # Give services a moment to start up
    print("Waiting for services to be ready...")
    time.sleep(5)
    test_graphql_connection()