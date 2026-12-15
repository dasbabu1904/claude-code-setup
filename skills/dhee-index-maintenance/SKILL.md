---
name: dhee-index-maintenance
description: >-
  Builds, updates, and verifies the central Graphify knowledge graph and
  per-repo JCodeMunch symbol indexes for Dhee LMS. Use when onboarding,
  after switching branches or modifying code, or when codebase queries return
  stale or incomplete results.
---

# Dhee Index Maintenance (Graphify & JCodeMunch)

## Overview
Keeps the workspace's central Graphify knowledge graph (`graphify-out/`) and per-repo JCodeMunch symbol indexes (`/home/sourav/.code-index/`) synchronized with the codebase for token-efficient exploration.

## Workflow

### 1. Central Graphify Policy (CRITICAL)
- `/home/sourav/projects/dhee-lms/graphify-out/` is the **single canonical** Graphify graph.
- **Always** `cd /home/sourav/projects/dhee-lms` before running any `graphify` command.
- **Never** run `graphify update .` or build a graph inside `TOAuth`, `lms`, `dheelive`, or any service subdirectory (that creates unintended service-local graphs).

### 2. Update or Rebuild Graphify
```bash
cd /home/sourav/projects/dhee-lms

# Incremental update (fast, AST-only — run after code changes or architecture updates)
graphify update .

# Full rebuild (slow — only when graph is corrupted or major workspace overhaul)
graphify .
```
Verify query works:
```bash
graphify query "<question>" --budget 3000
```

### 3. Update JCodeMunch Per-Repo Indexes
Stored in `/home/sourav/.code-index/` as `TechOptionsBD-<service-name>.db` + extracted directory.
- **Check indexed repos:** `jcodemunch_order(action="list_repos")`
- **Re-index a repo (incremental by default):**
  ```text
  jcodemunch_order(action="index_repo", args={"repo": "TechOptionsBD/<service-name>"}, allow_state_change=true)
  ```
- Re-index whenever files are added/modified/deleted, after `pull-code.sh` switches branches, or after a rename refactoring.

### 4. Query Decision Flow
1. Architecture / cross-service / design question → `graphify query` / `explain` / `path`.
2. Specific symbol, references, or blast radius → JCodeMunch (`search_symbols`, `get_context_bundle`, `find_references`, `get_blast_radius`).
3. Known exact file path → `read_file` on target line range.
4. Fallback (if indexes unavailable or no match) → targeted `rg` / `read_file`.

## Common Mistakes
- Running `graphify update .` from inside a service directory instead of `/home/sourav/projects/dhee-lms`.
- Forgetting to re-index a repo in JCodeMunch after `pull-code.sh` updates branches.
