# Pattern: Session Branch Workflow

The session branch workflow is **mandatory in all Suntinus repos**. It ensures that every code change — regardless of how small — goes through a branch and a PR. This protects `main`/`master` from accidental commits and provides a clear audit trail of what was done in each session.

---

## The Rule

```
START   → create a branch from main/master
WORK    → all code changes happen on that branch
END     → open a PR via GitHub MCP or CLI
```

**No exceptions.** Even a one-line typo fix goes through a branch and PR.

---

## Step-by-Step

### 1. Start of session — create branch

```bash
git checkout main
git pull origin main
git checkout -b feat/gap-NAME-etapaN
```

Or using a worktree for parallel agents:
```bash
git worktree add ../product-gap-NAME -b feat/gap-NAME origin/main
```

Branch naming follows [git-conventions.md](git-conventions.md).

### 2. During session — work normally

- Edit files using `Edit`/`Write` tools (in Claude Code) or direct filesystem access
- Stage and commit incrementally:
  ```bash
  git add path/to/changed/file.ts
  git commit -m "feat(gap-NAME): description of this step"
  ```
- Multiple commits per session are fine and encouraged for logical grouping

### 3. End of session — open PR

```bash
git push -u origin feat/gap-NAME-etapaN
gh pr create \
  --title "feat(gap-NAME): session summary" \
  --body "## What\n...\n## Checklist\n- [ ] type-check\n- [ ] lint" \
  --base main
```

Or via GitHub MCP tool `create_pull_request`.

---

## Why Not Commit Directly to Main?

1. **No accidental breakage** — main is always in a known-good state
2. **Review opportunity** — even solo founders benefit from reviewing a diff before merging
3. **Agent safety** — Claude Code agents that write code must not be able to push directly to production branches
4. **Rollback** — a failed deployment can be rolled back by reverting the merge commit

---

## Worktrees for Multi-Agent Sessions

When multiple Claude Code agents work in parallel, each agent gets its own `git worktree` on a separate branch. This prevents filesystem conflicts when agents write to the same repo.

```bash
# Create worktrees for two parallel agents
git worktree add ../parcai-agent-A -b feat/gap-NAME-moduleA origin/main
git worktree add ../parcai-agent-B -b feat/gap-NAME-moduleB origin/main

# Agent A works in ../parcai-agent-A/
# Agent B works in ../parcai-agent-B/

# After both finish:
# 1. Review each branch independently
# 2. Merge agent-A first (or rebase)
# 3. Merge agent-B (resolve conflicts if any)
# 4. Remove worktrees
git worktree remove ../parcai-agent-A
git worktree remove ../parcai-agent-B
```

---

## Claude Code Agents — Critical Restriction

Claude Code agents **must not run `git` commands via the bash sandbox** (`/sessions/.../mnt/<repo>/`). The bash sandbox can corrupt `git index.lock` files and cause branch state inconsistencies.

**Correct approach:**
1. Agent edits files using `Edit`/`Write` tools with Windows paths (`C:\Users\raphi\workspace\<repo>\`)
2. Agent provides the git commands as a **code block for the founder to run in a local terminal (Cmder)**
3. Founder runs: `git add`, `git commit`, `git push`, `gh pr create`

This separation of "agent writes files" + "human runs git" is a firm boundary in all Suntinus workflows.

---

## Branch Cleanup

After a PR is merged, delete the branch:

```bash
# Local
git branch -d feat/gap-NAME-etapaN

# Remote
git push origin --delete feat/gap-NAME-etapaN
```

GitHub can be configured to auto-delete branches on merge (recommended).

---

## Emergency Hotfix Flow

For critical production bugs that need immediate deployment:

```bash
git checkout main
git pull origin main
git checkout -b fix/critical-bug-description

# ... fix ...
git commit -m "fix(auth): patch null pointer in token refresh"
git push -u origin fix/critical-bug-description

# Open PR with "hotfix" label
gh pr create --title "fix: critical auth null pointer" --label hotfix --base main

# After merge, immediately deploy:
npm run deploy:vps:api  # or equivalent
```

Even hotfixes go through a branch. The PR review step is shortened (self-approve if solo), but the branch exists as an audit trail.
