# ADR-004: Docker Compose for All Deployments

**Status:** Accepted  
**Date:** 2026-01  
**Deciders:** Raphael (founder)

---

## Context

Suntinus needs to deploy multiple services (APIs, frontends, databases, caches) to a single VPS. The deployment options considered were:

- **Bare Node.js processes with PM2** — simple, low overhead, no container isolation
- **Docker Compose** — containerized, reproducible, no orchestration overhead
- **Kubernetes (k3s or managed)** — full orchestration, autoscaling, complex ops
- **Platform-as-a-Service (Render, Railway, Fly.io)** — managed hosting, higher cost, vendor lock-in

Key constraints:
- Single VPS, single engineer, pre-revenue stage
- Kubernetes is over-engineered for the current scale (< 1000 DAU per product)
- Reproducible builds are required — "works on my machine" failures are unacceptable
- CI/CD should push to GHCR and pull on VPS (image-based deploy, not rsync)

---

## Decision

**All Suntinus services are deployed via Docker Compose.** No Kubernetes. No PM2 for production services.

Deployment pattern:
1. Developer builds a Docker image locally or in CI
2. Image is pushed to GHCR (`ghcr.io/suntinus/<product>:latest`)
3. VPS pulls the image: `docker compose pull && docker compose up -d --force-recreate --no-deps <service>`

Each product has a `docker-compose.prod.yml` (or equivalent) stored in its repo. The holding-level compose file at `/opt/suntinus/docker-compose.prod.yml` on the VPS defines the full multi-product deployment.

---

## Consequences

**Positive:**
- Reproducible builds: the same image runs in dev and prod
- Easy rollback: `docker pull ghcr.io/suntinus/<product>:<previous-tag> && docker compose up -d`
- No Kubernetes learning curve or ops complexity
- Docker Compose is well-understood by Claude Code agents

**Negative:**
- No automatic failover or health-based restarts (must use `restart: unless-stopped`)
- Scaling horizontally requires manual load balancer configuration
- Docker image build times add latency to the deploy cycle

**Key conventions:**
- `restart: unless-stopped` on all production services
- `network_mode: host` for services that need direct access to other containers on the VPS (e.g., GapRadar API accessing `eventingon-mysql` on localhost)
- Health checks defined in compose for all API services
- Never use `ports:` when `network_mode: host` is set — the two are incompatible

**Port allocations (to avoid conflicts):**

| Service | Port |
|---------|------|
| Eventoando BFF | 3000 |
| Eventoando Auth API | 3001 |
| Eventoando Content API | 3002 |
| SUN Job API | 3002 (internal, same VPS, different bind) |
| ParcAI frontend | 3003 |
| GapRadar API | 3100 |
| MySQL | 3306 |
| Redis (Eventoando) | 6379 |
| Redis (GapRadar) | 6380 |
