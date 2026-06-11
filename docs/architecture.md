# Architecture — Suntinus Holding

## Overview

Suntinus is a holding of AI-native products. SUN is the shared brain: it provides context, orchestrates automation, and connects all agents to a consistent view of the company's state.

```mermaid
graph TD
    subgraph Agents["AI Agents"]
        CC[Claude Code]
        CW[Cowork Session]
        CD[Claude Desktop]
    end

    subgraph SUN["SUN — Orchestration Hub"]
        MCP[MCP Server\nstdio · 10 tools]
        JOBS[Job API\nlocalhost:3002]
        MEMO[MemoForge API\nlocalhost:3001]
    end

    subgraph Products["Suntinus Products"]
        EV[Eventoando\nNestJS + Flutter]
        PA[ParcAI\nNext.js + NestJS]
        GR[GapRadar\nNestJS + React]
        IR[IdeaRadar\nin construction]
    end

    subgraph Infra["Shared Infra — VPS 187.77.56.120"]
        MYSQL[(MySQL\nshared container)]
        REDIS[(Redis\nper product)]
        NGINX[Nginx\nreverse proxy]
    end

    CC --> MCP
    CW --> MCP
    CD --> MCP

    MCP --> JOBS
    MCP --> MEMO

    JOBS --> EV
    JOBS --> PA
    JOBS --> GR

    EV --> MYSQL
    PA --> MYSQL
    GR --> MYSQL

    NGINX --> EV
    NGINX --> PA
    NGINX --> GR
```

---

## SUN's Role

SUN does **not** handle user traffic. It is an internal orchestration layer with three responsibilities:

1. **Context provision** — agents call MCP tools to get up-to-date context about products, priorities, and personas without reading raw files.
2. **Job automation** — the Job API triggers long-running processes (gap scans, refinements, audits) as background jobs with a simple poll-for-result interface.
3. **Memory management** — MemoForge merges and processes memory documents (`CLAUDE.md`, `TASKS.md`, status files) across repos.

---

## How Agents Connect via MCP

The MCP server uses **stdio transport**. Claude Desktop and Claude Code launch it as a child process. Each tool call is a JSON-RPC message over stdin/stdout.

```
Claude Desktop
    │
    │  spawn: node mcp-server/index.js
    │  stdin/stdout JSON-RPC
    ▼
SUN MCP Server
    │
    ├── reads: docs/gaps/GAPS.md
    ├── reads: products/*.md
    ├── calls: Job API (localhost:3002)
    └── calls: MemoForge API (localhost:3001)
```

The server is stateless — each tool call reads fresh data from disk or downstream APIs.

---

## How Jobs Orchestrate Repos

The Job API exposes named jobs that run as background Node.js workers. Each job has a defined lifecycle:

```
POST /jobs/:name
    │
    ├── validates job name
    ├── spawns worker process
    └── returns { jobId }

GET /jobs/:id/status
    │
    ├── "running"   → poll again
    ├── "completed" → read result
    └── "failed"    → read error
```

Jobs interact with product repos via the local filesystem (all repos cloned on the same VPS).

---

## Shared Infrastructure

All Suntinus products run on a single VPS and share infrastructure components to minimize cost and complexity.

| Component | Details |
|-----------|---------|
| **MySQL** | Single `eventingon-mysql` container, multiple databases (one per product) |
| **Redis** | Separate container per product to avoid key collisions |
| **Nginx** | Single reverse proxy, virtual hosts per domain |
| **Docker Compose** | All services defined in per-product compose files, orchestrated from `/opt/suntinus/` |

See [ADR-003](adrs/ADR-003-mysql.md) and [ADR-004](adrs/ADR-004-docker.md) for the decisions behind this approach.

---

## Key Constraints

- **Apps never call internal APIs directly.** All Flutter/web apps talk exclusively to the BFF (Eventoando) or Next.js API routes (ParcAI). Internal NestJS services are not publicly routable.
- **No Kubernetes.** Docker Compose is sufficient for the current scale. See [ADR-004](adrs/ADR-004-docker.md).
- **MySQL, not PostgreSQL.** The VPS runs a single MySQL 8 instance shared by all products. See [ADR-003](adrs/ADR-003-mysql.md).
- **Prisma 6, not 7.** Prisma 7 is ESM-only and breaks NestJS CommonJS builds.
