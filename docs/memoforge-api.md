# MemoForge API

MemoForge is a NestJS service that handles memory document merging and processing. It runs at `http://localhost:3001/memoforge` (internal only).

Its primary use case is keeping memory files (`CLAUDE.md`, `TASKS.md`, status docs) consistent across repos without manual copy-paste. It can append new content, replace stale sections, or perform an intelligent merge that deduplicates and structures content.

> **Internal only.** This API is never exposed publicly.

---

## Base URL

```
http://localhost:3001/memoforge
```

---

## Endpoints

### POST /memoforge/merge

Merges a source document into a target document. The operation mode controls how content is combined.

**Request:**
```http
POST /memoforge/merge
Content-Type: application/json
```

**Request body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | yes | Path to the source document (relative to repo root or absolute) |
| `target` | string | yes | Path to the target document to write into |
| `mode` | string | yes | One of `"append"`, `"replace"`, `"merge"` |

**Modes:**

| Mode | Behavior |
|------|----------|
| `append` | Adds source content to the end of the target file. Does not deduplicate. |
| `replace` | Overwrites the target file completely with source content. |
| `merge` | Intelligent merge: deduplicates sections by heading, preserves newer content, resolves structural conflicts using LLM assistance. |

**Example — append new notes to TASKS.md:**
```json
{
  "source": "sun/docs/intake/NOTES.md",
  "target": "sun/TASKS.md",
  "mode": "append"
}
```

**Response `200 OK`:**
```json
{
  "merged": true,
  "linesAdded": 12,
  "output": "sun/TASKS.md"
}
```

**Example — smart merge of two CLAUDE.md files:**
```json
{
  "source": "parcai/.claude/CLAUDE.md",
  "target": "sun/memory/parcai-context.md",
  "mode": "merge"
}
```

**Response `200 OK`:**
```json
{
  "merged": true,
  "linesAdded": 34,
  "linesRemoved": 8,
  "deduplicatedSections": ["Stack", "Regras Absolutas"],
  "output": "sun/memory/parcai-context.md"
}
```

**Response `400 Bad Request`** (invalid mode):
```json
{
  "error": "Invalid mode 'upsert'. Valid modes: append, replace, merge"
}
```

**Response `404 Not Found`** (source or target not found):
```json
{
  "error": "Source file not found: sun/docs/intake/NOTES.md"
}
```

**Response `409 Conflict`** (merge conflict that could not be auto-resolved):
```json
{
  "error": "MERGE_CONFLICT",
  "message": "Could not auto-resolve conflict in section '## Stack'. Use dry-run to inspect, then resolve manually.",
  "conflictingSection": "## Stack"
}
```

---

### POST /memoforge/dry-run

Previews a merge without writing any files. Returns a diff-style preview of what would change. Use this to validate a merge before committing to it.

**Request:**
```http
POST /memoforge/dry-run
Content-Type: application/json
```

**Request body:** Same as `/memoforge/merge`.

**Example:**
```json
{
  "source": "sun/docs/intake/NOTES.md",
  "target": "sun/TASKS.md",
  "mode": "append"
}
```

**Response `200 OK`:**
```json
{
  "preview": "+ ## New Task — Review GapRadar pricing page\n+ - [ ] Confirm Stripe webhook is firing on plan upgrade\n+ - [ ] Verify email confirmation is sent\n",
  "linesAdded": 3,
  "linesRemoved": 0,
  "willWrite": false
}
```

The `preview` field uses a unified diff format: `+` for lines that would be added, `-` for lines that would be removed, and no prefix for context lines.

---

## Common Workflows

### Sync intake notes into TASKS.md

```bash
# Preview first
curl -s -X POST http://localhost:3001/memoforge/dry-run \
  -H "Content-Type: application/json" \
  -d '{"source":"sun/docs/intake/NOTES.md","target":"sun/TASKS.md","mode":"append"}' \
  | jq '.preview'

# Apply if preview looks good
curl -s -X POST http://localhost:3001/memoforge/merge \
  -H "Content-Type: application/json" \
  -d '{"source":"sun/docs/intake/NOTES.md","target":"sun/TASKS.md","mode":"append"}' \
  | jq .
```

### Keep product context files up to date

```bash
# Merge latest ParcAI CLAUDE.md into SUN memory
curl -s -X POST http://localhost:3001/memoforge/merge \
  -H "Content-Type: application/json" \
  -d '{
    "source": "parcai/.claude/CLAUDE.md",
    "target": "sun/memory/parcai-context.md",
    "mode": "merge"
  }' | jq .
```

### Replace a stale status file

```bash
curl -s -X POST http://localhost:3001/memoforge/merge \
  -H "Content-Type: application/json" \
  -d '{
    "source": "parcai/docs/ESTADO_ATUAL.md",
    "target": "sun/memory/parcai-status.md",
    "mode": "replace"
  }' | jq .
```

---

## Notes

- MemoForge uses the `merge` mode for LLM-assisted deduplication when sections have conflicting content. This requires the LiteLLM gateway to be reachable.
- For `append` and `replace`, no LLM is involved — these are pure file operations and always succeed if paths are valid.
- File paths are resolved relative to the working directory of the MemoForge process (typically the `sun` repo root). Absolute paths are also accepted.
