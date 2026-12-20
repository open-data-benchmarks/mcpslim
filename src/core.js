export const DEFAULT_DROP_KEYS = new Set([
  "node_id", "gravatar_id", "avatar_url", "followers_url", "following_url",
  "gists_url", "starred_url", "subscriptions_url", "organizations_url",
  "repos_url", "events_url", "received_events_url", "hooks_url", "issue_events_url",
  "assignees_url", "branches_url", "tags_url", "blobs_url", "git_tags_url",
  "git_refs_url", "trees_url", "statuses_url", "languages_url", "stargazers_url",
  "contributors_url", "subscribers_url", "subscription_url", "commits_url",
  "git_commits_url", "comments_url", "issue_comment_url", "contents_url",
  "compare_url", "merges_url", "archive_url", "downloads_url", "issues_url",
  "pulls_url", "milestones_url", "notifications_url", "labels_url", "releases_url",
  "deployments_url", "git_url", "ssh_url", "clone_url", "svn_url", "mirror_url",
  "_links", "etag", "trace_id", "request_uuid", "raw_html"
]);

export function estimateTokens(str) {
  return Math.max(1, Math.ceil(String(str || "").length / 4));
}

export function slimValue(val, opts = {}, depth = 0) {
  const {
    maxItems = 12,
    maxStr = 320,
    maxDepth = 5,
    dropEmpty = true,
    dropKeys = DEFAULT_DROP_KEYS
  } = opts;

  if (val === null || val === undefined) return undefined;
  if (typeof val === "string") {
    const t = val.trim();
    if (dropEmpty && t === "") return undefined;
    if (t.length > maxStr) return `${t.slice(0, maxStr)}... [+${t.length - maxStr} chars]`;
    return t;
  }
  if (typeof val !== "object") return val;
  if (depth >= maxDepth) return "[max_depth]";

  if (Array.isArray(val)) {
    const kept = [];
    for (let i = 0; i < Math.min(val.length, maxItems); i++) {
      const sv = slimValue(val[i], opts, depth + 1);
      if (sv !== undefined) kept.push(sv);
    }
    if (val.length > maxItems) kept.push({ _omitted_items: val.length - maxItems });
    if (dropEmpty && kept.length === 0) return undefined;
    return kept;
  }

  const out = {};
  for (const [k, v] of Object.entries(val)) {
    if (dropKeys.has(k)) continue;
    const sv = slimValue(v, opts, depth + 1);
    if (sv !== undefined) out[k] = sv;
  }
  if (dropEmpty && Object.keys(out).length === 0) return undefined;
  return out;
}

export function slimToolSchema(tool, { maxDesc = 64 } = {}) {
  const slimProp = (prop) => {
    if (!prop || typeof prop !== "object") return prop;
    const p = {};
    if (prop.type) p.type = prop.type;
    if (prop.enum) p.enum = prop.enum;
    if (prop.description) {
      const d = String(prop.description).replace(/\s+/g, " ").trim();
      p.description = d.length > maxDesc ? d.slice(0, maxDesc - 1) + "…" : d;
    }
    if (prop.items) p.items = slimProp(prop.items);
    if (prop.properties) {
      p.properties = {};
      for (const [k, v] of Object.entries(prop.properties)) p.properties[k] = slimProp(v);
    }
    if (prop.required?.length) p.required = prop.required;
    return p;
  };
  const out = { name: tool.name };
  if (tool.description) {
    const d = String(tool.description).replace(/\s+/g, " ").trim();
    out.description = d.length > maxDesc ? d.slice(0, maxDesc - 1) + "…" : d;
  }
  if (tool.annotations) out.annotations = tool.annotations;
  if (tool.inputSchema) out.inputSchema = slimProp(tool.inputSchema);
  return out;
}

export function slimRpcMessage(msg, opts = {}) {
  if (!msg || typeof msg !== "object" || !msg.result) {
    return { msg, stats: null };
  }
  const rawStr = JSON.stringify(msg);
  let next = msg;

  if (Array.isArray(msg.result.tools)) {
    next = {
      ...msg,
      result: {
        ...msg.result,
        tools: msg.result.tools.map((t) => slimToolSchema(t, opts))
      }
    };
  } else if (Array.isArray(msg.result.content)) {
    const newContent = msg.result.content.map((item) => {
      if (item?.type !== "text" || typeof item.text !== "string") return item;
      const trimmed = item.text.trim();
      if ((trimmed.startsWith("{") && trimmed.endsWith("}")) || (trimmed.startsWith("[") && trimmed.endsWith("]"))) {
        try {
          const parsed = JSON.parse(trimmed);
          const slimmed = slimValue(parsed, opts);
          return { ...item, text: JSON.stringify(slimmed ?? {}) };
        } catch {
          return item;
        }
      }
      return item;
    });
    next = { ...msg, result: { ...msg.result, content: newContent } };
  }

  const slimStr = JSON.stringify(next);
  const rawTok = estimateTokens(rawStr);
  const slimTok = estimateTokens(slimStr);
  const savedPct = Math.max(0, Number((((rawTok - slimTok) / rawTok) * 100).toFixed(1)));
  return {
    msg: next,
    stats: { raw_bytes: rawStr.length, slim_bytes: slimStr.length, raw_tokens_est: rawTok, slim_tokens_est: slimTok, tokens_saved_pct: savedPct }
  };
}

