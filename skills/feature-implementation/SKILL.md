---
name: feature-implementation
description: >-
  Executes a gated workflow for implementing new features in Dhee LMS
  (read-only discovery, paired feature-spec and feature-design docs, explicit
  numbered decisions, phased implementation, and approval gates before any code
  edits). Use when implementing a new feature issue or enhancement rather than
  diagnosing a bug report.
---

# Dhee Feature Implementation (Gated Workflow)

## Overview
Enforces a decision-gated, spec-first process for new features so scope,
acceptance criteria, API contracts, data models, tenant isolation, security
rules, and test plans are explicitly approved before any code or configuration
changes begin.

Use `issue-resolution` for bugs, defects, and PR review rounds. Use this skill
for new features and enhancements.

## Workflow

### Gate 1 — Discovery & Context (Read-Only)
- Read the feature issue/request and extract stated goals and acceptance criteria.
- Confirm the **full picture** with the developer before drafting specs or design:
  - User story: who uses it, why, and the expected outcome.
  - End-to-end flow: step-by-step behavior (happy path, error/edge cases, state changes).
  - Exact scope: what the feature **must do** and what is **out of scope**.
  - **Services in scope**: explicitly confirm every service/repo involved (and which are untouched).
- Use Graphify/JCodeMunch first where available before broad source searches.
- Identify owning service(s), reusable utilities, existing conventions, and integration boundaries.
- Note multi-tenant, RBAC/security, database, event/outbox, and cross-service impacts.
- Distinguish confirmed facts, assumptions, and open questions.
- **Zero code, schema, API, or production config changes** during Gate 1.

### Gate 2 — Paired Planning Docs (Single Proposal)
Propose both files together and obtain approval once before creating either:
1. **Feature Spec** (`Documentation/features/feature-<id>-spec.md`) — *What we're building*:
   - Goal & user value
   - Confirmed user story, end-to-end flow & acceptance criteria
   - In-scope / out-of-scope (including **services in scope**)
   - Functional rules, edge cases, tenant & RBAC rules
   - Numbered open decisions (`Decision N` — question, choices with consequences, recommendation)
2. **Feature Design** (`Documentation/features/feature-<id>-design.md`) — *How we're building it*:
   - Architecture & service ownership (including events/outbox if cross-service)
   - Data model & migration plan (indexes, constraints, rollback safety)
   - API contract (endpoints, request/response schemas, status/error codes)
   - Security, performance, and compatibility notes
   - Phased implementation plan & test plan (unit / integration / e2e)
   - Decision log matching `spec.md` (`Approved`, `Rejected`, or `Pending`)

### Gate 3 — Decision & Scope Approval
- Resolve every numbered decision in `spec.md` / `design.md`.
- Do **not** modify business logic or code until the user replies with standalone
  `approve` / `approved` for the exact implementation scope.

### Gate 4 — Phased Implementation
- Implement only the approved scope in clear phases (e.g., DB migration → service/domain → API → frontend → tests).
- Follow existing service architecture, conventions, and multi-tenant patterns.
- If scope changes, pause and request approval again.

### Gate 5 — Verification
- Add or update relevant automated tests (unit, integration, edge cases).
- Run service tests using the deployment script:
  - `./deploy.sh test dev <service-name> --unit`
  - `./deploy.sh test dev <service-name> --integration`
  - `./deploy.sh test dev <service-name> --all`
- **Do NOT** fall back to running `pytest` directly in a local Python `venv`. If `./deploy.sh test` fails due to environment, permissions, or tooling issues, stop and ask the user to run the exact command.

### Gate 6 — Summary & Handoff
- Summarize changes made, migration/rollout notes, and test results.
- Suggest a Conventional Commit message (do not commit or push without explicit permission).

## Common Mistakes
- Using bug-report framing ("problem explanation") instead of spec + acceptance criteria.
- Writing code before every material decision is marked `Approved` and scope is approved.
- Silently falling back to a local Python `venv` when `./deploy.sh test` fails.
