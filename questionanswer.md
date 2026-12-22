# ClaimOrbit AI — Demo Q&A (Business, Technical, Security & Guardrails)

## 1. Business Perspective Questions

**Q1: What problem does ClaimOrbit AI solve?**  
Manual motor insurance claim checking is slow and inconsistent because officers have to open multiple policy PDFs, SOPs, and claim records by hand. ClaimOrbit AI brings claim details, policy coverage checks, repair cost estimates, missing evidence checks, and AI specialist analysis into one screen.

**Q2: Does the AI approve or reject claims automatically?**  
No. **AI = assistant, Human = decision maker.** The AI only generates an advisory preliminary assessment. A human **Claims Reviewer** always makes the final decision (**Approve**, **Request more information**, or **Reject**) with a written reason.

**Q3: Why are there two separate roles (Claims Officer and Claims Reviewer)?**  
Separation of duties: the person who prepares/submits a claim (`Claims Officer`) is different from the person who approves or rejects it (`Claims Reviewer`). This reduces mistakes, lowers fraud risk, and creates clear accountability.

**Q4: Why is "Run assessment" separate from "Submit for human review"?**  
`Run assessment` gives the officer a quick first opinion (saved as `preliminary_assessment` on the claim) without creating a formal review task. Only when the officer clicks `Submit for human review` does the claim enter the reviewer's queue with a `Review ID`.

**Q5: How does the system handle a case like `CLM-1002` (real damage, but not covered)?**  
`CLM-1002` has a real front bumper collision (estimated repair cost ₹29,500), but its policy (`POLICY-5002`) is third-party only. The system flags it as **Not covered** because third-party policies do not cover own-vehicle damage—showing that an estimate is not a payout.

**Q6: How are decisions tracked for compliance?**  
Every reviewer decision is recorded in the `review_audit` table (and shown in the **Audit History** screen) with the claim ID, decision, old status → new status, reviewer ID, timestamp, and reason.

---

## 2. Technical Perspective Questions

**Q1: Why did you choose Streamlit + FastAPI instead of putting everything in Streamlit?**  
Separating the UI (`src/frontend/app6.py`) from the backend (`main.py` and `src/api/routes/`) keeps the AI logic, database, and UI independent. Streamlit never calls the AI or database directly—every action goes through FastAPI HTTP endpoints, making the backend easier to test and reuse.

**Q2: Why did you use LangGraph instead of a single LLM prompt?**  
LangGraph (`src/workflows/graph.py`, `nodes.py`, `state.py`) gives us:
1. **Clear, modular steps** (each node has one job: `load_claim`, policy check, estimate, RAG, specialists, status).
2. **Parallel execution** of the **Policy Specialist** and **Evidence Specialist** so they run at the same time with focused prompts.
3. **Pause and resume** (`interrupt` + `Command(resume=...)`) for Human-in-the-Loop reviews.

**Q3: How does Human-in-the-Loop (HITL) pause and resume work?**  
- When the officer clicks **Submit for human review**, FastAPI invokes the graph in `human_review` mode with a new `thread_id`.
- The graph pauses at `await_human_review` using LangGraph's `interrupt`, and `SqliteSaver` saves the state to `storage/checkpoints.db`.
- When the reviewer submits a decision, FastAPI calls `graph.invoke(Command(resume=decision), config={"configurable": {"thread_id": review["thread_id"]}})` to resume from the exact paused point—even after a server restart.

**Q4: Why do you use both ChromaDB and BM25 for RAG?**  
- **ChromaDB** (vector search) finds passages by **meaning** (e.g., "car hit in parking" matches "collision damage").
- **BM25** (keyword search) finds **exact terms** (e.g., `POLICY-5002`, `SOP-003`, `deductible`).
Combining both retrieves more accurate policy and SOP passages, which are passed to Gemini so answers include **citations**.

