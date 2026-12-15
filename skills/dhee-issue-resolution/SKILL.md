---
name: dhee-issue-resolution
description: >-
  Executes the gated Dhee LMS issue-resolution and PR review round workflow
  (read-only inspection, paired problem-explanation and solution-design docs,
  explicit numbered decisions, and approval gates before any code edits). Use
  when resolving a GitHub issue, bug report, or PR review round under
  ISSUE_RESOLUTION_RULE.md.
---

# Dhee Issue Resolution (Gated Workflow)

## Overview
Enforces a strict, decision-gated process so business logic, API contracts, tenant isolation, security rules, and file scope are explicitly approved before any code or configuration changes begin.

## Workflow

### Gate 1 — Read-Only System Inspection
- Understand the reported behavior, owning service, and architectural boundaries.
- Use Graphify/JCodeMunch first where available before broad source searches.
- Inspect routes, schemas, models, configs, consumers, tests, tenant isolation, and failure modes.
- Distinguish confirmed facts, assumptions, and unknowns.
- **Zero code, schema, API, or production config changes** during Gate 1.

### Gate 2 & Gate 4 — Paired Planning Artifacts (Single Proposal)
Prepare both planning documents together as one proposal (present both exact paths and scope, and get user approval once before creating either file):
1. **Problem Explanation** (`problem-explanation.md`) — written **issue-by-issue**, each material finding containing:
   - `Problem explanation` (evidence + affected code/config)
   - `Business logic impact` (rules, roles, tenants, state transitions, invariants)
   - `API behavior impact` (request/response, status/error codes, auth, side effects)
   - `Decision N — Explicit question`
   - `Possible choices` (numbered options with consequences)
   - `Recommended` (proposed choice and rationale)
2. **Solution Design** (`solution-design.md`) — preserves matching issue and decision numbering, explains alternatives/trade-offs, and records each decision's status as `Approved`, `Rejected`, or `Pending`.

### Gate 5–10 — Decision Gate & Implementation
- Do **not** modify business logic or code until every material decision is explicitly resolved and the user replies with standalone `approve` / `approved` for the exact implementation scope.
- Implement only the approved scope, update/add relevant tests, and run verification (`pytest`, `make lint`, `./deploy.sh test dev <service-name>`).
- If scope changes, pause and request approval again.

### Gate 11 — PR Review Round Workflow
When a PR receives `CHANGES_REQUESTED` or material reviewer concerns:
1. Create paired docs in `Documentation/issues/`:
   - `issue-<id>-pr-review-round<N>-problem-explanation.md`
   - `issue-<id>-pr-review-round<N>-solution-design.md`
2. Formulate numbered decisions for every material concern and obtain explicit approval before modifying code.

## Common Mistakes
- Writing a consolidated summary instead of issue-by-issue findings with numbered decisions.
- Asking for approval twice between creating the paired problem-explanation and solution-design docs when scope hasn't changed.
- Starting code edits before pending business/security/compatibility decisions are marked `Approved`.
