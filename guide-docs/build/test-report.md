# Test Report - Module 2

## Summary

All three functions implemented successfully. All tests pass, the index builds correctly, and real queries work as expected.

## Test Results

### 1. Unit Tests (`uv run pytest tests/test_module2.py`)

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Asus\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             
collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.95s =========================
```

**Result:** ✓ PASS - All 6 tests passed, 1 skipped (live test)

**Tests covered:**
- Handbook splits into 12 rules
- Each rule has correct ID, title, and text boundaries
- Search returns closest match first with valid scores (0-1)
- Made-up rule IDs (FIN-099) are filtered out from citations
- Passages include all required fields

### 2. Index Building (`uv run build_index.py`)

```
2026-12-05 16:56:44,029 - __main__ - INFO -   - Rules indexed: 12
2026-12-05 16:56:44,029 - __main__ - INFO - ============================================================
```

**Result:** ✓ PASS - Ends with "Rules indexed: 12"

**What happened:**
- Downloaded handbook from Google Docs (3,916 characters)
- Split into 12 rules using `split_into_rules()`
- Generated embeddings for all 12 passages
- Stored in ChromaDB with cosine distance metric

### 3. Real Query - Valid Rule (`uv run ask.py "What is my meal limit?" --as E012`)

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Result:** ✓ PASS - Cites FIN-001, citations list contains only FIN-001

**How it works:**
- Search found 5 passages, best match score 0.72 (FIN-001 Meals)
- Reply mentions FIN-001
- `found_rule_ids()` filtered the reply: FIN-001 was in the search results, so it appears in citations
- Confidence level: "verified" because score >= 0.7

### 4. Real Query - Non-existent Rule (`uv run ask.py "What does rule FIN-099 say?" --as E012`)

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance with this.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✓ PASS - No citation for FIN-099 (no "citations" field at all)

**How it works:**
- Search returned 5 passages (best match 0.75), but none with ID FIN-099
- Gemini correctly said FIN-099 isn't covered
- Even if Gemini had mentioned FIN-099, `found_rule_ids()` would have filtered it out
- Confidence: "unsure" with note explaining no rule was cited

### 5. System Checks (`uv run check.py`)

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

**Result:** ✓ PASS - Every line passed

**Checks verified:**
- Environment settings configured
- Chat page loads (GET /)
- Employees endpoint works (GET /api/employees)
- Chat endpoint returns reply, steps, usage (POST /api/chat)
- Gemini API responds
- LangSmith tracing configured
- Handler function works
- **Handbook index exists** (new check for Module 2)

### 6. Web API Test (via check.py)

The check.py script tests POST /api/chat and verified:
- Reply field present
- Steps field present with search and AI steps
- Usage field present with token counts
- Citations field present when rules are cited

**Result:** ✓ PASS - Verified through check.py

## Implementation Notes

### How `split_into_rules()` works:
1. Find all headings matching `### **FIN-001 Meals**` pattern using `RULE_ID_PATTERN.finditer()`
2. Extract rule_id ("FIN-001") and title ("Meals") from regex groups
3. Slice text from end of this heading to start of next heading (or end of file)
4. Strip whitespace and validate (raise error if empty)
5. Build dict with rule_id, title, text, and full_content for embedding

### How `search()` works:
1. Convert question to vector using `embed_question()` (Gemini embedding, task type RETRIEVAL_QUERY)
2. Open ChromaDB collection with `open_collection()`
3. Query for TOP_K (5) results using cosine distance
4. For each result, calculate score = max(0, min(1, 1 - distance))
5. Build passage dicts with metadata fields and score
6. Return list (already sorted by ChromaDB)

### How `found_rule_ids()` works:
1. Build set of valid IDs from search results: `{p["rule_id"] for p in passages}`
2. Find all IDs in reply using `RULE_ID.findall(reply)` (matches FIN-001, AUTO-001, etc.)
3. Keep only IDs that are both in valid set AND not already in result (deduplication)
4. Return in first-mention order from the reply

## Why RAG Works Here

**The problem:** Gemini might make up rule IDs or give outdated information from its training data.

**The solution:** We only show sources that the search actually found:
1. **Retrieve:** Find the 5 most relevant handbook passages by semantic similarity
2. **Augment:** Give those passages to Gemini as context
3. **Generate:** Gemini writes the answer based on the passages
4. **Filter:** `found_rule_ids()` removes any IDs Gemini mentions that weren't in the search results

This guarantees that every citation the user sees came from the real handbook, making answers verifiable.