**Q5: Why are there two SQLite databases (`knowledgehub.db` and `checkpoints.db`)?**  
- `storage/knowledgehub.db` (SQLAlchemy) stores **business records**: `claims`, `chats`, `messages`, `reviews`, and `review_audit`.
- `storage/checkpoints.db` (LangGraph `SqliteSaver`) stores **paused workflow state** per `thread_id` so HITL reviews can resume reliably.

**Q6: How does the AI Assistant remember conversations?**  
Conversations and messages are persisted per `user_id` and `chat_id` in `knowledgehub.db` via `src/memory/chat_store.py`, allowing users to start new chats or switch between saved conversations.

---

## 3. Security & Guardrails Questions

**Q1: How is authentication handled, and is it production-ready?**  
In `src/frontend/login.py`, we implemented a **demo login** using credentials from `.env` and constant-time password comparison (`hmac.compare_digest`). As noted in the sidebar, this is a **demo role switch** (not production-grade auth/JWT/OAuth).

**Q2: How are roles enforced in the backend?**  
FastAPI routes in `src/api/routes/claims.py` check the `user-id` header against `USERS`:
- Only `claims_officer` can submit claims for review.
- Only `claims_reviewer` can view pending reviews, submit decisions, or view audit history.

**Q3: What guardrails prevent the AI from hallucinating or making final decisions?**  
1. **RAG grounding & citations:** Specialists and the AI Assistant answer from retrieved policy/SOP passages and attach citations.
2. **Explicit prompt boundaries:** Specialist prompts instruct the AI not to approve or reject claims.
3. **Human-in-the-Loop:** A human reviewer must explicitly approve, reject, or request more information before `claim_status` changes.

**Q4: What safeguards exist in the workflow and API?**  
- **Recursion limit:** `graph.invoke(..., {"recursion_limit": 15})` prevents infinite loops.
- **Duplicate review prevention:** `save_review` in `src/memory/review_store.py` checks if a `pending_human_review` already exists for a `claim_id` before inserting.
- **Input validation:** Pydantic models (`NewClaim`, `ReviewDecision`) validate request payloads, and `review_decision` rejects invalid decisions or already-processed reviews.

---

## 4. Technology Choices ("Why This & Why Not Others?")

**Q1: Why did you use ChromaDB instead of FAISS, Pinecone, or Weaviate?**  
- **ChromaDB** is lightweight, runs locally in-process (`storage/chroma_db/`), persists to disk automatically, and supports metadata filtering out of the box—no external cloud account or separate server needed.
- **Why not Pinecone/Weaviate?** They require cloud hosting or Docker containers, which adds setup overhead for a local student/demo project.
- **Why not FAISS?** FAISS is great for pure vector similarity, but it doesn't include built-in document/metadata storage as cleanly as ChromaDB.

**Q2: Why did you use SQLite instead of PostgreSQL or MySQL?**  
- **SQLite** is zero-configuration, file-based (`storage/knowledgehub.db` and `storage/checkpoints.db`), and works out of the box with Python and SQLAlchemy.
- **Why not PostgreSQL/MySQL?** They require installing and running a separate database server. Because we use SQLAlchemy, migrating to PostgreSQL later only requires changing the connection string.

**Q3: Why did you use FastAPI instead of Flask or Django?**  
- **FastAPI** gives automatic request/response validation with Pydantic (`NewClaim`, `ReviewDecision`), built-in interactive API docs (`/docs`), and high performance.
- **Why not Flask?** Flask requires extra extensions for validation and OpenAPI docs.
- **Why not Django?** Django is heavier and built around server-rendered templates/admin, whereas we only needed a clean REST API for Streamlit.

**Q4: Why did you use Streamlit instead of React or Angular?**  
- **Streamlit** lets us build an interactive dashboard, forms, tabs, and chat UI in pure Python (`app6.py`) without writing HTML/CSS/JavaScript boilerplate.
- **Why not React/Angular?** A separate JS frontend would double the codebase and setup time for a demo/prototype.

