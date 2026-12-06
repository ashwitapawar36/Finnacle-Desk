    # Requirements Questions: Module 4

    ## Question 1: Order of duplicate vs deadline checks when both fail
    If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which refusal reason takes precedence?

    **Options:**
    - A. FIN-008 (duplicate) wins because duplicates must always be caught first to prevent fraud
    - B. FIN-003 (deadline) wins because it comes earlier in the rule order (FIN-001, FIN-003, FIN-008)
    - C. Either one is acceptable
    - D. Other (please describe)

    **Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: duplicates are caught first because fraud detection is the highest priority.

    [Answer]:A

    ## Question 2: Empty or whitespace-only vendor names
    If a vendor name is empty or only whitespace, should the duplicate check treat it as a valid vendor that could match other empty-vendor claims, or should it always pass the duplicate check?

    **Options:**
    - A. Treat empty/whitespace as a valid vendor name that can create matches
    - B. Always pass the duplicate check if the vendor is empty (can't be a duplicate without a vendor)
    - C. Send to manager review if vendor is empty
    - D. Other (please describe)

    **Recommended:** B — Without a real vendor name, we can't determine if it's a duplicate, so it passes the duplicate check but may be caught by other validations.

    [Answer]:B

    ## Question 3: Date parsing for expense_date
    The claim's `expense_date` arrives as a string "YYYY-MM-DD". Should we validate it's a proper date, or assume it's always valid since earlier modules created it?

    **Options:**
    - A. Always trust it's valid (earlier validation already happened)
    - B. Wrap parsing in try/except and send to manager review if parsing fails
    - C. Raise an error if the date is invalid
    - D. Other (please describe)

    **Recommended:** A — The function's contract says `expense_date` is "YYYY-MM-DD", which means earlier modules guarantee it. Pure functions trust their inputs within the contract.

    [Answer]:A

    ## Question 4: Negative or zero amounts
    Should `decide_claim()` validate that the amount is positive, or assume it's already valid?

    **Options:**
    - A. Assume amount is always positive (validated earlier)
    - B. Send to manager review if amount is zero or negative
    - C. Check FIN-001 normally (a negative amount is under any limit)
    - D. Other (please describe)

    **Recommended:** A — The contract says amount is "rupees, a number", and earlier modules created it. We trust the input is sensible within the contract.

    [Answer]:A

    ## Question 5: Structure of the checks list
    Each check should have `rule_id`, `name`, `checked`, and `passed`. What should `name` and `checked` contain?

    **Options:**
    - A. `name`: short rule description (e.g., "Meal limit for grade"), `checked`: the specific comparison (e.g., "₹2600 against limit ₹2500 for grade 3")
    - B. `name`: full rule title from handbook, `checked`: technical details like variable names
    - C. `name`: rule_id repeated, `checked`: just the result (passed/failed)
    - D. Other (please describe)

    **Recommended:** A — The test `test_each_check_says_what_was_compared` verifies that `checked` explains what was actually compared. Human-readable names and comparisons help debugging.

    [Answer]:A

    ## Question 6: Date comparison edge case — expense on today
    If the expense date equals today (zero days old), does it pass FIN-003?

    **Options:**
    - A. Yes, it passes (zero days old is within 30 days)
    - B. No, it fails (must be at least one day old)
    - C. Send to manager review
    - D. Other (please describe)

    **Recommended:** A — "30 calendar days of the expense" includes the expense date itself. Zero is less than or equal to 30.

    [Answer]:A

    ---

    ## Assumptions

    1. **Rule order matters:** We check FIN-001, then FIN-003, then FIN-008, as listed in the docstring and tests.

    2. **Refusals are immediate:** When FIN-003 or FIN-008 fails, we return "refused" with that rule_id, even if earlier checks failed too.

    3. **All checks are recorded:** Even when we refuse, we still record all three checks in the result so the manager can see everything that was evaluated.

    4. **Manager review is the safe default:** When we can't determine approval (no meal limit for the grade, or any unexpected condition), we never default to approval—we send it to manager review.

    5. **Vendor normalization is simple:** Lowercasing and collapsing whitespace (` " ".join(vendor.split())`) is sufficient to catch duplicates like "Cafe  Aroma" matching "CAFE AROMA".
