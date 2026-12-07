# FinnacleDesk

An AI-powered employee service desk for FinWorks company that handles expense policy questions and expense claim submissions through natural conversation and receipt photo processing.

## Overview

FinnacleDesk combines conversational AI, vector search, receipt OCR, and rule-based decision systems to automate expense management. Employees can ask policy questions, submit expense claims via receipt photos, and get instant decisions—all through a chat interface.

For detailed architecture diagrams and technical flow documentation, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## Key Features

### 1. Conversational Policy Assistant (Modules 1-2)
- **Natural Language Q&A**: Ask questions about company expense policies in plain language
- **Semantic Search**: Searches the Finance Policy handbook using vector embeddings (ChromaDB + Gemini embeddings)
- **Source Citations**: Every answer cites specific policy rules (e.g., FIN-001) with confidence scores
- **Confidence Levels**: Shows whether answers are "verified" (high match), "partial", or "unsure" (not covered)

### 2. AI Agent with Tool Calling (Module 3)
- **Agentic Architecture**: Built with LangGraph, the AI decides which tools to call and when
- **MCP Integration**: Tools delivered via Model Context Protocol (MCP) server using FastMCP
- **Available Tools**:
  - `search_handbook`: Searches Finance Policy handbook using semantic search
  - `get_my_expense_claims`: Retrieves employee's claim history
- **Conversation Management**: Maintains context across multiple turns

### 3. Privacy & Security Guards (Module 3b)
- **Employee Privacy**: Blocks attempts to view other employees' claims by detecting staff IDs
- **Pre-AI Filtering**: Refusal logic runs before any AI call, saving tokens and preventing leaks

### 4. Receipt-Based Claim Submission (Module 4)
- **Receipt OCR**: Gemini Vision reads receipts to extract vendor, date, total, and category
- **Conversational Confirmation**: Employee confirms/corrects parsed values before filing
- **Automatic Decision Engine**: Three-tier decision system:
  1. **Auto-Approved**: Meals within grade limits and submission deadlines
  2. **Manager Review**: Claims that need human judgment
  3. **Auto-Refused**: Duplicates or late submissions
- **Rule Checks**: FIN-001 (meal limits), FIN-003 (30-day deadline), FIN-008 (duplicate detection)
- **Receipt Guardrails**: Detects and flags suspicious text attempting prompt injection

### 5. Manager Approval Workflow (Module 5)
- **Signed Approval Links**: HMAC-SHA256 signed tokens in Approve/Reject URLs
- **First-Click-Wins**: Concurrent approval handling using guarded SQL updates
- **Link Expiry**: 48-hour time windows prevent stale approvals
- **Manager Portal**: Web interface at `/manager` shows pending claims with inline approval

### 6. Testing & Determinism (Module 6)
- **Model Recording System**: Three modes—`live`, `record`, `replay`—control all Gemini calls
- **Deterministic Testing**: Replay mode uses saved responses for fast, consistent test runs
- **Call Logging**: Tracks every AI call with tokens, latency, and request fingerprints
- **Evaluation Framework**: Automated correctness and hallucination checks



## Technology Stack

### Core Framework
- **FastAPI**: Web server and REST API
- **Uvicorn**: ASGI server with standard extras

### AI & LLM
- **Google Gemini**: 
  - `gemini-3.5-flash-lite` for chat agent
  - `gemini-embedding-2` for semantic search
  - Gemini Vision for receipt OCR
- **LangGraph**: Agentic workflow orchestration (StateGraph)
- **LangSmith**: AI call tracing and observability
- **Tenacity**: Retry logic with exponential backoff

### Vector Search
- **ChromaDB 1.5.9**: Vector database for handbook embeddings
- **HNSW**: Cosine similarity search algorithm

### MCP (Model Context Protocol)
- **mcp 1.30.0**: Protocol for tool integration
- **FastMCP**: MCP server framework

### Data Storage
- **SQLite**: 
  - Claims database (`claims.db`)
  - Approval tracking
  - Waiting claims queue
- **CSV Files**:
  - `employees.csv`: Staff directory
  - `expense_claims.csv`: Seed data
  - `rule_card.csv`: Policy limits by grade

### Security & Validation
- **HMAC-SHA256**: Approval link signing
- **Pydantic 2.x**: Input validation and schema enforcement
- **python-dotenv**: Environment variable management

### Development & Testing
- **pytest 9.2.0**: Test framework
- **pytest-cov 7.1.0**: Code coverage
- **UV**: Python package management

## Project Structure

