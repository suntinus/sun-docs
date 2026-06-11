# Job API

The Job API is a lightweight REST API that runs at `http://localhost:3002` (internal only). It exposes a small set of named jobs for gap automation and provides a simple trigger-and-poll interface.

> **Internal only.** This API is never exposed publicly. It binds to `localhost:3002` on the VPS.

---

## Base URL

```
http://localhost:3002
```

---

## Endpoints

### GET /health

Health check. Returns immediately with server status.

**Request:**
```http
GET /health
```

**Response `200 OK`:**
```json
{
  "status": "ok",
  "uptime": 3842
}
```

`uptime` is seconds since the process started.

---

### GET /jobs

List all jobs with their current status and schedule information.

**Request:**
```http
GET /jobs
```

**Response `200 OK`:**
```json
[
  {
    "name": "gap-scan",
    "status": "idle",
    "lastRun": "2026-06-11T06:00:00Z",
    "nextRun": "2026-06-12T06:00:00Z"
  },
  {
    "name": "gap-refine",
    "status": "idle",
    "lastRun": "2026-06-10T18:00:00Z",
    "nextRun": null
  },
  {
    "name": "gap-run",
    "status": "running",
    "lastRun": "2026-06-11T09:45:00Z",
    "nextRun": null
  },
  {
    "name": "gap-audit",
    "status": "idle",
    "lastRun": "2026-06-09T12:00:00Z",
    "nextRun": null
  },
  {
    "name": "gap-full",
    "status": "idle",
    "lastRun": "2026-06-08T00:00:00Z",
    "nextRun": null
  },
  {
    "name": "gap-test",
    "status": "idle",
    "lastRun": null,
    "nextRun": null
  }
]
```

---

### POST /jobs/:name

Trigger a job by name. Returns immediately with a job ID that can be used to poll status.

**Request:**
```http
POST /jobs/gap-scan
```

**Response `202 Accepted`:**
```json
{
  "jobId": "uuid-example-123",
  "status": "started",
  "name": "gap-scan",
  "startedAt": "2026-06-11T10:30:00Z"
}
```

**Response `404 Not Found`** (invalid job name):
```json
{
  "error": "Job 'unknown-job' not found",
  "available": ["gap-scan", "gap-refine", "gap-run", "gap-audit", "gap-full", "gap-test"]
}
```

**Response `409 Conflict`** (job already running):
```json
{
  "error": "Job 'gap-scan' is already running",
  "runningJobId": "uuid-example-456"
}
```

---

### GET /jobs/:id/status

Poll the status of a running or completed job.

**Request:**
```http
GET /jobs/uuid-example-123/status
```

**Response `200 OK` — running:**
```json
{
  "jobId": "uuid-example-123",
  "name": "gap-scan",
  "status": "running",
  "startedAt": "2026-06-11T10:30:00Z",
  "elapsed": 12
}
```

**Response `200 OK` — completed:**
```json
{
  "jobId": "uuid-example-123",
  "name": "gap-scan",
  "status": "completed",
  "startedAt": "2026-06-11T10:30:00Z",
  "completedAt": "2026-06-11T10:30:45Z",
  "elapsed": 45,
  "result": {
    "newGapsFound": 2,
    "gapsUpdated": 1,
    "reposScanned": ["eventoando", "parcai", "gapradar"]
  }
}
```

**Response `200 OK` — failed:**
```json
{
  "jobId": "uuid-example-123",
  "name": "gap-scan",
  "status": "failed",
  "startedAt": "2026-06-11T10:30:00Z",
  "failedAt": "2026-06-11T10:30:08Z",
  "error": "Could not access repo: permission denied reading parcai/docs/gaps/"
}
```

**Response `404 Not Found`** (job ID not found or expired):
```json
{
  "error": "Job 'uuid-example-999' not found. Jobs expire after 24 hours."
}
```

---

## Available Jobs

### `gap-scan`

Scans all product repos for new or updated gap documents. Compares file modification times against the last scan and flags new or changed GAPs for review.

**Typical duration:** 10–30 seconds  
**Side effects:** Updates `sun/docs/gaps/GAPS.md` with newly detected gaps.

---

### `gap-refine`

Reads raw or draft GAP documents and applies the EO-GAPS standard template. Fills in missing sections (KPIs, BDD scenarios, dependencies) using LLM assistance.

**Typical duration:** 30–120 seconds (LLM calls)  
**Side effects:** Writes back to gap documents in `docs/gaps/active/`.

---

### `gap-run`

Executes the next pending implementation step for a specified GAP. This is the most powerful job — it can write code, create branches, and open PRs. Always verify output before merging.

**Typical duration:** 1–10 minutes  
**Side effects:** May create branches, write files, and open GitHub PRs.

---

### `gap-audit`

Audits completed GAPs against the definition-of-done checklist: EO-DONE criteria, docs updated, no regressions in CI. Marks gaps as fully closed or flags remaining items.

**Typical duration:** 20–60 seconds  
**Side effects:** Updates gap status in `GAPS.md`.

---

### `gap-full`

Runs the full pipeline in sequence: `gap-scan` → `gap-refine` → `gap-audit`. Useful for a scheduled daily run.

**Typical duration:** 2–5 minutes  
**Side effects:** All of the above combined.

---

### `gap-test`

Dry run of `gap-scan`. Reads repos and reports what would be detected, but makes **no changes** to any file. Use this to validate connectivity and repo access without side effects.

**Typical duration:** 5–15 seconds  
**Side effects:** None.

---

## Polling Pattern

Jobs are asynchronous. The recommended pattern is to trigger, then poll until the status is no longer `"running"`. A 30-second timeout is reasonable for most jobs.

```bash
#!/bin/bash
# Trigger
RESPONSE=$(curl -s -X POST http://localhost:3002/jobs/gap-scan)
JOB_ID=$(echo "$RESPONSE" | jq -r '.jobId')
echo "Started job: $JOB_ID"

# Poll
for i in $(seq 1 60); do
  STATUS_RESP=$(curl -s "http://localhost:3002/jobs/$JOB_ID/status")
  STATUS=$(echo "$STATUS_RESP" | jq -r '.status')
  echo "[$i] status: $STATUS"
  
  if [ "$STATUS" != "running" ]; then
    echo "Final response:"
    echo "$STATUS_RESP" | jq .
    break
  fi
  
  sleep 1
done
```

Or in JavaScript:

```javascript
async function runJobAndWait(jobName, timeoutMs = 30000) {
  const { jobId } = await fetch(`http://localhost:3002/jobs/${jobName}`, {
    method: 'POST',
  }).then(r => r.json());

  const deadline = Date.now() + timeoutMs;

  while (Date.now() < deadline) {
    const result = await fetch(`http://localhost:3002/jobs/${jobId}/status`).then(r => r.json());
    if (result.status !== 'running') return result;
    await new Promise(r => setTimeout(r, 1000));
  }

  throw new Error(`Job ${jobName} (${jobId}) timed out after ${timeoutMs}ms`);
}

// Usage
const result = await runJobAndWait('gap-scan');
console.log(result);
```
