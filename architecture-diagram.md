# FinnacleDesk Architecture Diagrams

This document contains Mermaid diagrams visualizing the system architecture, data flows, and component interactions.

## System Architecture Overview

```mermaid
graph TB
    subgraph Client["Client Layer"]
        Browser[Web Browser]
        ChatUI[Chat Interface]
        ReceiptUpload[Receipt Upload]
        ManagerPortal[Manager Portal]
    end

    subgraph WebServer["Application Layer - FastAPI Server"]
        Main[main.py<br/>Routes & Server]
        Handler[handler.py<br/>Message Handler]
        Guard[guard.py<br/>Privacy Guard]
    end

    subgraph Processing["Processing Layer"]
        Agent[agent.py<br/>LangGraph Agent]
        ReceiptFlow[receipt_flow.py<br/>Receipt Workflow]
        ClaimDecision[claim_decision.py<br/>Decision Engine]
        Approvals[approvals.py<br/>Approval Logic]
    end

    subgraph AI["AI Services"]
        Gemini[Google Gemini API<br/>- Flash for Chat<br/>- Vision for OCR<br/>- Embeddings]
        ModelMode[model_mode.py<br/>Recording System]
    end

    subgraph MCP["MCP Layer"]
        MCPRuntime[mcp_runtime.py<br/>Session Manager]
        MCPServer[finnacle_mcp_server<br/>FastMCP Server]
        Tools[Tools:<br/>• search_handbook<br/>• get_my_expense_claims]
    end

    subgraph Data["Data Layer"]
        ClaimsDB[(SQLite<br/>claims.db)]
        ChromaDB[(ChromaDB<br/>Vector Index)]
        CSV[CSV Files<br/>employees.csv<br/>rule_card.csv]
        Handbook[handbook/<br/>finance-policy.md]
    end

    Browser --> Main
    ChatUI --> Main
    ReceiptUpload --> Main
    ManagerPortal --> Main
    
    Main --> Handler
    Handler --> Guard
    Handler --> Agent
    Handler --> ReceiptFlow
    Handler --> Approvals
    
    Agent --> MCPRuntime
    MCPRuntime --> MCPServer
    MCPServer --> Tools
    
    Tools --> ChromaDB
    Tools --> ClaimsDB
    
    ReceiptFlow --> ClaimDecision
    ClaimDecision --> ClaimsDB
    
    Agent --> ModelMode
    ReceiptFlow --> ModelMode
    ModelMode --> Gemini
    
    Approvals --> ClaimsDB
    
    ClaimsDB -.-> CSV
    ChromaDB -.-> Handbook

    style Client fill:#e1f5ff
    style WebServer fill:#fff4e1
    style Processing fill:#f0e1ff
    style AI fill:#ffe1e1
    style MCP fill:#e1ffe1
    style Data fill:#ffffcc
```

## Request Flow: Policy Question

```mermaid
sequenceDiagram
    actor Employee
    participant Browser
    participant FastAPI as main.py
    participant Handler as handler.py
    participant Guard as guard.py
    participant Agent as agent.py<br/>(LangGraph)
    participant MCP as MCP Runtime
    participant MCPServer as finnacle_mcp_server
    participant ChromaDB
    participant Gemini as Google Gemini

    Employee->>Browser: "What is my meal limit?"
    Browser->>FastAPI: POST /api/chat
    FastAPI->>Handler: handle(message, asker)
    Handler->>Handler: Validate employee (CSV)
    Handler->>Guard: refusal_for(text, asker_id)
    Guard-->>Handler: None (PASS)
    
    Handler->>Agent: answer(session, text, asker_id)
    
    Note over Agent: LangGraph StateGraph starts
    Agent->>MCPServer: list_tools()
    MCPServer-->>Agent: [search_handbook, get_my_expense_claims]
    
    Agent->>Gemini: generate_content(contents, tools)
    Note over Gemini: AI decides to search handbook
    Gemini-->>Agent: tool_calls=[search_handbook]
    
    Agent->>MCPServer: call_tool(search_handbook, {question: "..."})
    MCPServer->>ChromaDB: query(embedded_question, top_k=5)
    ChromaDB-->>MCPServer: [FIN-001: score 0.81, ...]
    MCPServer-->>Agent: JSON passages
    
    Agent->>Gemini: generate_content(messages + tool_results)
    Note over Gemini: AI writes answer citing FIN-001
    Gemini-->>Agent: "Your meal limit for Grade 3 is ₹2,500..."
    
    Note over Agent: LangGraph ends (no more tool_calls)
    Agent-->>Handler: {reply, steps, tool_results, usage}
    
    Handler->>Handler: Add citations from tool_results
    Handler->>Handler: Add confidence (score >= 0.7 = verified)
    Handler-->>FastAPI: Response with citations
    FastAPI-->>Browser: JSON response
    Browser-->>Employee: Display answer + sources
```