**Q5: Why did you use Gemini (via LangChain) instead of OpenAI or a local LLM?**  
- **Gemini** provides strong reasoning, structured output support, and a generous free/developer tier for student projects.
- Using **LangChain** (`ChatGoogleGenerativeAI`) keeps the model layer modular, so switching to OpenAI or a local model (like Ollama) only requires changing the LLM initialization.

---

## 5. How Many Times & Where the LLM Is Called

**Q: How many times is the LLM (Gemini) called during a claim assessment, and where?**  
During **Run assessment** (or **Submit for human review**), the LLM (`ChatGoogleGenerativeAI`) is called **2 times**—once by each specialist running **in parallel** in `src/workflows/nodes.py`:
1. **Policy Specialist** (`src/workflows/nodes.py` — `structured_llm.invoke(prompt)` around line 353)
2. **Evidence Specialist** (`src/workflows/nodes.py` — `structured_llm.invoke(prompt)` around line 429)

*(Other workflow steps like loading the claim, policy lookup, repair cost calculation, and ChromaDB/BM25 retrieval are deterministic code/tool calls and do **not** call the LLM.)*

**Q: Where else is the LLM called in the project?**  
- **AI Assistant (`src/agents/gemini_tool_agent.py`):** Called when the user sends a message in the **AI Assistant** chat (1+ calls per message if it invokes tools).
- **RAG Answer Generator (`src/rag/answer_generator.py`):** Called when generating grounded answers from retrieved RAG passages.

---

## 6. Node-by-Node Flow (From Start to Audit History)

Here is the exact step-by-step flow in `src/workflows/graph.py` and `src/workflows/nodes.py` in simple words:

1. **`load_claim`**
   - **What it does:** Loads the claim details from the database using `claim_id`.
   - **How:** Calls the `get_claim_details` tool. If the claim doesn't exist, the graph stops early with `claim_not_found`.

2. **`policy_check`**
   - **What it does:** Checks whether the claim's policy covers this type of damage.
   - **How:** Calls `lookup_policy_coverage` with the policy number, incident date, and damage type (e.g., finds that `POLICY-5002` is third-party only).

3. **`repair_estimate`**
   - **What it does:** Calculates an indicative repair cost.
   - **How:** Calls `calculate_repair_estimate` using vehicle type, damage type, and severity.

4. **`retrieve_knowledge`** (RAG)
   - **What it does:** Finds the most relevant policy clauses and SOP rules for this claim.
   - **How:** Searches **ChromaDB** (meaning) + **BM25** (exact keywords) and stores the top passages + citations in the state.

5. **`policy_specialist` & `evidence_specialist` (Run in Parallel)**
   - **`policy_specialist`:** Uses Gemini (`structured_llm.invoke`) to summarize applicable policy clauses, exclusions, and conflicts with citations.
   - **`evidence_specialist`:** Uses Gemini (`structured_llm.invoke`) to list what evidence is present vs. missing and recommend the next step (e.g., assign a surveyor).

6. **`assessment_coordinator`**
   - **What it does:** Combines the policy check, repair estimate, and both specialists' outputs into one `preliminary_report` dictionary.

7. **`set_assessment_status`**
   - **What it does:** Sets the assessment status (e.g., `needs_review`, `needs_information`, or `ready_for_human_review`) and **saves `preliminary_assessment` into the `claims` table** in `knowledgehub.db`.
   - **Branching:**
     - If `workflow_mode == "assessment"` → **stops here (`END`)** (nothing is sent for human review).
     - If `workflow_mode == "human_review"` → continues to the next node.

8. **`create_review_request`**
   - **What it does:** Creates a `review_request` with a unique `review_id` (e.g., `REV-...`) and recommendation.

