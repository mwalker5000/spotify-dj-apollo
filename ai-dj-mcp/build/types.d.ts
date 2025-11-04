export interface Track {
    id: string;
    name: string;
    uri: string;
    artists: Artist[];
    album?: {
        name: string;
        releaseDate?: {
            date: string;
        };
        images?: {
            url: string;
        }[];
    };
    popularity?: number;
}
export interface Artist {
    id: string;
    name: string;
    genres?: string[];
    popularity?: number;
}
export interface Playlist {
    id: string;
    name: string;
    description?: string;
    totalTracks?: number;
    preview?: PlaylistTrack[];
}
export interface PlaylistTrack {
    name: string;
    artists: string;
}
export interface AnalyzeUserMusicTasteResult {
    topGenres: string[];
    topTracks: Track[];
    topArtists: Artist[];
    recommendation: string;
}
export interface DiscoverTracksByGenreResult {
    genre: string;
    tracks: Track[];
    totalFound: number;
}
export interface GetUserPlaylistsResult {
    playlists: Playlist[];
}
export interface CreatePlaylistResult {
    success: boolean;
    playlist: {
        id: string;
        name: string;
        totalTracks: number;
    };
    tracksAdded: number;
}
export type TimeRange = 'SHORT_TERM' | 'MEDIUM_TERM' | 'LONG_TERM';
//# sourceMappingURL=types.d.ts.map