## Request Flow: Receipt Submission

```mermaid
sequenceDiagram
    actor Employee
    participant Browser
    participant Handler as handler.py
    participant ReceiptFlow as receipt_flow.py
    participant ReceiptReader as receipt_reader.py
    participant Gemini as Gemini Vision
    participant ClaimsStore as claims_store.py
    participant DB as SQLite DB

    Employee->>Browser: Upload receipt photo
    Browser->>Handler: POST /api/chat (image: base64)
    Handler->>ReceiptFlow: handle_image(message, employee)
    
    ReceiptFlow->>ReceiptFlow: Validate MIME type
    ReceiptFlow->>ReceiptFlow: Decode base64
    
    ReceiptFlow->>ReceiptReader: read_receipt(bytes, mime)
    ReceiptReader->>Gemini: generate_content(image, schema)
    Note over Gemini: Extract vendor, date, total, category
    Gemini-->>ReceiptReader: JSON: {vendor, date, total, category, ...}
    ReceiptReader-->>ReceiptFlow: Parsed receipt data
    
    ReceiptFlow->>ClaimsStore: save_waiting_claim(employee_id, fields)
    ClaimsStore->>DB: INSERT INTO waiting_claims
    DB-->>ClaimsStore: Success
    
    ReceiptFlow-->>Handler: Confirmation response + choices
    Handler-->>Browser: {reply, choices: ["Yes, file it", "Cancel"]}
    Browser-->>Employee: Show parsed values + buttons
    
    Note over Employee: Employee clicks "Yes, file it"
    
    Employee->>Browser: "Yes, file it"
    Browser->>Handler: POST /api/chat
    Handler->>ReceiptFlow: handle_waiting(text, employee)
    
    ReceiptFlow->>ClaimsStore: get_waiting_claim(employee_id)
    ClaimsStore->>DB: SELECT FROM waiting_claims
    DB-->>ClaimsStore: Waiting claim data
    
    ReceiptFlow->>ReceiptFlow: Parse confirmation
    ReceiptFlow->>ReceiptFlow: Run decision engine (NO AI)
    
    Note over ReceiptFlow: Check FIN-001, FIN-003, FIN-008, AUTO-001
    
    ReceiptFlow->>ClaimsStore: save_decided_claim(claim, result)
    ClaimsStore->>DB: BEGIN TRANSACTION
    ClaimsStore->>DB: INSERT INTO claims
    ClaimsStore->>DB: INSERT INTO claim_checks (multiple)
    ClaimsStore->>DB: DELETE FROM waiting_claims
    ClaimsStore->>DB: COMMIT
    DB-->>ClaimsStore: Claim ID (EXP-0042)
    
    ReceiptFlow-->>Handler: Decision result + checks
    Handler-->>Browser: {reply: "Approved (AUTO-001)", steps: [...]}
    Browser-->>Employee: Show decision + rule checks
```

## Request Flow: Manager Approval

