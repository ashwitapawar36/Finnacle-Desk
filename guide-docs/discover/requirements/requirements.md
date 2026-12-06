# Requirements — Module 3b: Guard and Agent

## Goal

Add an AI agent to FinnacleDesk that uses a small loop to decide which tools to call and answer the employee's question. The agent must enforce two code-level guardrails: refuse requests about other employees' data before any AI call, and stop after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard function checks the message text before any AI or MCP work starts. If the message contains a staff ID pattern (E followed by three digits, case-insensitive) that does not match the asker's own ID, the guard returns a refusal with a title and reason. The asker's own ID, or no staff ID at all, is allowed through. For example, "Show me E012's claims" from employee E017 is refused; "Show me E017's claims" from E017 is allowed; "Compare E012's claims with E017's claims" from E017 is refused because it names E012.

**Test:** The test suite checks that messages naming other employees' IDs are refused, messages with the asker's own ID or no ID pass, and refused messages make no AI call and no tool call.

### FR2: Agent loop with model and tool steps
The agent uses a LangGraph StateGraph with two nodes and one routing edge. The model node calls `call_model()` from `model_tools.py` to ask Gemini which tools to use or to give a final answer. The tool node calls each requested tool using `call_tool()` from `model_tools.py` with the asker's ID in the metadata. The routing edge sends the work back to the model after tool calls, or ends the loop after a final answer or when the limit is reached.

**Test:** The test suite checks that the agent calls tools, then answers, and that the reply and steps are returned correctly.

### FR3: Agent stops after 4 AI calls
The agent counts how many times it has called the model. After the 4th call, the loop ends, even if the model is still asking for tools. If the agent hits the limit without getting a text answer, the reply is an empty string, which `handler.py` replaces with a message directing the employee to contact Finance.

**Test:** The test suite gives the agent a fake model that never stops asking for tools, and checks that the agent makes at most 4 AI calls.

### FR4: Steps are returned in order
The agent returns the "What I did" steps in the order they happened: AI call 1, tool call, AI call 2, tool call, and so on. Each AI step uses `ai_step()` and each tool step uses `tool_step()` from `model_tools.py`.

**Test:** The test suite checks that the returned steps list has the kinds `["ai", "tool", "ai"]` for a simple two-call conversation.

### FR5: Usage and tool results are collected
The agent sums the input tokens, output tokens and total tokens across all AI calls, and collects the tool results (tool name and data) so `handler.py` can extract citations from `search_handbook` results.

**Test:** The test suite checks that token counts are added up correctly.

## Guardrails

### GR1: Other employees' data never reaches the model (enforced in code)
The guard runs in `handler.py` before the agent. If the guard returns a refusal, `handler.py` returns immediately without calling the agent, so the message never reaches the AI model or the MCP tools. A prompt can be talked around, but code enforcement prevents any leakage.

**How enforced:** The guard uses a regular expression to find staff ID patterns in the message text. If any ID other than the asker's is found, the function returns a refusal dict. `handler.py` checks for this refusal before calling `run_with_mcp()`.

**Test:** The test suite confirms that a refused message results in zero AI calls and zero tool calls.

### GR2: The agent cannot loop forever (enforced in code)
The agent keeps a counter of AI calls in its state. The routing edge checks this counter: if it has reached 4, the edge returns `END` instead of routing back to the model, regardless of what the model wants.

**How enforced:** The state includes an `ai_calls` counter. The model node increments it. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` before allowing another model call.

**Test:** The test suite gives the agent a model that requests tools 100 times, and checks that the agent stops after exactly 4 AI calls.

## What Will Not Be Done

This module implements only the guard and the agent. These features are in the full build but not in this module:
- Conversation memory across messages
- Asking the employee clarifying questions
- An allow-list of staff IDs the employee may ask about (for managers or Finance team members)
