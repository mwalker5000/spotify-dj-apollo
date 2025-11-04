import mcpClient from '../mcp_client.js';
let detectedTools = null;
async function ensureTools() {
    if (detectedTools)
        return detectedTools;
    const tools = await mcpClient.listTools();
    // tools might be array of strings or objects
    const names = tools.map((t) => (typeof t === 'string' ? t : t.name || t.id || ''));
    const find = (pred) => names.find((n) => pred(n.toLowerCase()));
    detectedTools = {
        analyze: find((n) => n.includes('analyze') || n.includes('taste') || n.includes('user_taste')),
        discover: find((n) => n.includes('discover') || (n.includes('genre') && n.includes('track'))),
        playlists: find((n) => n.includes('playlist') && n.includes('get')) || find((n) => n.includes('playlists')),
        create_playlist: find((n) => n.includes('create') && n.includes('playlist')) || find((n) => n.includes('add') && n.includes('playlist')),
    };
    return detectedTools;
}
export async function analyzeUserMusicTaste(accessToken, limit = 20, time_range = 'MEDIUM_TERM') {
    const tools = await ensureTools();
    const name = tools.analyze || tools.playlists || 'analyze_user_music_taste';
    const input = { spotify_token: accessToken, limit, time_range };
    const res = await mcpClient.callTool(name, input);
    return res;
}
export async function discoverTracksByGenre(accessToken, genre, limit = 50) {
    if (!genre)
        throw new Error('genre is required');
    const tools = await ensureTools();
    const name = tools.discover || 'discover_tracks_by_genre';
    const input = { spotify_token: accessToken, genre, limit };
    const res = await mcpClient.callTool(name, input);
    return res;
}
export async function getUserPlaylistsWithPreview(accessToken, limit = 50) {
    const tools = await ensureTools();
    const name = tools.playlists || 'get_user_playlists_with_preview';
    const input = { spotify_token: accessToken, limit, includePreview: true };
    const res = await mcpClient.callTool(name, input);
    return res;
}
export async function createPlaylistFromTracks(accessToken, playlistId, trackUris) {
    if (!playlistId)
        throw new Error('playlistId required');
    if (!trackUris || trackUris.length === 0)
        throw new Error('trackUris required');
    const tools = await ensureTools();
    const name = tools.create_playlist || 'create_playlist_from_tracks';
    const input = { spotify_token: accessToken, playlist_id: playlistId, track_uris: trackUris };
    const res = await mcpClient.callTool(name, input);
    return res;
}
//# sourceMappingURL=index.js.map