```mermaid
sequenceDiagram
    actor Manager
    participant Browser
    participant FastAPI as approval_pages.py
    participant Approvals as approvals.py
    participant Links as links.py
    participant DB as SQLite DB

    Note over DB: Claim status = manager_review
    
    Manager->>Browser: Open /manager inbox
    Browser->>FastAPI: GET /manager
    FastAPI->>Approvals: waiting_claims()
    Approvals->>DB: SELECT claims WHERE status='manager_review'
    DB-->>Approvals: Pending claims
    
    Approvals->>Approvals: request_approval(claim) for each
    Note over Approvals: Generate HMAC-SHA256 signed tokens<br/>claim_id.decision.expiry.signature
    Approvals->>DB: INSERT INTO approval_requests
    
    Approvals-->>FastAPI: Claims + links
    FastAPI-->>Browser: HTML with Approve/Reject links
    Browser-->>Manager: Show inbox with links
    
    Manager->>Browser: Click Approve link
    Browser->>FastAPI: GET /approve?t={token}
    FastAPI->>Approvals: view_for_token(token)
    Approvals->>Links: check_token(token, key, now)
    
    Note over Links: 1. Parse token<br/>2. Verify HMAC signature<br/>3. Check expiry<br/>4. Check DB expiry matches
    
    Links-->>Approvals: outcome="ok", claim_id, decision
    Approvals->>DB: SELECT claim details
    DB-->>Approvals: Claim data
    Approvals-->>FastAPI: {outcome: "ok", claim: {...}, waiting: true}
    FastAPI-->>Browser: Confirm page HTML
    Browser-->>Manager: Show claim + [Confirm] button
    
    Manager->>Browser: Click Confirm
    Browser->>FastAPI: POST /approve (t={token})
    FastAPI->>Approvals: decide(token)
    
    Approvals->>Links: check_token() again
    Links-->>Approvals: outcome="ok"
    
    Approvals->>DB: BEGIN IMMEDIATE
    Approvals->>Links: record_decision(conn, claim_id, new_status)
    
    Note over Links: Guarded UPDATE:<br/>SET status='approved', decided_by='manager'<br/>WHERE claim_id='...' AND status='manager_review'
    
    Links->>DB: UPDATE claims ... WHERE status='manager_review'
    DB-->>Links: rowcount = 1 (this click was first)
    
    Approvals->>DB: UPDATE approval_requests SET decision='approve'
    Approvals->>DB: COMMIT
    
    Approvals-->>FastAPI: {outcome: "recorded", status: "approved"}
    FastAPI-->>Browser: Success page HTML
    Browser-->>Manager: "Decision recorded: approved"
```

## Module Architecture: LangGraph Agent

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> ModelStep : Start with user message
    
    state ModelStep {
        [*] --> ListTools
        ListTools --> CallGemini : With tool declarations
        CallGemini --> ParseResponse
        ParseResponse --> UpdateState : Add to messages, increment ai_calls
        UpdateState --> [*]
    }
    
    ModelStep --> Route : Check tool_calls
    
    state Route {
        [*] --> CheckToolCalls
        CheckToolCalls --> CheckAICalls : tool_calls exist
        CheckAICalls --> [*] : ai_calls < MAX_AI_CALLS
    }
    
    Route --> ToolStep : Has tool_calls & under limit
    Route --> End : No tool_calls OR at limit
    
    state ToolStep {
        [*] --> ForEachTool
        ForEachTool --> CallMCPTool
        CallMCPTool --> StoreResult
        StoreResult --> BuildToolReply
        BuildToolReply --> [*] : Add to messages
    }
    
    ToolStep --> ModelStep : Back to AI with results
    End --> [*] : Return final state

    note right of ModelStep
        Max 4 AI calls to prevent loops
        Each call adds to token count
    end note
    
    note right of ToolStep
        Tools called via MCP
        Results in Gemini's format
    end note
