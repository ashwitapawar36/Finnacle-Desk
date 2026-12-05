# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### **FIN-001 Meals**"), or only the content that follows it?

**A.** Include the heading in the `text` field  
**B.** Exclude the heading from `text` (only content between this heading and the next) ✓ **[RECOMMENDED]**  
**C.** Include heading in `text` but strip the markdown markers  
**D.** Other (please describe)

**Why B:** The `full_content` field already combines `rule_id`, `title`, and `text`, so the heading information isn't lost. The `text` field should be just the rule's content for cleaner presentation.

[Answer]:B

---

## Question 2: Whitespace handling in rule text
How should leading/trailing whitespace and blank lines be handled in each rule's text?

**A.** Strip leading and trailing whitespace only ✓ **[RECOMMENDED]**  
**B.** Preserve all whitespace exactly as in the markdown  
**C.** Strip whitespace and also normalize internal blank lines to single newlines  
**D.** Other (please describe)

**Why A:** Clean up the edges but preserve the internal formatting of lists and paragraphs, which makes the text readable while removing artifacts from splitting.

[Answer]:A

---

## Question 3: Empty or malformed rules
If the handbook contains a heading that matches the pattern but has no content before the next heading (or end of file), what should happen?

**A.** Skip it - don't include it in the results list  
**B.** Include it with empty string as `text` ✓ **[RECOMMENDED]**  
**C.** Raise an error and stop processing  
**D.** Other (please describe)

**Why B:** Be tolerant of edge cases. An empty rule won't match queries well anyway, but including it means the rule count stays predictable and the index reflects what's actually in the handbook.

[Answer]:C

---

## Question 4: Score clamping
When calculating score as `1 - cosine_distance`, if the distance is somehow negative or greater than 2 (outside normal cosine range), how should we handle it?

**A.** Clamp the final score to [0.0, 1.0] ✓ **[RECOMMENDED]**  
**B.** Raise an error - this indicates a data problem  
**C.** Return the unclamped value and let the caller handle it  
**D.** Other (please describe)

**Why A:** Defensive programming. Cosine distance should be in [0, 2] normally, but clamping ensures we always return a valid score even if Chroma returns unexpected values.

[Answer]:A

---

## Question 5: Rule ID matching in found_rule_ids()
When scanning the LLM's reply for rule IDs, should we match case-sensitively?

**A.** Case-sensitive only (FIN-001 matches, fin-001 doesn't) ✓ **[RECOMMENDED]**  
**B.** Case-insensitive (both FIN-001 and fin-001 match)  
**C.** Normalize to uppercase before matching  
**D.** Other (please describe)

**Why A:** The handbook uses uppercase rule IDs consistently (FIN-001, AUTO-001), and the pattern `[A-Z]+-\d{3}` only matches uppercase. The LLM should echo them correctly.

[Answer]:A

---

## Question 6: Duplicate rule IDs in reply
If the LLM mentions the same rule ID multiple times (e.g., "Per FIN-001... and also FIN-001"), should it appear once or multiple times in the returned list?

**A.** Once only - deduplicate, keeping first occurrence position ✓ **[RECOMMENDED]**  
**B.** Multiple times - preserve every mention  
**C.** Once only - deduplicate, keeping last occurrence position  
**D.** Other (please describe)

**Why A:** The citations list should show each rule once. The order reflects which rule was mentioned first, which is most natural for the user reading the reply.

[Answer]:A

---

## Assumptions

1. **Handbook structure is consistent:** Every rule follows the pattern `### **RULE-ID Title**` exactly as defined by `RULE_ID_PATTERN`. The current saved handbook in `handbook/finance-policy.md` is representative.

2. **ChromaDB returns valid results:** The `collection.query()` method returns a dict with `ids`, `distances`, and `metadatas` keys, and all three lists have the same length.

3. **Embedding quality:** The Gemini embedding model produces consistent, meaningful vectors. We trust the cosine similarity scores it generates.

4. **No concurrent modifications:** While the index is being queried, it won't be modified by another process.

5. **Rule IDs are unique:** No two rules in the handbook share the same ID. The 12 rules are distinct.

6. **TOP_K is sufficient:** Retrieving 5 passages (`TOP_K = 5`) gives enough context for Gemini to answer most questions accurately.
