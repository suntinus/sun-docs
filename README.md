# Suntinus / SUN — Internal Orchestration Hub

SUN is the central brain of **Suntinus**, a holding of AI-native products. It exposes an MCP server, a Job API, and a MemoForge API so that Claude Code agents, Cowork sessions, and background automation can all share a single source of truth about the company's products, priorities, and context.

> **Audience:** Suntinus internal developers and AI agents (Claude Code / Cowork).  
> **This is not a public-facing product.** All APIs run on internal VPS ports.

---

## Suntinus Products

| Product | Description | Status |
|---------|-------------|--------|
| **Eventoando** | Event marketplace for Brazil | 🟡 Pre-launch |
| **ParcAI** | AI-powered life coaching | 🟡 Active beta |
| **GapRadar** | Idea and market gap validation | 🟢 Live |
| **IdeaRadar** | MVP exploration tool | 🔵 In construction |

---

## What SUN Provides

| Component | Port / Transport | Purpose |
|-----------|-----------------|---------|
| **MCP Server** | stdio | 10 tools for Claude agents — context, briefings, gap management, memory |
| **Job API** | `localhost:3002` | REST API to trigger and poll background automation jobs |
| **MemoForge API** | `localhost:3001/memoforge` | Memory document merging and processing |

---

## Documentation Index

| Document | Description |
|----------|-------------|
| [`docs/architecture.md`](docs/architecture.md) | Holding architecture, SUN's role, agent connection diagram |
| [`docs/mcp-server.md`](docs/mcp-server.md) | All 10 MCP tools with params and examples |
| [`docs/job-api.md`](docs/job-api.md) | Job API endpoints, available jobs, polling pattern |
| [`docs/memoforge-api.md`](docs/memoforge-api.md) | MemoForge merge and dry-run endpoints |
| [`docs/adrs/`](docs/adrs/) | Architecture Decision Records (ADR-001 through ADR-009) |
| [`docs/patterns/`](docs/patterns/) | Agent patterns, git conventions, session workflow |
| [`docs/changelog/CHANGELOG.md`](docs/changelog/CHANGELOG.md) | Version history |

---

## Quick Start — Connect MCP to Claude Desktop

Add the following to your `claude_desktop_config.json`:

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

Replace `/absolute/path/to/sun/` with the actual path where the `sun` repo is cloned on your machine.

After restarting Claude Desktop, the `sun` MCP server will be available. You can verify with:

```
Use the suntinus_context tool to describe the company
```

---

## Quick Start — Job API

```bash
# Trigger a gap scan
curl -X POST http://localhost:3002/jobs/gap-scan

# Poll the result
curl http://localhost:3002/jobs/{jobId}/status
```

See [`docs/job-api.md`](docs/job-api.md) for all endpoints and jobs.

---

## Repository Structure

```
sun-docs/
├── README.md               ← you are here
├── LICENSE                 ← MIT 2026
├── SKILL.md                ← skill descriptor for AI agents
├── context7.json           ← Context7 machine-readable metadata
├── docs/
│   ├── architecture.md
│   ├── mcp-server.md
│   ├── job-api.md
│   ├── memoforge-api.md
│   ├── adrs/               ← Architecture Decision Records
│   ├── patterns/           ← Agent and workflow patterns
│   └── changelog/
└── .claude/
    └── commands/           ← Slash command descriptors for agents
```

---

## Notes

- All APIs are **internal only** — never expose `localhost:3001` or `localhost:3002` publicly.
- The MCP server uses **stdio transport** — it is launched as a child process by Claude Desktop or Claude Code.
- See [`docs/patterns/session-branch-workflow.md`](docs/patterns/session-branch-workflow.md) for the mandatory branching rules applied in all Suntinus repos.