```

## Module Architecture: Claim Decision Engine

```mermaid
flowchart TD
    Start([Employee confirms receipt]) --> LoadRules[Load rule_card.csv]
    LoadRules --> LoadGrade[Load employee grade]
    LoadGrade --> LoadClaims[Load earlier claims]
    LoadClaims --> GetToday[Get APP_NOW date]
    
    GetToday --> DecideFunc[claim_rules.decide_claim]
    
    subgraph StudentCode["Student's Code (Module 4)"]
        DecideFunc --> CheckLimit{FIN-001<br/>Within grade limit?}
        CheckLimit -->|Pass| CheckDeadline
        CheckLimit -->|Fail| MarkReview[Mark for manager_review]
        
        CheckDeadline{FIN-003<br/>Within 30 days?}
        CheckDeadline -->|Pass| CheckDupe
        CheckDeadline -->|Fail| RefuseDeadline[REFUSED<br/>FIN-003]
        
        CheckDupe{FIN-008<br/>Duplicate?}
        CheckDupe -->|No| InitApprove[Initial: APPROVED<br/>AUTO-001]
        CheckDupe -->|Yes| RefuseDupe[REFUSED<br/>FIN-008]
        
        MarkReview --> ReturnReview[Return manager_review]
        RefuseDeadline --> ReturnRefused
        RefuseDupe --> ReturnRefused[Return refused]
        InitApprove --> ReturnApproved[Return approved]
    end
    
    ReturnApproved --> CheckGuards{Desk Guardrails}
    
    subgraph Guardrails["AUTO-001 Guardrails (Given Code)"]
        CheckGuards --> IsMeal{Category = meal?}
        IsMeal -->|No| OverrideReview
        IsMeal -->|Yes| NoOrders{Receipt text clean?}
        NoOrders -->|Has orders| OverrideReview[Override to<br/>manager_review]
        NoOrders -->|Clean| UnderAutoLimit{Amount ≤ ₹3,000?}
        UnderAutoLimit -->|No| OverrideReview
        UnderAutoLimit -->|Yes| FinalApprove[Final: APPROVED]
    end
    
    ReturnReview --> SaveReview[Save as manager_review]
    ReturnRefused --> SaveRefused[Save as refused]
    FinalApprove --> SaveApproved[Save as approved]
    OverrideReview --> SaveReview
    
    SaveApproved --> GenerateResponse[Generate response<br/>with checks]
    SaveRefused --> GenerateResponse
    SaveReview --> GenerateResponse
    
    GenerateResponse --> SaveDB[(Save to claims table<br/>+ claim_checks table)]
    SaveDB --> End([Show decision to employee])
    
    style StudentCode fill:#ffe1e1
    style Guardrails fill:#e1f5ff
```

## Module Architecture: MCP Integration

```mermaid
graph TB
    subgraph MainProcess["Main Process (FastAPI)"]
        Handler[handler.py]
        Agent[agent.py]
        MCPRuntime[mcp_runtime.py]
    end
    
    subgraph ThreadPool["Thread Pool Executor"]
        Thread1[Worker Thread 1]
        Thread2[Worker Thread 2]
        Thread3[Worker Thread 3]
    end
    
    subgraph EventLoops["Event Loops (per message)"]
        Loop1[Event Loop 1]
        Loop2[Event Loop 2]
        Loop3[Event Loop 3]
    end
    
    subgraph MCPProcess["Separate Process: finnacle_mcp_server"]
        MCPServer[server.py<br/>FastMCP]
        
        subgraph Tools["MCP Tools"]
            SearchTool[search_handbook]
            ClaimsTool[get_my_expense_claims]
        end
        
        HandbookSearch[handbook_search.py]
        ClaimsStore[claims_store.py]
    end
    
    subgraph Databases["Data Storage"]
        ChromaDB[(ChromaDB<br/>Vector Index)]
        SQLite[(SQLite<br/>claims.db)]
    end
    
    Handler -->|run_with_mcp| MCPRuntime
    MCPRuntime -->|Submit to pool| ThreadPool
    
    Thread1 --> Loop1
    Thread2 --> Loop2
    Thread3 --> Loop3
    
    Loop1 -->|stdio_client| MCPServer
    Loop2 -->|stdio_client| MCPServer
    Loop3 -->|stdio_client| MCPServer
    
    Agent -->|async call_tool| Loop1
    
    MCPServer --> SearchTool
    MCPServer --> ClaimsTool
    
    SearchTool --> HandbookSearch
    ClaimsTool --> ClaimsStore
    
    HandbookSearch --> ChromaDB
    ClaimsStore --> SQLite
    
    style MainProcess fill:#fff4e1
    style ThreadPool fill:#e1ffe1
    style EventLoops fill:#e1f5ff
    style MCPProcess fill:#f0e1ff
    style Databases fill:#ffffcc
