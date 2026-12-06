# Code Generation Plan — Module 3b

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` for regular expression matching.
- [x] Define a regex pattern that matches staff IDs: `E` or `e`, followed by exactly three digits.
- [x] Use `re.findall()` to extract all staff IDs from the message text.
- [x] Convert both the found IDs and the asker's ID to uppercase for case-insensitive comparison.
- [x] Check if any found ID differs from the asker's ID.
- [x] If yes, return a dict with `title` and `reason` explaining that the employee can only view their own data.
- [x] If no other employee's ID is found, return `None`.

## Step 2: Set up the agent structure in `agent.py`
- [x] Import necessary types: `TypedDict` from `typing`, `StateGraph` and `END` from `langgraph.graph`, `types` from `google.genai`, and `ClientSession` from `mcp`.
- [x] Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`.
- [x] Define a `State` TypedDict with these fields:
  - `conversation`: list of `types.Content` (the messages sent to and from Gemini)
  - `tools`: list of dicts (the MCP tools)
  - `asker_id`: str
  - `steps`: list of dicts (the "What I did" lines)
  - `ai_calls`: int (how many times we've called the model)
  - `input_tokens`, `output_tokens`, `total_tokens`: int (summed across AI calls)
  - `tool_results`: list of dicts (tool name and data)
  - `reply`: str (the final answer text)

## Step 3: Implement the model step
- [x] Define an async function `model_step(state: State) -> State` that:
  - Calls `await call_model(state["conversation"], state["tools"])`.
  - Increments `state["ai_calls"]` by 1.
  - Adds the usage metadata to `input_tokens`, `output_tokens`, and `total_tokens`.
  - Appends an AI step to `state["steps"]` using `ai_step(state["ai_calls"], result)`.
  - If the result has text, stores it in `state["reply"]`.
  - Appends the result's `content` to `state["conversation"]`.
  - Returns the updated state.

## Step 4: Implement the tool step
- [x] Define an async function `tool_step(state: State) -> State` that:
  - Gets the last message in the conversation (the model's last Content).
  - Extracts the tool calls from that Content's parts.
  - For each tool call:
    - Calls `await call_tool(session, call.name, call.args, state["asker_id"])` with timing.
    - Appends a tool step to `state["steps"]` using `tool_step(call.name, result, seconds)`.
    - Appends `{"name": call.name, "data": result}` to `state["tool_results"]`.
    - Collects the (call, result) tuple for the tool reply.
  - Appends the tool reply Content to `state["conversation"]` using `tool_reply(calls_and_results)`.
  - Returns the updated state.
- [x] Note: `session` needs to be available in this function. We'll pass it via the state or use a closure.

## Step 5: Implement the routing edge
- [x] Define a function `should_continue(state: State) -> str` that:
  - Checks if `state["ai_calls"] >= MAX_AI_CALLS`. If yes, return `END`.
  - Checks if the last message in the conversation has tool calls (look at the last Content's parts). If yes, return `"tool_step"`.
  - Otherwise, return `END`.

## Step 6: Build and run the graph
- [x] In the `answer()` function:
  - Get the tool list: `tools = await list_tools(session)`.
  - Create the initial state with the user's message as the first Content in the conversation.
  - Create a `StateGraph(State)`.
  - Add the `model_step` node.
  - Add the `tool_step` node.
  - Set `model_step` as the entry point.
  - Add a conditional edge from `model_step` using `should_continue`.
  - Add an edge from `tool_step` back to `model_step`.
  - Compile the graph.
  - Run the graph with the initial state: `result = await graph.ainvoke(initial_state)`.
  - Return a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results` from the final state.

## Step 7: Handle the session in tool_step
- [x] Since `tool_step` needs access to `session`, and LangGraph nodes receive only `state`:
  - Option A: Store `session` in the state (requires making State accept `session: ClientSession`).
  - Option B: Use a closure by defining `tool_step` inside `answer()` where `session` is in scope.
- [x] Choose Option B for simplicity: define `model_step`, `tool_step`, and `should_continue` as inner functions inside `answer()`.

## Step 8: Verify the implementation
- [ ] Run `uv run pytest tests/test_module3b.py` and check all tests pass.
- [ ] Run the success criteria commands and verify outputs.
- [ ] Run `uv run check.py` and ensure all checks pass.
