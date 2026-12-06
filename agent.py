"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, passed between nodes in the graph."""
    conversation: list[types.Content]  # Messages to and from Gemini
    tools: list[dict]  # MCP tool list
    asker_id: str  # Who is asking
    steps: list[dict]  # "What I did" lines
    ai_calls: int  # How many AI calls made so far
    input_tokens: int  # Summed across AI calls
    output_tokens: int  # Summed across AI calls
    total_tokens: int  # Summed across AI calls
    tool_results: list[dict]  # Tool name and data for each tool call
    reply: str  # The final answer text


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the MCP tools
    tools = await list_tools(session)
    
    # Define the nodes and routing as inner functions so they can access session
    async def model_step(state: State) -> State:
        """Call the AI model and update state with the result."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add up tokens
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store the reply text if present
        if result["text"]:
            state["reply"] = result["text"]
        
        # Append the model's Content to conversation
        state["conversation"].append(result["content"])
        
        return state
    
    async def tool_step_node(state: State) -> State:
        """Call the requested tools and update state with results."""
        # Get the last message (the model's response with tool calls)
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the parts
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
                seconds = round(time.time() - start, 2)
                
                # Append tool step
                state["steps"].append(make_tool_step(call.name, result, seconds))
                
                # Collect tool result
                state["tool_results"].append({"name": call.name, "data": result})
                
                calls_and_results.append((call, result))
            except Exception as e:
                seconds = round(time.time() - start, 2)
                
                # Append error step
                state["steps"].append(make_tool_step(call.name, e, seconds))
                
                calls_and_results.append((call, e))
        
        # Append the tool reply Content to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def should_continue(state: State) -> str:
        """Decide whether to continue to tools, back to model, or end."""
        # Stop if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tool_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    compiled_graph = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Run the graph
    final_state = await compiled_graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
