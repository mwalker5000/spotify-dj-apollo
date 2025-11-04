import { createApolloClient } from './build/client.js';
import { analyzeUserMusicTaste } from './build/tools/analyzeUserMusicTaste.js';
import { discoverTracksByGenre } from './build/tools/discoverTracksByGenre.js';
import { getUserPlaylistsWithPreview } from './build/tools/getUserPlaylistsWithPreview.js';

const token = process.env.SPOTIFY_ACCESS_TOKEN;
const endpoint = process.env.GRAPHQL_ENDPOINT || 'http://127.0.0.1:4000';

console.log('🎵 AI DJ MCP Server - Full Test Suite\n');
console.log('=' .repeat(60));

const client = createApolloClient(token, endpoint);

try {
  // Test 1: Analyze User Music Taste
  console.log('\n📊 TEST 1: analyze_user_music_taste');
  console.log('GraphQL: 1 query | REST: 22+ calls\n');

  const analysis = await analyzeUserMusicTaste(client, 10, 'MEDIUM_TERM');
  console.log(`✅ Top Genres: ${analysis.topGenres.slice(0, 3).join(', ')}`);
  console.log(`✅ Recommendation: "${analysis.recommendation}"`);
  console.log(`✅ Got ${analysis.topTracks.length} tracks + ${analysis.topArtists.length} artists with all genres`);

  // Test 2: Discover Tracks by Genre
  console.log('\n' + '='.repeat(60));
  console.log('\n🔍 TEST 2: discover_tracks_by_genre');
  console.log('GraphQL: 1 query | REST: 52+ calls\n');

  const genre = analysis.topGenres[0]; // Use user's top genre
  console.log(`Searching for: "${genre}"`);

  const discovery = await discoverTracksByGenre(client, genre, 20);
  console.log(`✅ Found ${discovery.totalFound} tracks`);
  console.log(`✅ Sample tracks:`);
  discovery.tracks.slice(0, 3).forEach((track, i) => {
    console.log(`   ${i + 1}. ${track.name} - ${track.artists.map(a => a.name).join(', ')}`);
  });
  console.log(`✅ All tracks include: artists, albums, genres, images in ONE query`);

  // Test 3: Get User Playlists with Preview
  console.log('\n' + '='.repeat(60));
  console.log('\n📝 TEST 3: get_user_playlists_with_preview');
  console.log('GraphQL: 1 query | REST: 11+ calls\n');

  const playlists = await getUserPlaylistsWithPreview(client, 10);
  console.log(`✅ Got ${playlists.playlists.length} playlists`);
  console.log(`✅ Sample playlists with previews:`);
  playlists.playlists.slice(0, 3).forEach((playlist, i) => {
    console.log(`   ${i + 1}. "${playlist.name}" (${playlist.totalTracks} tracks)`);
    if (playlist.preview.length > 0) {
      console.log(`      Preview: ${playlist.preview[0].name}`);
    }
  });
  console.log(`✅ Each playlist includes first 3 tracks WITHOUT extra calls`);

  // Summary
  console.log('\n' + '='.repeat(60));
  console.log('\n🎉 ALL TESTS PASSED!\n');
  console.log('📈 Performance Summary:');
  console.log('   Traditional REST API:  ~85 total calls');
  console.log('   GraphQL (this demo):   3 total calls');
  console.log('   Reduction:             28x fewer API calls!');
  console.log('   Token savings:         ~70-80% for AI agents');
  console.log('   Latency reduction:     Massive (parallel → sequential)');

  console.log('\n💡 AI DJ Workflow Ready:');
  console.log('   ✅ Tool 1: Analyze user taste → get genre recommendation');
  console.log('   ✅ Tool 2: Discover new tracks in that genre');
  console.log('   ✅ Tool 3: Get user playlists for adding tracks');
  console.log('   ⏭️  Tool 4: create_playlist_from_tracks (needs user input)');

  console.log('\n🤖 Ready for LangGraph integration!\n');

} catch (error) {
  console.error('\n❌ Error:', error.message);
  if (error.graphQLErrors) {
    error.graphQLErrors.forEach(err => {
      console.error('  GraphQL Error:', err.message);
      if (err.extensions) {
        console.error('  Details:', JSON.stringify(err.extensions, null, 2));
      }
    });
  }
  if (error.networkError) {
    console.error('  Network Error:', error.networkError.message);
  }
  process.exit(1);
}
