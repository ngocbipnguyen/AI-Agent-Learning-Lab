import uuid

jobs = {}


def create_job():
    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "pending",
        "result": None,
        "error": None
    }

    return job_id