9. **`await_human_review` (PAUSE)**
   - **What it does:** **Pauses** the workflow using LangGraph's `interrupt(...)` and waits for a human reviewer.
   - **How:** `SqliteSaver` saves the paused state in `checkpoints.db` under `thread_id`, and `claims.py` saves the pending review in `reviews`.

10. **`apply_review_decision` (RESUME → END)**
    - **What it does:** Runs when the reviewer clicks **Submit decision** (`Command(resume=decision)`).
    - **How:** Maps the reviewer's choice (`approve` → `approved`, `request_more_information` → `needs_more_information`, `reject` → `rejected`).
    - **Final Save (in `claims.py`):** Updates `reviews`, inserts a permanent record into **`review_audit`** (Audit History), and updates `claims.claim_status`.

---

## 7. AI Assistant Chatbot Flow (Pointwise)

Here is how the **Gemini AI Assistant** works from the moment you type a message:

1. **User opens AI Assistant (`app6.py`)**
   - Both **Claims Officer** and **Claims Reviewer** have their own separate chat history (isolated by `user_id`).
   - You can click **New conversation** or pick an existing conversation from the dropdown.

2. **User sends a message**
   - Streamlit sends the question, `chat_id`, and `user_id` to the FastAPI backend (`src/api/routes/assistant.py` / `chats.py`).

3. **Save user message (`chat_store.py`)**
   - The user's message is saved in `knowledgehub.db` (`messages` table) under that `chat_id` so the conversation is remembered.

4. **Agent & Tools (`src/agents/gemini_tool_agent.py`)**
   - Gemini receives the question + conversation history.
   - If needed, it calls tools (such as **RAG search** in ChromaDB + BM25 for policies/SOPs, or **claim/policy lookup** tools) to get accurate facts.

5. **Generate grounded answer**
   - Gemini writes a clear answer based on the retrieved policy/SOP passages and claim data.

6. **Save assistant reply & display**
   - The assistant's reply is saved in `knowledgehub.db` (`messages` table) and returned to Streamlit to display in the chat window.

---

## 8. How Retrieval (RAG) Works (Pointwise)

Here is how the project finds the right policy and SOP passages (`src/ingestion/` and `src/retrieval/`):

1. **Step 1 — Load & Split Documents (`src/ingestion/`)**
   - Policy files (`POL-001`..`POL-006`), SOPs (`SOP-001`..), and historical claims (`HIST-001`..) are loaded and split into small, searchable text chunks with metadata (document ID, page/section).

2. **Step 2 — Index in Two Places**
   - **ChromaDB (`src/retrieval/dense.py`):** Converts chunks into vector embeddings and stores them in `storage/chroma_db/` for **meaning-based search**.
   - **BM25 (`src/retrieval/BM25.py`):** Indexes exact words and frequencies for **keyword-based search**.

3. **Step 3 — Hybrid Search (`src/retrieval/retriever.py` & `fusion.py`)**
   - When a claim is assessed or a user asks the AI Assistant a question, the query is sent to **both** ChromaDB and BM25.
   - **ChromaDB** catches similar meanings (e.g., *"parking hit"* → *"collision damage"*).
   - **BM25** catches exact terms (e.g., *"third-party"*, *"SOP-003"*, *"deductible"*).

4. **Step 4 — Merge & Rank (`fusion.py`)**
   - Results from ChromaDB and BM25 are combined and ranked so the best, most relevant passages rise to the top.

5. **Step 5 — Pass to Gemini with Citations**
   - The top passages (along with their document IDs) are given to Gemini so its answer is grounded in your actual documents and includes **citations** (like `POL-003`, `SOP-002`).

---

## 9. Logging in ClaimOrbit AI (Easy Language)

Python's built-in `logging` module is used in two main places to trace what the AI and workflow are doing in the terminal:

1. **LangGraph Workflow Logging (`src/workflows/graph.py`)**
   - Uses a `logger` (`logging.INFO`) to record workflow execution events (when nodes run, state transitions, and errors).
   - Helps you see step-by-step what happened during **Run assessment** or **Human review** in the FastAPI console.