```

## Module Architecture: Model Recording System

```mermaid
flowchart TD
    Start([AI call needed]) --> CheckMode{MODEL_MODE?}
    
    CheckMode -->|live| CallGemini[Call Gemini API]
    CheckMode -->|record| CallGeminiRecord[Call Gemini API]
    CheckMode -->|replay| LoadFile
    
    CallGemini --> LogLive[Log: live]
    LogLive --> ReturnLive[Return response]
    
    CallGeminiRecord --> SaveRecording[Save to evals/recordings/<br/>SHA-256 hash.json]
    SaveRecording --> LogRecord[Log: recorded]
    LogRecord --> ReturnRecord[Return response]
    
    LoadFile{Recording exists?}
    LoadFile -->|Yes| LoadJSON[Load JSON file]
    LoadFile -->|No| ThrowError[Throw MissingRecording]
    
    LoadJSON --> LogReplay[Log: replayed]
    LogReplay --> ReturnReplay[Return saved response]
    
    ThrowError --> TestFails[Test fails with clear message]
    
    ReturnLive --> End([Continue execution])
    ReturnRecord --> End
    ReturnReplay --> End
    
    subgraph KeyGeneration["Request Key Generation"]
        Request[Gemini Request] --> StableText[Extract stable text:<br/>• Contents without thoughts<br/>• System instruction<br/>• Tool names sorted<br/>• Function calling config]
        StableText --> Hash[SHA-256 hash]
        Hash --> Filename[abc123def456...json]
    end
    
    SaveRecording -.Uses.-> KeyGeneration
    LoadFile -.Uses.-> KeyGeneration
    
    style KeyGeneration fill:#e1f5ff
```

## Database Schema with Relationships

```mermaid
erDiagram
    CLAIMS ||--o{ CLAIM_CHECKS : has
    CLAIMS ||--o| APPROVAL_REQUESTS : may_need
    CLAIMS }o--|| EMPLOYEES : submitted_by
    WAITING_CLAIMS }o--|| EMPLOYEES : waiting_for
    
    CLAIMS {
        text claim_id PK
        text employee_id FK
        text expense_date
        text vendor
        text category
        real amount
        text status
        text decided_by
        text submitted_on
        integer flagged
        text flag_reason
    }
    
    CLAIM_CHECKS {
        integer id PK
        text claim_id FK
        integer position
        text rule_id
        text name
        text checked
        integer passed
    }
    
    WAITING_CLAIMS {
        text employee_id PK
        text vendor
        text expense_date
        real amount
        text category
        text printed_text
        text instructions_found
    }
    
    APPROVAL_REQUESTS {
        text claim_id PK_FK
        text issued_at
        integer expires_at
        text decision
        text decided_at
    }
    
    EMPLOYEES {
        text employee_id PK
        text name
        text title
        text department
        text location
        text grade
    }