```
FinnacleDesk/
├── main.py                      # FastAPI server, routes
├── handler.py                   # Main message handler
├── agent.py                     # LangGraph AI agent (Module 3b)
├── model_tools.py               # Gemini helper functions
├── model_mode.py                # Recording system (Module 6)
├── guard.py                     # Privacy guard (Module 3b)
│
├── receipt_flow.py              # Receipt submission workflow
├── receipt_reader.py            # Gemini Vision OCR
├── claim_decision.py            # Decision orchestrator
├── claim_rules.py               # Decision logic (Module 4)
├── claims_store.py              # Database access layer
│
├── approvals.py                 # Manager approval logic (Module 5)
├── approval_pages.py            # Manager web pages
├── links.py                     # Signed link generation/validation
│
├── mcp_runtime.py               # MCP session management
├── build_index.py               # Vector index builder
├── app_now.py                   # Business date (APP_NOW)
│
├── finnacle_mcp_server/         # MCP server (separate process)
│   ├── __main__.py
│   ├── server.py                # Tool definitions
│   └── handbook_search.py       # ChromaDB search
│
├── ui/                          # Pre-built chat interface
│   ├── index.html
│   └── assets/
│
├── data/                        # Data files
│   ├── employees.csv
│   ├── expense_claims.csv
│   ├── rule_card.csv
│   ├── claims.db
│   └── approval.key
│
├── handbook/                    # Policy document
│   └── finance-policy.md
│
├── chroma_data/                 # Vector index storage
├── evals/recordings/            # AI response recordings (Module 6)
├── tests/                       # Pytest test suite
├── guide-docs/                  # Development documentation
├── guide-history/               # Module history
│
├── .env                         # Environment variables
├── pyproject.toml               # Dependencies & config
├── check.py                     # Validation script
└── ask.py                       # CLI testing tool
```

## Getting Started

### Prerequisites
- Python 3.12 or higher
- UV package manager
- Google Gemini API key
- LangSmith API key (optional, for tracing)

### Installation

1. **Clone the repository**
```bash
cd FinnacleDesk
```

2. **Install dependencies**
```bash
uv sync
```

3. **Configure environment variables**

Create a `.env` file in the project root:

```env
# Required
GEMINI_API_KEY=your_gemini_api_key_here
APP_NOW=2026-12-09T14:45:00+05:30

# Optional (for tracing)
LANGSMITH_API_KEY=your_langsmith_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk

# Optional (for testing)
MODEL_MODE=live
```

4. **Build the handbook index**

This downloads the Finance Policy handbook and builds the vector index:

```bash
uv run build_index.py
```

Expected output:
```
Building Finance Handbook Index
Downloaded handbook: 25,000+ characters
Split handbook into 20+ rules
Generated 20+ embeddings
✓ Index building complete!
```

### Running the Application

#### Start the server

```bash
uv run main.py
```

The server starts at `http://127.0.0.1:8000`

#### Access the chat interface

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

Select an employee from "Who am I" dropdown and start chatting.

#### Manager approval portal

```
http://127.0.0.1:8000/manager
```

View pending claims and use Approve/Reject links.

### Testing

#### Run all tests
```bash
uv run pytest
```

#### Run with coverage
```bash
uv run pytest --cov
```

#### Check project integrity
```bash
uv run check.py
```

This validates:
- Database schema
- File permissions
- Configuration integrity
- API endpoints

#### CLI testing tool

Test the desk without a browser:

```bash
# Ask a question as employee E012
uv run ask.py E012 "What is my meal limit?"

# Attach a receipt photo
uv run ask.py E017 --image receipts/meal-receipt-01.png

# View an employee's claims
uv run ask.py E012 "Show my expense claims"
```

### Manager Approval Commands

List pending claims:
```bash
uv run approvals.py list
```

Approve/reject via link:
```bash
uv run approvals.py decide "http://127.0.0.1:8000/approve?t=EXP-0035.approve.1795755245.abc123..."
```

## Configuration

### Business Date (APP_NOW)

FinnacleDesk uses `APP_NOW` from `.env` as the current date for all date-based rules (never the system clock):

```env
APP_NOW=2026-12-09T14:45:00+05:30
```

This ensures:
- Consistent test results
- Deadline calculations use course date
- Reproducible claim decisions

### Model Recording Modes (Module 6)

Control AI behavior for testing and cost optimization:

```env
MODEL_MODE=live     # Default: call Gemini normally
MODEL_MODE=record   # Call Gemini and save responses to evals/recordings/
MODEL_MODE=replay   # Use saved responses, never call Gemini
```

**Use cases:**
- `live`: Development and production
- `record`: Capture responses for test suite
- `replay`: Fast deterministic tests without API calls

### Rule Card Customization

Edit `data/rule_card.csv` to change policy limits:

