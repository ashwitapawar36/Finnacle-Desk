# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` — Fill in `decide_claim()` function
Replace the `raise NotImplementedError` with the implementation of the three rules:
- Parse the expense date from string to `datetime.date`
- Build a set of normalized (vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: meal limit for the grade
- Check FIN-003: deadline (30 days old passes, 31 fails)
- Check FIN-008: duplicate check using the pre-built set
- Determine decision and decided_by based on which checks passed
- Return the result dictionary with decision, decided_by, and checks list

## Tests to Write

No new test files needed. The module provides `tests/test_module4.py` with 12 locked tests that fully cover the requirements.

## Tests to Run

1. `uv run pytest tests/test_module4.py` — verify all 12 tests pass
2. `uv run pytest` — verify no regression in earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — verify integration (approved with AUTO-001)
4. `uv run check.py` — verify code quality (line length, style)

## What We Will Not Do

- Change any given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Modify the locked test file `tests/test_module4.py`
- Add validation for negative amounts, invalid dates, or other input checks (the contract says earlier modules guarantee valid inputs)
- Add extra features like logging, caching, or optimization beyond what the requirements specify
- Create additional helper functions outside `claim_rules.py` (keep it self-contained)
