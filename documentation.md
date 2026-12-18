# KnowledgeHub — Project Documentation (Class Presentation Guide)

> **Project Name:** KnowledgeHub (Northstar Assurance — Motor Insurance Assistant)  
> **Built As:** An Incremental Learning Project (Day 32 to Day 37)  
> **Audience:** Designed to be simple and easy to explain to both technical and non-technical listeners.

---

## 1. Project Discovery

### 1.1 Business Problem Statement
At **Northstar Assurance** (a motor/car insurance company), handling customer questions and checking accident claims is slow and error-prone for two main reasons:

1. **Information is trapped in PDFs:** Company policy rules, step-by-step procedures (SOPs), and past claim examples are spread across **19 separate PDF files**. When a staff member needs an answer, they have to manually open and search through multiple documents.
2. **Manual Claim Checking Takes Time:** When a customer reports car damage (for example, a broken front bumper), an officer has to manually:
   - Check if the customer's policy is active and covers that damage,
   - Check the SOP rules to see what photos or documents are missing,
   - Estimate the repair cost,
   - Send the case to a senior reviewer for final human approval.

**Our Solution (KnowledgeHub):**  
We built an AI-powered assistant and claim-checking system that:
- Searches all company PDFs and gives **exact answers with page numbers** (so nothing is guessed).
- Connects to a **Smart Assistant** that can look up a specific claim, check policy coverage, and calculate an indicative repair estimate.
- Runs a **step-by-step automated claim check** that **pauses** and waits for a real human reviewer to approve or request more information.

> **Simple Real-Life Example:**  
> Suppose a Claims Officer receives claim `CLM-1004` (front bumper damage). Instead of reading 19 PDFs and doing math by hand, the officer clicks **"Run assessment"** in KnowledgeHub. In seconds, the system checks the policy, finds the matching SOP rules, calculates the estimated repair cost in ₹, and puts the case in the **Human Reviewer's** queue for final sign-off.

---

### 1.2 Actors & Application Scope

#### Who uses KnowledgeHub?
1. **Claims Officer (Primary Actor — Internal Staff):**
   - Registers new motor insurance claims.
   - Runs preliminary claim assessments.
   - Submits claims for human review.
   - Uses the AI Assistant to ask policy, SOP, or claim questions.
2. **Claims Reviewer (Primary Actor — Senior Internal Staff):**
   - Views all claims and opens the **Pending Reviews** queue.
   - Inspects the AI-generated preliminary report, repair estimate, and supporting PDF passages.
   - Makes the final human decision (**Approve** or **Request more information**) with a written reason.
   - Checks the **Audit History** to see past decisions.
3. **Claimant / Policyholder (External Actor):**
   - The customer who owns the insurance policy and submits a car damage claim with supporting evidence (photos, description, etc.).
   - **Scope Note:** Claimants do **not** directly log in to KnowledgeHub in this initial release. Their details and evidence are already stored in the claims records (`claims.json` / SQLite database) and are accessed by the Claims Officer and Claims Reviewer.

#### What is Inside vs. Outside Scope?
- **In Scope:** PDF knowledge search with citations, conversational chat memory, 4 AI helper tools, automated claim assessment workflow, human-in-the-loop pause/resume, audit trail, and a local web UI (FastAPI + Streamlit).
- **Out of Scope (for this incremental project):** Direct customer login portal, real payment/payout processing, automatic claim approval without a human, and cloud deployment.

---

### 1.3 Data Discovery (What Data Do We Have?)

Our project uses two kinds of data stored in the `data/` folder:

#### A. Unstructured Data (19 PDF Documents for RAG Search)
Located in `data/rag_documents/`:
- **Policies (`policies/` — 6 PDFs):** Official coverage rules, exclusions, and terms (e.g., `POL-001`). *Authoritative source.*
- **Standard Operating Procedures (`sops/` — 5 PDFs):** Step-by-step instructions for staff, like what photos or documents are needed (`SOP-001` to `SOP-005`).
- **Historical Claims (`historical_claims/` — 8 PDFs):** Past claim examples (`HIST-001` to `HIST-008`). *Used as examples only, never as official policy rules.*
- **Metadata (`data/metadata/document_metadata.json`):** Stores extra info for each PDF (Document ID, title, version, department, and **access level** like `shared`, `claims_officer`, or `claims_reviewer`).

#### B. Structured Data (JSON Tables for Exact Lookups & Math)
Located in `data/structured_data/`:
- `claims.json`: Sample motor claim records (Claim ID, vehicle type, damage type, severity, missing evidence, etc.).
- `policies.json`: Customer policy records (`POLICY-5001` to `POLICY-5010`, dates, status).
- `coverage_rules.json`: Clear rules mapping damage types to coverage outcomes.
- `rate_card.json`: Standard repair rates (parts, labour, tax) used to calculate indicative repair estimates.