2. **AI Assistant Agent Logging (`src/agents/gemini_tool_agent.py`)**
   - Uses a `logger` (`logging.INFO`) with a `StreamHandler` and formatted timestamps to log when the assistant receives a question, which tools it calls, and any errors.
   - Makes it easy to debug why the AI Assistant gave a certain answer or whether a tool was called.

*(Plus, business-level decisions are permanently logged in the **`review_audit`** table in `knowledgehub.db` for the **Audit History** screen.)*

---

## 10. How the 4 Tools Work (Pointwise)

The project has 4 tools in `src/tools/` used by the LangGraph workflow and the AI Assistant:

1. **Claims Tool (`src/tools/claims.py` — `get_claim_details`)**
   - **What it does:** Fetches all details of a specific claim using its `claim_id` (e.g., `CLM-1002`).
   - **How it works:** Queries the `claims` table in `knowledgehub.db` and returns the claim's policy number, incident date, vehicle type, damage type, severity, reported amount, evidence present/missing, and status as JSON. If not found, it returns `"No claim found..."`.

2. **Policy Tool (`src/tools/policy.py` — `lookup_policy_coverage`)**
   - **What it does:** Checks whether the customer's policy is valid and covers the reported damage.
   - **How it works:** Looks up the `policy_number` in `data/structured_data/policies.json`, checks the policy period, cancellation status, and coverage type (e.g., comprehensive vs. third-party only), and returns the coverage result + `rule_id` (like `PERIOD-001` or `CANCEL-001`).

3. **Repair Estimate Tool (`src/tools/estimates.py` — `calculate_repair_estimate`)**
   - **What it does:** Calculates an indicative repair cost for the damaged part.
   - **How it works:** Uses deterministic pricing rules based on `vehicle_type`, `damage_type`, and `severity` (no LLM guessing) to return an estimated cost breakdown.

4. **Knowledge / RAG Tool (`src/tools/knowledge.py` — `search_knowledge_for_graph` / knowledge search)**
   - **What it does:** Finds relevant policy clauses, SOPs, and historical claim passages.
   - **How it works:** Runs hybrid search (**ChromaDB** for meaning + **BM25** for exact keywords) and returns the top matching passages with their source document IDs and page numbers for citations.

---

## 11. Persisted Memory & Database Schema

ClaimOrbit AI uses **two SQLite databases** for persisted memory:
1. **`storage/knowledgehub.db`** (SQLAlchemy) — stores business records (`claims`, `reviews`, `review_audit`, `chats`, `messages`).
2. **`storage/checkpoints.db`** (LangGraph `SqliteSaver`) — stores paused LangGraph workflow state per `thread_id` so Human-in-the-Loop reviews can resume even after a server restart.

### Schema & Connection Diagram

```mermaid
erDiagram
    CLAIMS {
        string claim_id PK
        string policy_number
        string claim_status
        json preliminary_assessment
        string user_id
    }
    REVIEWS {
        string review_id PK
        string claim_id FK
        string thread_id
        string status
        string recommendation
        string reviewer_id
        string decision
        string reason
    }
    REVIEW_AUDIT {
        int id PK
        string review_id FK
        string claim_id FK
        string reviewer_id
        string decision
        string old_status
        string new_status
        string reason
    }
    CHATS {
        int id PK
        string user_id
        string title
    }
    MESSAGES {
        int id PK
        int chat_id FK
        string role
        string content
    }
    CHECKPOINTS_DB {
        string thread_id PK
        blob checkpoint_state
    }

    CLAIMS ||--o{ REVIEWS : "has"
    REVIEWS ||--o{ REVIEW_AUDIT : "logs"
    REVIEWS }o--|| CHECKPOINTS_DB : "resumes via thread_id"
    CHATS ||--o{ MESSAGES : "contains"
```

