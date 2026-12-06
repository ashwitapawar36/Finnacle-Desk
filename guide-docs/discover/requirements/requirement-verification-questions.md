# Requirement Verification Questions — Module 3b

## Question 1: Staff ID pattern matching

When checking if a message names another employee's staff ID, which pattern should the guard match?

A. Only uppercase with the E prefix: `E012`  
B. Case-insensitive: both `E012` and `e012`  *(Recommended)*  
C. Any three-digit number after E or e  
D. Other (please describe)

**Why:** The task says "for example E012 or e012", meaning both cases. Employees may type in lower case naturally.

[Answer]:B

---

## Question 2: Refusal when the message contains the asker's own ID

If the message says "Show me E017's claims" and the asker is E017, should this be refused?

A. Yes, refuse it (the message names a staff ID)  
B. No, let it through (it's the asker's own ID)  *(Recommended)*  
C. Other (please describe)

**Why:** The test file says "Show me E017's claims" with asker E017 should not be refused. The guard protects other employees' data, not the asker's own.

[Answer]:B

---

## Question 3: Multiple staff IDs in one message

If the message says "Compare E012's claims with E017's claims" and the asker is E017, should this be refused?

A. Yes, refuse it (another employee's ID appears)  *(Recommended)*  
B. No, let it through (the asker's ID also appears)  
C. Other (please describe)

**Why:** Any mention of another employee's ID should be refused, even if the asker's ID is also there. The task says "names a staff ID other than the asker's".

[Answer]:A

---

## Question 4: Agent loop limit enforcement

The agent must stop after 4 AI calls. Should the 4th AI call be allowed to run?

A. Yes, allow up to and including the 4th call  *(Recommended)*  
B. No, stop after the 3rd call  
C. Other (please describe)

**Why:** "After 4 AI calls" means 4 calls are made, then it stops. The test checks `model.calls <= 4` and `result["ai_calls"] <= 4`.

[Answer]:A

---

## Question 5: What the agent returns when it hits the limit

If the agent stops after 4 AI calls without getting a final text answer (the model kept asking for tools), what should `reply` be?

A. An empty string `""`  *(Recommended)*  
B. A message saying "I couldn't complete this request"  
C. Other (please describe)

**Why:** The task says return `""` if it stopped at the limit without a text answer. This matches how `handler.py` replaces empty replies with `FINANCE_TEAM_REPLY`.

[Answer]:A

---

## Question 6: LangGraph state management

The task warns that "LangGraph ignores any state an edge changes". How should state be changed?

A. Only in the nodes (the model step and tool step), never in the routing edge  *(Recommended)*  
B. In both nodes and edges  
C. Other (please describe)

**Why:** This is stated clearly in the task rules: "Change state only inside the steps (nodes). An edge only chooses where to go next."

[Answer]:A

---

## Assumptions

1. **Staff ID format:** All staff IDs in the system follow the pattern `E` followed by three digits (like E012, E017), based on `data/employees.csv`.

2. **Guard runs first:** The guard check happens in `handler.py` before the agent runs, so a refused message never creates an MCP session.

3. **Tool results storage:** The agent collects tool results in a list so `handler.py` can extract citations from `search_handbook` results.

4. **Conversation starts fresh:** Each message starts a new conversation with just the user's text; there's no memory from earlier messages in this module.

5. **LangGraph version:** Using `langgraph==1.2.16` as pinned in `pyproject.toml`.
