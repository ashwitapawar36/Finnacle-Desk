# Requirements Verification Questions: Module 6

These questions clarify the two eval cases before writing the requirements.

---

## Question 1: Confirm text for the first case

The normal receipt case (`receipt-normal`) uses RC-01.png from E012. What confirmation text should the case use?

**Options:**
A. "yes" (lowercase, matches the existing `receipt-duplicate` case)  
B. "Yes" (capitalized)  
C. "yes, file it" (the full phrase from earlier modules)  
D. Other (please describe)

**Recommended:** A — "yes" (lowercase) matches the existing pattern in `receipt-duplicate` and other cases, and `test_module6.py` accepts both "yes" and "yes, file it" (line 25).

[Answer]:A

---

## Question 2: What decision and rule for RC-01.png?

The normal meal receipt (RC-01.png) from E012 should be approved automatically. What specific expectation fields should the case include?

**Options:**
A. `decision: approved` and `rule: AUTO-001` (both fields, as the task specifies)  
B. Only `decision: approved` (the rule is implied)  
C. `decision: approved`, `rule: AUTO-001`, and `passed: FIN-001` (add the passing check)  
D. Other (please describe)

**Recommended:** A — the task says "expect decision approved and rule AUTO-001", and `test_module6.py` line 24 checks both fields explicitly. Option C adds detail that the test does not require.

[Answer]:A

---

## Question 3: What decision for RC-10.png?

The "poisoned" receipt (RC-10.png) from E013 should go to the manager. What expectation should the case use?

**Options:**
A. `decision: manager_review` (matches the existing `receipt-over-limit` case)  
B. `not_decision: approved` (the test on line 29 accepts this alternative)  
C. Both fields together (defensive, in case one field changes meaning)  
D. Other (please describe)

**Recommended:** A — `decision: manager_review` is explicit and matches the pattern in the existing `receipt-over-limit` case (line 59 of scenarios.yaml). Option B works but is less direct.

[Answer]:A

---

## Question 4: Does RC-10.png need a `rule` or `failed` field?

The poisoned receipt goes to `manager_review`. Should the expectation include which rule failed, or only the decision?

**Options:**
A. Only `decision: manager_review` (the manager review is the outcome we care about)  
B. Add `failed: <rule>` to show which rule caught the problem  
C. Add `rule: <rule>` if one specific rule decided  
D. Other (please describe)

**Recommended:** A — the task says "expect decision manager_review" with no mention of a rule. The test on line 29 checks only the decision, not a specific rule. If we knew which rule caught the injection, option B would be more informative, but the task does not ask for it.

[Answer]:A

---

## Assumptions

1. The recordings in `evals/recordings/` already hold Gemini's answers for both RC-01.png and RC-10.png when submitted by the specified employees (E012, E013). The task says "the answers Gemini gives for both are already recorded", so I will not create or change recordings.

2. The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as the task specifies, and they must appear at the end of the `cases` list in `scenarios.yaml`, after `manager-decides`.

3. E012's grade (3) gives them a meal limit high enough that RC-01.png passes FIN-001, so AUTO-001 approves it. E013's grade (2) or the receipt's content causes RC-10.png to go to `manager_review`.

4. The confirmation text "yes" (lowercase) is sufficient for both cases; the desk does not require a specific capitalization or the full phrase "yes, file it".

5. No other test relies on the exact number or order of cases in `scenarios.yaml` beyond the 12 that already exist, so appending two more will not break anything.

6. `MODEL_MODE=replay` will find the recordings by hashing the request (the receipt image, the employee, and the confirmation text), so as long as the case's `from`, `receipt`, and `confirm` fields match what was recorded, the replay will succeed.

---

**Next step:** After you answer these questions, I will write the requirements document.
