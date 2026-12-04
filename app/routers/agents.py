
from fastapi import APIRouter

from app.schemas.agent import (
    AgentRequest,
    DecisionRequest
)

from app.services.agent_tools import (
    get_available_tools
)

from app.services.agent_service import (
    run_enterprise_agent
)

from app.services.multi_agent_service import (
    run_multi_agent_workflow
)

from app.routers.context import (
    handle_error
)


router = APIRouter()


@router.get("/status")
def agent_status():

    return {
        "status": "available",
        "agent_type": "enterprise_knowledge_agent",
        "tool_calling": "Gemini function calling",
        "total_tools": len(
            get_available_tools()
        ),
        "multi_agent_workflow": [
            "research_agent",
            "analyst_agent",
            "reviewer_agent"
        ],
        "decision_intelligence": "available"
    }


@router.get("/tools")
def available_tools_api():

    tools = get_available_tools()

    return {
        "total_tools": len(tools),
        "tools": tools
    }


@router.post("/run")
def run_agent_api(
    request: AgentRequest
):

    try:

        return run_enterprise_agent(
            **request.model_dump()
        )

    except Exception as error:

        handle_error(error)


@router.post("/workflow")
def multi_agent_api(
    request: DecisionRequest
):

    try:

        return run_multi_agent_workflow(
            **request.model_dump()
        )

    except Exception as error:

        handle_error(error)


@router.post("/decision")
def decision_intelligence_api(
    request: DecisionRequest
):

    try:

        return run_multi_agent_workflow(
            **request.model_dump()
        )

    except Exception as error:

        handle_error(error)
