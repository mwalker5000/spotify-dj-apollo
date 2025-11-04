# AI DJ Agent (LangGraph)

LangGraph-based AI agent that creates personalized Spotify playlists and demonstrates GraphQL API efficiency benefits.

## 🎯 Features

**Two Workflows**:
1. **DJ Workflow**: Creates personalized playlists with human-in-the-loop approval
2. **Metrics Reporter**: Calculates and explains GraphQL vs REST API savings

**Smart Routing**: LLM-powered router automatically detects user intent and routes to the appropriate workflow.

## 🏗️ Architecture

```
                    ┌─────────────┐
                    │   ROUTER    │ ← LLM decides intent
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │                         │
     ┌────────▼────────┐       ┌───────▼──────────┐
     │ METRICS_REPORT  │       │   DJ_WORKFLOW    │
     │  (Calculator)   │       │  (Multi-step)    │
     └─────────────────┘       └──────────────────┘
```

### DJ Workflow Steps

1. **Analyze Taste** → Calls `analyze_user_music_taste` MCP tool
2. **Human Approval** → User approves or changes genre
3. **Discover Tracks** → Calls `discover_tracks_by_genre` MCP tool
4. **Curate Playlist** → Balances 30% familiar + 70% new tracks
5. **Human Approval** → User reviews tracklist
6. **Select Playlist** → Calls `get_user_playlists_with_preview` MCP tool
7. **Human Selection** → User chooses playlist
8. **Add Tracks** → Calls `create_playlist_from_tracks` MCP tool

### Metrics Reporter

Analyzes all MCP tool calls made during the workflow and generates a comprehensive report:
- Total GraphQL calls vs REST equivalent
- Reduction factor (e.g., 21x fewer calls)
- Token savings estimate (70-80%)
- Per-tool breakdown

## 📋 Prerequisites

1. **MCP Server Running**
   - AI DJ MCP server built and running
   - Path: `../ai-dj-mcp/build/index.js`

2. **Backend Services**
   - Apollo Router at `http://127.0.0.1:4000`
   - Spotify and Playback subgraphs

3. **API Keys**
   - OpenAI API key (for LLM routing)
   - Spotify access token

## 🚀 Setup

```bash
cd ai-dj-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

## ⚙️ Configuration

Edit `.env`:

```bash
# Required
OPENAI_API_KEY=your-openai-key
SPOTIFY_ACCESS_TOKEN=your-spotify-token

# Optional (defaults shown)
MCP_SERVER_PATH=../ai-dj-mcp/build/index.js
GRAPHQL_ENDPOINT=http://127.0.0.1:4000
```

## 🎮 Running in LangGraph Studio

LangGraph Studio provides a visual interface for running and debugging the agent.

### Install LangGraph CLI

```bash
pip install langgraph-cli
```

### Start LangGraph Studio

```bash
# From the ai-dj-agent directory
langgraph dev
```

This will:
1. Start LangGraph Studio server
2. Open web UI at `http://localhost:8123`
3. Load the `ai_dj_agent` graph

### Using the UI

**Create Playlist**:
```
User: "Create a playlist based on my music taste"
Agent: Analyzes taste → Proposes genre → Discovers tracks → Curates → Adds to playlist
```

**View Metrics** (The Demo Surprise! 🎉):
```
User: "How much did we save using GraphQL?"
Agent: Generates comprehensive savings report
```

The metrics report shows:
- 21x reduction in API calls
- 70-80% token savings
- Detailed per-tool breakdown

## 📊 Example Usage

### DJ Workflow

```python
from ai_dj_agent import dj_agent_graph
from langchain_core.messages import HumanMessage

# Initialize state
initial_state = {
    "messages": [HumanMessage(content="Create me a playlist")],
    "user_request": "Create me a playlist",
    "api_calls_made": [],
    "current_phase": "routing",
    "next_action": "",
    "needs_approval": False,
}

# Run graph
config = {"configurable": {"thread_id": "1"}}
result = dj_agent_graph.invoke(initial_state, config)
```

### Metrics Report

```python
# After DJ workflow completes, ask for metrics
metrics_state = {
    "messages": [HumanMessage(content="Show me the GraphQL savings")],
    "user_request": "Show me the GraphQL savings",
    "api_calls_made": result["api_calls_made"],  # From previous run
    "current_phase": "routing",
    "next_action": "",
    "needs_approval": False,
}

metrics_result = dj_agent_graph.invoke(metrics_state, config)
print(metrics_result["metrics_report"])
```

## 🎯 Hackathon Demo Script

1. **Start the agent** in LangGraph Studio
2. **Create playlist**: "Create a playlist based on my taste"
3. **Go through workflow**: Approve genre, review tracks, select playlist
4. **The surprise**: "How much did we save using GraphQL?"
5. **Show metrics**: Agent displays comprehensive savings report

The metrics report is the **"aha moment"** that demonstrates GraphQL's power!

## 📁 Project Structure

```
ai-dj-agent/
├── graph.py              # LangGraph definition
├── state.py              # State schema
├── mcp_client.py         # MCP server client
├── nodes/
│   ├── router.py         # LLM-based routing
│   ├── metrics_reporter.py  # GraphQL savings calculator
│   └── dj_workflow.py    # DJ workflow nodes
├── langgraph.json        # LangGraph Studio config
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md            # This file
```

## 🔧 Development

### Adding New Nodes

1. Create node function in `nodes/`
2. Add to `graph.py`
3. Update edges and routing logic

### Testing Individual Nodes

```python
from ai_dj_agent.nodes import generate_metrics_report

test_state = {
    "api_calls_made": [
        {"tool": "analyze_user_music_taste", "timestamp": "..."},
        {"tool": "discover_tracks_by_genre", "timestamp": "..."},
    ]
}

result = generate_metrics_report(test_state)
print(result["metrics_report"])
```

## 🐛 Troubleshooting

**MCP Server Connection Issues**:
- Ensure MCP server is built: `cd ../ai-dj-mcp && npm run build`
- Check `MCP_SERVER_PATH` in `.env`

**Import Errors**:
- Make sure you're in the virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

**LangGraph Studio Not Loading**:
- Ensure `langgraph.json` is present
- Check that graph exports correctly: `python -c "from graph import dj_agent_graph; print(dj_agent_graph)"`

## 📝 License

MIT
