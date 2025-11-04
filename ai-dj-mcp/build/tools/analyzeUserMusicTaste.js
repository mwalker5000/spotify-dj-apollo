import { ANALYZE_USER_TASTE } from '../graphql/queries.js';
export async function analyzeUserMusicTaste(client, limit = 20, timeRange = 'MEDIUM_TERM') {
    const { data } = await client.query({
        query: ANALYZE_USER_TASTE,
        variables: { limit, timeRange },
    });
    const topTracks = data.me.topTracks.edges.map((edge) => ({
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
        } : undefined,
    }));
    const topArtists = data.me.topArtists.edges.map((edge) => ({
        id: edge.node.id,
        name: edge.node.name,
        genres: edge.node.genres || [],
        popularity: edge.node.popularity,
    }));
    // Aggregate genres from all artists
    const genreMap = new Map();
    [...topTracks, ...topArtists].forEach((item) => {
        const genres = 'artists' in item
            ? item.artists.flatMap((a) => a.genres || [])
            : item.genres || [];
        genres.forEach((genre) => {
            genreMap.set(genre, (genreMap.get(genre) || 0) + 1);
        });
    });
    // Get top genres sorted by frequency
    const topGenres = Array.from(genreMap.entries())
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5)
        .map(([genre]) => genre);
    // Generate genre recommendation (top 1-2 genres combined)
    const recommendation = topGenres.length >= 2
        ? `${topGenres[0]} ${topGenres[1]}`
        : topGenres[0] || 'pop';
    return {
        topGenres,
        topTracks,
        topArtists,
        recommendation,
    };
}
//# sourceMappingURL=analyzeUserMusicTaste.js.map