# Code Generation Plan — Module 5

## Steps

### 1. Add imports to links.py
- [x] Import `hmac` and `hashlib` at the top of the file
- [x] Import `re` for regex pattern matching in token validation

### 2. Implement sign() function
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC object with `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest (64 lowercase hex characters)

### 3. Implement make_token() function
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### 4. Implement check_token() function
- [x] Handle None/empty input: return `("invalid", "", "")`
- [x] Split token on dots: `parts = token.split(".")`
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: claim_id, decision, expires_str, provided_sig = parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expires_str is all digits
- [x] Validate provided_sig is exactly 64 hex characters
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Parse expires_at as int: `expires_at = int(expires_str)`
- [x] Recompute signature: `computed_sig = sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare using `hmac.compare_digest(computed_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`

### 5. Implement record_decision() function
- [x] Execute UPDATE with WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check `cursor.rowcount`: if 1, return True; if 0, return False
- [x] Don't call commit

### 6. Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all pass
- [x] Run `uv run pytest` to ensure earlier tests still pass
- [x] Run `uv run check.py` for code quality

### 7. Test through terminal commands
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"
