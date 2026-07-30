# Customer Support Platform

A multi-agent customer support system powered by **LangGraph** orchestration and the **A2A (Agent-to-Agent)** protocol. An orchestrator routes user queries to specialized AI agents — Billing, Customer Profile, and Technical Support — and composes a coherent final answer.

## Architecture

```
User (index.html) ──HTTP──> Orchestrator (port 8001)
                                │
                    ┌───────────┴───────────┐
                    │   LangGraph State      │
                    │   Machine              │
                    │                        │
                    │ 1. analyze_and_plan    │
                    │ 2. execute_agents      │
                    │ 3. reflect             │
                    │ 4. generate_response   │
                    └───────────────────────┘
                                │
              ┌─────────────────┼──────────────────┐
              ▼                 ▼                   ▼
     Billing Agent    Customer Profile     Technical Support
     (port 8104)      Agent (port 8101)    Agent (port 8103)
              │                 │                   │
              └─────────────────┴───────────────────┘
                              │
                         PostgreSQL DB
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| **Orchestrator** | 8001 | LangGraph state machine: classifies intent, dispatches agents, validates results, generates response |
| **Billing Agent** | 8104 | Handles refund requests, checks for duplicate charges, consults Customer Profile Agent |
| **Customer Profile Agent** | 8101 | Fetches and manages customer profile data |
| **Technical Support Agent** | 8103 | RAG-based troubleshooting using sentence embeddings + pgvector similarity search |

## Tech Stack

- **Backend:** FastAPI (Python 3.10+)
- **Orchestration:** LangGraph
- **Agent Protocol:** A2A (Agent-to-Agent)
- **LLM:** Groq (Llama 3.1-8B-Instant)
- **Vector Search:** sentence-transformers (`all-MiniLM-L6-v2`) + pgvector
- **Database:** PostgreSQL with psycopg2
- **Frontend:** Vanilla HTML/CSS/JS
- **Config:** Pydantic Settings + `.env`

## Prerequisites

- Python 3.10+
- PostgreSQL with pgvector extension
- Groq API key

## Setup

### 1. Database

Create a PostgreSQL database and run the required schema. The tables used include: `agent_cards`, `customers`, `billing_records`, `refund_requests`, `conversation_history`, `support_queries`, `knowledge_documents`, `knowledge_chunks`.

### 2. Environment Variables

Each service has a `.env` file with its own settings. Common variables:

```
DATABASE_URL=postgresql://user:pass@localhost:5432/support_ops
GROQ_API_KEY=gsk_...
```

Service ports are set in `.env` or default to the values in the table above.

### 3. Install Dependencies

```bash
# Each service has its own virtual environment and requirements.txt
cd orchestrator
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Repeat for: billing_agent, customer_profile_agent, technical_support_agent
# Technical support also needs: pip install sentence-transformers
```

### 4. Ingest Knowledge Base (one-time)

```bash
cd technical_support_agent
python scripts/ingest_knowledge.py
```

### 5. Start Services

Run each service in its own terminal:

```bash
cd orchestrator     && python -m orchestrator.main
cd billing_agent     && python -m billing_agent.main
cd customer_profile_agent && python -m customer_profile_agent.main
cd technical_support_agent && python -m technical_support_agent.main
```

### 6. Open the UI

Open `index.html` in a browser — it connects to `http://localhost:8001`.

## Project Structure

```
├── orchestrator/              # Central orchestration service
│   ├── main.py                # FastAPI entry point (port 8001)
│   ├── graph.py               # LangGraph state machine
│   ├── state.py               # State definitions
│   ├── agent_registry.py      # Agent discovery from DB
│   └── nodes/                 # LangGraph nodes
│       ├── analyzer.py        # Intent classification & agent plan
│       ├── executor.py        # Parallel A2A agent calls
│       ├── reflection.py      # Result validation + retry
│       └── responder.py       # Final response composition
│
├── billing_agent/             # Billing specialist
├── customer_profile_agent/    # Customer profile specialist
├── technical_support_agent/   # Technical support specialist (RAG)
│
├── shared/                    # Shared libraries
│   ├── database/              # DB session factory
│   ├── agent_registry/        # Agent card CRUD
│   ├── conversation/          # Conversation history CRUD
│   └── classification/        # Keyword-based classifier
│
├── data/                      # Static data
│   ├── customers.json         # Customer name -> UUID mapping
│   └── troubleshooting_docs/  # Raw knowledge base (.txt files)
│
├── index.html                 # Frontend UI
└── .gitignore
```

## API Endpoints

### Orchestrator

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/lookup?name={name}` | Resolve customer name to ID |
| POST | `/chat` | Send a message (`{name, message, conversation_id?}`) |
| GET | `/debug/registry` | List registered agents |

### Agents

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/{agent_name}/process` | A2A task processing |

## Workflow

1. User enters name → orchestrator looks up customer ID
2. User sends message → `POST /chat`
3. **Analyze** — LLM classifies intent (`billing`, `technical`, `profile`, `other`)
4. **Execute** — Selected agents called in parallel via A2A
5. **Reflect** — Validates results (structural + LLM check), retries up to 2x
6. **Respond** — LLM composes final answer from agent results
7. Response saved to conversation history and returned to UI
