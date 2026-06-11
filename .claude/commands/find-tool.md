# /find-tool

Find the right SUN MCP tool for a given task.

## Usage

```
/find-tool <what you want to do>
```

## Examples

```
/find-tool get company context
/find-tool list active gaps for parcai
/find-tool merge two memory files
/find-tool trigger a gap scan job
/find-tool get cto persona
```

## How it works

This command searches the MCP tool list in `docs/mcp-server.md` and returns the best matching tool with its parameters and a ready-to-use example call.

## Quick reference

| I want to... | Use tool |
|-------------|----------|
| Get company overview | `suntinus_context` |
| Get daily/weekly status | `sun_briefing` |
| Get context for one product | `product_context` |
| See active GAPs | `active_gaps` |
| Enrich a prompt with company context | `prepare_prompt` |
| Process inbox items | `drain` |
| Merge memory documents | `memoforge_merge` |
| Get CEO/CTO/founder perspective | `persona_context` |
| See all personas | `list_personas` |
| Analyze a new idea | `refine_idea` |

## Trigger job actions

For job automation (gap-scan, gap-refine, etc.), use the Job API directly:
```bash
curl -X POST http://localhost:3002/jobs/gap-scan
```

See `docs/job-api.md` for the full list.
