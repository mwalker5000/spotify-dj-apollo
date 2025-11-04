import { ApolloClient, NormalizedCacheObject } from '@apollo/client/core/index.js';
import { DiscoverTracksByGenreResult } from '../types.js';
export declare function discoverTracksByGenre(client: ApolloClient<NormalizedCacheObject>, genre: string, limit?: number): Promise<DiscoverTracksByGenreResult>;
//# sourceMappingURL=discoverTracksByGenre.d.ts.map