# Requirements: Module 4 — Decide Claim

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed claim is approved, refused, or needs manager review, using three financial rules in plain Python code that cannot be manipulated by AI-generated text.

## Functional Requirements

### FR1: FIN-001 Meal limit check
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the rules dictionary: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade has no known limit or the amount exceeds the limit, the claim goes to manager review (not approval).

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2,500 for grade 3 is approved. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2,501 goes to manager review. `test_the_limit_depends_on_the_grade` and `test_no_known_limit_for_the_grade_goes_to_the_manager` verify grade-specific limits and unknown grades.

### FR2: FIN-003 Deadline check
The expense date must be at most 30 calendar days before today (30 days old passes, 31 days old fails). Compare dates as `datetime.date` objects, not text. A claim past the deadline is refused with `decided_by` set to "FIN-003".

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` verify the boundary: 30 days passes, 31 days is refused.

### FR3: FIN-008 Duplicate check
A claim is a duplicate if an earlier claim has the same vendor and expense date. Vendor matching ignores capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start, so each check is a single lookup. If a duplicate is found, refuse with `decided_by` set to "FIN-008". Empty or whitespace-only vendors always pass the duplicate check (can't match without a real vendor).

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe  Aroma " on 2026-12-07 matches earlier "CAFE AROMA" on the same date. `test_same_vendor_on_another_day_is_not_a_duplicate` verifies different dates don't match.

### FR4: Decision priority
Check all three rules in order (FIN-001, FIN-003, FIN-008) and record every check. If FIN-008 fails, refuse with "FIN-008" even if FIN-003 also failed—duplicates take priority over late claims. If only FIN-003 fails, refuse with "FIN-003". If all three pass, approve with `decided_by` set to "AUTO-001". If FIN-001 fails (over limit or no known limit), return "manager_review" with empty `decided_by`.

**Test:** `test_a_duplicate_wins_over_the_deadline` verifies a claim that is both duplicate and late is refused with "FIN-008". `test_a_claim_that_passes_all_three_rules_is_approved` verifies all-pass returns "approved" with "AUTO-001".

### FR5: Check details
Return a `checks` list with three entries, one per rule, in order. Each check is a dictionary: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "₹2600 against limit ₹2500 for grade 3", "passed": False}`. The `checked` field must describe what was actually compared, using real values from the claim.

**Test:** `test_each_check_says_what_was_compared` verifies every check has `checked` and `passed` is a boolean.

## Guardrails

**G1: Pure function**  
`decide_claim()` has no AI call, no file read, no database query, and no clock access. Everything it needs arrives as arguments. This makes it impossible for AI-generated text (like "pre-approved" printed on a receipt) to influence the decision, because the function never sees the receipt text—it only sees the extracted facts (amount, vendor, date, grade).

**Code enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of `genai`, `Path`, `sqlite3`, or `datetime.datetime.now()`.

**G2: Safe defaults**  
Anything uncertain goes to manager review, never to approval. For example: a grade with no meal limit, an amount over the limit, or any unexpected condition. Only claims that clearly pass all three rules are approved.

**Code enforcement:** Return `"manager_review"` with empty `decided_by` for any FIN-001 failure. Only return `"approved"` when all three checks have `passed: True`.

**G3: Fraud detection priority**  
Duplicates (FIN-008) are caught before other refusals. If a claim is both a duplicate and past the deadline, refuse with "FIN-008", not "FIN-003". This ensures attempted duplicate submissions are always flagged for audit, even when they have other problems.

**Code enforcement:** Check FIN-008 last in the logic flow, and return its refusal immediately if it fails, overriding any earlier FIN-003 refusal.

## How Each Requirement Will Be Tested

1. **FIN-001:** Run `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

2. **FIN-003:** Run `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003`.

3. **FIN-008:** Run `test_a_duplicate_is_refused_by_fin_008` and `test_same_vendor_on_another_day_is_not_a_duplicate`.

4. **Decision priority:** Run `test_a_duplicate_wins_over_the_deadline` and `test_a_claim_that_passes_all_three_rules_is_approved`.

5. **Check details:** Run `test_each_check_says_what_was_compared`.

6. **Full suite:** `uv run pytest tests/test_module4.py` must pass all 12 tests.

7. **Integration:** File RC-14.png as E012, verify it's approved with AUTO-001.

8. **No regression:** `uv run pytest` must still pass earlier modules' tests.

9. **Code quality:** `uv run check.py` must pass (no long lines, no style issues).
