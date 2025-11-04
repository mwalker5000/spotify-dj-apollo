#!/usr/bin/env node
import express from 'express';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { SSEServerTransport } from '@modelcontextprotocol/sdk/server/sse.js';
import { CallToolRequestSchema, ListToolsRequestSchema, } from '@modelcontextprotocol/sdk/types.js';
import { analyzeUserMusicTaste, discoverTracksByGenre, getUserPlaylistsWithPreview, createPlaylistFromTracks } from './tools/index.js';
// Get Spotify access token from environment
const SPOTIFY_ACCESS_TOKEN = process.env.SPOTIFY_ACCESS_TOKEN;
const GRAPHQL_ENDPOINT = process.env.GRAPHQL_ENDPOINT || 'http://127.0.0.1:4000';
const PORT = parseInt(process.env.MCP_PORT || '8000');
if (!SPOTIFY_ACCESS_TOKEN) {
    console.error('Error: SPOTIFY_ACCESS_TOKEN environment variable is required');
    process.exit(1);
}
const server = new Server({
    name: 'ai-dj-mcp-server',
    version: '1.0.0',
}, {
    capabilities: {
        tools: {},
    },
});
// Register tool handlers
server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
        tools: [
            {
                name: 'analyze_user_music_taste',
                description: 'Analyze user\'s music preferences by fetching top tracks and artists with genres in a SINGLE GraphQL request. This consolidates what would be 20+ REST API calls into one, showcasing GraphQL\'s power to reduce latency and token usage for AI agents.',
                inputSchema: {
                    type: 'object',
                    properties: {
                        limit: {
                            type: 'number',
                            description: 'Number of tracks and artists to fetch (default: 20)',
                            default: 20,
                        },
                        time_range: {
                            type: 'string',
                            enum: ['SHORT_TERM', 'MEDIUM_TERM', 'LONG_TERM'],
                            description: 'Time range for top items (default: MEDIUM_TERM)',
                            default: 'MEDIUM_TERM',
                        },
                    },
                },
            },
            {
                name: 'discover_tracks_by_genre',
                description: 'Search for tracks in a specific genre and get FULL metadata (artists, albums, genres, images) in a SINGLE GraphQL request. This replaces 50+ REST API calls with one optimized query.',
                inputSchema: {
                    type: 'object',
                    properties: {
                        genre: {
                            type: 'string',
                            description: 'Genre to search for (e.g., "indie", "rock", "jazz")',
                        },
                        limit: {
                            type: 'number',
                            description: 'Number of tracks to discover (default: 50)',
                            default: 50,
                        },
                    },
                    required: ['genre'],
                },
            },
            {
                name: 'get_user_playlists_with_preview',
                description: 'Get user\'s playlists with track previews in a SINGLE GraphQL request. Instead of fetching playlists then making separate calls for each playlist\'s tracks, this gets everything at once.',
                inputSchema: {
                    type: 'object',
                    properties: {
                        limit: {
                            type: 'number',
                            description: 'Number of playlists to return (default: 50)',
                            default: 50,
                        },
                    },
                },
            },
            {
                name: 'create_playlist_from_tracks',
                description: 'Add tracks to a playlist and get the updated playlist info back in a SINGLE mutation. Efficient workflow for AI agents.',
                inputSchema: {
                    type: 'object',
                    properties: {
                        playlist_id: {
                            type: 'string',
                            description: 'Spotify playlist ID',
                        },
                        track_uris: {
                            type: 'array',
                            items: { type: 'string' },
                            description: 'Array of Spotify track URIs (format: "spotify:track:ID")',
                        },
                    },
                    required: ['playlist_id', 'track_uris'],
                },
            },
        ],
    };
});
server.setRequestHandler(CallToolRequestSchema, async (request) => {
    try {
        switch (request.params.name) {
            case 'analyze_user_music_taste': {
                const { limit = 20, time_range = 'MEDIUM_TERM' } = request.params.arguments;
                const result = await analyzeUserMusicTaste(SPOTIFY_ACCESS_TOKEN, limit, time_range);
                return {
                    content: [
                        {
                            type: 'text',
                            text: JSON.stringify(result, null, 2),
                        },
                    ],
                };
            }
            case 'discover_tracks_by_genre': {
                const { genre, limit = 50 } = request.params.arguments;
                const result = await discoverTracksByGenre(SPOTIFY_ACCESS_TOKEN, genre, limit);
                return {
                    content: [
                        {
                            type: 'text',
                            text: JSON.stringify(result, null, 2),
                        },
                    ],
                };
            }
            case 'get_user_playlists_with_preview': {
                const { limit = 50 } = request.params.arguments;
                const result = await getUserPlaylistsWithPreview(SPOTIFY_ACCESS_TOKEN, limit);
                return {
                    content: [
                        {
                            type: 'text',
                            text: JSON.stringify(result, null, 2),
                        },
                    ],
                };
            }
            case 'create_playlist_from_tracks': {
                const { playlist_id, track_uris } = request.params.arguments;
                const result = await createPlaylistFromTracks(SPOTIFY_ACCESS_TOKEN, playlist_id, track_uris);
                return {
                    content: [
                        {
                            type: 'text',
                            text: JSON.stringify(result, null, 2),
                        },
                    ],
                };
            }
            default:
                throw new Error(`Unknown tool: ${request.params.name}`);
        }
    }
    catch (error) {
        const errorMessage = error instanceof Error ? error.message : String(error);
        return {
            content: [
                {
                    type: 'text',
                    text: JSON.stringify({ error: errorMessage }, null, 2),
                },
            ],
            isError: true,
        };
    }
});
// Express app with SSE transport
const app = express();
app.use(express.json());
// Enable CORS
app.use((req, res, next) => {
    res.header('Access-Control-Allow-Origin', '*');
    res.header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.header('Access-Control-Allow-Headers', 'Content-Type');
    if (req.method === 'OPTIONS') {
        res.sendStatus(200);
    }
    else {
        next();
    }
});
// SSE endpoint for MCP
app.get('/sse', async (req, res) => {
    console.log('Client connected to SSE endpoint');
    const transport = new SSEServerTransport('/message', res);
    await server.connect(transport);
});
// Message endpoint for client requests
app.post('/message', async (req, res) => {
    console.log('Received message:', JSON.stringify(req.body, null, 2));
    // The SSE transport will handle this internally
    res.sendStatus(200);
});
// Health check
app.get('/health', (req, res) => {
    res.json({ status: 'ok', name: 'ai-dj-mcp-server', version: '1.0.0' });
});
app.listen(PORT, () => {
    console.log(`AI DJ MCP Server running on http://localhost:${PORT}`);
    console.log(`SSE endpoint: http://localhost:${PORT}/sse`);
    console.log(`Connected to GraphQL endpoint: ${GRAPHQL_ENDPOINT}`);
});
//# sourceMappingURL=index-http.js.map