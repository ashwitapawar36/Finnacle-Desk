# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing and retry mechanism
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Add `start_time = time.time()` to capture when the call starts
- [x] Set up tenacity retry using `retry()` function with:
  - `stop=stop_after_attempt(3)` for maximum 3 attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` for 1s, 2s, 4s waits
  - `reraise=True` to propagate exceptions after final failure

**Why this approach:** We use tenacity's `Retrying` class inside the function rather than the `@retry` decorator to keep the `@traceable` decorator working properly. The `Retrying` class gives us a for-loop that handles retry logic.

### Step 2: Implement the API call inside retry loop
- [x] Create a for-loop using `for attempt in retryer`
- [x] Inside the loop, wrap the API call in `with attempt:`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] If successful, loop exits naturally

**Why we do this:** The Gemini client needs the API key from environment. We create it fresh each call (not cached) since the key could theoretically change between calls. The config object wraps the system instruction as the API expects.

### Step 3: Extract reply text from response
- [x] After successful API call, get the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Handle the case where response has no text attribute (return empty string)

**Why this matters:** Sometimes Gemini returns a response with no text (maybe only structured data or an error state). The requirement says we return `""` for empty replies rather than failing.

### Step 4: Extract token counts from response
- [x] Read the usage metadata: `usage = response.usage_metadata`
- [x] Build the token dictionary:
  ```python
  usage_metadata = {
      "input_tokens": usage.prompt_token_count,
      "output_tokens": usage.candidates_token_count,
      "total_tokens": usage.total_token_count
  }
  ```

**Why these field names:** LangSmith's `@traceable` decorator looks for these specific keys in the returned dictionary. It uses them to calculate cost. We must use Gemini's actual counts, never estimate.

### Step 5: Handle retry failures
- [x] Add an except block to catch all exceptions after retries exhausted
- [x] Raise `GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")`

**Why we catch RetryError:** When all 3 attempts fail, tenacity raises a `RetryError`. We catch it, extract what went wrong, and convert it to our custom `GeminiAPIError` that the handler knows how to display to users.

### Step 6: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Return the dictionary:
  ```python
  return {
      "reply": reply,
      "usage_metadata": usage_metadata,
      "duration": duration
  }
  ```

**Why this structure:** The handler expects exactly these three keys. Duration includes all retries and waits, giving the true wall-clock time for the call.

## Technical Notes

**Retry behavior:** Tenacity will wait between failed attempts:
- First failure → wait 1 second → second attempt
- Second failure → wait 2 seconds → third attempt  
- Third failure → raise RetryError

**Exception handling:** We retry on ALL exceptions (network errors, API errors, timeouts, etc.) because:
- The test uses generic `RuntimeError` to verify retry works
- Real-world issues (503 overload, 429 rate limit, network drops) all benefit from retry
- Gemini client might raise various exception types we can't predict

**Thread safety:** Each call to `call_gemini()` has its own variables (`start_time`, `client`, `response`), so multiple concurrent calls won't interfere with each other.

**Key security:** The key comes from `os.getenv()` and goes straight to the client constructor. It never gets logged, printed, or assigned to a variable we might accidentally expose.

## Verification After Implementation

After writing the code, we will:
1. Run `uv run pytest tests/test_module1.py` - all 6 tests should pass, 1 skipped
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print reply with token counts
3. Run `uv run check.py` - all 7 checks should pass
