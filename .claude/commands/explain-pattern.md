# /explain-pattern

Explain a Suntinus architectural pattern or workflow convention.

## Usage

```
/explain-pattern <pattern name or description>
```

## Examples

```
/explain-pattern session branch workflow
/explain-pattern agent execution waves
/explain-pattern git commit conventions
/explain-pattern worktree multi-agent
/explain-pattern eo-docs-standard
/explain-pattern why mysql not postgres
```

## Available patterns

| Pattern | File | What it covers |
|---------|------|----------------|
| Agent execution | `docs/patterns/agent-pattern.md` | Decompose → plan → wave execution → verify → ship |
| Git conventions | `docs/patterns/git-conventions.md` | Commit format, branch naming, PR template, CHEAT-SHEET rule |
| Session branch workflow | `docs/patterns/session-branch-workflow.md` | Mandatory branch-per-session, worktrees, Claude Code restrictions |

## ADRs (architecture decisions)

| Decision | File | Summary |
|----------|------|---------|
| Monorepo vs. polyrepo | `docs/adrs/ADR-001-monorepo.md` | Separate repos per product, SUN as holding brain |
| Backend framework | `docs/adrs/ADR-002-nestjs.md` | NestJS with strict module/controller/service/DTO structure |
| Database strategy | `docs/adrs/ADR-003-mysql.md` | Shared MySQL container, one DB per product |
| Deployment | `docs/adrs/ADR-004-docker.md` | Docker Compose only, no Kubernetes |
| Docs structure | `docs/adrs/ADR-009-eo-docs-standard.md` | EO-DOCS-STANDARD for all public docs repos |

## How it works

This command reads the relevant pattern or ADR file from `docs/` and returns a concise explanation with the key decisions and their rationale.
