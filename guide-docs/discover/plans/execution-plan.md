# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**What will be added:**
- A Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces that the tool accepts no arguments)
- Helper function to read and parse `data/expense_claims.csv`
- The `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - Docstring describing what it returns and that it takes no input
  - Logic to read asker_id from `ctx.request_context.meta`
  - Error handling for missing asker_id
  - CSV reading and filtering by employee_id
  - Sorting by submitted_on (newest first), then by expense_date as secondary key
  - Return as JSON string

## Tests to Run

1. **`uv run pytest tests/test_module3a.py`** - Run all 7 locked tests:
   - `test_the_tool_exists` - tool is registered
   - `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
   - `test_claims_come_newest_first` - E012's claims ordered correctly
   - `test_each_claim_has_the_described_fields` - all 8 fields present
   - `test_the_tool_takes_no_inputs` - no input schema properties
   - `test_a_call_with_no_asker_is_refused` - error when no meta
   - `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

2. **`uv run tools_check.py --as E017`** - Manual check that E017 sees only EXP-0033

3. **`uv run tools_check.py --as E012`** - Manual check that E012 sees EXP-0027 and EXP-0031

4. **`uv run check.py`** - Verify existing functionality still works

## What Will NOT Be Done

- No changes to `mcp_runtime.py` (already handles passing asker_id in meta)
- No changes to `tests/test_module3a.py` (locked test file)
- No changes to data files (`expense_claims.csv`, `employees.csv`)
- No changes to `handler.py` (Module 3b will add agent logic)
- No caching of claims data (read fresh from CSV each call, like handbook search)
- No validation that asker_id exists in `employees.csv` (just filter claims)
- No new MCP server configuration or initialization code

## Work Units

This is one unit of work: add one tool function to the existing MCP server file.

