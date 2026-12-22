import json
from uuid import uuid4

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import interrupt

from src.workflows.state import ClaimAssessmentState
from src.database.database import SessionLocal
from src.database.models import Claim

from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate
from src.tools.knowledge import search_knowledge_for_graph


load_dotenv()


# --------------------------------------------------
# Initialize Gemini
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


# --------------------------------------------------
# Structured output models for specialist agents
# --------------------------------------------------

class PolicyFindings(BaseModel):

    applicable_clauses: list[str] = Field(default_factory=list)
    exclusions: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)
    summary: str = ""


class EvidenceFindings(BaseModel):

    required_evidence: list[str] = Field(default_factory=list)
    present_evidence: list[str] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    conditional_evidence: list[str] = Field(default_factory=list)
    next_step: str = ""
    citations: list[str] = Field(default_factory=list)


# --------------------------------------------------
# 1. Load Claim
# --------------------------------------------------

def load_claim(state: ClaimAssessmentState):

    result = get_claim_details.invoke({
        "claim_id": state["claim_id"]
    })

    if result.startswith("No claim found"):

        return {
            "claim": None,
            "status": "claim_not_found",
            "errors": [result]
        }

    claim = json.loads(result)

    return {
        "claim": claim,
        "status": "claim_loaded"
    }


# --------------------------------------------------
# 2. Check Policy
# --------------------------------------------------

def check_policy(state: ClaimAssessmentState):

    claim = state["claim"]

    result = lookup_policy_coverage.invoke({
        "policy_number": claim["policy_number"],
        "incident_date": claim["incident_date"],
        "damage_type": claim["damage_type"]
    })

    if result.startswith("No policy found"):

        return {
            "policy_result": None,
            "status": "policy_not_found",
            "errors": [result]
        }

    policy_result = json.loads(result)

    return {
        "policy_result": policy_result,
        "status": "policy_checked"
    }


# --------------------------------------------------
# 3. Retrieve Evidence
# --------------------------------------------------

def retrieve_evidence(state: ClaimAssessmentState):

    claim = state["claim"]

    question = state.get("question")

    policy_result = state.get("policy_result") or {}
    policy = policy_result.get("policy") or {}

    if not question:

        question = (
            f"Motor insurance claim assessment for "
            f"policy number {claim['policy_number']}, "
            f"policy type {policy.get('policy_type', 'unknown')}, "
            f"damage type {claim['damage_type']}, "
            f"vehicle type {claim['vehicle_type']}, "
            f"severity {claim['severity']}, "
            f"incident date {claim['incident_date']}. "
            f"Incident description: "
            f"{claim['reported_description']}. "
            f"Retrieve relevant policy documents and SOPs covering: "
            f"1. Applicable policy coverage clauses and conditions. "
            f"2. Policy exclusions and limitations. "
            f"3. Applicable coverage rule "
            f"{policy_result.get('rule_id', 'unknown')}. "
            f"4. Policy validity and cancellation conditions. "
            f"5. Required claim documents and evidence. "
            f"6. Missing and conditional evidence requirements. "
            f"7. Claim investigation and human review procedures. "
            f"Prioritize policy document IDs "
            f"{policy_result.get('source_document_ids', [])} "
            f"and SOP documents relevant to this claim."
        )

    documents = search_knowledge_for_graph(
        question,
        state.get("role")
    )

    evidence = []

    for doc in documents:

        evidence.append({
            "content": doc.page_content,
            "document_id": doc.metadata.get("document_id"),
            "page": doc.metadata.get("page"),
            "section": doc.metadata.get("section")
        })

    return {
        "retrieved_evidence": evidence,
        "status": "evidence_retrieved" if evidence else "evidence_not_found"
    }


# --------------------------------------------------
# 4. Calculate Repair Estimate
# --------------------------------------------------

def calculate_estimate(state: ClaimAssessmentState):

    claim = state["claim"]

    result = calculate_repair_estimate.invoke({
        "damage_type": claim["damage_type"],
        "vehicle_type": claim["vehicle_type"],
        "severity": claim["severity"]
    })

    try:

        estimate = json.loads(result)

    except json.JSONDecodeError:

        return {
            "estimate": None,
            "errors": [result],
            "status": "estimate_failed"
        }

    return {
        "estimate": estimate,
        "status": "estimate_calculated"
    }