---

## 12. FastAPI Backend & How It Connects to the UI

### Why FastAPI?
- **Clean separation:** Streamlit (`app6.py`) only handles what you see on screen; FastAPI (`main.py` + `src/api/routes/`) handles all business logic, AI workflows, and database calls.
- **Automatic validation:** FastAPI uses Pydantic models (`NewClaim`, `ReviewDecision`) to automatically check incoming data and return clear `400`/`404`/`403` errors if something is invalid.
- **Interactive docs:** FastAPI automatically generates `/docs` (Swagger UI) so you can test every endpoint directly in the browser.

### How the UI Talks to FastAPI
Every button click or page load in Streamlit sends an HTTP request (`requests.get` / `requests.post` to `http://127.0.0.1:8000`) with the `user-id` header (`user_01` / `officer_01` or `reviewer_01`):

| UI Action (Streamlit) | FastAPI Route | What FastAPI Does |
| :--- | :--- | :--- |
| **My Claims / All Claims** | `GET /claims` | Reads all claims from `knowledgehub.db` (`claims` table). |
| **Create Claim** | `POST /claims` | Validates `NewClaim` and saves a new claim with status `registered`. |
| **Run Assessment** | `POST /claims/{claim_id}/assess` | Runs LangGraph in `assessment` mode and saves `preliminary_assessment` JSON. |
| **Submit for Human Review** | `POST /claims/{claim_id}/submit-for-review` | Runs LangGraph in `human_review` mode, pauses at `await_human_review`, and saves a pending review. |
| **Pending Reviews Queue** | `GET /reviews/pending` | Returns all `pending_human_review` items for the reviewer. |
| **Submit Decision** | `POST /reviews/{review_id}/decision` | Resumes the paused LangGraph with `Command(resume=decision)`, updates `reviews` & `claims`, and logs to `review_audit`. |
| **Audit History** | `GET /cases/{claim_id}/audit` | Returns the audit trail from `review_audit`. |
| **AI Assistant Chat** | `POST /assistant` & `/chats` routes | Saves chat messages in `knowledgehub.db` and runs `gemini_tool_agent` + RAG. |

---

## 13. "What If..." Scenario Questions & Answers (10 Questions)

**Q1: What if the FastAPI server restarts while a claim is waiting for human review?**  
Nothing is lost. Because LangGraph uses `SqliteSaver` (`storage/checkpoints.db`), the paused workflow state is saved on disk under its `thread_id`. When the server restarts and the reviewer submits a decision, it resumes from the exact same point.

**Q2: What if the user clicks "Submit for human review" multiple times?**  
`save_review` in `src/memory/review_store.py` checks if a `pending_human_review` row already exists for that `claim_id`. If it does, it returns the existing `review_id` instead of creating duplicate entries in the queue.

**Q3: What if the Gemini API key is invalid, rate-limited, or the internet is down?**  
The LLM calls (`nodes.py` or `gemini_tool_agent.py`) will fail and FastAPI will return a `500` error, which Streamlit displays as an error message. Deterministic steps (creating claims, viewing dashboards, checking pending reviews, and viewing audit history) still work because they only use SQLite.

**Q4: What if a new policy PDF or SOP document is added?**  
We run the ingestion pipeline (`src/ingestion/ingest.py`) to chunk the new document and update ChromaDB (`storage/chroma_db/`) and BM25. No code changes are needed—RAG will automatically start retrieving from the new document.

**Q5: What if you need to scale this from a student demo to a real company with 1,000+ users?**  
1. Replace SQLite with **PostgreSQL** (only a connection-string change in SQLAlchemy + `PostgresSaver` for LangGraph).
2. Replace the demo `.env` login with real **JWT/OAuth2** authentication.
3. Deploy FastAPI and Streamlit as separate containers (e.g., Docker + cloud hosting).

