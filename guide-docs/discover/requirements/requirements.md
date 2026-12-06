# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a secure tool to the FinnacleDesk MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another person's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who is asking. Each claim includes: claim_id, employee_id, expense_date, vendor, category, amount, status, and submitted_on. Claims are ordered newest first by submitted_on date, with expense_date as a secondary sort key for ties.

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` in `tests/test_module3a.py` pass.

### FR2: No input parameters
The tool accepts no arguments. The model cannot specify which employee's data to fetch; this prevents prompt injection attacks where a user asks to see someone else's claims.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's input schema has no properties.

### FR3: Read asker from system metadata
Who is asking comes from `ctx.request_context.meta.asker_id`, set by the desk's MCP runtime. The meta is an object (not a dictionary), so it's read with `getattr(ctx.request_context.meta, "asker_id", None)`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033.

### FR4: Handle missing asker
If there is no asker_id in the request metadata, the tool raises an error with a message containing the word "asker" (lowercase).

**Test:** `test_a_call_with_no_asker_is_refused` checks that a call without meta fails with an appropriate error.

### FR5: Return empty list for unknown employees
If the asker_id doesn't match any claims, return an empty JSON list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` checks that E999 gets `[]`.

### FR6: Include all claim fields
Each claim in the result has these fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees, as a number), status, and submitted_on (YYYY-MM-DD).

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields are present.

## Guardrails

### G1: Privacy isolation
**Rule:** The tool must never return claims from a different employee, regardless of how the AI model phrases the request.  
**How enforced:** The tool has no input parameters, so the model cannot name an employee. The asker_id comes from the system (the desk's MCP runtime), not from the model's arguments.

### G2: No logging to stdout
**Rule:** The MCP server must not write to standard output, which would break the MCP protocol.  
**How enforced:** Use only `logging` to stderr, never `print()`.

### G3: Fail securely
**Rule:** If the tool cannot determine who is asking, it must fail with an error, not return any data.  
**How enforced:** Check `asker_id` before reading claims. Raise an error if it's `None`.

## How Requirements Will Be Tested

1. Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass.
2. Run `uv run tools_check.py --as E017` - output lists only EXP-0033.
3. Run `uv run tools_check.py --as E012` - output lists EXP-0027 and EXP-0031 (E012's claims), newest first.
4. Run `uv run check.py` - all checks pass (the tool doesn't break existing functionality).

