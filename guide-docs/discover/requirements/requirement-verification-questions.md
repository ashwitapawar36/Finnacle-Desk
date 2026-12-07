# Requirements Verification Questions — Module 5

## Questions

### 1. Token expiry boundary condition
When checking if a token is expired, should the token be considered expired exactly at the expiry timestamp (`now >= expires_at`), or only after it (`now > expires_at`)?

**Options:**
- A. Expired at the exact timestamp (now >= expires_at) ✓ **Recommended**
- B. Expired after the timestamp (now > expires_at)
- C. Other (please describe)

**Why A:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` (clearly expired) and `NOW` (boundary), expecting both to fail. This means at-or-after is expired.

**[Answer]:** A

---

### 2. Token validation order
When a token has multiple problems (bad form AND bad signature, or bad form AND expired), which outcome should be returned?

**Options:**
- A. Always return "invalid" for any form or signature problem, check expiry only if those pass ✓ **Recommended**
- B. Check expiry first, return "expired" even if the signature is wrong
- C. Return the first problem found
- D. Other (please describe)

**Why A:** Security-wise, we don't want to give feedback about whether an expiry is valid if the signature is wrong. The tests suggest form/signature problems take precedence.

**[Answer]:** A

---

### 3. Signature comparison
The requirement says use `hmac.compare_digest` for constant-time comparison. Should this apply only to the final signature check, or to all string comparisons in token validation?

**Options:**
- A. Only for comparing the computed signature with the provided signature ✓ **Recommended**
- B. For all comparisons (decision name, claim ID format, etc.)
- C. Other (please describe)

**Why A:** `compare_digest` prevents timing attacks on cryptographic secrets. Regular string checks for format (claim ID, decision) don't leak information about the secret key.

**[Answer]:** A

---

### 4. Invalid token return values
When a token is invalid due to form or signature problems, should we extract and return the claim_id and decision if they exist, or always return empty strings?

**Options:**
- A. Always return empty strings for claim_id and decision when outcome is "invalid" ✓ **Recommended**
- B. Return the parsed values even if the signature is wrong
- C. Other (please describe)

**Why A:** The docstring says "For 'invalid', return '' for claim_id and decision." The test confirms this: `assert check_token(bad, KEY, NOW) == ("invalid", "", "")`.

**[Answer]:** A

---

### 5. Claim ID and decision validation
What exact format should be validated? Should we reject claim IDs that don't match `EXP-\d+`, or decisions that aren't "approve" or "reject"?

**Options:**
- A. Validate that claim_id matches the pattern `EXP-\d+` and decision is exactly "approve" or "reject" ✓ **Recommended**
- B. Accept any non-empty claim_id and decision as long as the signature is valid
- C. Other (please describe)

**Why A:** The docstring describes the exact expected form. The test `test_a_badly_formed_token_is_refused()` includes `"EXP-0035.pay.1800172800." + "a" * 64` as invalid because "pay" is not a valid decision.

**[Answer]:** A

---

### 6. Database transaction handling
The requirement says `record_decision()` doesn't commit. Should it also avoid starting a transaction (since `approvals.py` manages that)?

**Options:**
- A. Don't start a transaction; just execute the UPDATE and return the row count ✓ **Recommended**
- B. Start a nested transaction
- C. Other (please describe)

**Why A:** The docstring says "Don't commit: approvals.py runs this inside its own transaction." Looking at `approvals.py`'s `decide()`, it explicitly manages `BEGIN IMMEDIATE` and `COMMIT`/`ROLLBACK`, so we should just run the UPDATE.

**[Answer]:** A

---

## Assumptions

1. **Signature encoding:** The payload is encoded as UTF-8 before HMAC computation.

2. **Hexadecimal case:** Signatures are lowercase hexadecimal (64 characters).

3. **Token parsing:** A token is split on dots; we expect exactly 4 parts.

4. **Expiry format:** The expiry timestamp is an integer (seconds since Unix epoch).

5. **Status values:** When recording a decision, the WHERE clause checks for `status = 'manager_review'` exactly, and `new_status` will be "approved" or "rejected" (called by `approvals.py` with `DECISIONS[decision]`).

6. **Column names:** The UPDATE sets `status` to new_status and `decided_by` to the literal string `'manager'`.

7. **Thread safety:** SQLite's `BEGIN IMMEDIATE` in `approvals.py` provides the locking; our UPDATE just needs the WHERE clause.

8. **Empty/whitespace input:** `check_token()` should handle empty strings, None, or whitespace gracefully (return "invalid").
