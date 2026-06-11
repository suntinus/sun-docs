# ADR-003: MySQL Shared Database per VPS

**Status:** Accepted  
**Date:** 2026-01  
**Deciders:** Raphael (founder)

---

## Context

Suntinus runs all products on a single VPS (Hostinger, 187.77.56.120). Each product needs a relational database. The options were:

- **One MySQL container per product** — full isolation, higher memory cost
- **One shared MySQL container, one database per product** — shared process, logical isolation
- **PostgreSQL instead of MySQL** — more features (JSONB, full-text), different ecosystem
- **PlanetScale / managed DB** — removes ops burden, adds cost and latency

Key constraints:
- VPS has limited RAM — running 4+ database containers is expensive
- Solo engineer — minimizing the number of moving parts is critical
- All products use Prisma or TypeORM which support both MySQL and PostgreSQL equally well
- Hostinger VPS has MySQL tooling available; no managed DB budget at pre-revenue stage

---

## Decision

**One shared MySQL 8 container (`eventingon-mysql`) with a separate database per product.**

Each product gets:
- Its own database (e.g., `eventoando`, `gapradar`, `parcai`)
- Its own MySQL user with `GRANT ALL` on only its database
- Its own `DATABASE_URL` environment variable pointing to its database

```
MySQL container: eventingon-mysql (port 3306)
├── database: eventoando  (user: eventoando)
├── database: gapradar    (user: gapradar)
└── database: parcai      (user: parcai)
```

**PostgreSQL is explicitly rejected.** The VPS runs MySQL. Adding a second DB engine doubles ops surface area. MySQL 8 provides adequate JSON support, full-text search, and window functions for all current use cases.

---

## Consequences

**Positive:**
- Single container to maintain, monitor, and back up
- Significantly lower RAM footprint (one process vs. four)
- Logical isolation via separate databases and users prevents cross-product access
- All Suntinus engineers (and agents) work with one mental model for DB operations

**Negative:**
- A MySQL crash or resource spike affects all products simultaneously
- One large `mysqldump` backup captures all products — restoring a single product requires filtering
- Noisy-neighbor risk: a heavy query in one product can degrade MySQL performance for others

**Mitigations:**
- Separate MySQL users prevent accidental cross-product queries
- Individual database backups can be scripted with `mysqldump --databases <name>`
- Connection pool limits per product service prevent one product from exhausting all MySQL connections

**Critical rule for all agents:**
> `provider = "mysql"` in all Prisma schemas. Never `"postgresql"`. Changing this would require re-provisioning the database from scratch.
