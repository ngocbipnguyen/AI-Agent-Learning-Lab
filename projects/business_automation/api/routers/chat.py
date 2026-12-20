from fastapi import APIRouter

from ..schemas.chat import ChatRequest, ChatResponse


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):

    return ChatResponse(
        response=f"Received customer message: {request.email}"
    )