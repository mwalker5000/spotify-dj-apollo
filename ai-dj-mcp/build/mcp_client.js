import fetch from 'cross-fetch';
const APOLLO_KEY = process.env.APOLLO_KEY || process.env.MCP_KEY || '';
const GRAPHQL_ENDPOINT = process.env.GRAPHQL_ENDPOINT || 'http://127.0.0.1:4000';
const APOLLO_GRAPH_REF = process.env.APOLLO_GRAPH_REF || process.env.GRAPH_REF || '';
function getBase() {
    const base = (process.env.MCP_ENDPOINT || `${GRAPHQL_ENDPOINT}`).replace(/\/$/, '');
    // try to form an MCP base path
    if (!base.includes('/mcp')) {
        return `${base}/mcp`;
    }
    return base;
}
async function tryEndpoints(candidates, opts, predicate) {
    for (const url of candidates) {
        try {
            const res = await fetch(url, opts);
            if (!res.ok)
                continue;
            const json = await res.json();
            if (predicate(json))
                return { url, json };
        }
        catch (e) {
            // ignore and try next
        }
    }
    return null;
}
export async function listTools() {
    const base = getBase();
    const candidates = [
        `${base}/tools`,
        `${base}/list-tools`,
        `${base}/list`,
        `${base}`,
        `${base}/.well-known/mcp`,
        `${base}/.well-known/mcp/list-tools`,
        `${base}/.well-known/mcp`,
        `${base}/v1/list`,
        `${base}/v1/tools`,
    ];
    // Also try GraphOS public MCP endpoint if graph ref is present
    const graphosBase = APOLLO_GRAPH_REF ? `https://api.apollographql.com/mcp/${encodeURIComponent(APOLLO_GRAPH_REF)}` : null;
    if (graphosBase) {
        candidates.unshift(graphosBase);
        candidates.unshift(`${graphosBase}/tools`);
        candidates.unshift(`${graphosBase}/list-tools`);
        candidates.unshift(`${graphosBase}/invoke`);
    }
    const baseHeaders = {
        'content-type': 'application/json',
    };
    const headerVariants = [];
    // prefer x-apollo-key + authorization
    headerVariants.push({ ...baseHeaders, 'x-apollo-key': APOLLO_KEY, authorization: `Bearer ${APOLLO_KEY}` });
    headerVariants.push({ ...baseHeaders, 'x-api-key': APOLLO_KEY, authorization: `Bearer ${APOLLO_KEY}` });
    headerVariants.push({ ...baseHeaders, 'apollo-key': APOLLO_KEY });
    headerVariants.push(baseHeaders);
    // Try each header variant against each candidate
    for (const headers of headerVariants) {
        const opts = { method: 'GET', headers };
        const found = await tryEndpoints(candidates, opts, (json) => Array.isArray(json.tools) || Array.isArray(json.result?.tools));
        if (found) {
            const j = found.json;
            return j.tools || j.result?.tools;
        }
    }
    // Try POST variants
    const postCandidates = [
        ...candidates.map((u) => u + '/invoke'),
        ...candidates.map((u) => u + '/call'),
        ...candidates.map((u) => u + '/list-tools'),
        ...candidates.map((u) => u + '/.well-known/mcp'),
        ...candidates.map((u) => u + '/v1/invoke'),
    ];
    if (graphosBase) {
        postCandidates.unshift(`${graphosBase}/invoke`);
        postCandidates.unshift(`${graphosBase}/call`);
        postCandidates.unshift(`${graphosBase}/tools/invoke`);
    }
    for (const headers of headerVariants) {
        const postOpts = { method: 'POST', headers, body: JSON.stringify({ action: 'list_tools' }) };
        const foundPost = await tryEndpoints(postCandidates, postOpts, (json) => Array.isArray(json.tools) || Array.isArray(json.result?.tools));
        if (foundPost) {
            const j = foundPost.json;
            return j.tools || j.result?.tools;
        }
    }
    // Fallback empty
    return [];
}
export async function callTool(name, input) {
    const base = getBase();
    const candidates = [
        `${base}/invoke`,
        `${base}/call`,
        `${base}/tools/invoke`,
        `${base}/tools/call`,
        `${base}`,
        `${base}/.well-known/mcp/invoke`,
        `${base}/v1/invoke`,
    ];
    const baseHeaders = { 'content-type': 'application/json' };
    const headerVariants = [];
    headerVariants.push({ ...baseHeaders, 'x-apollo-key': APOLLO_KEY, authorization: `Bearer ${APOLLO_KEY}` });
    headerVariants.push({ ...baseHeaders, 'x-api-key': APOLLO_KEY, authorization: `Bearer ${APOLLO_KEY}` });
    headerVariants.push({ ...baseHeaders, 'apollo-key': APOLLO_KEY });
    headerVariants.push(baseHeaders);
    const body = JSON.stringify({ name, input });
    for (const headers of headerVariants) {
        for (const url of candidates) {
            try {
                const res = await fetch(url, { method: 'POST', headers, body });
                if (!res.ok)
                    continue;
                const json = await res.json();
                if (json?.result)
                    return json.result;
                if (json?.content)
                    return json.content;
                return json;
            }
            catch (e) {
                // continue
            }
        }
    }
    throw new Error(`Failed to call MCP tool ${name} at ${base} (tried ${candidates.join(', ')})`);
}
export default { listTools, callTool };
//# sourceMappingURL=mcp_client.js.map