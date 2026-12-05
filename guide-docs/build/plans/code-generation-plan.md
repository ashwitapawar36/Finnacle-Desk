# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] For each match, extract `rule_id` from `match.group(1)` and `title` from `match.group(2)`
- [x] Calculate start position: `match.end()` (after the heading)
- [x] Calculate end position: `next_match.start()` for next rule, or `len(text)` for the last rule
- [x] Extract text slice: `text[start:end]`
- [x] Strip leading/trailing whitespace: `text_content = raw_text.strip()`
- [x] Validate: raise error if `text_content` is empty (strict validation)
- [x] Build dict: `{"rule_id": rule_id, "title": title, "text": text_content, "full_content": f"{rule_id} {title}\n\n{text_content}"}`
- [x] Return list of all rule dicts

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `question_vector = embed_question(question)` to get the embedding
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query the collection: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract parallel lists: `ids = results["ids"][0]`, `distances = results["distances"][0]`, `metadatas = results["metadatas"][0]`
- [x] Iterate with `zip(ids, distances, metadatas)`
- [x] For each result, calculate score: `score = max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict: `{"rule_id": metadata["rule_id"], "title": metadata["title"], "text": metadata["text"], "source": metadata["source"], "score": score}`
- [x] Return list of passage dicts (already sorted by ChromaDB)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build valid ID set: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Find all IDs in reply: `mentioned_ids = RULE_ID.findall(reply)`
- [x] Create result list: `result = []`
- [x] Iterate through `mentioned_ids` in order
- [x] For each ID, check if it's in `valid_ids` and not already in `result`
- [x] If both conditions pass, append to `result`
- [x] Return `result`

### Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test is skipped)
- [x] Check output includes "passed" count

### Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

### Step 6: Test real query with valid rule
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes citation for FIN-001
- [x] Check that citations list contains only rules mentioned in reply

### Step 7: Test query that might trigger hallucinated ID
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify response has no citation for FIN-099
- [x] Confirm the filtering is working

### Step 8: Run system checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Check handbook index check shows PASS

### Step 9: Test through web API (optional verification)
- [x] Start server if needed
- [x] Send POST to `/api/chat` with finance question
- [x] Verify response includes citations
- [x] Stop server

## Technical Notes

**For `split_into_rules()`:**
- The regex `RULE_ID_PATTERN` matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` where group 1 is the ID and group 2 is the title
- Using `finditer()` gives us match objects with positions, making it easy to slice the text between rules
- The last rule extends to the end of the document

**For `search()`:**
- ChromaDB returns nested lists (batch support), so we access `[0]` to get the first (only) result set
- Cosine distance is in range [0, 2] where 0 means identical and 2 means opposite
- Score of 1 means perfect match, score of 0 means completely unrelated
- The results are already sorted by distance ascending (best first)

**For `found_rule_ids()`:**
- The `RULE_ID` pattern is simpler: `\b[A-Z]+-\d{3}\b` (word boundaries prevent partial matches)
- Using a set for `valid_ids` makes lookup O(1)
- Checking `id not in result` before appending ensures deduplication
- The order is preserved from the reply text (first mention wins)
