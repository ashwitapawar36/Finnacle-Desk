# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user questions to Google's Gemini AI, return answers with accurate token counts for cost tracking, and handle failures with automatic retry.

## Functional Requirements

### FR1: AI Request and Response
**Requirement:** Send the user's message and system instruction to Gemini, return the AI's answer text.
- Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to connect
- Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- Return the response text in a dictionary with key `"reply"`
- Empty replies are valid: return `""` if the response has no text

**Test:** `test_it_returns_the_answer()` verifies the reply is returned; `uv run ask.py "What is FinnacleDesk?" --as E012` prints a real answer.

### FR2: Token Count Reporting
**Requirement:** Read and return the actual token counts from Gemini's response for LangSmith cost tracking.
- Extract `prompt_token_count`, `candidates_token_count`, `total_token_count` from the response's `usage_metadata`
- Return these as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}` under the `"usage_metadata"` key
- Never estimate or invent token counts

**Test:** `test_it_returns_the_real_token_counts()` verifies the counts match the response; `uv run ask.py` output shows token counts above zero.

### FR3: Retry on Failure
**Requirement:** When a call fails (network issue, API overload, rate limit, any exception), retry automatically with exponential backoff.
- Maximum 3 attempts total (initial call + 2 retries)
- Wait time grows between attempts: 1 second, then 2 seconds, then 4 seconds (use tenacity's `wait_exponential(multiplier=1, min=1, max=4)`)
- Retry all exceptions
- After 3 failures, raise `GeminiAPIError` with a brief message

**Test:** `test_a_failure_is_retried()` checks one failure then success; `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts before raising the error.

### FR4: Duration Measurement
**Requirement:** Measure and return total wall-clock time for the call, including all retries and waits.
- Start timing before the first attempt
- Stop timing after final success or failure
- Return seconds as `"duration"` in the result dictionary

**Test:** `test_it_reports_how_long_the_call_took()` checks the duration is a non-negative number.

### FR5: Request Parameter Passing
**Requirement:** Send the exact message text and system instruction the caller provides.
- Pass `message_text` as the `contents` parameter
- Pass `system_instruction` inside `types.GenerateContentConfig(system_instruction=...)`
- Use the given `MODEL_NAME` constant

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model, message, and instruction are sent correctly.

## Guardrails

### G1: API Key Security
**Requirement:** The API key must never appear in logs, error messages, test output, or any file except `.env`.
- Read the key only from environment variable `GEMINI_API_KEY`
- Never print, log, or write the key value
- The key check at Finish stage scans staged files to ensure no key leaked

**Enforcement:** Code reads from `os.getenv("GEMINI_API_KEY")` only. No logger calls reference the key. Finish stage runs: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` and confirms no matches.

### G2: Preserve Existing Instrumentation
**Requirement:** Keep the `@traceable` decorator intact so LangSmith can track AI usage and cost.
- Do not remove or modify the `@traceable` line
- Do not add additional retry decorators that might interfere with tracing
- Implement retry logic inside the function body using tenacity's `Retrying` class or equivalent

**Enforcement:** Code review confirms `@traceable` line unchanged. LangSmith receives token counts from the `usage_metadata` we return.

### G3: Accurate Token Reporting
**Requirement:** Token counts must come directly from Gemini's response, never estimated or calculated.
- If `usage_metadata` is missing, let the code fail (indicates API breaking change)
- Return exact values from `prompt_token_count`, `candidates_token_count`, `total_token_count`

**Enforcement:** Test `test_it_returns_the_real_token_counts()` fails if counts don't match the response. Code has no token calculation logic.

## Success Criteria
1. All tests pass: `uv run pytest tests/test_module1.py` (live test skipped)
2. Terminal command works: `uv run ask.py "What is FinnacleDesk?" --as E012` prints reply with real token counts > 0
3. All checks pass: `uv run check.py` shows PASS for every line
