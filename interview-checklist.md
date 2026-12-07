# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

[1.]
1->Every part has different roles to play which makes it easy for us to test and debug the code. The chat page communicates with the server and handler.py processes messages.

3a->For module 3a, we mainly create tools using mcp servers (Fastmpi) through which the kiro accesses the tool we created which is get my expense claims in server.py to get employee's claims.

3b-> The chat page sends msg to handler.py, which checks the guard and passes valid requests to the LangGraph. The agent then interacts with MCP tools to get the expense claims.

6->Our project has different parts for the chat page, backend, AI, and the tools. Each part has different jobs to do. In mod 6, we also added evals and GitHub Actions.

[2.]
2->We use a handbook search to retrieve relevant financial rules and their rule IDs. The system checks whether the quoted rule ID actually exists in the search results, which helps the ai to avoid making up things.The agent has limited permissions and can only perform the operations allowed by its tools.

6->We use RAG to find the correct finance rules before answering. In mod 6, we added tests using saved responses to check if the answers are correct.

[3.]
3a-> The asked_id is not allowed to search through the employee.csv and we do not pass the employee_id parameter in the main tool only context is passed to avoid prompt injection  .  The ai  model is not allowed to decide whose expense claims it can access.

3b->The guard blocks requests for other employees' claims before any AI call. the agent has a four-call limit.

4->The agent doesnt allow duplicate filing option  in rule  fin-008 and in fin 003 the claim must be filed within 30 days of expense date. Here the agent is not allowed to approve automatically withotu checking the rules first.

5->In mod 5, system doesn't allow unauthorized or repeated manager decisions. The approval links are signed by HMAC and signatures are verified and hmac is compared.
       
 [4.]
1->We use exponential backoff to retry failed Gemini API calls up to 3 times, with increasing wait times. 

[5.]
1->Only necessary info and dumy employee data should be sent to the AI model. API keys are stored securely in .env.

3a-> We use dummy data or synthetic data here for employee id and expense which is stored in the .csv file

[6.]
2->We use different data structures for different tasks. 

3b->I used a graph in LangGraph with model and tool nodes connected by edges.

4->here a decision table is used and set from python is used which has the (vendor,date) pairs. These are used to check for duplicate claims and also check if it is filed within 30 days of expense date.

5->In mod 5, we use Hash based Message Authentication Code to verify that approval links haven't been tampered with.

[7.]
1->We track prompt tokens, response tokens, total tokens and response time for each answer. LangSmith helps us monitor token usage and API costs.

3a-> this claims tools retrives data locally from the given csv files so as for now there are no llm calls.

3b->The agent allows a maximum of 4 AI calls per message to control API usage and prevent infinite loops and at & after 4th call the request stops.

4->The decision making is free because it runs locally on python and th eslower part is gemini reading the script.

6->In mod 6, we use replay mode, which uses saved responses instead of calling gemini again and again, so running evals doesn't cost extra API money.

[8.]
1->I worked module by module, following the GUIDE. workflow and using Kiro to understand requirements and implement features. I tested at every stage.

 3a->For module 3a, we only created claims tools which are accessed through the mcp servers and data retrieval is done from the csv file already given. 

3b->I implemented MCP tool in Module 3a and created guard and LangGraph in Module 3b. This module was focused on providing confidentiality towards access of other employee's claims and data.

4->For module 4, i learnt how to use sets and check duplicates and apply rules to not allow prompt injection attacks.

5->In mod 5, I implemented secure manager approval using HMAC. I worked on approvals.py to record manager decisions.

6->In mod 6, I added two receipt test cases and checked that they passed using replay mode i.e. using saved responses and GitHub Actions.
