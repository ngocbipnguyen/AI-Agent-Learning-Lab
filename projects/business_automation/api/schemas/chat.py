from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    email: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Customer email content"
    )


class ChatResponse(BaseModel):
    response: str