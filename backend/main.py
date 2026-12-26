import os
import logging
import time

from dotenv import load_dotenv

# Load environment variables before importing the workflow.
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from graph.workflow import graph


# ============================================================
# Logging
# ============================================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ============================================================
# FastAPI Application
# ============================================================

app = FastAPI(
    title="AI Developer Assistant",
    description="Jira ticket and source-code analysis API",
    version="1.0.0",
)


# ============================================================
# CORS Configuration
# ============================================================

ALLOWED_ORIGINS = [
    "http://localhost:4200",
    "http://localhost:4201",
    "http://localhost:58955",
    "http://127.0.0.1:4200",
    "http://127.0.0.1:4201",
    "http://127.0.0.1:58955",
]

# Optional additional frontend origins from .env.
extra_origins = os.getenv(
    "FRONTEND_ORIGINS",
    ""
)

if extra_origins:
    ALLOWED_ORIGINS.extend(
        origin.strip().rstrip("/")
        for origin in extra_origins.split(",")
        if origin.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(ALLOWED_ORIGINS)),
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# ============================================================
# Public API Response Fields
# ============================================================

RESPONSE_FIELDS = [
    # Ticket
    "ticket",
    "jira_summary",
    "jira_description",

    # Jira analysis
    "jira_comment_analysis",
    "root_cause_analysis",
    "similar_tickets",

    # Resolution
    "resolution_status",
    "defect_status",
    "confidence_score",
    "recommended_action",
    "ticket_resolution",

    # Implementation
    "implementation_status",
    "gap_analysis",
    "implementation_plan",

    # Code analysis
    "dependency_analysis",
    "impact_analysis",
    "git_diff_analysis",
    "codebase_knowledge",

    # Evidence
    "evidence_list",

    # Suggestions
    "code_changes",
    "suggested_code",
    "patch_suggestions",
    "patch_validation",

    # Validation
    "hallucination_validation",
    "hallucination_report",

    # Estimation
    "story_point_estimate",

    # QA
    "test_cases",
    "regression_summary",
    "qa_summary",

    # Communication
    "ado_comment",
    "work_item_comment",

    # Pull Request
    "pr_title",
    "pr_description",

    # Review
    "review_report",
]


# ============================================================
# Response Builder
# ============================================================

def build_analysis_response(result: dict) -> dict:
    """
    Return only fields required by the Angular UI.

    Internal LangGraph fields such as code_context,
    rbac_files, and classified_files are excluded.
    """

    if not isinstance(result, dict):
        raise ValueError(
            "Workflow returned an invalid result."
        )

    response = {}

    for field in RESPONSE_FIELDS:
        response[field] = result.get(field)

    # Ensure the ticket identifier is preserved.
    response["ticket"] = result.get(
        "ticket",
        ""
    )

    # Normalize confidence to an integer.
    confidence = result.get(
        "confidence_score",
        0
    )

    try:
        confidence = int(confidence)
    except (TypeError, ValueError):
        confidence = 0

    response["confidence_score"] = max(
        0,
        min(100, confidence)
    )

    # Structured status defaults.
    response["resolution_status"] = (
        result.get("resolution_status")
        or "UNKNOWN"
    )

    response["defect_status"] = (
        result.get("defect_status")
        or "UNKNOWN"
    )

    response["recommended_action"] = (
        result.get("recommended_action")
        or "Additional Investigation Required"
    )

    return response


# ============================================================
# Health Check
# ============================================================

@app.get("/")
def health_check():
    return {
        "status": "running",
        "service": "AI Developer Assistant",
    }


# ============================================================
# Analyze Jira Ticket
# ============================================================
@app.post("/analyze")
def analyze(ticket: str):

    ticket = ticket.strip().upper()

    if not ticket:
        raise HTTPException(
            status_code=400,
            detail="Jira ticket number is required.",
        )

    logger.info(
        "Starting analysis for ticket %s",
        ticket
    )

    # Start performance timer
    start_time = time.perf_counter()

    try:

        # Execute LangGraph workflow
        result = graph.invoke({
            "ticket": ticket
        })

        # Calculate workflow execution time
        execution_time = (
            time.perf_counter() - start_time
        )

        # Build optimized API response
        response = build_analysis_response(
            result
        )

        logger.info(
            "Analysis completed | Ticket: %s | Duration: %.2f seconds",
            ticket,
            execution_time
        )

        return response

    except Exception:

        execution_time = (
            time.perf_counter() - start_time
        )

        logger.exception(
            "Analysis failed | Ticket: %s | Duration: %.2f seconds",
            ticket,
            execution_time
        )

        raise HTTPException(
            status_code=500,
            detail="Ticket analysis failed. Check backend logs.",
        )

    ticket = ticket.strip().upper()

    if not ticket:
        raise HTTPException(
            status_code=400,
            detail="Jira ticket number is required.",
        )

    logger.info(
        "Starting analysis for ticket %s",
        ticket
    )

    try:
        result = graph.invoke({
            "ticket": ticket
        })

        response = build_analysis_response(
            result
        )

        logger.info(
            "Analysis completed for ticket %s",
            ticket
        )

        return response

    except Exception:
        logger.exception(
            "Analysis failed for ticket %s",
            ticket
        )

        raise HTTPException(
            status_code=500,
            detail="Ticket analysis failed. Check backend logs.",
        )