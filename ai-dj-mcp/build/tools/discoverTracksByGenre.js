import { DISCOVER_TRACKS_BY_GENRE } from '../graphql/queries.js';
export async function discoverTracksByGenre(client, genre, limit = 50) {
    // Format genre query for Spotify search
    const genreQuery = `genre:"${genre}"`;
    const { data } = await client.query({
        query: DISCOVER_TRACKS_BY_GENRE,
        variables: { genreQuery, limit },
    });
    const tracks = data.search.tracks.edges.map((edge) => ({
        id: edge.node.id,
        name: edge.node.name,
        uri: edge.node.uri,
        popularity: edge.node.popularity,
        artists: edge.node.artists.map((artist) => ({
            id: artist.id,
            name: artist.name,
            genres: artist.genres || [],
        })),
        album: edge.node.album ? {
            name: edge.node.album.name,
            releaseDate: edge.node.album.releaseDate,
            images: edge.node.album.images || [],
        } : undefined,
    }));
    return {
        genre,
        tracks,
        totalFound: tracks.length,
    };
}
//# sourceMappingURL=discoverTracksByGenre.js.map