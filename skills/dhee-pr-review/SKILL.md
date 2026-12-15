---
name: dhee-pr-review
description: >-
  Guides Dhee LMS pull request preparation, rebasing onto the target branch,
  deliberate conflict resolution, feature-only diff inspection, and evidence-based
  PR reviews via gh CLI. Use when preparing a PR, rebasing a branch, resolving
  merge conflicts, or reviewing a pull request.
---

# Dhee PR Review & Merge Preparation

## Overview
Standard workflow for preparing, rebasing, verifying, and reviewing Dhee LMS pull requests without losing commits, bypassing conflicts, or missing security/tenant checks.

## Dependencies
- **gh CLI**: Used to inspect PRs, review comments, and issues (`gh pr view`, `gh issue view`).
- **dhee-issue-resolution** (when a PR receives `CHANGES_REQUESTED` or material review feedback): Treat each review round as a gated issue-resolution cycle.

## Workflow

### 1. Start with a Clean Branch
```bash
git status --short --branch
git fetch origin
git pull origin
```
- Confirm the branch tracks the expected remote branch and matches `dhee-deployment/repos/<environment>.conf` (do not assume `master`).
- Stop if unrelated uncommitted changes exist or if local and upstream have diverged unexpectedly.

### 2. Rebase onto the Target Branch
```bash
git rebase <target-branch>
```
- After rebasing, divergence from the remote feature branch is expected. Never run `git pull` to merge old remote history back into a rebased branch.

### 3. Resolve Conflicts Deliberately
For every conflicted file:
1. Inspect both sides (`git diff -- <conflicted-file>`).
2. Understand the business and security intent of both changes and preserve compatible behavior.
3. Never resolve conflicts by blindly choosing `ours` or `theirs`.
4. If multiple technically valid resolutions could change behavior, stop and ask the user.
5. Check for syntax errors and conflict markers before `git add <file>` and `git rebase --continue`.

### 4. Inspect Feature-Only Diff & Range-Diff
Review only the feature changes against `<target-branch>`:
```bash
git diff --stat <target-branch>...HEAD
git diff --name-status <target-branch>...HEAD
git diff --check <target-branch>...HEAD
git log --oneline <target-branch>..HEAD
git range-diff <target-branch> <old-head> HEAD
```

### 5. Evidence-Based PR Review Checklist
When reviewing a PR, report:
- What changed and its intended purpose.
- Impact on affected components, APIs, tenants, and users.
- Security vulnerabilities (auth, tenant isolation, validation), regressions, correctness issues, and test gaps.
- Recommended changes before merging, prioritized by severity.
- Open decisions, trade-offs, and assumptions.

### 6. Commit & Push Policy
- Never create, amend, or rewrite commits without explicit user permission.
- Never push — the user handles all pushes (including `--force-with-lease` after rebases).

## Common Mistakes
- Running `git pull` after a rebase instead of keeping linear history for the user to push.
- Resolving conflicts with `ours`/`theirs` without checking business or tenant-isolation impact.
- Reviewing `git diff <branch>` instead of `<target-branch>...HEAD` (three-dot feature-only diff).