#### C. Evaluation Data (Testing Accuracy)
Located in `data/evaluation/`:
- `rag_golden_questions.json`: **20 test questions** (8 Policy, 6 SOP, 4 Historical Claim, 2 Unanswerable) with expected source PDFs and key facts.
- `tool_test_cases.json`: Test cases for checking whether our tools handle valid and invalid inputs properly.

---

## 2. Product Backlog (Epics, User Stories & Story Points)

This project was built **day by day** in small, working increments:

| Day | Epic | User Story (Simple Plain English) | Story Points |
| :--- | :--- | :--- | :---: |
| **Day 32** | **Epic 1: Knowledge Base & Ingestion** | As a system, I want to read all 19 PDFs, clean the text, cut them into small pieces, and save them in a searchable database so we can find answers fast. | 5 |
| **Day 33** | **Epic 2: Grounded RAG & Citations** | As a Claims Officer, I want to ask a policy question and get an answer **only from our PDFs** with exact page numbers, plus test accuracy on 20 golden questions. | 8 |
| **Day 34** | **Epic 3: Conversational Memory** | As a user, I want the AI to remember my previous messages in a chat (and keep different users' chats separate) so I can ask short follow-up questions. | 5 |
| **Day 35** | **Epic 4: AI Agent & Tools** | As a user, I want one smart AI Assistant that can automatically pick the right tool (check claim, check policy, estimate repair cost, or search PDFs) to answer me. | 8 |
| **Day 36** | **Epic 5: Automated Claim Workflow** | As a Claims Officer, I want a step-by-step workflow (LangGraph) that checks a claim's policy, gathers PDF evidence, calculates repair cost, and creates a preliminary report. | 8 |
| **Day 37** | **Epic 6: Human Review, API & UI** | As a Claims Reviewer, I want the workflow to pause for my decision (Approve / Request Info), save an audit log, and let everyone use a clean web app (FastAPI + Streamlit). | 8 |

**Total Story Points:** 42

---

## 3. Architecture & Key Design Choices

### 3.1 How Everything Connects (Simple Diagram)

```mermaid
flowchart LR
    User["👤 Officer / Reviewer\n(Browser)"] --> UI["🖥️ Frontend\n(Streamlit - app5.py)"]
    UI -->|HTTP Requests| API["🔌 Backend API\n(FastAPI - main.py)"]
    
    API --> Chat["💬 AI Assistant\n(Gemini + 4 Tools)"]
    API --> RAG["📚 Direct RAG\n(Search + Answer)"]
    API --> Flow["⚙️ Claim Workflow\n(LangGraph)"]
    
    Chat --> DB["🗄️ SQLite\n(Chats, Claims, Audits)"]
    Flow --> DB
    Flow --> CP["⏸️ Checkpoints\n(checkpoints.db)"]
    Chat --> VDB["🔍 ChromaDB + BM25\n(19 PDFs / 38 Chunks)"]
    RAG --> VDB
```

### 3.2 Tech Stack Used

| Layer | Technology | Why We Used It (Simple Reason) |
| :--- | :--- | :--- |
| **User Interface** | **Streamlit** | Lets us build a clean web app (forms, tables, chat) quickly using only Python. |
| **Backend Server** | **FastAPI + Uvicorn** | Fast, modern Python web framework that creates clean URLs (routes) and auto-generates `/docs` for testing. |
| **AI Brain (LLM)** | **Google Gemini** (`gemini-3.5-flash` / `gemini-3.5-flash-lite`) | Understands questions, calls tools, and writes clear answers. |
| **Embeddings** | **Gemini Embeddings** (`gemini-embedding-001`) | Turns text into numbers so the computer can search by *meaning*, not just exact words. |
| **Vector Database** | **ChromaDB** | Runs locally as a simple folder (`storage/chroma_db/`)—no external server setup needed. |
| **Keyword Search** | **Rank-BM25** | Finds exact words/codes (like `POL-001`) that meaning-based search might miss. |
| **Workflow Engine** | **LangGraph** | Runs step-by-step claim checks and supports **pausing & resuming** for human review. |
| **Database** | **SQLite + SQLAlchemy** | Saves chats, claims, review decisions, and checkpoints in simple local `.db` files. |

---

### 3.3 Scope-Based Technical Choices (Explained Simply)

#### 1. Which Vector DB & Why? → **ChromaDB**
- **What it is:** A database that stores paragraphs as number lists (vectors) so you can search by meaning.
- **Why ChromaDB for our scope:** We have 19 PDFs (38 chunks) running on a local laptop. ChromaDB saves directly to `storage/chroma_db/` with zero extra setup, unlike heavy cloud vector databases.

#### 2. How Did We Chunk the PDFs & Why? → **500 Characters with 50-Character Overlap**
- **What it is:** Cutting long PDF pages into smaller bite-sized pieces so the AI only reads the relevant part.
- **Why 500 / 50:**
  - `500` characters is small enough to stay focused on one rule, but big enough to hold a complete thought.
  - `50` characters of overlap means the end of Chunk 1 repeats at the start of Chunk 2, so a sentence isn't cut in half and lost.
  - Together, our 19 PDFs produced **38 clean chunks**.

#### 3. How Do We Keep Memory? (Implemented vs. Future Options)
- **What we implemented in our scope:**
  1. **Conversation History (SQLite — `chat_store.py`):** Every user question and AI reply is saved in `knowledgehub.db` under a `user_id` and `chat_id`. That way, users can refresh the page or ask *"What about theft?"* as a follow-up, and users cannot see each other's chats.
  2. **Workflow Checkpointing (SQLite — `checkpoints.db`):** LangGraph saves the exact state of a claim assessment when it pauses for a human reviewer, and reloads it when the reviewer clicks **Approve**.
- **Other memory types we learned about (not needed for this scope, but possible later):**
  - *Summary Memory:* Compressing very long chats into a short summary to save space.
  - *Entity Memory:* Remembering specific facts like *"User's car is a Sedan"* across all chats.
  - *Knowledge Graph Memory:* Connecting people, policies, and claims in a web of relationships.

#### 4. Why Multi-Agent / Specialist Architecture?
- **The Idea:** As an insurance system grows, asking **one** AI prompt to read policies, check SOP evidence, calculate costs, and inspect claims all at once makes it confused and more likely to make mistakes.
- **Why split into Specialists:** When complexity increases, each **Specialist Agent** can have its **own focused RAG documents** and its **own tools**:
  - **Policy Specialist** (`policy_specialist` in `src/workflows/nodes.py`): Only looks at `POL-*` policy PDFs to find clauses and exclusions.
  - **Evidence Specialist** (`evidence_specialist` in `src/workflows/nodes.py`): Only looks at `SOP-*` procedure PDFs to check what documents are required or missing.
  - **Supervisor / Coordinator** (`specialist_supervisor` & `assessment_coordinator`): Dispatches work and combines the findings.
- **Honest Scope Note:** In our codebase, these specialist nodes are already written and defined in `src/workflows/nodes.py`, while the active `src/workflows/graph.py` runs the streamlined Day 36/37 claim assessment + human-review pipeline so the demo stays fast and reliable.

---

## 4. Predefined Class Demo Prompts & Scenarios

Use these exact examples when presenting in front of the class!

### 1. RAG & Citations (Grounded Answers from PDFs)
- **What to show:** The AI answers using only our PDFs and gives page numbers.
- **Prompt (from Golden Dataset Q01):**
  > *"What documents are required when registering a new motor claim?"*
- **What happens:** Searches ChromaDB + BM25, combines results (RRF), answers from `SOP-001`, and lists the source document ID and page number.

### 2. Memory & Follow-up Questions
- **What to show:** The AI remembers what you just talked about.
- **Prompt 1:** *"Does my policy cover accidental damage?"*
- **Prompt 2 (Follow-up):** *"What about theft?"*
- **What happens:** The system reads previous messages from SQLite (`chat_store.py`), understands *"What about theft?"* refers to motor policy coverage, and answers without making you repeat the whole sentence.

### 3. Tool Calling (AI Picks the Right Tool)
- **What to show:** The AI doesn't just chat—it looks up real records and does math.
- **Prompt A (Claim Lookup):** *"My claim ID is CLM-1001. Can you check its details?"* → Calls `get_claim_details`.
- **Prompt B (Policy Lookup):** *"Can you check coverage for POLICY-5004 for front_bumper damage on 2026-10-18?"* → Calls `lookup_policy_coverage`.
- **Prompt C (Repair Estimate):** *"How much will it cost to repair moderate front_bumper damage on a sedan?"* → Calls `calculate_repair_estimate` and reminds the user it's an *indicative estimate, not a payout*.

### 4. Tool Failure & Error Handling
- **What to show:** What happens when someone gives fake or incomplete data?
- **Prompt (Unknown Claim):** *"Check details for claim CLM-9999."*
- **What happens:** `get_claim_details` returns `"No claim found for CLM-9999"`. In the workflow (`load_claim`), LangGraph detects `claim is None` and safely stops at `claim_not_found` instead of crashing.
- **Prompt (Missing Info for Estimate):** *"Calculate repair cost for my car."* → The agent asks the user for the missing vehicle type, damage type, and severity instead of guessing.
- **API Validation Errors:** In `claims.py`, trying to create a claim with a fake policy number (`POLICY-9999`) or an invalid date immediately returns a clear `400` error message.

### 5. Routing & Task Delegation
- **Agent Routing:** Depending on your question, Gemini delegates to 1 of 4 tools (`get_claim_details`, `lookup_policy_coverage`, `calculate_repair_estimate`, or `search_knowledge`).
- **Workflow Routing (`route_assessment` in `nodes.py`):**
  - If claim doesn't exist → routes to `claim_not_found` (stops).
  - If policy has a period/cancellation issue (`PERIOD-001`, `CANCEL-001`) → routes to `needs_review`.
  - If mandatory evidence is missing → routes to `needs_information`.
  - Otherwise → routes to `ready_for_human_review`.

### 6. Checkpointing (Pause & Resume for Human Review)
- **What to show:** A workflow that pauses and waits for a human, even if you close the browser!
- **Steps in UI (`app5.py`):**
  1. As **Claims Officer**, open a claim (e.g., `CLM-1004`) and click **Submit for human review**.
  2. LangGraph runs up to `await_human_review`, calls `interrupt(...)`, and saves the paused state in `storage/checkpoints.db`.
  3. Switch sidebar role to **Claims Reviewer** → open **Pending Reviews** → select the review → choose **Approve** (or **Request more information**) and type a reason → click **Submit decision**.
  4. Backend resumes the exact same `thread_id` using `Command(resume=decision)` and finishes the case!

### 7. Evaluation (Golden Dataset)
- **What to show:** How we proved our search actually works instead of just guessing.
- **Dataset:** `data/evaluation/rag_golden_questions.json` (20 questions).
- **Result (documented in `README.md`):** Out of 18 answerable questions, 17 got 100% of expected PDFs in the top 8 results, and 1 got 50% — giving an **Average Recall@8 of 97.22%**.

---

## 5. Observability, Traceability & Guardrails (In Our Project)

Here is where these three important concepts live inside our actual code:

### 5.1 Observability (Seeing what the system is doing)
- **Step-by-step Workflow Tracing:** In `main.py`, `graph.stream(inputs, config=config)` prints each LangGraph node name and its updated `status` as it runs, plus total execution time in seconds.
- **Interactive API Docs:** FastAPI automatically provides `http://127.0.0.1:8000/docs` (Swagger UI) to inspect every route, input, and response.
- **UI Dashboards & Status Badges:** Streamlit (`app5.py`) shows live counts (Total claims, Pending review, Approved, Needs information) and color-coded status pills.

### 5.2 Traceability (Knowing *why* and *where* an answer or decision came from)
- **Source Citations:** Every RAG answer returns `document_id`, `source`, `source_type`, `page` (1-indexed), `section`, and `chunk_id`.
- **Deterministic Chunk IDs:** Every PDF chunk has a stable ID (`{document_id}-chunk-{index}`), so re-running ingestion doesn't create duplicates and every passage can be traced back.
- **Human Review Audit Log:** Every reviewer decision is saved in SQLite via `save_audit()` (`src/memory/review_store.py`) with `review_id`, `claim_id`, `reviewer_id`, `decision`, `old_status`, `new_status`, `reason`, and timestamp — viewable in the **Audit History** tab.
- **Checkpoint `thread_id`:** Every human-review workflow gets a unique `thread_id` stored in `checkpoints.db`, linking the exact assessment snapshot to the final human decision.

### 5.3 Guardrails (Keeping the AI safe and stopping mistakes)
1. **No Hallucination / Grounding Rules (`prompts.py` & `nodes.py`):**
   - The AI is strictly instructed: *use only the retrieved context, never invent policy clauses, and treat historical claims as examples only (not rules).*
   - **Early-Exit Guardrail:** In `policy_specialist` and `evidence_specialist`, if no `POL-*` or `SOP-*` documents were retrieved, the code **does not even call Gemini**—it immediately returns `"No policy/SOP documents were retrieved."`
2. **No Auto-Approval / Human-in-the-Loop:**
   - Prompts explicitly forbid Gemini from approving, rejecting, or settling claims. Final decisions *must* go through `await_human_review` by a human reviewer.
3. **Role-Based Document Access (`retriever.py`):**
   - During workflows, `retrieve_documents(question, role)` filters PDFs by `access_level`:
     - `claims_officer` sees `["shared", "claims_officer"]`
     - `claims_reviewer` sees `["shared", "claims_officer", "claims_reviewer"]`
4. **Input & Decision Validation (`claims.py`):**
   - Creating a claim checks for valid `policy_number` (must exist in `policies.json`), valid `YYYY-MM-DD` date, allowed `vehicle_type`, `damage_type`, and `severity`, and non-negative damage amount.
   - Overriding a recommendation requires a written reason of at least **10 characters**.
5. **User Chat Isolation (`chats.py` & `assistant.py`):**
   - Before answering or loading chat history, the API checks that `chat_id` actually belongs to `user_id` (otherwise returns `404 Chat not found`).
