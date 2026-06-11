# ADR-009: EO-DOCS-STANDARD for Public Documentation Repos

**Status:** Accepted  
**Date:** 2026-06  
**Deciders:** Raphael (founder)

---

## Context

Each Suntinus product has internal documentation scattered across `CLAUDE.md`, `docs/`, ADRs, and pattern files. This content is valuable for:

1. AI agents (Claude Code / Cowork) that need structured context to work effectively
2. External developers or collaborators who need to understand how a product works
3. Context7 and similar tools that index repos for LLM retrieval

The question was how to structure public-facing documentation repos (separate from the product codebases) so they are maximally useful for both humans and AI agents.

---

## Decision

All Suntinus public documentation repos follow the **EO-DOCS-STANDARD** structure:

```
<product>-docs/
├── README.md          ← human-first overview, quick start
├── LICENSE            ← MIT
├── SKILL.md           ← AI agent descriptor: what this context can answer
├── context7.json      ← Context7 machine-readable metadata
├── docs/
│   ├── architecture.md
│   ├── <api-name>.md  ← one file per API or major component
│   ├── adrs/          ← ADR-NNN-slug.md for each decision
│   ├── patterns/      ← reusable workflow and agent patterns
│   └── changelog/
│       └── CHANGELOG.md
└── .claude/
    └── commands/      ← slash command descriptors for Claude agents
```

**SKILL.md** is mandatory. It follows this template:
- What the product/system is (2–3 sentences)
- Products or components described
- List of capabilities (tools, APIs, endpoints)
- How to use this repo as context
- Useful questions the context can answer

**context7.json** is mandatory. It provides machine-readable metadata for Context7 indexing:
```json
{
  "projectName": "...",
  "description": "...",
  "language": "pt-BR",
  "baseUrl": "...",
  "docsDir": "docs",
  "tags": [...]
}
```

---

## Consequences

**Positive:**
- Consistent structure means agents can navigate any `*-docs` repo without onboarding
- `SKILL.md` gives Claude Code a clear description of what the repo contains, improving tool selection
- Context7 indexing works reliably with `context7.json` present
- ADRs in public docs repos serve as lightweight architecture communication without leaking internal metrics or security details

**Negative:**
- Public docs repos must be kept in sync with the product repos they describe — this is a maintenance burden
- Some internal context (GAP IDs, metrics, roadmap specifics) cannot be included for security reasons, so the public docs are necessarily incomplete

**Security rules (mandatory for all EO-DOCS-STANDARD repos):**
- Never include: tokens, passwords, secrets, financial projections, competitor analysis, internal metrics, security incident details, specific GAP completion percentages
- All examples use fictional data (`"Bearer eyJ..."`, `uuid-example-123`)
- Do not mention specific internal GAP IDs or real VPS credentials

**Applicable repos:**
- `suntinus/sun-docs` — SUN orchestration hub
- `eventingon/eventoando-docs` — Eventoando API
- `suntinus/parcai-docs` — ParcAI API
- `suntinus/gapradar-docs` — GapRadar API
