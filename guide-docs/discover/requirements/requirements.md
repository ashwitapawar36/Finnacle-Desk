# Requirements - Module 2: RAG over the Handbook

## Goal

Build a retrieval-augmented generation (RAG) system that answers Finance questions using only the company handbook, not Gemini's general knowledge. The system finds relevant handbook rules, passes them to Gemini as context, and shows only rules the search actually found as sources - preventing the LLM from citing made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules(text)` extracts 12 individual rules from the handbook markdown, each with its ID, title, text content, and a combined full_content string for embedding.

**How it works:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. For each match, extract the rule_id (FIN-001) and title (Meals) from the regex groups. The text runs from after the heading to the start of the next heading (or end of file), with leading and trailing whitespace stripped. The full_content combines them as `"{rule_id} {title}\n\n{text}"` for embedding.

**Test:** The saved handbook in `handbook/finance-policy.md` splits into exactly 12 rules. Each rule dict has keys `rule_id`, `title`, `text`, and `full_content`. FIN-001's text contains "2,500" (the meal limit) but not "FIN-003" (proving it stops at the next heading).

### FR2: Search the index for closest matching rules
**What:** `search(question)` returns the TOP_K (5) handbook passages most relevant to the question, ranked by semantic similarity from best to worst match.

**How it works:** Convert the question to a vector using `embed_question()`, which calls Gemini's embedding model with task type RETRIEVAL_QUERY. Query the ChromaDB collection (opened via `open_collection()`) using the question vector. For each result, build a dict with the rule's metadata (rule_id, title, text, source) plus a score calculated as `1 - cosine_distance`, clamped to [0.0, 1.0]. Return the list sorted by score descending.

**Test:** With a fake embedder pointing at FIN-003, that rule appears first. All scores are between 0 and 1. The best match has a score above 0.99 (almost identical vectors). Each passage dict contains rule_id, title, text, source, and score.

### FR3: Filter out fabricated rule IDs
**What:** `found_rule_ids(reply, passages)` extracts rule IDs from the LLM's reply text, keeps only those the search actually found, and returns them in the order the reply first mentions each one.

**How it works:** Use the `RULE_ID` regex pattern (`[A-Z]+-\d{3}`) to find all rule IDs mentioned in the reply text. Build a set of valid IDs from the passages list. Walk through the reply's IDs in order, keeping only those in the valid set, and deduplicate (each ID appears at most once, at its first position).

**Test:** Given passages with IDs [FIN-001, FIN-003] and a reply mentioning "FIN-099 and FIN-001", the function returns ["FIN-001"] only. FIN-099 is excluded because it wasn't in the search results. If FIN-001 is mentioned twice, it appears once in the output.

## Guardrails

**G1: No hallucinated sources**
- **Risk:** Gemini might cite rule IDs that don't exist or weren't in the retrieved passages, misleading users who check the sources.
- **Enforcement:** `found_rule_ids()` acts as a filter between the LLM's reply and the citations shown to users. Only rule IDs present in the `passages` list (what the search actually returned) are kept. This is enforced in plain Python with no AI call, so it's deterministic and reliable.
- **Test:** When the reply cites FIN-099 but the search found only FIN-001 and FIN-011, the citations list shows FIN-001 only (test: `test_a_made_up_rule_is_never_shown_as_a_source`).

**G2: Handbook structure validation**
- **Risk:** A malformed handbook (empty rules, missing headings) could cause silent failures or indexing errors that break search results.
- **Enforcement:** If a rule heading matches the pattern but has no content before the next heading, `split_into_rules()` raises an error immediately. This fails fast during index building, forcing the handbook to be fixed before the desk can answer questions incorrectly.
- **Test:** Building the index with a well-formed handbook succeeds and reports "Rules indexed: 12". A handbook with an empty rule would cause `build_index.py` to exit with an error.

**G3: Score validity**
- **Risk:** Invalid similarity scores (negative, greater than 1, or NaN) could cause crashes or incorrect ranking.
- **Enforcement:** Scores are clamped to [0.0, 1.0] after calculating `1 - cosine_distance`. This handles any unexpected values from ChromaDB gracefully.
- **Test:** All returned scores satisfy `0.0 <= score <= 1.0` (tested in `test_passages_are_best_first_with_all_their_fields`).

## Success Criteria

1. **Tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped without RUN_LIVE=1).

2. **Index builds correctly:** `uv run build_index.py` completes with output line "Rules indexed: 12".

3. **Real query cites correct rule:** `uv run ask.py "What is my meal limit?" --as E012` returns a reply that cites FIN-001, and the citations list contains only FIN-001 (or other rules the reply actually mentions).

4. **Fabricated IDs filtered out:** `uv run ask.py "What does rule FIN-099 say?" --as E012` returns a reply with no citation for FIN-099 (since that rule doesn't exist in the handbook).

5. **All checks pass:** `uv run check.py` shows PASS for every line, including the handbook index check.

## Out of Scope

- Multi-turn conversations (history handling) - deferred to Module 3
- Updating the handbook or reindexing automatically
- Passage ranking beyond cosine similarity (e.g., re-ranking with cross-encoders)
- Highlighting which parts of a passage match the question
- Alternative embedding models or vector databases
