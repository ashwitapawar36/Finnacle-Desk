# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or missing reply
When Gemini returns a response object but the `text` field is empty or missing, should we:

A. Return an empty string `""` as the reply (treat it as valid but empty)  
B. Treat it as a failure and retry (count toward the 3 attempts)  
C. Raise GeminiAPIError immediately without retry  
D. Other (please describe)

**Recommended:** A - Return empty string as valid response  
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, indicating empty replies are acceptable.

[Answer]:A

---

## Question 2: What exceptions should trigger a retry?
When calling Gemini's `generate_content()`, which failures should we retry?

A. All exceptions (network errors, API errors, timeouts, etc.)  
B. Only specific HTTP errors like 503 (overloaded) and 429 (rate limit)  
C. Only exceptions from the genai library, not network errors  
D. Other (please describe)

**Recommended:** A - All exceptions  
**Reason:** The test uses a generic `RuntimeError`, and real-world issues (network, rate limits, overload) all benefit from retry.

[Answer]:A

---

## Question 3: Duration measurement with retries
The function returns `duration` in seconds. Should this include:

A. Only the final successful call time  
B. Total time including all retry waits and failed attempts  
C. Average time across all attempts  
D. Other (please describe)

**Recommended:** B - Total time including retries  
**Reason:** The docstring says "the seconds the call took, including any retries" - this gives the user the true wall-clock time.

[Answer]:B

---

## Question 4: LangSmith tracing with retries
The `@traceable` decorator records each call. With retries, should:

A. Only the final attempt be traced  
B. Each retry attempt create a separate trace entry  
C. Use tenacity's `@retry` decorator directly on the function (creates one trace with retry metadata)  
D. Other (please describe)

**Recommended:** C - Use `@retry` on the function  
**Reason:** Keeps implementation clean, tenacity handles retries automatically, and the traceable decorator will capture the final successful call.

[Answer]:D. No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

1. **API key validation**: We assume the API key in `.env` is valid. If it's missing or invalid, the genai.Client will raise an exception, which we'll catch and retry, then eventually raise GeminiAPIError.

2. **Model availability**: We use `MODEL_NAME = "gemini-3.5-flash-lite"` as given. We won't validate if this model exists - Gemini API will error if it doesn't.

3. **Token count presence**: We assume Gemini's response always includes `usage_metadata` with the three token count fields when successful. If missing, we'll let it raise an AttributeError (this would be a critical API change).

4. **System instruction format**: We pass `system_instruction` as a string to `GenerateContentConfig`. This matches the Google genai library's expected format.

5. **Thread safety**: We assume `call_gemini()` will be called from one thread at a time per request. No locking needed.

6. **Logging**: The existing logger is configured. We won't add extra logging inside `call_gemini()` beyond what's already in the module.
