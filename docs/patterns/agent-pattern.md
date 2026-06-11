# Pattern: Agent Task Execution

This document describes the standard pattern used by Claude Code agents operating in Suntinus repos. All agents — whether invoked via Cowork, Claude Desktop, or Claude Code CLI — follow this structure.

---

## Pattern Overview

```
1. Decompose         ← break the task into atomic steps
2. Read context      ← gather what you need, nothing more
3. Plan              ← preview + await confirmation (for non-trivial tasks)
4. Execute in waves  ← parallel where safe, sequential where dependent
5. Verify            ← BDD / checklist before shipping
6. Ship              ← branch → PR, never commit to main
```

---

## 1. Decompose

Before writing a single line of code, an agent decomposes the task into steps that can each be independently verified. Decomposition output is a numbered list with:
- Action (what to do)
- Artifact (what file/endpoint/test changes)
- Dependency (what must be done first)

Example:
```
Task: Add email notification when a new event is published

1. Create EmailNotificationService (no deps)
2. Create email template for event-published event (no deps)
3. Inject EmailNotificationService into EventsService (deps: 1)
4. Call notification in publishEvent() method (deps: 1, 2, 3)
5. Write unit test for EmailNotificationService (deps: 1)
6. Write e2e test for publish → email flow (deps: 1–4)
```

---

## 2. Read Context

Agents read only what they need. Reading strategy:

| What you need | How to get it |
|---------------|---------------|
| Architecture constraints | `CLAUDE.md` in the product repo |
| Current task state | `PENDING.md` or `TASKS.md` |
| Existing code structure | `Grep` + `Read` on specific files |
| API contracts | Existing DTOs and controllers |
| Company context | MCP tool `suntinus_context` or `product_context` |

**Never read the entire codebase.** Start narrow: find the files that directly relate to the task.

---

## 3. Plan (Preview)

For any task touching 2+ files or creating new endpoints, agents present a structured preview before writing code:

```
## Preview — [Task Name]
### What I will do
- [ ] Action 1
- [ ] Action 2

### Files I will modify
- `path/to/file.ts` — reason

### Out of scope
- What will NOT be done in this session

### Open questions
- Anything requiring founder decision before proceeding

Confirm or adjust?
```

Skip the preview for single-file, obvious changes or continuations of already-confirmed work.

---

## 4. Execute in Waves

Execution uses a wave model: steps that have no dependencies run in parallel (wave 1), then their dependents run (wave 2), and so on.

```
Wave 1 (parallel):
  - Create EmailNotificationService
  - Create email template

Wave 2 (parallel, depends on wave 1):
  - Inject service into EventsService
  - Write unit tests for EmailNotificationService

Wave 3 (sequential, depends on wave 2):
  - Call notification in publishEvent()
  - Write e2e test
```

In practice, within a single Claude Code session, waves are executed sequentially because the agent writes files one by one. The value of the wave model is **knowing which steps can be done independently** — this matters for multi-agent orchestration where parallel subagents can work simultaneously.

---

## 5. Verify

Before opening a PR, the agent runs the verification checklist:

```
□ TypeScript compiles: 0 errors in modified files
□ Lint: no new errors
□ Unit tests pass for changed modules
□ git diff --stat shows no unexpected files
□ .env not committed
□ CHEAT-SHEET.md updated if scripts changed
□ GAP doc updated if this closes a gap step
```

For security-sensitive changes (auth, payments, webhooks), also run `/cso` (security review) before shipping.

---

## 6. Ship

```
git checkout -b feature/gap-NAME-etapaN
git add <specific files>
git commit -m "feat(gap-NAME): description"
git push -u origin feature/gap-NAME-etapaN
gh pr create --title "feat: [GAP-NAME] ..." --base main
```

**Never commit directly to `main` or `master`.** Even for trivial fixes. This is a hard rule in all Suntinus repos.

---

## Multi-Agent Orchestration

When a task is large enough to warrant parallel agents, the orchestrator pattern applies:

```
Orchestrator Agent
    │
    ├── spawn Agent A (worktree: parcai-gap-XXX-A)
    │       └── implements module A
    │
    ├── spawn Agent B (worktree: parcai-gap-XXX-B)
    │       └── implements module B
    │
    └── wait for both → review → merge → PR
```

Each agent works in its own `git worktree` on a separate branch. The orchestrator synthesizes results and opens the final PR.

See [`session-branch-workflow.md`](session-branch-workflow.md) for the branching mechanics.
