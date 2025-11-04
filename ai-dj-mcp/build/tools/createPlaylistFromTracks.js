import { ADD_TRACKS_TO_PLAYLIST } from '../graphql/mutations.js';
export async function createPlaylistFromTracks(client, playlistId, trackUris) {
    const { data } = await client.mutate({
        mutation: ADD_TRACKS_TO_PLAYLIST,
        variables: {
            playlistId,
            uris: trackUris,
        },
    });
    const playlist = data.addItemsToPlaylist.playlist;
    const totalTracks = playlist.tracks.pageInfo.total;
    return {
        success: true,
        playlist: {
            id: playlist.id,
            name: playlist.name,
            totalTracks,
        },
        tracksAdded: trackUris.length,
    };
}
//# sourceMappingURL=createPlaylistFromTracks.js.map