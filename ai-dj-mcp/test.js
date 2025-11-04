import { createApolloClient } from './build/client.js';
import { analyzeUserMusicTaste } from './build/tools/analyzeUserMusicTaste.js';

const token = process.env.SPOTIFY_ACCESS_TOKEN;
const endpoint = process.env.GRAPHQL_ENDPOINT || 'http://127.0.0.1:4000';

console.log('🎵 Testing AI DJ MCP Server\n');
console.log(`GraphQL Endpoint: ${endpoint}`);
console.log(`Token: ${token.substring(0, 20)}...\n`);

const client = createApolloClient(token, endpoint);

try {
  console.log('📊 Testing: analyze_user_music_taste');
  console.log('This single GraphQL query replaces 22+ REST API calls!\n');

  const result = await analyzeUserMusicTaste(client, 10, 'MEDIUM_TERM');

  console.log('✅ Success! Results:');
  console.log(`\n🎸 Top Genres: ${result.topGenres.join(', ')}`);
  console.log(`💡 Recommendation: "${result.recommendation}"`);
  console.log(`\n🎵 Top ${result.topTracks.length} Tracks:`);
  result.topTracks.slice(0, 5).forEach((track, i) => {
    console.log(`  ${i + 1}. ${track.name} - ${track.artists.map(a => a.name).join(', ')}`);
  });
  console.log(`\n🎤 Top ${result.topArtists.length} Artists:`);
  result.topArtists.slice(0, 5).forEach((artist, i) => {
    console.log(`  ${i + 1}. ${artist.name} (${artist.genres.slice(0, 2).join(', ')})`);
  });

  console.log('\n✨ GraphQL Power Demonstrated:');
  console.log('   • 1 GraphQL query instead of 22+ REST calls');
  console.log('   • All data (tracks, artists, genres) in single response');
  console.log('   • Optimized for AI agents - reduced tokens & latency');

} catch (error) {
  console.error('❌ Error:', error.message);
  if (error.graphQLErrors) {
    error.graphQLErrors.forEach(err => console.error('  GraphQL Error:', err.message));
  }
  process.exit(1);
}
