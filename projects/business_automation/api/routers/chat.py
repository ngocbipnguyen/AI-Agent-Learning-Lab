from fastapi import APIRouter, HTTPException, BackgroundTasks, Header

from ..schemas.chat import ChatRequest, ChatResponse
from ...agent.runner import run_agent
from ...services.job_service import (
    create_job,
    get_job,
    update_job
)
from ..schemas.job import JobStatusResponse
from ...security.rate_limiter import RateLimiter

rate_limiter = RateLimiter(
    max_calls=5,
    time_window=60
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


def process_agent_task(
    job_id: str,
    email: str,
    authenticated_user_email: str
):
    update_job(job_id, status="running")

    try:
        result = run_agent(
            email=email,
            authenticated_user_email=authenticated_user_email
        )

        update_job(
            job_id,
            status="completed",
            result=str(result)
        )

    except Exception as e:
        update_job(
            job_id,
            status="failed",
            error=str(e)
        )

        print(f"[BACKGROUND TASK ERROR] {type(e).__name__}: {e}")




@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    idempotency_key: str = Header(
        default=None,
        alias="Idempotency-Key"
    )
):

    if not rate_limiter.allow_request(request.email):
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again later."
        )
    
    try:
        job_id, is_new = create_job(
            idempotency_key=idempotency_key,
            email=request.email
        )

    except ValueError as e:
        raise HTTPException(
            status_code=409,
            detail=str(e)
        )

    if is_new:
        background_tasks.add_task(
            process_agent_task,
            job_id=job_id,
            email=request.email,
            authenticated_user_email="customer@example.com"
        )

    return {
        "response": f"Your request has been accepted. Job ID: {job_id}"
    }



@router.get(
    "/jobs/{job_id}",
    response_model=JobStatusResponse
)
def get_job_status(job_id: str):

    job = get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return {
        "job_id": job.job_id,
        "status": job.status,
        "result": job.result,
        "error": job.error
    }