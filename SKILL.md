# SKILL: SUN — Suntinus Orchestration Hub Context

## What is SUN?

SUN is the central orchestration hub for **Suntinus**, a holding company that builds AI-native products. SUN acts as the "brain" of the holding: it stores product context, manages gap automation, handles memory document merging, and provides a unified interface for all AI agents operating across the company's repos.

## Suntinus Products

| Product | Description |
|---------|-------------|
| **Eventoando** | Event marketplace targeting the Brazilian market. Full-stack: NestJS BFF + Flutter mobile/admin. |
| **ParcAI** | AI coaching platform for personal and professional growth. Stack: Next.js + NestJS. |
| **GapRadar** | Market gap and idea validation SaaS. Stack: NestJS + React/Vite. |
| **IdeaRadar** | MVP ideation and exploration tool. Currently in construction. |

## What SUN Exposes

### MCP Server (10 tools, stdio transport)

| Tool | Description |
|------|-------------|
| `suntinus_context` | Returns full holding context: company description, products, current status |
| `sun_briefing` | Returns a briefing/status summary for a given period (daily or weekly) |
| `product_context` | Returns rich context for a specific product (eventoando, parcai, gapradar, idearadar) |
| `active_gaps` | Returns the sanitized list of active GAPs for a product or all products |
| `prepare_prompt` | Injects company context into a prompt before sending it to an LLM |
| `drain` | Drains and processes pending items from the holding inbox |
| `memoforge_merge` | Merges two memory documents (append, replace, or smart merge) |
| `persona_context` | Returns the persona context for a given role (ceo, cto, founder) |
| `list_personas` | Lists all available personas |
| `refine_idea` | Runs structured analysis on a raw idea and returns a refined version |

### Job API (port 3002)

Background automation for gap management: scan repos for gaps, refine gap docs, run gap steps, audit completed gaps.

### MemoForge API (port 3001)

Merge and process memory documents: combine CLAUDE.md files, update TASKS.md, merge status docs.

## How to Use This Repo as Context

Load this repo when:
- You need to understand Suntinus product architecture or ADRs
- You need the list of MCP tools and their exact parameters
- You need to call the Job API or MemoForge API
- You need to understand agent patterns, git conventions, or session workflow rules
- You need to connect the `sun` MCP server to a new Claude instance

## Useful Questions This Context Can Answer

- "What MCP tools does SUN provide and what parameters do they accept?"
- "How do I trigger a gap-scan job and poll for results?"
- "What is the architecture decision behind using MySQL over PostgreSQL?"
- "What is the session branch workflow required in all Suntinus repos?"
- "How does MemoForge merge two memory documents?"
- "What products does Suntinus currently operate?"
- "What is the agent-pattern for parallel task execution?"
- "What are the git commit conventions for this project?"
