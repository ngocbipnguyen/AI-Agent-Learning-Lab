from fastapi import APIRouter

from ..schemas.chat import ChatRequest, ChatResponse
from ...agent.runner import run_agent

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):

    result = run_agent(
        email=request.email,
        authenticated_user_email="customer@example.com"
    )

    return ChatResponse(
        response=str(result)
    )