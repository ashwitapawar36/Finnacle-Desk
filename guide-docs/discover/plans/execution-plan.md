# Execution Plan - Module 2

## Overview

This module adds retrieval-augmented generation (RAG) to FinnacleDesk by implementing three functions that work together: parsing the handbook into searchable chunks, finding relevant chunks by semantic similarity, and filtering out any rule IDs the LLM invents that weren't actually found.

## Files to Change

### 1. `build_index.py` - `split_into_rules()`
**Current state:** Function raises `NotImplementedError`

**Changes needed:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the markdown text
- For each match, extract rule_id and title from regex groups
- Extract the text content between this heading and the next (or end of document)
- Strip leading/trailing whitespace from the text
- Raise an error if text is empty (strict validation per Q3 answer)
- Build a dict with `rule_id`, `title`, `text`, and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`)
- Return list of all rule dicts in order

**Why this order:** This must work first because `build_index.py` needs it to create the vector database that the search functions will query.

### 2. `handbook_search.py` - `search()`
**Current state:** Function raises `NotImplementedError`

**Changes needed:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract the results: iterate through ids, distances, and metadatas in parallel
- For each result, calculate `score = max(0.0, min(1.0, 1 - distance))` (clamped)
- Build a passage dict with rule_id, title, text, source from metadata, plus the score
- Return the list (already sorted best-first by ChromaDB)

**Why this order:** Once the index exists, we can query it. This must work before `found_rule_ids()` because the passages it returns are inputs to that function.

### 3. `handbook_search.py` - `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`

**Changes needed:**
- Build a set of valid IDs from the passages list: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- Iterate through the found IDs in order
- Keep only IDs that are in the valid set
- Deduplicate: skip IDs already added to the result list
- Return the filtered, deduplicated list in first-mention order

**Why this order:** This function depends on the structure of passages returned by `search()`, so it comes last.

## Tests to Write

No additional tests needed. The locked test file `tests/test_module2.py` already covers:
- Splitting the handbook into 12 rules with correct structure
- Each rule having proper boundaries (FIN-001 contains its content, not FIN-003's)
- Search returning closest match first with valid scores
- Filtering out made-up rule IDs like FIN-099

If useful for debugging, we could add `tests/test_module2_extra.py` with additional edge cases, but the locked tests are sufficient for the requirements.

## What We Will Not Do

- Modify `handler.py`, `main.py`, `ui/`, or any other files - they already integrate the search correctly
- Change the locked test file `tests/test_module2.py`
- Alter the download, embedding, or storage logic in `build_index.py` - only `split_into_rules()` is ours
- Touch `open_collection()` or `embed_question()` in `handbook_search.py` - they're given helpers
- Add any new dependencies or change chromadb version (stays at 1.5.9)
- Implement conversation history handling (deferred to Module 3)
- Build a UI for reindexing or viewing passages
- Add logging or tracing to the three functions (the caller handles that)

## Verification Steps

After implementing the three functions:

1. Run the unit tests: `uv run pytest tests/test_module2.py`
2. Build the index: `uv run build_index.py` (should output "Rules indexed: 12")
3. Test a real query: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
4. Test fabricated ID filtering: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should not cite FIN-099)
5. Run all system checks: `uv run check.py`
6. Test through the web UI: `POST /api/chat` with a finance question

All tests use the saved handbook copy, so no network access is needed except for the Gemini API calls in steps 3-4.
