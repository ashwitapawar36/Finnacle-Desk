# Code Generation Plan - Module 3a

## Steps

### 1. Create the input validation model
- [X] Add `GetMyExpenseClaimsInput` class (inherits from `BaseModel`)
- [X] Leave the class body empty (using `pass`) so it accepts no fields
- [X] Add a docstring: "No inputs: the model cannot name an employee."

### 2. Create the helper function to read claims
- [X] Add `_read_expense_claims()` function that:
  - Opens `data/expense_claims.csv` using Python's `csv.DictReader`
  - Reads all rows into a list of dictionaries
  - Returns the list
  - Logs any errors to stderr using `logger.error()`

### 3. Implement the tool function
- [X] Add the `@mcp.tool()` decorator
- [X] Define function signature: `get_my_expense_claims(ctx: Context) -> str`
- [X] Write the docstring for the AI model:
  - Describe what it returns: JSON list of expense claims for the calling employee
  - List all fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, submitted_on (YYYY-MM-DD)
  - State it takes no input

### 4. Read and validate the asker
- [X] Get asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [X] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [X] Check if asker_id is None, raise error: "No asker specified"

### 5. Filter and sort claims
- [X] Call `_read_expense_claims()` to get all claims
- [X] Filter: keep only claims where `claim["employee_id"] == asker_id`
- [X] Sort by submitted_on descending (newest first), then by expense_date descending as secondary key
  - Use `sorted()` with a key function that returns `(-date1, -date2)` for reverse order

### 6. Format and return
- [X] Convert the filtered and sorted claims list to JSON using `json.dumps()`
- [X] Use `ensure_ascii=False` to handle any Unicode characters properly
- [X] Return the JSON string

### 7. Run tests and verify
- [X] Run `uv run pytest tests/test_module3a.py` - all 7 tests pass
- [X] Run `uv run tools_check.py --as E017` - shows only EXP-0033
- [X] Run `uv run tools_check.py --as E012` - shows EXP-0031, EXP-0027 in that order
- [X] Run `uv run check.py` - all checks pass

