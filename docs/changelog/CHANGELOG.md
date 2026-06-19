# Changelog

All notable changes to the SUN documentation are recorded here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.1.0] — 2026-06-18

### Added

- `docs/adrs/ADR-013-memoforge-v3-append-only.md` — decision: append-only memory (supersede, provenance, typed records); SQLite-binary store rejected, Markdown+git kept canonical.
- `docs/gaps/GAPS.md` — MemoForge v3 GAPs: MF3-1 (supersede), MF3-2 (provenance + drift-check), MF3-3 (typed records).
- `docs/patterns/memoforge-v3-frontmatter.md` — frontmatter spec v3 (typed categories, supersede, provenance).
- `tools/drift_check.py` — MF3-2 drift-check reference (stdlib only).

## [1.0.0] — 2026-06-11

### Added

- `README.md` — overview of Suntinus holding and SUN orchestration hub
- `LICENSE` — MIT 2026 Suntinus
- `SKILL.md` — AI agent descriptor with MCP tools list and useful questions
- `context7.json` — Context7 machine-readable metadata
- `docs/architecture.md` — holding architecture diagram (Mermaid), SUN's role, agent connection pattern
- `docs/mcp-server.md` — all 10 MCP tools with parameters, examples, and error codes
- `docs/job-api.md` — Job API endpoints, 6 jobs with descriptions, polling pattern
- `docs/memoforge-api.md` — MemoForge merge and dry-run endpoints with examples
- `docs/adrs/ADR-001-monorepo.md` — decision: separate repos per product, SUN as brain
- `docs/adrs/ADR-002-nestjs.md` — decision: NestJS as primary backend framework
- `docs/adrs/ADR-003-mysql.md` — decision: shared MySQL container, one database per product
- `docs/adrs/ADR-004-docker.md` — decision: Docker Compose for all deployments, no Kubernetes
- `docs/adrs/ADR-009-eo-docs-standard.md` — decision: EO-DOCS-STANDARD structure for public docs repos
- `docs/patterns/agent-pattern.md` — standard agent task execution pattern (decompose → plan → wave → verify → ship)
- `docs/patterns/git-conventions.md` — conventional commits, branch naming, PR conventions
- `docs/patterns/session-branch-workflow.md` — mandatory branch-per-session pattern for all repos
- `.claude/commands/find-tool.md` — slash command to find the right MCP tool
- `.claude/commands/explain-pattern.md` — slash command to explain a Suntinus pattern

### Initial release

This is the first public documentation release for SUN. It covers the MCP server, Job API, and MemoForge API as of June 2026, along with the ADRs and patterns that have guided Suntinus architecture decisions since the holding was formed.
