# MCP Server

SUN exposes a stdio-based MCP server with 10 tools. Claude Code agents, Cowork sessions, and Claude Desktop connect to it as a child process.

## Starting the Server

```bash
node /absolute/path/to/sun/mcp-server/index.js
```

The server reads from stdin and writes to stdout using the MCP JSON-RPC protocol. It is stateless and safe to restart at any time.

---

## Claude Desktop Configuration

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sun": {
      "command": "node",
      "args": ["/absolute/path/to/sun/mcp-server/index.js"],
      "env": {}
    }
  }
}
```

Replace the path with the actual absolute path on your machine. Restart Claude Desktop after saving.

---

## Tools Reference

### 1. `suntinus_context`

Returns a full description of the Suntinus holding: company mission, active products, and current operational status.

**Parameters:** none

**Example call:**
```json
{
  "tool": "suntinus_context"
}
```

**Example response:**
```json
{
  "company": "Suntinus",
  "mission": "Build AI-native products for real markets",
  "products": [
    { "name": "Eventoando", "status": "pre-launch" },
    { "name": "ParcAI", "status": "active-beta" },
    { "name": "GapRadar", "status": "live" },
    { "name": "IdeaRadar", "status": "construction" }
  ]
}
```

---

### 2. `sun_briefing`

Returns a summary briefing for the given period. Useful for agents that need a quick status snapshot at session start.

**Parameters:**

| Name | Type | Required | Values |
|------|------|----------|--------|
| `period` | string | yes | `"daily"` \| `"weekly"` |

**Example call:**
```json
{
  "tool": "sun_briefing",
  "params": { "period": "daily" }
}
```

**Example response:**
```json
{
  "period": "daily",
  "date": "2026-06-11",
  "summary": "3 active gaps in progress. No critical blockers. Next action: run gap-scan on GapRadar.",
  "activeGaps": 3,
  "criticalBlockers": 0
}
```

---

### 3. `product_context`

Returns rich context for a specific Suntinus product: tech stack, architecture notes, current status, and key constraints.

**Parameters:**

| Name | Type | Required | Values |
|------|------|----------|--------|
| `product` | string | yes | `"eventoando"` \| `"parcai"` \| `"gapradar"` \| `"idearadar"` |

**Example call:**
```json
{
  "tool": "product_context",
  "params": { "product": "parcai" }
}
```

**Example response:**
```json
{
  "product": "parcai",
  "stack": "Next.js 16 + NestJS + TypeScript + Tailwind",
  "vps": "187.77.56.120",
  "status": "active-beta",
  "keyConstraints": [
    "Route handlers with dynamic params require await ctx.params",
    "Deploy via docker:release (GHCR), never direct npm run deploy:vps"
  ]
}
```

---

### 4. `active_gaps`

Returns the sanitized list of active GAPs for the given scope. Security-sensitive content is stripped. Useful for agents planning next implementation steps.

**Parameters:**

| Name | Type | Required | Values |
|------|------|----------|--------|
| `product` | string | yes | `"eventoando"` \| `"parcai"` \| `"gapradar"` \| `"all"` |

**Example call:**
```json
{
  "tool": "active_gaps",
  "params": { "product": "all" }
}
```

**Example response:**
```json
{
  "product": "all",
  "gaps": [
    {
      "id": "GAP-EV-042",
      "title": "Checkout flow v2",
      "product": "eventoando",
      "status": "in-progress",
      "priority": "P1"
    },
    {
      "id": "GAP-GR-015",
      "title": "Categorical scraper fallback",
      "product": "gapradar",
      "status": "planned",
      "priority": "P2"
    }
  ]
}
```

---

### 5. `prepare_prompt`

Injects Suntinus company context and optionally product-specific context into a prompt. Use this before sending a prompt to an LLM when you want the model to have full company awareness without requiring the caller to manually concatenate context.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `prompt` | string | yes | The raw prompt to enrich |
| `product` | string | no | If provided, also injects product-specific context |

**Example call:**
```json
{
  "tool": "prepare_prompt",
  "params": {
    "prompt": "Suggest a name for our new pricing tier.",
    "product": "parcai"
  }
}
```

**Example response:**
```json
{
  "enrichedPrompt": "[Suntinus context: ...] [ParcAI context: ...]\n\nSuggest a name for our new pricing tier.",
  "contextTokensAdded": 312
}
```

---

### 6. `drain`

Drains the holding inbox: reads pending items (ideas, notes, captured audio transcripts) and processes them into the appropriate intake folders. Returns a summary of what was processed.

**Parameters:** none

**Example call:**
```json
{
  "tool": "drain"
}
```

**Example response:**
```json
{
  "processed": 3,
  "items": [
    { "type": "idea", "routed_to": "sun/docs/intake/IDEAS.md" },
    { "type": "note", "routed_to": "sun/docs/intake/NOTES.md" },
    { "type": "task", "routed_to": "sun/TASKS.md" }
  ]
}
```

---

### 7. `memoforge_merge`

Merges two memory documents. Wraps the MemoForge API for agent convenience. Three modes: `append` (add source content to end of target), `replace` (overwrite target with source), `merge` (intelligent deduplication and structural merge).

**Parameters:**

| Name | Type | Required | Values |
|------|------|----------|--------|
| `source` | string | yes | Path to source document |
| `target` | string | yes | Path to target document |
| `mode` | string | yes | `"append"` \| `"replace"` \| `"merge"` |

**Example call:**
```json
{
  "tool": "memoforge_merge",
  "params": {
    "source": "sun/docs/intake/NOTES.md",
    "target": "sun/TASKS.md",
    "mode": "append"
  }
}
```

**Example response:**
```json
{
  "merged": true,
  "linesAdded": 7,
  "output": "sun/TASKS.md"
}
```

---

### 8. `persona_context`

Returns the persona context for a specific role. Useful for agents that need to write in a particular voice or make decisions from a specific perspective (e.g., CEO prioritization vs. CTO architecture).

**Parameters:**

| Name | Type | Required | Values |
|------|------|----------|--------|
| `role` | string | yes | `"ceo"` \| `"cto"` \| `"founder"` |

**Example call:**
```json
{
  "tool": "persona_context",
  "params": { "role": "cto" }
}
```

**Example response:**
```json
{
  "role": "cto",
  "focus": "Architecture, developer productivity, technical debt",
  "decisionCriteria": ["scalability", "maintainability", "build vs buy"],
  "activeConstraints": ["single VPS", "solo engineer", "no Kubernetes"]
}
```

---

### 9. `list_personas`

Lists all available personas in the system.

**Parameters:** none

**Example call:**
```json
{
  "tool": "list_personas"
}
```

**Example response:**
```json
{
  "personas": ["ceo", "cto", "founder"]
}
```

---

### 10. `refine_idea`

Takes a raw idea string and returns a structured analysis: problem statement, proposed solution, target user, key risks, and suggested next action (intake to GAP, spike, or discard).

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `idea` | string | yes | Raw idea text |
| `context` | string | no | Additional context (product, market, constraints) |

**Example call:**
```json
{
  "tool": "refine_idea",
  "params": {
    "idea": "Add a WhatsApp notification when a ticket is purchased",
    "context": "Eventoando — Brazilian event marketplace, users are event organizers"
  }
}
```

**Example response:**
```json
{
  "problem": "Organizers miss revenue notifications because they don't have the app open",
  "solution": "Trigger a WhatsApp message via Twilio/Z-API when a ticket sale is confirmed",
  "targetUser": "Event organizers on Eventoando",
  "risks": ["WhatsApp Business API approval time", "per-message cost at scale"],
  "suggestedAction": "intake → GAP",
  "estimatedEffort": "M"
}
```

---

## Error Handling

All tools return a standard error shape when something goes wrong:

```json
{
  "error": true,
  "code": "PRODUCT_NOT_FOUND",
  "message": "Product 'xyz' is not a valid Suntinus product. Valid values: eventoando, parcai, gapradar, idearadar"
}
```

Common error codes:

| Code | Meaning |
|------|---------|
| `PRODUCT_NOT_FOUND` | Invalid product name |
| `INVALID_PERIOD` | Period must be `daily` or `weekly` |
| `INVALID_ROLE` | Role not in `ceo`, `cto`, `founder` |
| `MERGE_CONFLICT` | MemoForge could not resolve a merge conflict |
| `JOB_API_UNAVAILABLE` | Job API at localhost:3002 is not responding |
