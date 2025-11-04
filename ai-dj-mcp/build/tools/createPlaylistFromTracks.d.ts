import { ApolloClient, NormalizedCacheObject } from '@apollo/client/core/index.js';
import { CreatePlaylistResult } from '../types.js';
export declare function createPlaylistFromTracks(client: ApolloClient<NormalizedCacheObject>, playlistId: string, trackUris: string[]): Promise<CreatePlaylistResult>;
//# sourceMappingURL=createPlaylistFromTracks.d.ts.map