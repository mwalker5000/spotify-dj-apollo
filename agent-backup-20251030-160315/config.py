from dotenv import load_dotenv
import os
import sys

# Load environment variables
load_dotenv()

# Check for required environment variables
required_vars = ["OPENAI_API_KEY", "LANGCHAIN_API_KEY", "SPOTIFY_ACCESS_TOKEN"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    print("Error: Missing required environment variables:")
    for var in missing_vars:
        print(f"- {var}")
    print("\nPlease add them to your .env file")
    sys.exit(1)

# LangSmith configuration
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "spotify-dj"
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"

# OpenAI configuration
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# Initialize tools with configuration
config = {
    "spotify_access_token": os.getenv("SPOTIFY_ACCESS_TOKEN"),
    "graphql_endpoint": os.getenv("GRAPHQL_ENDPOINT", "http://127.0.0.1:4000")
}