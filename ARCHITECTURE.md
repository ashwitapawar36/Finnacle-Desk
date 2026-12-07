# FinnacleDesk Architecture

This document provides detailed architecture diagrams showing how all components and modules connect.

## High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 CLIENT LAYER                                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐  │
│  │                         Web Browser                                     │  │
│  │                                                                         │  │
│  │  ┌───────────────┐  ┌───────────────┐  ┌──────────────────────────┐  │  │
│  │  │  Chat UI      │  │  Receipt      │  │  Manager Approval        │  │  │
│  │  │  (Employee)   │  │  Upload       │  │  Portal                  │  │  │
│  │  └───────────────┘  └───────────────┘  └──────────────────────────┘  │  │
│  │                                                                         │  │
│  │  • Ask policy questions                                                │  │
│  │  • Upload receipt photos                                               │  │
│  │  • View claim history                                                  │  │
│  │  • Confirm/correct parsed receipts                                     │  │
│  └─────────────────────────────────────────────────────────────────────────┘  │
│                                    │                                           │
│                                    │ HTTPS                                     │
└────────────────────────────────────┼───────────────────────────────────────────┘
                                     │
┌────────────────────────────────────▼───────────────────────────────────────────┐
│                              APPLICATION LAYER                                 │
├────────────────────────────────────────────────────────────────────────────────┤
│                                                                                │
│  ┌──────────────────────────────────────────────────────────────────────────┐ │
│  │                     FastAPI Web Server (main.py)                         │ │
│  │                                                                          │ │
│  │  Routes:                                                                 │ │
│  │  • GET  /                 → Serve chat UI                               │ │
│  │  • GET  /api/employees    → Employee list                               │ │
│  │  • POST /api/chat         → Message handler                             │ │
│  │  • GET  /manager          → Approval inbox                              │ │
│  │  • GET  /approve          → Approval confirmation                       │ │
│  │  • POST /approve          → Record approval decision                    │ │
│  └────────────────────────┬─────────────────────────────────────────────────┘ │
│                           │                                                   │
│                           │                                                   │
│  ┌────────────────────────▼─────────────────────────────────────────────────┐ │
│  │                   Message Handler (handler.py)                           │ │
│  │                                                                          │ │
│  │  Flow:                                                                   │ │
│  │  1. Validate employee (employees.csv)                                   │ │
│  │  2. Receipt photo? → Receipt flow                                       │ │
│  │  3. Guard check → Privacy enforcement                                   │ │
│  │  4. Waiting claim? → Confirm/correct/cancel                             │ │
│  │  5. Otherwise → AI agent                                                │ │
│  │  6. Add citations & confidence                                          │ │
│  └────┬──────────────┬──────────────┬─────────────────┬────────────────────┘ │
│       │              │              │                 │                      │
└───────┼──────────────┼──────────────┼─────────────────┼──────────────────────┘
        │              │              │                 │
        │              │              │                 │
