# Execution Plan — Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find all staff ID patterns (E or e, then three digits) in the message text.
- Check if any found ID is different from the asker's ID (case-insensitive comparison).
- If yes, return `{"title": "...", "reason": "..."}` with a plain-language explanation.
- If no other employee's ID is found, return `None`.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a state TypedDict with: `conversation` (list of Gemini Contents), `tools` (the MCP tool list), `asker_id`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`, and `reply`.
- Build a LangGraph StateGraph with two nodes: `model_step` and `tool_step`.
- The `model_step` node calls `call_model()`, appends the AI step, increments `ai_calls`, adds up tokens, stores the reply text if present, and appends the model's Content to the conversation.
- The `tool_step` node calls each requested tool using `call_tool()`, appends a tool step for each, collects tool results, and appends the tool reply Content to the conversation.
- The routing edge after `model_step` checks: if `ai_calls >= MAX_AI_CALLS`, return `END`; else if there are tool calls, return `"tool_step"`; else return `END`.
- After `tool_step`, the edge always returns `"model_step"`.
- Compile the graph, run it with the initial state, and return the final state's reply, steps, token counts, and tool results.

## Tests to Write

No new test files needed. The existing `tests/test_module3b.py` is locked and covers:
- Guard refuses other employees' IDs (parametrized test).
- Guard allows the asker's own ID or no ID (parametrized test).
- Refused message makes no AI call or tool call.
- Agent calls tools then answers.
- Steps are in order.
- Tokens are summed.
- Agent stops after 4 AI calls.
- Two messages in a row through the chat route.

## Tests to Run

1. `uv run pytest tests/test_module3b.py` — all tests must pass.
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033.
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI or tool call.
5. `uv run check.py` — all checks must pass.

## What Will Not Be Done

- No changes to `handler.py`, `model_tools.py`, `mcp_runtime.py`, or `tests/test_module3b.py` (all given).
- No conversation memory, clarifying questions, or allow-list feature (not in this module's scope).
- No new test files unless we want to add extra checks beyond the locked tests.
