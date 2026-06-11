# Pattern: Git Conventions

All Suntinus repos follow the same git conventions. This consistency allows agents and engineers to understand commits, branches, and PRs across all products without product-specific onboarding.

---

## Commit Message Format

Suntinus uses **Conventional Commits**:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Types

| Type | When to use |
|------|-------------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `refactor` | Code change with no behavior change |
| `docs` | Documentation only |
| `chore` | Tooling, config, dependencies |
| `test` | Adding or fixing tests |
| `perf` | Performance improvement |
| `ci` | CI/CD configuration |

### Scope

The scope is the affected area. For product repos, common scopes:

| Scope | Meaning |
|-------|---------|
| `gap-NAME` | Work related to a specific GAP (e.g., `gap-checkout-v2`) |
| `auth` | Authentication / JWT |
| `events` | Events domain (Eventoando) |
| `billing` | Stripe / payment flows |
| `db` | Database schema or migrations |
| `api` | API layer changes |
| `mobile` | Flutter mobile app |
| `admin` | Flutter admin app |
| `infra` | Docker, Nginx, VPS config |

### Examples

```bash
# Good
git commit -m "feat(gap-checkout-v2): add payment confirmation email"
git commit -m "fix(auth): resolve JWT expiry race condition in refresh flow"
git commit -m "docs(adr): add ADR-009 EO-DOCS-STANDARD"
git commit -m "chore(deps): upgrade Prisma from 6.1 to 6.3"
git commit -m "refactor(billing): extract StripeWebhookValidator into separate class"

# Bad — too vague
git commit -m "fix stuff"
git commit -m "update"
git commit -m "wip"
```

---

## Branch Naming

```
<type>/<slug>
```

| Prefix | When to use |
|--------|-------------|
| `feat/` | New feature |
| `fix/` | Bug fix |
| `docs/` | Documentation |
| `refactor/` | Refactoring |
| `chore/` | Tooling / dependencies |
| `session/` | Ad-hoc work session (e.g., `session/2026-06-11-db-analysis`) |

For GAP-related branches, the convention is:
```
feat/gap-<GAP-SLUG>[-etapa<N>]
```

Examples:
```
feat/gap-checkout-v2
feat/gap-checkout-v2-etapa2
fix/gap-notifications-null-pointer
docs/adr-009-eo-docs-standard
session/2026-06-11-performance-audit
```

---

## Branch Lifecycle

```
main/master (protected)
    │
    ├── feat/gap-NAME   ← created at session start
    │       │
    │       ├── commits during session
    │       └── PR opened at session end
    │
    └── [merge via PR]
```

**Rules:**
1. **Never commit directly to `main` or `master`.** All work happens on a feature branch.
2. Every session that produces code changes ends with a PR (even if small).
3. Branches are deleted after merge.
4. Claude Code agents must never use `git commit` via bash sandbox — provide the commands for the founder to run in a local terminal.

---

## PR Conventions

PR titles follow the same format as commit messages:
```
feat(gap-checkout-v2): add payment confirmation email
```

PR description template:
```markdown
## What
Brief description of what changed.

## Why
The reason for this change (GAP, bug report, tech debt).

## How
Key implementation decisions or notes for the reviewer.

## Checklist
- [ ] TypeScript compiles with 0 errors
- [ ] Lint passes
- [ ] Tests added or updated
- [ ] .env not committed
- [ ] CHEAT-SHEET.md updated if scripts changed
```

---

## Tagging and Releases

Production releases are tagged with semantic versioning:
```
v<major>.<minor>.<patch>
```

Tags are created after merge to `main`/`master` when the change is significant enough to track:
```bash
git tag v1.2.0 -m "feat: checkout v2 complete"
git push origin v1.2.0
```

Pre-release or beta tags use:
```
v1.2.0-beta.1
v1.2.0-rc.1
```

---

## CHEAT-SHEET.md Rule

Every Suntinus repo has a `CHEAT-SHEET.md` with the most-used commands. **If you change or add an npm script, Makefile target, or deployment command, you must update `CHEAT-SHEET.md` in the same commit.** This ensures the cheat sheet stays accurate and agents can rely on it as a quick reference.
