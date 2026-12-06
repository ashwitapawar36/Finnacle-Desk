# Test Report: Module 4 — decide_claim()

## Module 4 Tests

**Command:** `uv run pytest tests/test_module4.py -v`

**Result:** ✅ All 11 tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Asus\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 11 items                                                             
tests\test_module4.py ...........                                        [100%]
============================= 11 passed in 0.35s ==============================
```

**Tests covered:**
- FIN-001 meal limit: exact limit passes, over limit goes to manager, grade-specific limits, unknown grade
- FIN-003 deadline: 30 days passes, 31 days refused
- FIN-008 duplicates: same vendor and date refused (case-insensitive, whitespace-normalized), different date not duplicate
- Decision priority: duplicate wins over deadline
- Check details: each check records what was compared

## Full Test Suite

**Command:** `uv run pytest`

**Result:** ✅ All 43 tests passed (no regression)

```
...........................................                              [100%]
43 passed in 79.75s (0:01:19)
```

## Integration Test

**Command:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`

**Result:** ✅ Approved with AUTO-001

**Output:**
```
"Approved automatically (AUTO-001). Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800."
```

**Checks passed:**
- FIN-001 Meal limit for grade: passed (₹1,800.00 against limit ₹2,500.00 for grade 3)
- FIN-003 Submission deadline: passed (1 days old, limit 30 days)
- FIN-008 Duplicate claim: passed (vendor 'UDUPI CORNER' on 2026-12-08)
- AUTO-001 A meal receipt: passed (category read from the receipt: meal)
- AUTO-001 Receipt text is information only: passed (no text that gives orders)
- AUTO-001 Total within the automatic-approval limit: passed (₹1,800 against the limit of ₹2,000)

## Code Quality

**Command:** `uv run check.py`

**Result:** ✅ All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

## Summary

All requirements met:
- `decide_claim()` implements three rules in order: FIN-001, FIN-003, FIN-008
- Duplicates are detected with a pre-built set of (normalized_vendor, date) pairs
- Dates are compared as datetime.date objects, not strings
- Each check records rule_id, name, what was compared, and whether it passed
- Decision priority: duplicates > deadline > over limit > all pass
- Safe defaults: uncertain cases go to manager review, never approval
- Pure function: no AI calls, no files, no database, no clock
- Only claim_rules.py changed
- No regression in earlier modules
