# Code Generation Plan: Module 4

## Steps to implement `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Import `datetime` at the top of the file for date parsing and comparison

- [x] **Step 2:** Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` object using `datetime.date.fromisoformat()`

- [x] **Step 3:** Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup. Normalize each vendor by: stripping whitespace, lowercasing, and collapsing internal spaces with `" ".join(vendor.split())`

- [x] **Step 4:** Initialize an empty `checks` list to record all three rule checks

- [x] **Step 5:** Implement FIN-001 check — meal limit for grade:
  - Get the meal limit for `claim["grade"]` from `rules["meal_limit"]`
  - If the grade has no limit in the dictionary, record check as failed
  - Otherwise compare `claim["amount"]` against the limit (at or under passes)
  - Append check dict to `checks` with rule_id "FIN-001", name "Meal limit for grade", checked showing the comparison, and passed boolean

- [x] **Step 6:** Implement FIN-003 check — 30-day deadline:
  - Calculate age in days: `(today - expense_date).days`
  - Check if age <= 30 (passes) or > 30 (fails)
  - Append check dict to `checks` with rule_id "FIN-003", name "Submission deadline", checked showing the age and limit, and passed boolean

- [x] **Step 7:** Implement FIN-008 check — duplicate detection:
  - Normalize the claim's vendor the same way as in step 3
  - If vendor is empty after normalization, the check passes (can't be duplicate without a vendor)
  - Otherwise check if (normalized_vendor, expense_date) is in the set from step 3
  - Append check dict to `checks` with rule_id "FIN-008", name "Duplicate claim", checked showing what was compared, and passed boolean

- [x] **Step 8:** Determine the decision and decided_by:
  - If FIN-008 failed (duplicate): return "refused" with decided_by "FIN-008"
  - Else if FIN-003 failed (past deadline): return "refused" with decided_by "FIN-003"
  - Else if FIN-001 failed (over limit or no limit): return "manager_review" with decided_by ""
  - Else all three passed: return "approved" with decided_by "AUTO-001"

- [x] **Step 9:** Return the result dictionary with keys: "decision", "decided_by", "checks"

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass

- [x] **Step 11:** Run `uv run pytest` and verify no regression in earlier modules

- [x] **Step 12:** Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify approved with AUTO-001

- [x] **Step 13:** Run `uv run check.py` and verify all checks pass
