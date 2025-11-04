import { ApolloClient, InMemoryCache, HttpLink } from '@apollo/client/core/index.js';
import fetch from 'cross-fetch';

export function createApolloClient(accessToken: string, endpoint: string = 'http://127.0.0.1:4000') {
  const httpLink = new HttpLink({
    uri: endpoint,
    fetch,
    headers: {
      authorization: accessToken,
    },
  });

  return new ApolloClient({
    link: httpLink,
    cache: new InMemoryCache(),
    defaultOptions: {
      query: {
        fetchPolicy: 'network-only',
      },
    },
  });
}
