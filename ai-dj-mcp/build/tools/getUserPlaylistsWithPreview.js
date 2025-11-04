import { GET_USER_PLAYLISTS_WITH_PREVIEW } from '../graphql/queries.js';
export async function getUserPlaylistsWithPreview(client, limit = 50) {
    const { data } = await client.query({
        query: GET_USER_PLAYLISTS_WITH_PREVIEW,
        variables: { limit },
    });
    const playlists = data.me.playlists.edges.map((edge) => {
        const playlistNode = edge.node;
        const totalTracks = playlistNode.tracks.pageInfo.total;
        const preview = playlistNode.tracks.edges.map((trackEdge) => ({
            name: trackEdge.node.name,
            artists: trackEdge.node.artists.map((a) => a.name).join(', '),
        }));
        return {
            id: playlistNode.id,
            name: playlistNode.name,
            description: playlistNode.description || '',
            totalTracks,
            preview,
        };
    });
    return { playlists };
}
//# sourceMappingURL=getUserPlaylistsWithPreview.js.map