# Requirement Verification Questions - Module 3a

## Question 1: What should the tool return when an employee has no claims?

A. Return an error message saying "No claims found"  
B. Return an empty JSON list `[]`  
C. Return `null`  
D. Other (please describe)

**Recommended:** B - Return an empty JSON list `[]`  
**Why:** The tests expect a list, and an empty list is the natural way to say "no results" in JSON. The test `test_an_unknown_employee_gets_no_claims` checks that `claims_for("E999") == []`.

[Answer]:B

---

## Question 2: How should dates be sorted when multiple claims have the same submission date?

A. Sort by claim ID alphabetically (EXP-0027 before EXP-0031)  
B. Keep the order from the CSV file  
C. Sort by expense_date as a secondary key  
D. Other (please describe)

**Recommended:** C - Sort by expense_date as a secondary key  
**Why:** Newest first should apply consistently. If two claims were submitted on the same day, showing the one with the later expense date first makes sense.

[Answer]:C

---

## Question 3: Should the tool validate that the asker_id exists in employees.csv?

A. Yes, raise an error if the asker is not in employees.csv  
B. No, just return an empty list if no claims match  
C. Log a warning but still return claims if they exist  
D. Other (please describe)

**Recommended:** B - No, just return an empty list if no claims match  
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list for E999, not an error. The tool is about claims, not employee validation.

[Answer]:B

---

## Question 4: What error message should appear when there's no asker_id in the request?

A. "Missing asker_id in request metadata"  
B. "No asker specified"  
C. "Authentication required"  
D. Other (please describe)

**Recommended:** B - "No asker specified"  
**Why:** The test checks that the error message contains the word "asker" in lowercase, so a simple, clear message works best.

[Answer]:B

---

## Assumptions

1. **CSV column names match the test expectations:** The fields in the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) will be returned as-is, except we won't include decided_by since the tests don't check for it.

2. **Date format is already YYYY-MM-DD in the CSV:** The dates in the CSV are already in the format the tests expect, so no conversion is needed.

3. **Amount values are already in rupees:** The CSV amounts are numeric values representing rupees, with no currency symbol or conversion needed.

4. **The tool reads the CSV file on every call:** Like the handbook search, this tool will read fresh data each time, not cache the claims in memory.

5. **Empty or malformed CSV handling:** If the CSV is missing or malformed, the tool should raise an error (not silently return an empty list), because that indicates a system problem, not "no claims."

