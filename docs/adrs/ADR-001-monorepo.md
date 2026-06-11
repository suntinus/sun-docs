# ADR-001: Monorepo Structure for Suntinus Products

**Status:** Accepted  
**Date:** 2026-01  
**Deciders:** Raphael (founder)

---

## Context

Suntinus operates multiple products (Eventoando, ParcAI, GapRadar, IdeaRadar) with shared infrastructure, overlapping tooling, and a single engineer owning all codebases. The question was whether to manage each product in its own repository or consolidate into a monorepo.

Key constraints:
- Solo engineer — tooling overhead must be minimal
- Products share a VPS, Docker Compose config, and some utility code
- Each product has its own CI/CD pipeline and deployment cadence
- Products are at different maturity levels and should be independently deployable

---

## Decision

**Each product lives in its own dedicated repository.** No cross-product monorepo.

The holding-level coordination is handled by the `sun` (SUN) repo, which acts as the brain: it stores shared context, ADRs, gap documents, and patterns — but does not contain product source code.

Repository structure:
```
suntinus/sun             ← holding brain (docs, ADRs, context, MCP server)
eventingon/eventingon-v0 ← Eventoando product
suntinus/parcai          ← ParcAI product
suntinus/gapradar        ← GapRadar product
suntinus/idea-radar      ← IdeaRadar product
```

---

## Consequences

**Positive:**
- Each repo has an independent CI/CD pipeline with no cross-product coupling
- Secrets and credentials are scoped per product
- Git history is clean and product-specific
- Claude Code sessions can be opened per-product without loading unrelated context
- Individual repos can be made public or shared with external collaborators without exposing other products

**Negative:**
- Shared utilities must be duplicated or published as npm packages
- Cross-product refactors require coordinating PRs across repos
- The SUN repo must be kept in sync manually when product architectures evolve

**Mitigations:**
- SUN's MCP server provides unified context, reducing the need for agents to read multiple repos
- The `session-branch-workflow` pattern ensures all repos follow the same conventions
- ADRs are stored in SUN so decisions apply holding-wide without repo duplication
