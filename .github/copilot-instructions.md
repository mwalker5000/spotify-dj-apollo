# AI Assistant Instructions for spotify-showcase

## Project Overview
This is a React + Apollo Client showcase application demonstrating modern GraphQL features through a Spotify clone. The architecture uses Apollo Federation with two specialized subgraphs:

- `spotify-subgraph` (queries only) - Designed for serverless deployment
- `playback-subgraph` (subscriptions/mutations) - Designed for dedicated hosting with WebSocket support

## Key Architecture Patterns

### Monorepo Structure
```
client/           # React + Vite frontend
subgraphs/
  spotify/        # Query-focused subgraph
  playback/       # Subscription/mutation subgraph  
shared/
  spotify-api/    # Shared Spotify REST client
  field-synthetics/# Dynamic field config system
router/           # Apollo Router config
```

### Important Patterns

1. **GraphQL Schema Conventions**
   - Use camelCase for fields (unlike Spotify's snake_case REST API)
   - Relay-style cursor pagination
   - Consolidated types (no "simplified" versions like Spotify's REST API)
   - See: `subgraphs/spotify/schema.graphql` and `subgraphs/playback/schema.graphql`

2. **Client Architecture** (`client/src/`)
   - Apollo Client setup in `apollo/client.ts` with persisted queries
   - Route-based code organization in `routes/`
   - Heavy use of React Suspense and `@defer`
   - Local state management through Apollo cache

3. **Development Workflow**
   ```bash
   npm install           # Install all workspace deps
   npm run start:all    # Starts all backend services
   npm run start:client # Starts frontend only
   ```

4. **Common File Locations**
   - GraphQL operations: `client/src/operations/`
   - React components: `client/src/components/`
   - Subgraph resolvers: `subgraphs/*/src/resolvers/`
   - Router config: `router/router.yaml`

5. **Testing Approach**
   - Tests located in `__tests__` directories
   - Run subgraph tests: `cd subgraphs/<name> && npm test`
   - Run client tests: `cd client && npm test`

## Environment Setup
Required `.env` variables:
```
APOLLO_GRAPH_REF=your-graph-id@main
APOLLO_KEY=your-graph-api-key
CALLBACK_URL=http://router:4000
ROUTER_SECRET=optional-secret-for-subgraph-auth
```

## Key Integration Points
1. **Spotify REST API**
   - Accessed through `shared/spotify-api` package
   - Mock mode available when no auth token provided
   - Uses `SpotifyClient` or `MockSpotifyClient`

2. **Authentication Flow**
   - OAuth implementation in `client/src/auth.ts`
   - Tokens passed through Apollo Client context

3. **Subscriptions**
   - WebSocket setup in `playback-subgraph`
   - Uses polling with RxJS observables

## Code Generation
After schema/operation changes:
```bash
npm run codegen   # Updates all TypeScript types
npm run generate:pq # Updates persisted queries
```

## Common Issues & Solutions
1. Apollo Explorer errors? Disable persisted queries in `router/router.yaml`
2. Subscription issues locally? Use `VITE_SERVER_HOST` production URL
3. Missing types? Run `npm run codegen`