# --------------------------------------------------
# 5. Prepare Preliminary Assessment
# --------------------------------------------------

def prepare_assessment(state: ClaimAssessmentState):

    claim = state["claim"]
    policy = state["policy_result"]
    evidence = state["retrieved_evidence"]
    estimate = state["estimate"]

    missing = claim.get("evidence_missing", [])

    mandatory_missing = []
    conditional_missing = []

    for item in missing:

        if item == "police_report_if_required":
            conditional_missing.append(item)

        else:
            mandatory_missing.append(item)

    report = {
        "claim_id": state["claim_id"],
        "claim_status": claim["claim_status"],
        "summary": claim["reported_description"],
        "coverage_result": (
            policy["coverage_result"]
            if policy
            else "needs_review"
        ),
        "policy_reason": (
            policy["reason"]
            if policy
            else "Policy information unavailable"
        ),
        "retrieved_evidence": evidence,
        "missing_information": missing,
        "conditional_evidence": conditional_missing,
        "estimate": estimate,
        "recommendation": "Requires human review"
    }

    return {
        "preliminary_report": report,
        "missing_information": mandatory_missing,
        "status": "assessment_prepared"
    }


# --------------------------------------------------
# 6. Specialist Supervisor
# --------------------------------------------------

def specialist_supervisor(state: ClaimAssessmentState):

    """
    Dispatch point for the two specialist agents.

    LangGraph will execute Policy Specialist and
    Evidence Specialist in parallel using graph edges.
    """

    return {
        "status": "specialists_dispatched"
    }


# --------------------------------------------------
# 7. Policy Specialist Agent
# --------------------------------------------------

def policy_specialist(state: ClaimAssessmentState):
 
    claim = state["claim"]
    policy_result = state.get("policy_result") or {}
 
    source_ids = policy_result.get("source_document_ids", [])
 
    # Retrieve only policy documents
    policies = [
        doc
        for doc in state["retrieved_evidence"]
        if (doc.get("document_id") or "").startswith("POL-")
    ]
 
    # Do not ask Gemini to invent findings without documents
    if not policies:
 
        return {
            "policy_findings": PolicyFindings(
                summary="No policy documents were retrieved."
            ).model_dump()
        }
 
    context = "\n\n".join(
        f"Document: {doc.get('document_id')}\n"
        f"Page: {doc.get('page')}\n"
        f"Content: {doc.get('content')}"
        for doc in policies
    )
 
    prompt = f"""
You are a motor insurance Policy Specialist Agent.
 
Your responsibility is to analyze relevant policy
clauses and exclusions for a motor insurance claim.
 
CLAIM DETAILS:
{claim}
 
RETRIEVED POLICY DOCUMENTS:
{context}
 
YOUR TASK:
 
1. Identify applicable policy clauses.
2. Identify relevant policy exclusions.
3. Identify conflicting or uncertain information.
4. Provide supporting document IDs and page numbers.
5. Summarize the policy findings.
 
IMPORTANT RULES:
 
- Use only the provided policy documents.
- Do not invent policy clauses.
- Do not use historical claims as policy authority.
- Do not calculate repair estimates.
- Do not approve or reject claims.
- Do not change deterministic policy coverage results.
- If information is insufficient, clearly mention it.
 
CLAIM POLICY REFERENCES:
{source_ids}
 
IMPORTANT:
- Prioritize policy documents referenced by the claim's policy lookup.
- Other retrieved policy documents may provide general context.
- Do not assume every retrieved policy document applies to this claim.
- If the referenced policy document is missing, explicitly mention it.
 
Return your findings in the required structured format.
"""
 
    structured_llm = llm.with_structured_output(
        PolicyFindings
    )
 
    response = structured_llm.invoke(prompt)
 
    return {
        "policy_findings": response.model_dump()
    }


# --------------------------------------------------
# 8. Evidence Specialist Agent
# --------------------------------------------------