**Q6: What if the AI gives a wrong or confusing assessment?**  
That is exactly why **Human-in-the-Loop** exists. The AI's output is only a *preliminary assessment*, and the **Claims Reviewer** can **Reject** or **Request more information** with a written reason before any final status is set.

**Q7: What if a reviewer tries to submit a decision on a review that was already decided?**  
The backend (`review_decision` in `src/api/routes/claims.py`) checks `if review["status"] != "pending_human_review":` and rejects it with a `400 Review already processed` error, preventing double-decisions.

**Q8: What if a Claims Officer tries to access the Reviewer's endpoints (or vice versa)?**  
FastAPI checks the `user-id` header on every protected route (`claims_officer` vs. `claims_reviewer`) and returns `403 Forbidden` if the role is not allowed.

**Q9: What if we want to switch from Gemini to OpenAI or a local model like Ollama?**  
Because we use LangChain (`ChatGoogleGenerativeAI`), we only need to swap the LLM initialization in `nodes.py`, `gemini_tool_agent.py`, and `answer_generator.py`—the LangGraph workflow, RAG, and UI stay the same.

**Q10: What if a claim is submitted with a `claim_id` that does not exist?**  
`load_claim` returns `claim: None`, `set_assessment_status` sets `status = "claim_not_found"`, and FastAPI returns a `404 Claim not found` response instead of crashing.

**Q11: What if someone tries prompt injection in the claim description or AI Assistant chat?**  
Our specialist nodes use **structured output** (`with_structured_output`) and explicit system instructions telling the AI not to approve or reject claims. Even if the text tries to trick the AI, the **Human Reviewer** still has to approve or reject it.

**Q12: What if someone tries to guess or brute-force the demo login password?**  
`login.py` uses `hmac.compare_digest(...)` for constant-time password comparison (preventing timing attacks) and reads credentials from `.env` instead of hardcoding them in source files.

**Q13: What if someone accidentally commits `.env` (API keys and passwords) to GitHub?**  
`.env` is listed in `.gitignore`, so Git ignores it, while `.env.example` only contains placeholder variable names without real secrets.

**Q14: What if a user tries to read another user's AI Assistant chat history?**  
In `src/memory/chat_store.py`, every query (`get_chats`, `save_chat_message`, `get_chat_messages`) filters by **both** `chat_id` and `user_id`, so one user cannot read or write to another user's chats.

**Q15: What if the AI hallucinates a policy rule that doesn't exist?**  
We use **RAG with citations**—the AI is grounded in retrieved ChromaDB + BM25 passages and attaches document IDs (`POL-003`, `SOP-002`) so the reviewer can verify the exact source.

**Q16: What if the LangGraph workflow gets stuck in an infinite loop?**  
Every `graph.invoke(...)` call passes `{"recursion_limit": 15}`, which stops execution if it ever exceeds 15 steps.

**Q17: What if someone sends malformed or missing fields to the FastAPI backend?**  
FastAPI validates all incoming JSON against **Pydantic models** (`NewClaim`, `ReviewDecision`) and automatically rejects invalid payloads with a `422` / `400` error before any database or AI code runs.

**Q18: What if someone tries SQL injection in a claim ID or search box?**  
We use **SQLAlchemy ORM** (`db.get(Claim, ...)`, `db.query(...)` with bound parameters) instead of raw string-concatenated SQL, which prevents SQL injection.

**Q19: What if a reviewer changes their mind or someone asks who approved a claim?**  
Every decision is written to `review_audit` with `reviewer_id`, `decision`, `old_status`, `new_status`, `reason`, and `created_at` timestamp, giving a permanent, traceable audit log.

**Q20: What if you need to add real production security later?**  
We would replace the demo `user-id` header with **JWT / OAuth2** tokens, add HTTPS/TLS, rate-limiting on `/assistant` and `/assess`, and PII masking before sending claim text to external LLMs.