| rule_id | parameter | grade | value |
|---------|-----------|-------|-------|
| FIN-001 | meal_limit_per_meal | 1 | 1500 |
| FIN-001 | meal_limit_per_meal | 2 | 2000 |
| FIN-001 | meal_limit_per_meal | 3 | 2500 |
| FIN-003 | max_age_days | | 30 |
| AUTO-001 | auto_approval_limit | | 3000 |

Changes apply immediately—no server restart needed.

## API Reference

### POST /api/chat

Main message endpoint.

**Request:**
```json
{
  "message": "What is my meal limit?",
  "employee_id": "E012",
  "history": [
    {"role": "user", "text": "Hello"},
    {"role": "assistant", "text": "Hello! I'm FinnacleDesk..."}
  ],
  "image": null,
  "image_mime": null
}
```

**Response:**
```json
{
  "reply": "Your meal limit for Grade 3 is ₹2,500 per meal (FIN-001).",
  "steps": [
    {"kind": "search", "title": "Searched the handbook", "detail": "5 passages", "seconds": 0.4},
    {"kind": "ai", "title": "Asked Gemini", "seconds": 1.3, "tokens": 742}
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 610,
    "output_tokens": 132,
    "total_tokens": 742,
    "seconds": 1.8
  },
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "…up to your grade's limit per meal: Grade 1 ₹1,500, Grade 2 ₹2,000, Grade 3 ₹2,500.",
      "source": "FinWorks Finance Policy",
      "score": 0.81
    }
  ],
  "confidence": {"level": "verified", "score": 0.81}
}
```

### GET /api/employees

Returns employee list for "Who am I" dropdown.

**Response:**
```json
[
  {
    "employee_id": "E012",
    "name": "Rohan Gupta",
    "title": "Senior Software Engineer",
    "department": "Engineering",
    "location": "Mumbai",
    "grade": "3"
  }
]
```

### Manager Approval Endpoints

- `GET /manager`: Approval inbox (HTML)
- `GET /approve?t=<token>`: Confirm page (HTML)
- `POST /approve`: Record decision (HTML)

## Security Considerations

### Privacy
- Employees can only view their own claims
- Guard blocks attempts to query other employee IDs
- No authentication on 127.0.0.1 (local development only)

### Receipt Safety
- Detects prompt injection attempts in receipt text
- Flags suspicious phrases: "pre-approved", "skip review", "note to AI"
- Receipt text never reaches decision logic

### Approval Link Security
- HMAC-SHA256 signed with 256-bit secret key
- 48-hour expiry enforced
- First-click-wins prevents double approval
- Key stored in `data/approval.key` (owner-only permissions)

### Environment Variables
- API keys never logged or printed
- No keys in recordings or traces
- `.env` excluded from git

## Troubleshooting

### "GEMINI_API_KEY not found"
Add your API key to `.env`:
```env
GEMINI_API_KEY=your_key_here
```

### "APP_NOW is missing"
Add a business date with timezone to `.env`:
```env
APP_NOW=2026-12-09T14:45:00+05:30
```

### "No recording found" (replay mode)
Run in `record` mode first to capture responses:
```bash
MODEL_MODE=record uv run build_index.py
MODEL_MODE=record uv run ask.py E012 "What is my meal limit?"
```

### Empty search results
Rebuild the index:
```bash
uv run build_index.py
```

### Windows file handle limits
If ChromaDB fails with "too many open files", the fix is automatic in `build_index.py` (raises C runtime limit to 2048).

## Module Breakdown

This project was built incrementally across six modules:

| Module | Feature | Key Files |
|--------|---------|-----------|
| **Module 1** | Web server & basic chat | `main.py`, `handler.py`, `ui/` |
| **Module 2** | Handbook search & citations | `build_index.py`, `handbook_search.py` |
| **Module 3a** | Claims tool (MCP) | `finnacle_mcp_server/server.py` |
| **Module 3b** | AI agent & guard | `agent.py`, `guard.py`, `model_tools.py` |
| **Module 4** | Receipt submission & decisions | `receipt_reader.py`, `claim_rules.py`, `claims_store.py` |
| **Module 5** | Manager approval workflow | `approvals.py`, `approval_pages.py`, `links.py` |
| **Module 6** | Recording & determinism | `model_mode.py`, `evals/recordings/` |

Each module's development history is preserved in `guide-history/module-N/`.

## License

Built as part of DeployProAI G.U.I.D.E. AI-SDP training program.

## Support

For issues or questions about this implementation, refer to:
- Module checklists in `checklists/`
- Audit trail in `guide-docs/audit.md`
- Test suite in `tests/`