def evidence_specialist(state: ClaimAssessmentState):

    claim = state["claim"]

    # Retrieve only SOP documents
    sops = [
        doc
        for doc in state["retrieved_evidence"]
        if (doc.get("document_id") or "").startswith("SOP-")
    ]

    # Do not ask Gemini to invent SOP requirements
    if not sops:

        return {
            "evidence_findings": EvidenceFindings(
                next_step="No SOP documents were retrieved."
            ).model_dump()
        }

    context = "\n\n".join(
        f"Document: {doc.get('document_id')}\n"
        f"Page: {doc.get('page')}\n"
        f"Content: {doc.get('content')}"
        for doc in sops
    )

    prompt = f"""
You are a motor insurance Evidence Specialist Agent.

Your responsibility is to analyze claim evidence
using the provided Standard Operating Procedures.

CLAIM DETAILS:
{claim}

RETRIEVED SOP DOCUMENTS:
{context}

YOUR TASK:

1. Identify evidence required by the SOPs.
2. Identify evidence already provided by the claimant.
3. Identify missing evidence.
4. Identify conditional evidence requirements.
5. Explain the recommended next procedural step.
6. Provide supporting document IDs and page numbers.

IMPORTANT RULES:

- Use only the provided claim details and SOP documents.
- Do not invent evidence requirements.
- Do not assume missing evidence is mandatory unless supported.
- Do not decide policy coverage.
- Do not calculate repair estimates.
- Do not approve or reject claims.
- Clearly mention insufficient information.

Return your findings in the required structured format.
"""

    structured_llm = llm.with_structured_output(
        EvidenceFindings
    )

    response = structured_llm.invoke(prompt)

    return {
        "evidence_findings": response.model_dump()
    }


# --------------------------------------------------
# 9. Assessment Coordinator
# --------------------------------------------------

def assessment_coordinator(state: ClaimAssessmentState):

    """
    Combine both specialist findings into the
    existing preliminary assessment report.
    """

    report = state["preliminary_report"].copy()

    policy_findings = state.get("policy_findings")
    evidence_findings = state.get("evidence_findings")

    report["policy_specialist"] = policy_findings
    report["evidence_specialist"] = evidence_findings

    return {
        "preliminary_report": report,
        "status": "specialists_completed"
    }


# --------------------------------------------------
# 10. Determine Assessment Route
# --------------------------------------------------

def set_assessment_status(state: ClaimAssessmentState):

    if state["claim"] is None:
        status = "claim_not_found"

    elif state["policy_result"] is None:
        status = "needs_review"

    elif state["policy_result"]["rule_id"] in ["PERIOD-001", "CANCEL-001"]:
        status = "needs_review"

    elif state["missing_information"]:
        status = "needs_information"

    else:
        status = "ready_for_human_review"

    # Save completed preliminary assessment
    with SessionLocal() as db:

        claim = db.get(Claim, state["claim_id"])

        if claim:
            claim.preliminary_assessment = state["preliminary_report"]
            db.commit()

    return {"status": status}


# --------------------------------------------------
# 11. Create Human Review Request
# --------------------------------------------------

def create_review_request(state: ClaimAssessmentState):

    review = {
        "review_id": "REV-" + str(uuid4())[:8],
        "claim_id": state["claim_id"],
        "recommendation": state["status"]
    }

    return {
        "review_request": review,
        "status": "pending_human_review"
    }


# --------------------------------------------------
# 12. Await Human Review
# --------------------------------------------------

def await_human_review(state: ClaimAssessmentState):

    review = state["review_request"]

    decision = interrupt({
        "review_id": review["review_id"],
        "claim_id": state["claim_id"],
        "recommendation": review["recommendation"]
    })

    return {
        "reviewer_decision": decision,
        "status": "review_received"
    }


# --------------------------------------------------
# 13. Apply Reviewer Decision
# --------------------------------------------------

def apply_review_decision(state: ClaimAssessmentState):

    decision = state["reviewer_decision"]["decision"]

    if decision == "approve":
        status = "approved"

    elif decision == "request_more_information":
        status = "needs_more_information"

    elif decision == "reject":
        status = "rejected"

    else:
        raise ValueError(
            f"Invalid reviewer decision: {decision}"
        )

    return {
        "status": status
    }


# --------------------------------------------------
# 14. Finalise Case
# --------------------------------------------------

def finalise_case(state: ClaimAssessmentState):

    report = state["preliminary_report"].copy()

    decision = state["reviewer_decision"]

    report["human_decision"] = decision

    report["claim_status"] = state["status"]

    report["original_recommendation"] = (
        state["review_request"]["recommendation"]
    )

    report["revised_recommendation"] = (
        decision.get("new_recommendation")
        if decision["decision"] == "override"
        else None
    )

    return {
        "preliminary_report": report
    }