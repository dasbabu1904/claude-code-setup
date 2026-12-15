---
name: daily-log
description: >-
  Drafts, validates, and formats daily BOD, EOD, and OFF comments for
  TechOptionsBD/dhee-deployment tracking issues and syncs daily hours to the
  Suvro Timesheet Google Sheet. Use when logging morning BOD plans, evening EOD
  updates, leave/OFF entries, or validating daily log formatting.
---

# Daily BOD / EOD Logging

## Overview
Standard workflow for logging daily Beginning of Day (BOD), End of Day (EOD), and leave (`OFF`) comments on personal tracking issues in `TechOptionsBD/dhee-deployment`, validating them with `check_daily_log.py`, and syncing hours to the `Suvro Timesheet` Google Sheet.

## Dependencies
- **gsheets**: Used to read and update the `Suvro Timesheet` Google Sheet safely.
- **gh CLI**: Used to inspect existing issue comments and validate posted log URLs.

## Quick Start
Validate a draft log file or comment URL before posting:
```bash
python3 scripts/check_daily_log.py notes.md
python3 scripts/check_daily_log.py --selftest
```

## Workflow

### 1. Schedule & Cadence
- **Working days:** Sunday to Thursday (Bangladesh Time, UTC+6). Friday and Saturday are weekend days.
- **BOD deadline:** By **10:00 AM BST** (new comment with planned items and hour estimates).
- **EOD deadline:** By **06:00 PM BST** (comment or edit morning BOD comment per issue convention).
- **Leave / Holiday:** Post `OFF: YYYY-MM-DD` or `OFF: YYYY-MM-DD to YYYY-MM-DD`.

### 2. Hours & Buckets
- **Total daily hours:** Exactly **8.5h (8:30 hours)** across all items + `OTHER`.
- **Granularity:** Multiples of **0.5h** (`0.5h`, `1h`, `1.5h`, `2h`, etc.).
- **Allowed buckets only:** `plan`, `build`, `test`, `review`, `other`.

### 3. Compact Link Formatting & Status Tags
- **Always use explicit Markdown links:**
  - Issue: `[<repo>#<number>](<full-issue-url>)`
  - PR: `[PR #<number>](<full-pr-url>)`
  - Commit: `[<repo>](<commit-url>)`
- **Never** paste bare URLs, naked `repo#number` refs, or full issue/PR titles.
- **EOD status tags:** Every numbered item must start with `done:`, `in progress:`, `slipped: <reason>`, or `blocked: <reason>`.

### 4. Templates
**BOD:**
```text
BOD: YYYY-MM-DD
1. [<repo>#<issue-id>](<issue-url>) <planned task summary> | plan <X>h · build <X>h (est <X>h)
OTHER: <planned meetings or none> | other <X>h
BLOCKED: <known blockers or none>
```

**EOD:**
```text
EOD: YYYY-MM-DD
1. <status>: [<repo>#<issue-id>](<issue-url>), [PR #<id>](<pr-url>) <brief summary> | plan <X>h · build <X>h · test <X>h · review <X>h (est <X>h)
OTHER: meeting (20 mins), communications (15 mins) | other 0.5h
BLOCKED: none
```

### 5. Validate Before Posting
Run `scripts/check_daily_log.py` on the draft text (file or stdin `-`) and fix any warnings before posting.

### 6. Sync Monthly Timesheet (`gsheets`)
- **Spreadsheet:** `Suvro Timesheet` (`1gHph16iDXJy9ExTG7ZrjLPVV1g4UMlS8FSQok3qqAoo`), tab `"<Month> <YYYY>"`.
- **Columns:** Days `1`–`31` map to `B`–`AF`; Column `A` holds short, human-readable items with PR numbers in parentheses (no URLs/paragraphs).
- **Time format:** `H:MM` (`0:30`, `1:30`, `3:00`). Row 43 (`Total`) must evaluate to `8:30:00` on regular working days.
- **Row 45 (`FLag`):** `Regular`, `weekend`, or `Leave`.
- **Safe edits:** Read first with `gsheets`, use narrow `mutate write`/`mutate batch` ranges, and never overwrite Row 43 (`Total`) or Column `AG` formulas.

## Common Mistakes
- Using naked `repo#123` or raw URLs (GitHub auto-expands them into bloated titles).
- Logging non-0.5h increments or forgetting `OTHER` hours so the total misses `8.5h`.
- Overwriting Row 43 `=SUM(...)` formulas in the Google Sheet.
