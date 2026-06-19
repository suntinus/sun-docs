# ADR-013: MemoForge v3 — Append-Only Memory (supersede, provenance, typed records)

**Status:** Accepted
**Date:** 2026-06-18
**Deciders:** Raphael (founder)
**Lineage:** Concepts adapted from KB Factory (Apache-2.0, regismvargas/kb-factory). We adopt its *discipline*, not its runtime.

---

## Context

SUN's memory today spans three layers, and two of them mutate destructively:

1. **Cowork auto-memory** — one Markdown file per fact (`memory/*.md`) + `MEMORY.md` index, frontmatter `type: user|feedback|project|reference`. MemoForge v2 added HOT/WARM/COLD tiering, `MEMORY-INDEX.json` and freshness decay. Mutation rule today: "update the file instead of duplicating; delete memories that turn out wrong" -> overwrite + delete.
2. **MemoForge API** (NestJS, `localhost:3001/memoforge`) — syncs `CLAUDE.md`/`TASKS.md`/status across repos. Modes: `append`, `replace` (full overwrite), `merge` (LLM dedup by heading; reports `linesRemoved`/`deduplicatedSections`; can fail with `409 MERGE_CONFLICT`).
3. **Orchestration** — MCP server reads `docs/gaps/GAPS.md` + `products/*.md`; Job API.

Three concrete pains follow:

- **No belief history.** `merge`/`replace` and "delete wrong memories" erase superseded content. We cannot reconstruct what the project believed at a past point and exactly what overturned it. Worst for cross-product GAP decisions that get reversed.
- **No provenance / drift detection.** Records do not point back to a hashed source, so `merge` cannot tell when the source drifted. Root cause of recurring "drift doc" incidents.
- **Non-deterministic consolidation.** `merge` relies on the LLM to dedup, can drop lines and hit unresolvable conflicts (409), with no audit of what it removed.

We evaluated adopting KB Factory wholesale. Its canonical store is a binary SQLite file, which conflicts with our git-reviewed, diff-auditable, Markdown-first model and with the existing sync workflow (zip -> `git add memory/`). A binary `.db` does not diff in a PR and worsens the Cowork<->repo sync problem. We already have what KB Factory adds in tiering and indexing.

## Decision

Adopt **append-only memory discipline** as MemoForge **v3**, keeping **Markdown + git as the canonical store** (reject the binary SQLite store). Tracked as GAPs `MF3-1`, `MF3-2`, `MF3-3` in `docs/gaps/GAPS.md`:

1. **Supersede instead of overwrite (MF3-1).** Frontmatter `status: ATIVO|SUPERSEDIDO|RESOLVIDO`, `supersedes:` / `replacement:` links. Nothing deleted; superseded records demoted to tier `COLD`. Retire destructive `replace`/`merge` for canonical memory in favor of supersede.
2. **Provenance + drift-check (MF3-2).** Frontmatter `source:` + `source_hash:`. A `drift-check` script in the weekly sync re-hashes sources and flags drifted records.
3. **Typed records (MF3-3).** Migrate `type:` to five categories `DECISAO / PREMISSA / FATO / PENDENCIA / APRENDIZADO` so the agent can reason about confidence (assumptions expire; facts are re-checkable against their source).

### Before -> After

| Dimension | Before (MemoForge v2) | After (v3) |
|---|---|---|
| Mutation model | `replace`/`merge` overwrite; delete wrong memories | Supersede; old record kept + linked, demoted to COLD |
| Belief history | Lost (`merge` reports `linesRemoved`) | Reconstructable via `supersedes`/`replacement` links |
| Typing | 4 loose types; merge groups by heading | 5 semantic categories enabling confidence reasoning |
| Provenance | None; `merge` blind to source drift | `source` + `source_hash` + `drift-check` |
| Consolidation | LLM, non-deterministic, can drop lines / 409 | Mechanical (exact-title dedupe + age-based demotion); semantic merge only via validated supersede |
| Canonical store | Markdown + git | Markdown + git (unchanged — SQLite rejected) |

## Consequences

**Positive:**
- Auditable belief history for decisions and reversals across products.
- Source-drift detection attacks the recurring "drift doc" bug class directly.
- Deterministic consolidation removes LLM-merge data-loss and 409 dead-ends.
- Stays Markdown + git: PRs remain diffable, sync workflow preserved, zero new infra.

**Negative:**
- Memory grows monotonically; mitigated by COLD-tier demotion keeping the always-loaded layer thin.
- One-time migration from 4 types to 5 categories.
- `drift-check` adds a step to the weekly sync and needs hashable on-disk sources.

**Rejected alternative:** KB Factory's runtime (binary SQLite canonical store). Reason: incompatible with git-diff review and the Cowork sync workflow; we replicate the discipline over Markdown.

**Security (per ADR-009):** this public repo carries only design + forward-looking GAPs. Authoritative internal GAP tracking lives in the private `sun` repo. No secrets, credentials, or completion percentages here.
