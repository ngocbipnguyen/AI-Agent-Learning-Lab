
from fastapi import APIRouter

from ...repositories.job_repository import get_job_metrics


router = APIRouter(
    prefix="/metrics",
    tags=["Metrics"]
)


@router.get("/")
def read_metrics():
    return get_job_metrics()