┌───────▼──────┐  ┌────▼─────┐  ┌────▼────────┐  ┌────▼──────────────────────┐
│   Receipt    │  │  Guard   │  │  AI Agent   │  │   Manager Approval        │
│   Flow       │  │  (3b)    │  │  (3b)       │  │   System (5)              │
│   (Module 4) │  │          │  │             │  │                           │
└──────────────┘  └──────────┘  └─────────────┘  └───────────────────────────┘
```

## Module-by-Module Architecture

### Module 1: Web Server & Basic Chat

```
┌─────────────────────────────────────────────────────────────┐
│                       Module 1                              │
│               Web Server & Chat Interface                   │
└─────────────────────────────────────────────────────────────┘

                    Browser
                       │
                       │ GET /
                       ▼
              ┌────────────────┐
              │   main.py      │  FastAPI server
              │                │
              │  Routes:       │
              │  • GET /       │───────► ui/index.html
              │  • /assets/*   │───────► ui/assets/*
              │                │
              │  • GET  /api/  │───────► data/employees.csv
              │    employees   │
              │                │
              │  • POST /api/  │
              │    chat        │
              └────────┬───────┘
                       │
                       │
                       ▼
              ┌────────────────┐
              │  handler.py    │  Minimal handler (Module 1)
              │                │
              │  • Load from   │◄────── data/employees.csv
              │    CSV         │
              │  • Echo back   │
              │    to chat     │
              └────────────────┘
```

### Module 2: Handbook Search & Citations

```
┌─────────────────────────────────────────────────────────────┐
│                       Module 2                              │
│          Semantic Search & Source Citations                 │
└─────────────────────────────────────────────────────────────┘

    build_index.py                     Query time
    (One-time setup)                   (Every search)
          │                                  │
          │                                  │
    ┌─────▼─────────┐                 ┌─────▼─────────┐
    │  Download     │                 │  Embed query  │
    │  handbook     │                 │  with Gemini  │
    │  from Google  │                 │  embeddings   │
    │  Docs         │                 └───────┬───────┘
    └───────┬───────┘                         │
            │                                  │
    ┌───────▼────────┐                        │
    │  Clean         │                        │
    │  Markdown      │                        │
    │  artifacts     │                        │
    └───────┬────────┘                        │
            │                                  │
    ┌───────▼────────┐                        │
    │  Split into    │                        │
    │  rules by      │                        │
    │  heading       │                        │
    │  (FIN-001...)  │                        │
    └───────┬────────┘                        │
            │                                  │
    ┌───────▼────────┐                        │
    │  Embed each    │                        │
    │  rule with     │                        │
    │  Gemini        │                        │
    └───────┬────────┘                        │
            │                                  │
            │                                  │
    ┌───────▼─────────────────────────────────▼──────┐
    │          ChromaDB Vector Store                 │
    │                                                 │
    │  Collection: finance_handbook                  │
    │  Distance: Cosine similarity                   │
    │  Dimension: 768 (Gemini embedding-2)           │
    │                                                 │
    │  Documents: 20+ Finance Policy rules           │
    │  Metadata: rule_id, title, text, source        │
    └───────┬─────────────────────────────────────────┘
            │
            │ Top 5 matches
            │ with scores
            ▼
    ┌────────────────┐
    │  handler.py    │
    │                │
    │  Adds:         │
    │  • citations   │────► Rule IDs from passages
    │  • confidence  │────► "verified" if score ≥ 0.7
    └────────────────┘
```

**Confidence Levels:**
- **verified**: Best match score ≥ 0.7
- **partial**: Best match score < 0.7
- **unsure**: Search ran but no rules cited in answer

### Module 3a: Claims Tool (MCP)

```
┌──────────────────────────────────────────────────────────────┐
│                       Module 3a                              │
│            MCP Server & Claims Tool                          │
└──────────────────────────────────────────────────────────────┘

   Employee asks:                       Main Process
   "Show my claims"                   (FastAPI server)
         │                                   │
         │                                   │
         ▼                                   ▼
   ┌──────────────┐                   ┌──────────────┐
   │  handler.py  │                   │ mcp_runtime  │
   │              │                   │    .py       │
   │              │                   │              │
   │              │                   │  • Opens new │
   │              │                   │    event loop│
   │              │                   │  • Thread    │
   │              │                   │    pool      │
   └──────┬───────┘                   └──────┬───────┘
          │                                  │
          │                                  │ Stdio
          │                                  │ transport
          │                                  │
          │                            ┌─────▼─────────────────┐
          │                            │  Separate Process:    │
          │                            │  finnacle_mcp_server  │
          │                            │                       │
          │                            │  ┌─────────────────┐  │
          │                            │  │  server.py      │  │
          │                            │  │  (FastMCP)      │  │
          │                            │  │                 │  │
          │                            │  │  @mcp.tool()    │  │
          │                            │  │  def            │  │
          │                            │  │  get_my_        │  │
          │                            │  │  expense_       │  │
          │                            │  │  claims():      │  │
          │                            │  │                 │  │
          │                            │  │  • Read asker   │  │
          │                            │  │    from _meta   │  │
          │                            │  │  • Query DB     │  │
          │                            │  │  • Add status   │  │
          │                            │  │    words        │  │
          │                            │  └────────┬────────┘  │
          │                            └───────────┼───────────┘
          │                                        │
          │                                        │
          │                                  ┌─────▼─────────┐
          │                                  │ claims_store  │
          │                                  │     .py       │
          │                                  │               │
          │                                  │  SQLite DB:   │
          │                                  │  claims table │
          │                                  └───────────────┘
          │
          │ Returns: JSON list of claims
          │
          └──────────────► Employee sees claim history
```

**MCP Benefits:**
- Tools defined once, used by any MCP-compatible AI
- Separate process isolation
- Clear tool/agent boundary
- Easy to add new tools

### Module 3b: AI Agent with LangGraph

```
┌──────────────────────────────────────────────────────────────────┐
│                        Module 3b                                 │
│               AI Agent & Privacy Guard                           │
└──────────────────────────────────────────────────────────────────┘

   Employee: "What is my meal limit?"
        │
        │
   ┌────▼─────────────┐
   │   handler.py     │
   │                  │
   │  1. Validate     │◄──── employees.csv
   │     employee     │
   │                  │
   │  2. Guard check  │
   └────┬─────────────┘
        │
        │
   ┌────▼──────────┐
   │   guard.py    │  Privacy guard (runs BEFORE AI)
   │               │
   │  Checks for:  │
   │  • Other      │  "Show E017's claims" → REFUSE
   │    employee   │  "What is my limit?" → PASS
   │    IDs        │
   │               │
   └────┬──────────┘
        │ PASS
        │
        │
   ┌────▼──────────────────────────────────────────────────────────┐
   │               agent.py (LangGraph StateGraph)                 │
   │                                                               │
   │   State:                                                      │
   │   • messages: list[Content]  (Gemini format)                 │
   │   • steps: list[dict]        ("What I did" trace)            │
   │   • tool_results: list[dict]                                 │
   │   • tool_calls: list         (from last AI response)         │
   │   • ai_calls: int            (max 4)                         │
   │   • tokens: int                                              │
   │                                                               │
   │   ┌──────────────┐                                           │
   │   │ model_step() │  Call Gemini with tools                   │
   │   └──────┬───────┘                                           │
   │          │                                                    │
   │          │ tool_calls?                                       │
   │          │                                                    │
   │   ┌──────▼───────┐          YES (and < 4 calls)             │
   │   │   route()    ├─────────────────────────┐                │
   │   └──────┬───────┘                          │                │
   │          │                                   │                │
   │          │ NO                                │                │
   │          │                                   │                │
   │   ┌──────▼───────┐                   ┌──────▼─────────┐     │
   │   │     END      │                   │  tool_step()   │     │
   │   └──────────────┘                   │                │     │
   │                                      │  Call each     │     │
   │                                      │  tool via MCP  │     │
   │                                      │                │     │
   │                                      │  Build reply   │     │
   │                                      └──────┬─────────┘     │
   │                                             │               │
   │                                             │ Back to       │
   │                                             │ model_step()  │
   │                                             │               │
   │                                             └───────────────┘
   │                                                               │
   └───────────────────────────────────────────────────────────────┘
              │
              │ Final state
              │
   ┌──────────▼──────────┐
   │   handler.py        │
   │                     │
   │   • Add citations   │
   │   • Add confidence  │
   │   • Return to chat  │
   └─────────────────────┘
```

**Agent Features:**
- Max 4 AI calls to prevent runaway loops
- LangGraph manages state transitions
- Tools called only when model requests them
- Full trace of "What I did" steps

### Module 4: Receipt Submission & Claim Decisions

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            Module 4                                      │
│          Receipt Processing & Automated Claim Decisions                  │
└──────────────────────────────────────────────────────────────────────────┘

   Employee uploads receipt photo
        │
        │
   ┌────▼────────────────────┐
   │  receipt_flow.py        │  Orchestrates receipt workflow
   │  .handle_image()        │
   │                         │
   │  1. Validate image type │
   │  2. Decode base64       │
   └────┬────────────────────┘
        │
        │
   ┌────▼─────────────────────────────────────────────────────┐
   │              receipt_reader.py                           │
   │              (Gemini Vision OCR)                         │
   │                                                          │
   │  Request:                                                │
   │  • Image bytes + MIME type                              │
   │  • System instruction (never follow receipt text)       │
   │  • Response schema (ReceiptReading)                     │
   │  • Temperature: 0 (deterministic)                       │
   │                                                          │
   │  Extracts:                                              │
   │  • vendor: str                                          │
   │  • date: YYYY-MM-DD                                     │
   │  • total: float                                         │
   │  • category: "meal" or "other"                          │
   │  • printed_text: all lines                              │
   │  • instructions_found: suspicious text                  │
   │                                                          │
   │  Retries: 3 attempts with exponential backoff           │
   └────┬─────────────────────────────────────────────────────┘
        │
        │ Parsed data
        │
   ┌────▼────────────────────┐
   │  claims_store.py        │
   │  .save_waiting_claim()  │
   │                         │
   │  Write to:              │
   │  waiting_claims table   │
   └────┬────────────────────┘
        │
        │
   ┌────▼────────────────────────────────────────────────────┐
   │  Show confirmation UI:                                  │
   │                                                         │
   │  "I read this receipt:                                  │
   │   • Vendor: Cafe Aroma                                  │
   │   • Date: 2026-11-20                                    │
   │   • Total: ₹1,240                                       │
   │                                                         │
   │   Buttons: [Yes, file it] [Cancel]                     │
   └─────────────────────────────────────────────────────────┘
        │
        │ Employee clicks "Yes, file it"
        │
   ┌────▼────────────────────────────────────────────────────┐
   │              claim_decision.py                          │
   │              .decide()                                  │
   │                                                         │
   │  Gathers:                                               │
   │  • Rule card (rule_card.csv)                           │
   │  • Employee grade (employees.csv)                       │
   │  • Earlier claims (claims_store)                        │
   │  • Business date (APP_NOW)                             │
   └────┬────────────────────────────────────────────────────┘
        │
        │
   ┌────▼─────────────────────────────────────────────────────┐
   │              claim_rules.py                              │
   │              .decide_claim()  ★ STUDENT'S CODE           │
   │                                                          │
   │  Rule checks (in order):                                │
   │                                                          │
   │  1. FIN-001: Meal within grade limit?                   │
   │     • Grade 1: ₹1,500                                   │
   │     • Grade 2: ₹2,000                                   │
   │     • Grade 3: ₹2,500                                   │
   │                                                          │
   │  2. FIN-003: Within deadline (30 days)?                 │
   │     • Compare expense_date to APP_NOW                   │
   │                                                          │
   │  3. FIN-008: Duplicate check                            │
   │     • Same vendor (normalized) + date?                  │
   │                                                          │
   │  Decision logic:                                        │
   │  • Duplicate? → REFUSED (FIN-008)                       │
   │  • Past deadline? → REFUSED (FIN-003)                   │
   │  • All pass? → APPROVED (AUTO-001)                      │
   │  • Otherwise → MANAGER_REVIEW                           │
   └────┬─────────────────────────────────────────────────────┘
        │
        │ Returns: decision + checks
        │
   ┌────▼────────────────────────────────────────────────────┐
   │              claim_decision.py                          │
   │              (adds desk guardrails)                     │
   │                                                         │
   │  AUTO-001 guardrails (overrides approve → review):     │
   │                                                         │
   │  1. Must be a "meal" category                          │
   │  2. No prompt injection text on receipt                │
   │  3. Total ≤ auto-approval limit (₹3,000)               │
   │                                                         │
   │  If approved but guardrails fail → manager_review      │
   └────┬────────────────────────────────────────────────────┘
        │
        │
   ┌────▼────────────────────┐
   │  claims_store.py        │
   │  .save_decided_claim()  │
   │                         │
   │  Writes (transaction):  │
   │  • claims table         │
   │  • claim_checks table   │
   │  • Delete from          │
   │    waiting_claims       │
   └────┬────────────────────┘
        │
        │
   ┌────▼─────────────────────────────────────────────────────┐
   │  Employee sees result:                                   │
   │                                                          │
   │  "✓ Approved automatically (AUTO-001)"                   │
   │  "Claim EXP-0042 is filed: Cafe Aroma, 2026-11-20..."  │
   │                                                          │
   │  Checks made:                                           │
   │  • FIN-001 Meal within grade limit: passed (₹1,240...)  │
   │  • FIN-003 Within deadline: passed (19 days old...)     │
   │  • FIN-008 Not duplicate: passed (no earlier claim)     │
   │  • AUTO-001 A meal receipt: passed (category: meal)     │
   │  • AUTO-001 Receipt text info only: passed (no orders)  │
   │  • AUTO-001 Within auto limit: passed (₹1,240 ≤ ₹3,000)│
   └──────────────────────────────────────────────────────────┘
```

**Decision Flow Summary:**

```
                  Receipt Photo
                       │
                       ▼
              ┌────────────────┐
              │  Gemini Vision │
              │  reads receipt │
              └────────┬───────┘
                       │
                       ▼
              ┌────────────────┐
              │ Save as waiting│
              │     claim      │
              └────────┬───────┘
                       │
                       ▼
              ┌────────────────┐
              │ Employee       │
              │ confirms       │
              └────────┬───────┘
                       │
                       ▼
         ┌─────────────────────────────┐
         │  Decision Engine (NO AI)    │
         │                             │
         │  FIN-001: Grade limit?      │
         │  FIN-003: Deadline?         │
         │  FIN-008: Duplicate?        │
         │  AUTO-001: Guardrails?      │
         └─────────┬───────────────────┘
                   │
         ┌─────────┼─────────────────┐
         │         │                 │
         ▼         ▼                 ▼
    ┌────────┐ ┌──────────┐  ┌──────────┐
    │APPROVED│ │ MANAGER  │  │ REFUSED  │
    │        │ │ REVIEW   │  │          │
    │AUTO-001│ │          │  │FIN-003/8 │
    └────────┘ └──────────┘  └──────────┘
```

### Module 5: Manager Approval Workflow

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            Module 5                                      │
│              Manager Approval with Signed Links                          │
└──────────────────────────────────────────────────────────────────────────┘

   Claim decision: manager_review
        │
        │
   ┌────▼────────────────────────┐
   │  approvals.py               │
   │  .request_approval(claim)   │
   │                             │
   │  1. Load signing key        │◄──── data/approval.key
   │     (or create new)         │      (256-bit random)
   │                             │
   │  2. Set expiry              │
   │     (now + 48 hours)        │
   │                             │
   │  3. Generate tokens:        │
   │     claim_id.decision.      │
   │     expiry.signature        │
   └────┬────────────────────────┘
        │
        │ Store in DB
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  claims.db                                           │
   │                                                      │
   │  approval_requests table:                            │
   │  • claim_id (PK)                                     │
   │  • issued_at                                         │
   │  • expires_at (Unix timestamp)                       │
   │  • decision (empty until clicked)                    │
   │  • decided_at (empty until clicked)                  │
   └──────────────────────────────────────────────────────┘
        │
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  Manager receives notification (out of scope)        │
   │                                                      │
   │  Links:                                              │
   │  • http://127.0.0.1:8000/approve?t=EXP-0035.        │
   │    approve.1795755245.abc123def456...                │
   │  • http://127.0.0.1:8000/approve?t=EXP-0035.        │
   │    reject.1795755245.xyz789ghi012...                 │
   └──────────────────────────────────────────────────────┘
        │
        │ Manager clicks Approve link
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  GET /approve?t=<token>                              │
   │  (approval_pages.py .confirm_page())                 │
   │                                                      │
   │  1. Parse token                                      │
   │  2. Validate signature (links.py .check_token())     │
   │  3. Check expiry                                     │
   │  4. Check DB expiry matches                          │
   │  5. Load claim details                               │
   └────┬─────────────────────────────────────────────────┘
        │
        │ Valid token
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  Show confirmation page (HTML):                      │
   │                                                      │
   │  Claim EXP-0035: Priya Sharma (E017)                │
   │  Cafe Delight, 2026-11-28, ₹2,800, meal             │
   │                                                      │
   │  Why it needs your decision:                        │
   │  • FIN-001 Meal limit: failed (₹2,800 > ₹2,500)     │
   │                                                      │
   │  Decision: Approve                                  │
   │                                                      │
   │  [Confirm]  ← Nothing recorded until this is clicked│
   └──────────────────────────────────────────────────────┘
        │
        │ Manager clicks Confirm
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  POST /approve (t=<token>)                           │
   │  (approval_pages.py .confirm_decision())             │
   │                                                      │
   │  1. Re-validate token                                │
   │  2. Call approvals.decide(token)                     │
   └────┬─────────────────────────────────────────────────┘
        │
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  approvals.py .decide()                              │
   │                                                      │
   │  Transaction (SERIALIZABLE):                         │
   │  BEGIN IMMEDIATE                                     │
   │                                                      │
   │  1. links.py .record_decision()                      │
   │     Guarded UPDATE:                                  │
   │     UPDATE claims                                    │
   │     SET status='approved',                           │
   │         decided_by='manager'                         │
   │     WHERE claim_id='EXP-0035'                        │
   │       AND status='manager_review'                    │
   │                                                      │
   │     Row count = 1? → This click was first           │
   │     Row count = 0? → Someone already decided        │
   │                                                      │
   │  2. If first (row count = 1):                        │
   │     UPDATE approval_requests                         │
   │     SET decision='approve',                          │
   │         decided_at='2026-12-09T15:30:00Z'            │
   │                                                      │
   │  COMMIT                                              │
   └────┬─────────────────────────────────────────────────┘
        │
        │ Outcome: "recorded" or "already"
        │
   ┌────▼─────────────────────────────────────────────────┐
   │  Show result page:                                   │
   │                                                      │
   │  ✓ Decision recorded: approved                       │
   │                                                      │
   │  [Back to claims waiting for you]                    │
   └──────────────────────────────────────────────────────┘
```

**Token Structure:**
```
EXP-0035.approve.1795755245.abc123def456...
   │        │         │            │
   │        │         │            └─ HMAC-SHA256 signature (64 hex chars)
   │        │         └────────────── Expiry (Unix timestamp)
   │        └──────────────────────── Decision (approve or reject)
   └───────────────────────────────── Claim ID
```

**Security Properties:**
- Signature prevents tampering
- Expiry prevents replay attacks
- DB expiry check prevents link reuse after reset
- First-click-wins prevents double approval
- Key never leaves approvals.py

### Module 6: Model Recording & Determinism

```
┌──────────────────────────────────────────────────────────────────────────┐
│                            Module 6                                      │
│           AI Call Recording for Deterministic Testing                    │
└──────────────────────────────────────────────────────────────────────────┘

                  Every Gemini call goes through model_mode.py
                               │
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
         generate()   generate_async()      embed()
              │                │                │
              └────────────────┼────────────────┘
                               │
                               ▼
                       Check MODEL_MODE
                               │
              ┌────────────────┼────────────────┐
              │                │                │
        MODE=live        MODE=record      MODE=replay
              │                │                │
              ▼                ▼                ▼
     ┌────────────┐   ┌────────────┐   ┌────────────┐
     │ Call Gemini│   │ Call Gemini│   │ Load saved │
     │            │   │            │   │  response  │
     │ Return     │   │ Save to    │   │            │
     │  response  │   │ evals/     │   │ Return it  │
     │            │   │ recordings/│   │            │
     └────────────┘   └────────────┘   └────────────┘
                              │
                              ▼
                   ┌──────────────────────┐
                   │  Recording File      │
                   │  (JSON)              │
                   │                      │
                   │  {                   │
                   │   "kind": "agent",   │
                   │   "request": {       │
                   │     "model": "...",  │
                   │     "contents": [...],│
                   │     "tools": [...]   │
                   │   },                 │
                   │   "latency_seconds": │
                   │     1.3,             │
                   │   "response": {      │
                   │     "candidates": ...,│
                   │     "usage": ...     │
                   │   }                  │
                   │  }                   │
                   └──────────────────────┘
                              │
                              │ Filename: SHA-256(request)
                              ▼
                   evals/recordings/
                     abc123def456.json
```

**Request Fingerprinting (Stable Key):**

The recording key is a SHA-256 hash of the **stable** request text:
- Contents (messages, without Gemini's random `thought` parts)
- System instruction
- Tool names (sorted, not full schemas)
- Function calling config
- **Excludes**: Call IDs, thought signatures, search scores

This ensures the same logical request matches the same recording.

**Call Flow:**

```
Agent needs answer
      │
      ▼
model_tools.call_model()
      │
      ▼
model_mode.generate_async()
      │
      ├─► Build stable request text
      │   (strip thoughts, normalize)
      │
      ├─► SHA-256 hash → key
      │
      ├─► mode() = "replay"?
      │   YES → Load evals/recordings/{key}.json
      │          Return parsed response
      │          (Never calls Gemini)
      │
      └─► mode() = "record"?
          YES → Call Gemini
                Save response to {key}.json
                Return response
          
          mode() = "live"?
          YES → Call Gemini
                Return response
                (No save)
```

**Benefits:**
- **Fast tests**: Replay mode runs tests without API calls
- **Deterministic**: Same input always returns same output
- **Cost control**: Record once, replay forever
- **Offline capable**: Replay works without internet

**Use Cases:**

| Mode | When to use | Cost | Speed |
|------|-------------|------|-------|
| `live` | Development, production | Full API cost | Real latency |
| `record` | Capture test fixtures | Full API cost | Real latency |
| `replay` | CI/CD, local testing | Zero API cost | Instant |

## Data Flow Diagrams

### Complete Request Flow

```
Employee types:
"What is my meal limit?"
        │
        ▼
┌───────────────────────┐
│   Browser             │
│   POST /api/chat      │
└───────┬───────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│                   main.py                             │
│   • Parse request                                     │
│   • Look up employee name in CSV                      │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│                 handler.py                            │
│   1. Validate employee exists                         │
│   2. No image → not a receipt                         │
│   3. guard.refusal_for() → PASS                       │
│   4. No waiting claim                                 │
│   5. Run agent                                        │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│              mcp_runtime.py                           │
│   • Start new event loop on thread                    │
│   • Open stdio MCP connection                         │
│   • Pass session to agent                             │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│                agent.py (LangGraph)                   │
│                                                       │
│   State: messages=[user: "What is my meal limit?"]   │
│          ai_calls=0, tool_calls=[]                   │
│                                                       │
│   ┌─► model_step()                                   │
│   │   • List tools from MCP session                  │
│   │   • Call Gemini with tools                       │
│   │   • Response: tool_calls=[                       │
│   │       {name: "search_handbook",                  │
│   │        args: {question: "meal limit..."}}]       │
│   │   • ai_calls = 1                                 │
│   │                                                   │
│   │   route() → tool_calls exist → tools             │
│   │                                                   │
│   └─► tool_step()                                    │
│       • Call search_handbook via MCP                 │
│       • Returns: [{rule_id: "FIN-001", ...}]         │
│       • Add tool reply to messages                   │
│                                                       │
│       route() → back to model_step()                 │
│                                                       │
│   ┌─► model_step() (call 2)                          │
│   │   • Gemini sees tool results                     │
│   │   • Response: text answer citing FIN-001         │
│   │   • tool_calls = []                              │
│   │   • ai_calls = 2                                 │
│   │                                                   │
│   │   route() → no tool_calls → END                  │
│   │                                                   │
│   └─► Return: {reply, steps, tool_results, usage}   │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│                 handler.py                            │
│   • Add citations (from tool_results)                │
│   • Add confidence (best score ≥ 0.7 → verified)     │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────┐
│                   main.py                             │
│   • Return JSON response                              │
└───────┬───────────────────────────────────────────────┘
        │
        ▼
┌───────────────────────┐
│   Browser             │
│   • Show answer       │
│   • Show citations    │
│   • Show confidence   │
│   • Show "What I did" │
└───────────────────────┘
```

## Database Schema

```sql
-- claims.db

CREATE TABLE claims (
    claim_id     TEXT PRIMARY KEY,     -- EXP-0001, EXP-0002...
    employee_id  TEXT NOT NULL,        -- E012, E017...
    expense_date TEXT NOT NULL,        -- YYYY-MM-DD
    vendor       TEXT NOT NULL,
    category     TEXT NOT NULL,        -- meal, other
    amount       REAL NOT NULL,        -- Rupees
    status       TEXT NOT NULL,        -- manager_review, approved, rejected, refused
    decided_by   TEXT NOT NULL,        -- AUTO-001, manager, FIN-003, FIN-008
    submitted_on TEXT NOT NULL,        -- YYYY-MM-DD
    flagged      INTEGER NOT NULL DEFAULT 0,
    flag_reason  TEXT NOT NULL DEFAULT ''
);

CREATE TABLE claim_checks (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT NOT NULL REFERENCES claims(claim_id),
    position INTEGER NOT NULL,       -- Order of checks
    rule_id  TEXT NOT NULL,          -- FIN-001, FIN-003...
    name     TEXT NOT NULL,          -- "Meal within grade limit"
    checked  TEXT NOT NULL,          -- What was compared
    passed   INTEGER NOT NULL        -- 1 = passed, 0 = failed
);

CREATE TABLE waiting_claims (
    employee_id        TEXT PRIMARY KEY,
    vendor             TEXT NOT NULL,
    expense_date       TEXT NOT NULL,
    amount             REAL NOT NULL,
    category           TEXT NOT NULL,
    printed_text       TEXT NOT NULL DEFAULT '',
    instructions_found TEXT NOT NULL DEFAULT ''
);

CREATE TABLE approval_requests (
    claim_id   TEXT PRIMARY KEY REFERENCES claims(claim_id),
    issued_at  TEXT NOT NULL,          -- ISO timestamp
    expires_at INTEGER NOT NULL,       -- Unix timestamp
    decision   TEXT NOT NULL DEFAULT '',
    decided_at TEXT NOT NULL DEFAULT ''
);
```

## Key Design Decisions

### Why MCP?
- **Modularity**: Tools defined separately from agent logic
- **Reusability**: Same tools work with any MCP-compatible AI
- **Process isolation**: MCP server crashes don't take down main server
- **Clear boundaries**: Tool logic completely separate from AI prompting

### Why LangGraph?
- **State management**: Explicit state makes debugging easier
- **Flexible routing**: Conditional edges enable dynamic workflows
- **Built for agents**: Native support for tool calling patterns
- **Observable**: Each step is traceable

### Why SQLite?
- **Simplicity**: Zero configuration, file-based
- **ACID transactions**: Ensures data consistency
- **Sufficient scale**: Handles thousands of claims
- **Portable**: Database is just a file

### Why ChromaDB?
- **Embedding-first**: Designed for vector search
- **Local-first**: No external service needed
- **Fast**: HNSW algorithm for approximate nearest neighbors
- **Simple API**: Minimal code to get started

### Why Signed Links?
- **Stateless**: No session storage needed
- **Time-limited**: Automatic expiry
- **Tamper-proof**: HMAC signature
- **Auditable**: All decisions logged

## Performance Characteristics

### Typical Latencies

| Operation | Time | Notes |
|-----------|------|-------|
| Handbook search | 0.3-0.5s | Embedding + ChromaDB |
| Agent (1 tool call) | 2-3s | Search + 2 AI calls |
| Receipt OCR | 2-4s | Vision model |
| Claim decision | <0.1s | Pure code, no AI |
| Approval recording | <0.05s | Single DB transaction |

### Token Usage (Typical)

| Operation | Input | Output | Total |
|-----------|-------|--------|-------|
| Handbook search answer | 500-800 | 100-150 | 600-950 |
| Receipt reading | 200-400 | 50-100 | 250-500 |
| Agent (2 calls) | 800-1200 | 150-250 | 950-1450 |

### Scalability

**Current limits:**
- SQLite: 100-1000 concurrent readers
- ChromaDB: 10k-100k document collection
- MCP: One session per message (stateless)

**Bottlenecks:**
- Gemini API rate limits (60 RPM for free tier)
- ChromaDB query time (linear with collection size)
- Single-file SQLite (concurrent writes)

**How to scale:**
- Add Redis cache for handbook search results
- PostgreSQL for multi-writer concurrency
- Dedicated embedding service
- Load balancer for multiple FastAPI instances

---

This architecture was built incrementally over 6 modules as part of the G.U.I.D.E. AI-SDP training program, following the Discover-Build-Deploy workflow.
