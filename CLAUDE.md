# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A React + Apollo Client showcase application that demonstrates Apollo GraphQL features (React Suspense, `@defer` directive, persisted queries) using a Spotify clone built on the Spotify REST API. The architecture uses Apollo Federation with two subgraphs:

- **spotify-subgraph**: Handles all Query operations
- **playback-subgraph**: Handles Subscription/Mutation operations (playback state, device control)

Both subgraphs wrap the Spotify REST API but are designed to run on different infrastructure (serverless vs. dedicated).

## Architecture

This is a **monorepo using npm workspaces**:
- `client/` - React 18 + Vite + Apollo Client app
- `subgraphs/spotify/` - Query-focused subgraph
- `subgraphs/playback/` - Subscription/Mutation-focused subgraph
- `shared/spotify-api/` - Shared Spotify REST API client with mock support
- `shared/field-synthetics/` - Custom field configuration system for dynamic schema behavior
- `router/` - Apollo Router configuration

The client uses Apollo Client 3.7+ features including `useSuspenseQuery`, `useBackgroundQuery`, `useFragment`, and GraphQL `@defer` directive for render-as-you-fetch patterns.

## Common Commands

### Development

```bash
# Install dependencies (run from root)
npm install

# Start client (points to local backend by default)
npm start
# OR
npm run start:client

# Start all backend services locally (requires router binary)
npm run start:all
# This runs: playback subgraph (dev mode) + spotify subgraph (dev mode) + router

# Start individual subgraphs in dev mode (watches for changes)
npm run start:spotify   # Port 4001
npm run start:playback  # Port 4002

# Start router (requires APOLLO_KEY and APOLLO_GRAPH_REF env vars)
npm run start:router    # Port 4000
```

### Docker

```bash
# Start everything with Docker Compose (requires .env file)
npm run docker:run

# Build individual Docker images
npm run docker:build:spotify
npm run docker:build:playback
npm run docker:build:router
```

### Testing and Linting

```bash
# Run all lint checks (format + eslint + type checks for all workspaces)
npm run lint

# Format code
npm run format

# Type check specific workspace
npm run lint:types:client
npm run lint:types:spotify
npm run lint:types:playback
npm run lint:types:spotify-api

# Run tests in a specific subgraph
cd subgraphs/spotify && npm test
cd subgraphs/playback && npm test
```

### Build

```bash
# Build all workspaces
npm run build

# Build specific workspace
npm run build -w client
npm run build -w spotify-subgraph
npm run build -w playback-subgraph
```

### Code Generation

```bash
# Generate TypeScript types from GraphQL schemas
# Uses graphql-codegen to generate:
#   - Resolver types for both subgraphs
#   - Client types and operations
#   - Fragment matcher introspection data
graphql-codegen

# Fetch latest schema from GraphOS and run codegen
npm run codegen

# Generate persisted query manifest
npm run generate:pq

# Generate mock data for spotify-api
npm run generate:mocks
```

## Working with Subgraphs

### Spotify Subgraph (Queries)

- Entry: `subgraphs/spotify/src/index.ts`
- Schema: `subgraphs/spotify/schema.graphql`
- Resolvers: `subgraphs/spotify/src/resolvers/` (organized by type name)
- Data source: Uses `SpotifyClient` or `MockSpotifyClient` from `spotify-api` package
- Context: Includes `defaultCountryCode` and `dataSources.spotify`

The subgraph uses router secret authentication (`ROUTER_SECRET` env var) and supports both real Spotify tokens and mock mode (when no token provided, uses `x-graphos-id` header for user-specific mocks).

### Playback Subgraph (Subscriptions/Mutations)

- Entry: `subgraphs/playback/src/index.ts`
- Schema: `subgraphs/playback/schema.graphql`
- Resolvers: `subgraphs/playback/src/resolvers/`
- Subscriptions: Uses polling via RxJS observables (`subgraphs/playback/src/observables.ts`)
- WebSocket support: Configured with `graphql-ws` protocol

The playback subscription polls Spotify's REST API to provide real-time playback state updates.

### Shared Packages

**spotify-api**: REST API client abstraction
- `SpotifyClient`: Real Spotify API client with caching
- `MockSpotifyClient`: Mock implementation with user-specific data

**field-synthetics**: Dynamic field configuration system
- Allows runtime control of field behavior (delays, errors)
- Used in Developer settings UI
- Wraps schema with synthetic resolvers

## Client Architecture

- Router: `client/src/router.tsx` defines all routes
- Apollo Client setup: `client/src/apollo/client.ts`
  - Persisted queries with verification link
  - Fragment registry for `useFragment` hook
  - Custom cache policies for pagination (offset and cursor-based)
  - Local state resolvers
- Authentication: `client/src/auth.ts` handles OAuth flow
- Routes: `client/src/routes/` (organized by feature)
- Components: `client/src/components/` (many use Suspense)

The client uses Relay-style cursor pagination and offset pagination depending on the Spotify API endpoint.

## Environment Setup

The repository requires a `.env` file for backend development. Key variables:

```
APOLLO_GRAPH_REF=your-graph-id@main
APOLLO_KEY=your-graph-api-key
CALLBACK_URL=http://router:4000 # or http://127.0.0.1:4000 for local
ROUTER_SECRET=optional-secret-for-subgraph-auth
SENTRY_URL=optional-sentry-dsn
DEFAULT_COUNTRY_CODE=US
```

For the client, environment variables are in `client/.env.development` (uses `VITE_` prefix).

## GraphQL Code Generation

The `codegen.ts` file configures `@graphql-codegen/cli`:
- Generates TypeScript resolvers for both subgraphs with mappers to `spotify-api` types
- Generates client types from GraphQL documents in `client/src/**/*.{ts,tsx}`
- Creates fragment matcher introspection data
- Generates local state resolver types

After modifying schemas or adding queries/mutations, run `graphql-codegen` to regenerate types.

## Key Technologies

- **Apollo Client 4.x** with React 18 Suspense support
- **Apollo Server 4.x** with Federation (`@apollo/subgraph`)
- **GraphQL Codegen** for type safety
- **Vite** for client bundling
- **TypeScript 5.x** throughout
- **React Router 6.x** for routing
- **Radix UI** for accessible components
- **Tailwind CSS** for styling
- **RxJS** for subscriptions/observables

## Running Single Tests

```bash
# In a subgraph directory
cd subgraphs/spotify
npm test -- --testNamePattern="your test name"

# Or run specific file
npm test -- src/__tests__/repo.test.ts
```

## Notes

- The GraphQL API uses camelCase (unlike Spotify's snake_case REST API)
- Simplified types from Spotify are consolidated into full types in GraphQL schema
- Pagination fields use Relay-style connection types
- The router requires persisted queries to be disabled for Apollo Explorer (`router/router.yaml`)
- Mock mode is available when no authorization token is provided (useful for development)