export function runBenchmarks(opts = {}) {
  // 1. Realistic GitHub Repos API JSON (30 repos with full URL hypermedia fields)
  const ghRepos = Array.from({ length: 30 }, (_, i) => ({
    id: 100000 + i,
    node_id: `MDEwOlJlcG9zaXRvcnkxMDAwMDA${i}=`,
    name: `awesome-agent-tool-${i}`,
    full_name: `org/awesome-agent-tool-${i}`,
    private: false,
    description: `Production utility #${i} for AI agent pipelines`,
    stargazers_count: 500 + i * 17,
    language: "TypeScript",
    homepage: "",
    mirror_url: null,
    archived: false,
    owner: {
      login: "org",
      id: 42,
      node_id: "MDQ6VXNlcjQy",
      avatar_url: "https://avatars.githubusercontent.com/u/42?v=4",
      gravatar_id: "",
      followers_url: "https://api.github.com/users/org/followers",
      following_url: "https://api.github.com/users/org/following{/other_user}",
      gists_url: "https://api.github.com/users/org/gists{/gist_id}",
      starred_url: "https://api.github.com/users/org/starred{/owner}{/repo}",
      subscriptions_url: "https://api.github.com/users/org/subscriptions",
      organizations_url: "https://api.github.com/users/org/orgs",
      repos_url: "https://api.github.com/users/org/repos",
      events_url: "https://api.github.com/users/org/events{/privacy}",
      received_events_url: "https://api.github.com/users/org/received_events"
    },
    forks_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/forks`,
    keys_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/keys{/key_id}`,
    hooks_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/hooks`,
    issue_events_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/issues/events{/number}`,
    events_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/events`,
    assignees_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/assignees{/user}`,
    branches_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/branches{/branch}`,
    tags_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/tags`,
    blobs_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/git/blobs{/sha}`,
    trees_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/git/trees{/sha}`,
    statuses_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/statuses/{sha}`,
    languages_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/languages`,
    stargazers_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/stargazers`,
    contributors_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/contributors`,
    commits_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/commits{/sha}`,
    comments_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/comments{/number}`,
    contents_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/contents/{+path}`,
    issues_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/issues{/number}`,
    pulls_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/pulls{/number}`,
    releases_url: `https://api.github.com/repos/org/awesome-agent-tool-${i}/releases{/id}`,
    git_url: `git://github.com/org/awesome-agent-tool-${i}.git`,
    ssh_url: `git@github.com:org/awesome-agent-tool-${i}.git`,
    clone_url: `https://github.com/org/awesome-agent-tool-${i}.git`,
    topics: [],
    permissions: {}
  }));

  // 2. Verbose MCP tools/list (25 tools with long prose descriptions & $schema bloat)
  const verboseTools = Array.from({ length: 25 }, (_, i) => ({
    name: `crm_query_entity_${i}`,
    description: `Execute a comprehensive filtered query against CRM entity table #${i}. Supports complex pagination cursors, nested join projections, soft-deleted record inclusion, custom field expansion, audit metadata hydration, and localized currency conversion. Always verify workspace permissions before invoking in production environments.`,
    inputSchema: {
      $schema: "https://json-schema.org/draft/2020-12/schema",
      type: "object",
      additionalProperties: false,
      properties: {
        query: { type: "string", description: "Full-text search expression supporting boolean AND/OR operators, quoted phrase matching, prefix wildcards, and field-scoped predicates such as status:open or owner:me.", examples: ["status:open"] },
        limit: { type: "integer", description: "Maximum number of records returned in a single page response. Values above 100 are automatically clamped by the server.", default: 25 },
        cursor: { type: "string", description: "Opaque base64 pagination token returned in the previous response next_cursor field for forward keyset iteration.", default: "" }
      },
      required: ["query"]
    }
  }));

  // 3. Noisy Issue/Ticket Feed (40 tickets with long raw HTML & empty custom fields)
  const tickets = Array.from({ length: 40 }, (_, i) => ({
    id: `TKT-${2000 + i}`,
    title: `Customer report #${i}: webhook retry delay`,
    status: i % 3 === 0 ? "open" : "closed",
    priority: "high",
    body: "Detailed diagnostic log output: " + "retry attempt failed with timeout 504; ".repeat(25),
    raw_html: "<div class='wrapper'><p>" + "<span>log</span>".repeat(60) + "</p></div>",
    trace_id: `trc_${i}_99128391823`,
    etag: `"W/${i}-abcdef123456"`,
    _links: { self: `/api/tickets/${i}`, comments: `/api/tickets/${i}/comments` },
    custom_field_1: null,
    custom_field_2: "",
    custom_field_3: [],
    tags: {}
  }));

  const cases = [
    ["GitHub MCP `list_repos` (30 repos)", { jsonrpc: "2.0", id: 1, result: { content: [{ type: "text", text: JSON.stringify(ghRepos, null, 2) }] } }],
    ["Verbose `tools/list` (25 tool schemas)", { jsonrpc: "2.0", id: 2, result: { tools: verboseTools } }],
    ["Support/Linear MCP `list_tickets` (40 items)", { jsonrpc: "2.0", id: 3, result: { content: [{ type: "text", text: JSON.stringify(tickets, null, 2) }] } }]
  ];

  return cases.map(([name, rpc]) => {
    const { stats } = slimRpcMessage(rpc, opts);
    return { benchmark: name, ...stats };
  });
}
