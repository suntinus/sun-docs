# ADR-002: NestJS as Primary Backend Framework

**Status:** Accepted  
**Date:** 2026-01  
**Deciders:** Raphael (founder)

---

## Context

Three of the four Suntinus products require a backend API. The options considered were:

- **Express.js** — minimal, flexible, widely used
- **Fastify** — performance-focused, good TypeScript support
- **NestJS** — opinionated, modular, built on TypeScript and decorators
- **Next.js API routes** — convenient for ParcAI which already uses Next.js frontend

Key constraints:
- Solo engineer — convention over configuration reduces decision fatigue
- All backends must work well with TypeORM or Prisma for MySQL
- Strong TypeScript support is mandatory
- Code must be maintainable by AI agents (Claude Code) which benefit from clear structure

---

## Decision

**NestJS is the primary backend framework for all dedicated API services.**

ParcAI uses Next.js API routes for BFF endpoints (colocation with the frontend) but NestJS for its dedicated NestJS service layer where separation is warranted.

---

## Consequences

**Positive:**
- Consistent module/controller/service/DTO structure across all products
- Decorators (`@Get`, `@Post`, `@Public`, `@Body`) make intent explicit and easy for agents to read
- Built-in dependency injection reduces boilerplate for testing and composition
- First-class TypeORM and Prisma integration
- `@nestjs/swagger` provides automatic OpenAPI spec generation from DTOs

**Negative:**
- Heavier startup time and memory footprint compared to Express/Fastify
- Decorator-heavy code can be verbose for simple CRUD endpoints
- Opinionated structure means agents must understand NestJS conventions to contribute effectively

**Key conventions established by this decision:**
- New entities must be registered in the relevant module's `TypeOrmModule.forFeature([...])`
- Public endpoints require the `@Public()` decorator (auth guard is global by default)
- API responses always follow `{ data, total?, metadata? }` shape
- Module boundaries are strict — cross-module access goes through exported services, not direct entity access