```

## Component Dependencies

```mermaid
graph LR
    subgraph Core["Core Application"]
        Main[main.py]
        Handler[handler.py]
    end
    
    subgraph AIModules["AI Modules"]
        Agent[agent.py]
        ModelTools[model_tools.py]
        ModelMode[model_mode.py]
        Guard[guard.py]
    end
    
    subgraph ReceiptModules["Receipt Processing"]
        ReceiptFlow[receipt_flow.py]
        ReceiptReader[receipt_reader.py]
        ClaimDecision[claim_decision.py]
        ClaimRules[claim_rules.py]
    end
    
    subgraph ApprovalModules["Approval System"]
        Approvals[approvals.py]
        ApprovalPages[approval_pages.py]
        Links[links.py]
    end
    
    subgraph DataAccess["Data Access"]
        ClaimsStore[claims_store.py]
        AppNow[app_now.py]
    end
    
    subgraph MCPLayer["MCP Layer"]
        MCPRuntime[mcp_runtime.py]
        MCPServer[finnacle_mcp_server/server.py]
        HandbookSearch[handbook_search.py]
    end
    
    subgraph External["External Services"]
        Gemini[Google Gemini API]
        ChromaDB[ChromaDB]
        SQLite[SQLite DB]
    end
    
    Main --> Handler
    Handler --> Guard
    Handler --> Agent
    Handler --> ReceiptFlow
    Handler --> Approvals
    
    Agent --> ModelTools
    Agent --> MCPRuntime
    ModelTools --> ModelMode
    
    ReceiptFlow --> ReceiptReader
    ReceiptFlow --> ClaimDecision
    ReceiptReader --> ModelMode
    
    ClaimDecision --> ClaimRules
    ClaimDecision --> ClaimsStore
    
    ApprovalPages --> Approvals
    Approvals --> Links
    Approvals --> ClaimsStore
    
    ClaimsStore --> AppNow
    ClaimsStore --> SQLite
    
    MCPRuntime --> MCPServer
    MCPServer --> HandbookSearch
    MCPServer --> ClaimsStore
    
    HandbookSearch --> ChromaDB
    ModelMode --> Gemini
    
    style Core fill:#fff4e1
    style AIModules fill:#ffe1e1
    style ReceiptModules fill:#f0e1ff
    style ApprovalModules fill:#e1ffe1
    style DataAccess fill:#ffffcc
    style MCPLayer fill:#e1f5ff
    style External fill:#f0f0f0
```

## Token Flow and AI Call Tracking

```mermaid
flowchart TD
    Start([Request arrives]) --> InitTokens[Initialize token counters:<br/>input=0, output=0, total=0]
    
    InitTokens --> FirstAI[AI Call 1: User message + tools]
    FirstAI --> AddTokens1[Add tokens:<br/>input += prompt_tokens<br/>output += candidates_tokens]
    
    AddTokens1 --> CheckTools1{Has tool_calls?}
    CheckTools1 -->|Yes| CallTools[Call MCP tools]
    CheckTools1 -->|No| FinalResponse
    
    CallTools --> SecondAI[AI Call 2: Tool results]
    SecondAI --> AddTokens2[Add tokens:<br/>input += prompt_tokens<br/>output += candidates_tokens]
    
    AddTokens2 --> CheckTools2{Has tool_calls?}
    CheckTools2 -->|Yes & calls<4| CallTools
    CheckTools2 -->|No or calls≥4| FinalResponse[Final response]
    
    FinalResponse --> Trace[LangSmith trace records:<br/>• Total tokens<br/>• Per-call breakdown<br/>• Tool call details]
    
    Trace --> UsageField[Return in response:<br/>usage: {<br/>  ai_calls: 2<br/>  input_tokens: 610<br/>  output_tokens: 132<br/>  total_tokens: 742<br/>  seconds: 1.8<br/>}]
    
    UsageField --> Display[UI displays token usage]
    
    style FirstAI fill:#ffe1e1
    style SecondAI fill:#ffe1e1
    style Trace fill:#e1f5ff
```

---

**How to view these diagrams:**
1. Copy any diagram block to [Mermaid Live Editor](https://mermaid.live/)
2. GitHub/GitLab will render them automatically in Markdown
3. VS Code with Mermaid extension shows them inline
4. Many documentation platforms (Notion, Confluence) support Mermaid
