# Execution Plan - Module 1: The Gemini Call

## Overview
This module has one deliverable: implement the body of `call_gemini()` in `gemini_client.py`. All other files remain unchanged.

## Files to Change

### 1. `gemini_client.py`
**Current state:** The function raises `NotImplementedError`. The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are already in place.

**Changes:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Add retry logic using tenacity's `Retrying` class (or equivalent approach that keeps the `@traceable` decorator intact)
- Create a Gemini client with the API key from environment
- Call `client.models.generate_content()` with the required parameters
- Extract the reply text (or empty string if none)
- Extract token counts from `usage_metadata`
- Measure total duration from start to finish
- Return dictionary with `"reply"`, `"usage_metadata"`, and `"duration"`
- Catch all exceptions during retry attempts, raise `GeminiAPIError` after 3 failed attempts

**Lines affected:** Approximately lines 32-34 (the function body only)

## Files That Will Not Change

The following files are given and locked - we will not modify them:
- `handler.py` - already handles the `GeminiAPIError` and formats responses
- `main.py` - FastAPI server routes
- `ask.py` - CLI command for testing
- `check.py` - validation script
- `ui/` - chat page frontend
- `tests/test_module1.py` - locked test file
- `tests/conftest.py` - test fixtures
- `pyproject.toml` - dependencies and versions
- `.env` - environment variables and API keys

## Tests to Run

### Unit Tests
**Command:** `uv run pytest tests/test_module1.py`

**Expected results:**
- `test_it_returns_the_answer` - PASS
- `test_it_returns_the_real_token_counts` - PASS
- `test_it_sends_the_question_and_the_instruction` - PASS
- `test_it_reports_how_long_the_call_took` - PASS
- `test_a_failure_is_retried` - PASS
- `test_it_gives_up_after_three_attempts` - PASS
- `test_live_gemini_answers` - SKIPPED (requires RUN_LIVE=1)

**Coverage:** These tests use a fake Gemini client, so no API key is needed for unit tests.

### Integration Test (CLI)
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Expected results:**
- Prints a reply from Gemini
- Shows usage statistics with real token counts > 0
- No errors or exceptions

### Validation Script
**Command:** `uv run check.py`

**Expected results:**
- All 7 checks PASS
- Specifically: "Gemini API" check will call `call_gemini()` with a test question and verify it returns a reply

## What We Will Not Do

As specified in the requirements, this module has one narrow scope:
- We will not add logging beyond what's already configured
- We will not modify the `@traceable` decorator or add additional decorators
- We will not change error messages in `handler.py`
- We will not add new test files (scope allows it, but not required)
- We will not add input validation (message text can be empty, Gemini will handle it)
- We will not add caching or conversation history (that's for future modules)
- We will not modify library versions in `pyproject.toml`

## Implementation Order

1. **Write the implementation** in `gemini_client.py`
2. **Run unit tests** to verify logic with fake Gemini
3. **Run CLI test** to verify real Gemini API integration
4. **Run validation script** to verify end-to-end functionality
5. **Review and fix** any failing tests
6. **Final verification** before proceeding to Finish stage
