from fastapi import APIRouter, HTTPException

from ..schemas.chat import ChatRequest, ChatResponse
from ...agent.runner import run_agent

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        result = run_agent(
            email=request.email,
            authenticated_user_email="customer@example.com"
        )

        return ChatResponse(
            response=str(result)
        )

    except Exception as e:
        print(f"[API ERROR] {type(e).__name__}: {e}")

        raise HTTPException(
            status_code=500,
            detail="AI Agent encountered an internal error."
        )