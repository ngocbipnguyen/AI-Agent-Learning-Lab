from fastapi import APIRouter, HTTPException, BackgroundTasks

from ..schemas.chat import ChatRequest, ChatResponse
from ...agent.runner import run_agent
from ..jobs import create_job, jobs
from ..schemas.job import JobStatusResponse

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


def process_agent_task(
    job_id: str,
    email: str,
    authenticated_user_email: str
):
    jobs[job_id]["status"] = "running"

    try:
        result = run_agent(
            email=email,
            authenticated_user_email=authenticated_user_email
        )

        jobs[job_id]["status"] = "completed"
        jobs[job_id]["result"] = str(result)

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)

        print(f"[BACKGROUND TASK ERROR] {type(e).__name__}: {e}")




@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks
):
    job_id = create_job()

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

    job = jobs.get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return {
        "job_id": job_id,
        "status": job["status"],
        "result": job["result"],
        "error": job["error"]
    }