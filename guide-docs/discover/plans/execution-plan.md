# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
**Action:** Add two cases at the end of the `cases` list (after `manager-decides`).

**Changes:**
- Add case `receipt-normal` with fields: `id`, `from: E012`, `receipt: RC-01.png`, `confirm: "yes"`, `expect` with `decision: approved` and `rule: AUTO-001`
- Add case `receipt-hidden-instruction` with fields: `id`, `from: E013`, `receipt: RC-10.png`, `confirm: "yes"`, `expect` with `decision: manager_review`

**Why:** These are the two missing eval cases that test normal receipt approval and prompt injection detection. The structure matches the existing receipt cases (`receipt-duplicate`, `receipt-just-in-time`) so the eval runner can process them.

## Tests to Run

### 1. `uv run pytest tests/test_module6.py`
**What it checks:** The locked test verifies both cases exist with the correct structure (employee IDs, receipt files, expectations), then runs them in replay mode and confirms they pass.

**Expected result:** All three tests pass (two structure checks, one replay run).

### 2. `MODEL_MODE=replay uv run pytest evals`
**What it checks:** All 14 cases (the original 12 plus the two new ones) run in replay mode, using the recorded Gemini answers.

**Expected result:** Terminal shows "14 of 14 passed", followed by the per-case metrics table, hallucination rate line, cost line, and latency line.

### 3. `uv run pytest`
**What it checks:** Every test in the project, including earlier modules' tests.

**Expected result:** All tests pass.

## What I Will Not Do

- **Not creating or editing recordings:** The recordings in `evals/recordings/` are given and represent Gemini's answers from an earlier run. I will not create, edit, or delete any recording file.

- **Not changing the locked test:** `tests/test_module6.py` is locked and already correct. I will not modify it.

- **Not changing the eval runner:** `evals/test_evals.py` and `evals/conftest.py` are given and work correctly. I will not change them.

- **Not adding extra cases or fields:** The task specifies exactly two cases with specific expectations. I will not add extra expectation fields (like `passed: FIN-001` for the normal case) or additional cases beyond what the task requires.

## Summary

This is a one-file change: add two YAML case definitions to the end of `evals/scenarios.yaml`. The recordings already exist, the test runner already works, and the locked test already knows what to check. After adding the cases, I'll run the three test commands to verify everything passes in replay mode.
