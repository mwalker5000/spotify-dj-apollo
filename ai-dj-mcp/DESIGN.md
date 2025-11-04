# AI DJ MCP Server - Design Document

## Overview
MCP (Model Context Protocol) server that exposes Spotify GraphQL API operations as tools for an AI agent. The agent will act as a DJ, creating personalized playlists based on user preferences and discovering new music.

**Key Design Principle**: Showcase GraphQL's ability to consolidate multiple REST API calls into a single request, reducing token count, cost, and latency for AI agents.

## Architecture

```
AI Agent (LangGraph)
    ↓
MCP Client
    ↓
AI DJ MCP Server (this project)
    ↓
Apollo Router (http://127.0.0.1:4000)
    ↓
Spotify Subgraphs
```

## Authentication Flow

The MCP server needs to:
1. Accept a Spotify access token from the user (obtained from the web app OAuth flow)
2. Pass the token in the `Authorization` header to the Apollo Router
3. Router forwards it to subgraphs which use it to call Spotify REST API

## MCP Tools (Optimized Set)

### 1. `analyze_user_music_taste`
**Purpose**: Get comprehensive view of user's music preferences in ONE request
**Why GraphQL Wins**: Instead of 3-4 REST calls (top tracks, top artists, artist details for each), this makes ONE GraphQL query that fetches everything with nested selections.

**GraphQL Query**:
```graphql
query AnalyzeUserTaste($limit: Int!, $timeRange: TimeRange!) {
  me {
    topTracks(limit: $limit, timeRange: $timeRange) {
      edges {
        node {
          id
          name
          uri
          artists {
            id
            name
            genres  # Nested! Would require separate REST call per artist
          }
          album {
            name
            releaseDate { date }
          }
        }
      }
    }
    topArtists(limit: $limit, timeRange: $timeRange) {
      edges {
        node {
          id
          name
          genres
          popularity
        }
      }
    }
  }
}
```

**Parameters**:
- `limit` (number, default: 20): Number of items per category
- `time_range` (enum: SHORT_TERM, MEDIUM_TERM, LONG_TERM, default: MEDIUM_TERM)

**Returns**:
- User's top tracks with artist details and genres (no extra lookups!)
- User's top artists with genres
- Aggregate genre analysis (most common genres)

**GraphQL Advantage**: Single request instead of:
1. GET /me/top/tracks
2. GET /me/top/artists
3. GET /artists/{id} for each artist in tracks (N additional calls!)

---

### 2. `discover_tracks_by_genre`
**Purpose**: Search for tracks in a specific genre AND get rich metadata in one shot
**Why GraphQL Wins**: Fetch search results with deeply nested artist/album info without additional lookups.

**GraphQL Query**:
```graphql
query DiscoverTracks($genreQuery: String!, $limit: Int!) {
  search(q: $genreQuery, type: [TRACK], limit: $limit) {
    tracks {
      edges {
        node {
          id
          name
          uri
          popularity
          artists {
            id
            name
            genres  # Included without extra REST call!
          }
          album {
            name
            releaseDate { date }
            images { url }  # Album art without extra call
          }
        }
      }
    }
  }
}
```

**Parameters**:
- `genre` (string, required): Genre to search (e.g., "rock", "indie", "jazz")
- `limit` (number, default: 50): Number of tracks to discover

**Returns**: List of tracks with full metadata (artists, albums, genres, images)

**GraphQL Advantage**: Single request instead of:
1. GET /search?type=track&q=genre:rock
2. GET /tracks/{id} for each track to get full details
3. GET /artists/{id} for each artist to get genres

---

### 3. `get_user_playlists_with_preview`
**Purpose**: Get user's playlists with track previews for context
**Why GraphQL Wins**: Fetch playlists AND first few tracks of each in one query.

**GraphQL Query**:
```graphql
query GetPlaylistsWithPreview($limit: Int!) {
  me {
    playlists(limit: $limit) {
      edges {
        node {
          id
          name
          description
          tracks(limit: 3) {  # Preview tracks without separate call!
            edges {
              node {
                ... on Track {
                  id
                  name
                  artists { name }
                }
              }
            }
            pageInfo {
              total
            }
          }
        }
      }
    }
  }
}
```

**Parameters**:
- `limit` (number, default: 50): Number of playlists to return

**Returns**:
- List of user's playlists
- For each playlist: name, description, total track count, preview of first 3 tracks

**GraphQL Advantage**: Single request instead of:
1. GET /me/playlists
2. GET /playlists/{id}/tracks for EACH playlist (N additional calls!)

---

### 4. `create_playlist_from_tracks`
**Purpose**: Add tracks to a playlist (create new or use existing)
**Why This Tool**: Simplified workflow for the agent

**GraphQL Mutation**:
```graphql
mutation AddTracksToPlaylist($playlistId: ID!, $uris: [String!]!) {
  addItemsToPlaylist(input: { playlistId: $playlistId, uris: $uris }) {
    playlist {
      id
      name
      tracks(limit: 10) {  # Return updated playlist with tracks
        edges {
          node {
            ... on Track {
              name
              artists { name }
            }
          }
        }
        pageInfo {
          total
        }
      }
    }
  }
}
```

**Parameters**:
- `playlist_id` (string, required): Target playlist ID
- `track_uris` (string[], required): Spotify track URIs (format: "spotify:track:ID")

**Returns**: Updated playlist with new track count and preview

**Note**: Playlist creation would require Spotify REST API (not in current schema), so agent should use existing playlists or ask user to create one via web app.

---

## Agent Use Cases

### Use Case 1: DJ Suggests Genre (HITL) + Balanced Playlist Creation
**Flow**:
1. Agent calls `analyze_user_music_taste`
   - Gets top tracks, top artists, all genres in ONE GraphQL request
   - Analyzes genre distribution (e.g., 40% indie, 30% rock, 20% electronic, 10% jazz)

2. **[Human in the Loop]**: Agent says:
   > "Based on your listening, I'd recommend an **indie rock** playlist. Sound good, or would you prefer a different genre?"

3a. **If user says yes**: Agent proceeds with suggested genre
3b. **If user suggests different genre**: Agent uses that genre instead

4. Agent calls `discover_tracks_by_genre` with chosen genre
   - Gets 50 new tracks with all metadata in ONE GraphQL request
   - Filters out tracks user already knows (by comparing against top tracks)

5. Agent creates balanced playlist:
   - 30% familiar tracks (from user's top tracks)
   - 70% new discoveries (from genre search)
   - Total: ~40-50 tracks

6. **[Human review]**: Agent shows track list preview

7. **[Human approval]**: User confirms

8. Agent calls `create_playlist_from_tracks`
   - User selects existing playlist from `get_user_playlists_with_preview`
   - Agent adds tracks in one request

**GraphQL Win**:
- Traditional REST: ~60-80 API calls (top tracks, top artists, artist details, search, track details, playlist operations)
- With GraphQL: **4 requests total** (analyze, discover, get playlists, add tracks)
- **15-20x reduction in API calls!**

### Use Case 2: Genre-Specific Discovery (for future LangGraph multi-agent demo)
**Flow** (with subagents):
1. **Preference Agent**: Calls `analyze_user_music_taste` → extracts genres
2. **Discovery Agent**: Calls `discover_tracks_by_genre` for each top genre
3. **Curator Agent**: Balances familiar vs. new
4. **Orchestrator**: Calls `create_playlist_from_tracks`

**Cycles**: Discovery agent can loop through multiple genres, curator can iterate on balance ratios

## Technical Implementation

### Package Structure
```
ai-dj-mcp/
├── package.json
├── tsconfig.json
├── src/
│   ├── index.ts                      # MCP server entry point
│   ├── tools/                        # 4 optimized tool implementations
│   │   ├── analyzeUserMusicTaste.ts
│   │   ├── discoverTracksByGenre.ts
│   │   ├── getUserPlaylistsWithPreview.ts
│   │   └── createPlaylistFromTracks.ts
│   ├── graphql/                      # GraphQL queries/mutations
│   │   ├── queries.ts
│   │   └── mutations.ts
│   ├── client.ts                     # Apollo Client setup
│   └── types.ts                      # TypeScript types
└── README.md
```

### Dependencies
- `@modelcontextprotocol/sdk` - MCP SDK
- `@apollo/client` - GraphQL client
- `graphql` - GraphQL query building
- `graphql-tag` - gql template tag
- `cross-fetch` - HTTP client for Node.js

### Configuration
The MCP server will accept configuration via:
- `SPOTIFY_ACCESS_TOKEN`: User's Spotify OAuth token (passed from client)
- `GRAPHQL_ENDPOINT`: Apollo Router URL (default: http://127.0.0.1:4000)

### Tool Response Format
Each tool returns structured JSON optimized for LLM consumption:

```typescript
// analyze_user_music_taste response
{
  topGenres: ["indie", "rock", "electronic"],  // Aggregated from artists
  topTracks: [
    { id, name, uri, artists: [{ name, genres }], album }
  ],
  topArtists: [
    { id, name, genres, popularity }
  ],
  recommendation: "indie rock"  // AI-friendly genre suggestion
}

// discover_tracks_by_genre response
{
  genre: "indie rock",
  tracks: [
    { id, name, uri, artists: [{ name }], album, popularity }
  ],
  totalFound: 50
}

// get_user_playlists_with_preview response
{
  playlists: [
    {
      id,
      name,
      description,
      totalTracks: 42,
      preview: [{ name, artists }]  // First 3 tracks
    }
  ]
}

// create_playlist_from_tracks response
{
  success: true,
  playlist: { id, name, totalTracks },
  tracksAdded: 45
}
```

## GraphQL Performance Metrics

### REST API Baseline (Traditional Approach)
For creating a 50-track playlist based on user taste:

1. Get top tracks: `GET /me/top/tracks` (1 call)
2. Get artist details for each track: `GET /artists/{id}` (20 calls for 20 tracks)
3. Get top artists: `GET /me/top/artists` (1 call)
4. Search for genre tracks: `GET /search?q=genre:indie` (1 call)
5. Get track details for results: `GET /tracks/{id}` (50 calls)
6. Get playlists: `GET /me/playlists` (1 call)
7. Get playlist tracks: `GET /playlists/{id}/tracks` (10 calls for 10 playlists)
8. Add tracks to playlist: `POST /playlists/{id}/tracks` (1 call)

**Total: ~84 REST API calls**

### GraphQL Approach (This Implementation)
1. `analyze_user_music_taste` (1 call - gets tracks, artists, and all nested genres)
2. `discover_tracks_by_genre` (1 call - gets tracks with full metadata)
3. `get_user_playlists_with_preview` (1 call - gets playlists with track previews)
4. `create_playlist_from_tracks` (1 call)

**Total: 4 GraphQL calls**

**Result: 21x reduction in API calls**

### Token Savings for LLM
- REST responses include redundant data across 84 responses
- GraphQL returns exactly what's needed in 4 responses
- Estimated token reduction: **70-80%** for the same information
- Cost savings: Proportional to token reduction

## Next Steps
1. ✅ Design complete
2. Initialize npm project with TypeScript
3. Set up Apollo Client with authentication
4. Implement 4 optimized tools
5. Test each tool against local GraphQL endpoint
6. Create usage examples for LangGraph integration
7. Add performance metrics/logging to demonstrate API call reduction
