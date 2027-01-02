
import uuid

from projects.business_automation.database import (
    Base,
    engine,
    SessionLocal
)

from projects.business_automation.repositories.job_repository import (
    create_job
)

from projects.business_automation.repositories.tool_operation_repository import (
    ToolOperationRepository
)


def test_create_tool_operation():

    Base.metadata.create_all(bind=engine)

    job_id = str(uuid.uuid4())
    operation_id = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        operation = repository.create(
            operation_id=operation_id,
            job_id=job_id,
            tool_name="send_email",
            operation_key=f"EMAIL-{operation_id}"
        )

        assert operation.operation_id == operation_id
        assert operation.job_id == job_id
        assert operation.tool_name == "send_email"
        assert operation.status == "running"

    finally:
        db.close()
    

def test_update_tool_operation_status():

    job_id = str(uuid.uuid4())
    operation_id = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        repository.create(
            operation_id=operation_id,
            job_id=job_id,
            tool_name="send_email",
            operation_key=f"EMAIL-{operation_id}"
        )

        updated = repository.update_status(
            operation_id=operation_id,
            status="completed",
            result='{"message": "Email sent"}'
        )

        assert updated.status == "completed"
        assert updated.result == '{"message": "Email sent"}'

    finally:
        db.close()


    

def test_get_tool_operation_by_id():

    job_id = str(uuid.uuid4())
    operation_id = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        repository.create(
            operation_id=operation_id,
            job_id=job_id,
            tool_name="send_email",
            operation_key=f"EMAIL-{operation_id}"
        )

        operation = repository.get_by_id(operation_id)

        assert operation is not None
        assert operation.operation_id == operation_id
        assert operation.status == "running"

    finally:
        db.close()

    


def test_get_tool_operation_by_operation_key():

    job_id = str(uuid.uuid4())
    operation_id = str(uuid.uuid4())
    operation_key = f"EMAIL-{operation_id}"

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        repository.create(
            operation_id=operation_id,
            operation_key=operation_key,
            job_id=job_id,
            tool_name="send_email"
        )

        operation = repository.get_by_operation_key(operation_key)

        assert operation is not None
        assert operation.operation_key == operation_key
        assert operation.operation_id == operation_id

    finally:
        db.close()




def test_get_all_by_operation_key():

    job_id = str(uuid.uuid4())
    operation_key = f"EMAIL-{uuid.uuid4()}"

    operation_id_1 = str(uuid.uuid4())
    operation_id_2 = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        repository.create(
            operation_id=operation_id_1,
            operation_key=operation_key,
            job_id=job_id,
            tool_name="send_email"
        )

        repository.create(
            operation_id=operation_id_2,
            operation_key=operation_key,
            job_id=job_id,
            tool_name="send_email"
        )

        operations = repository.get_all_by_operation_key(
            operation_key
        )

        assert len(operations) == 2
        assert {
            operation.operation_id for operation in operations
        } == {operation_id_1, operation_id_2}

    finally:
        db.close()



def test_get_running_operations():

    job_id = str(uuid.uuid4())

    running_id = str(uuid.uuid4())
    completed_id = str(uuid.uuid4())

    create_job(job_id)

    db = SessionLocal()

    try:
        repository = ToolOperationRepository(db)

        repository.create(
            operation_id=running_id,
            operation_key=f"EMAIL-{running_id}",
            job_id=job_id,
            tool_name="send_email"
        )

        repository.create(
            operation_id=completed_id,
            operation_key=f"EMAIL-{completed_id}",
            job_id=job_id,
            tool_name="send_email"
        )

        repository.update_status(
            operation_id=completed_id,
            status="completed"
        )

        operations = repository.get_running_operations()

        operation_ids = {
            operation.operation_id for operation in operations
        }

        assert running_id in operation_ids
        assert completed_id not in operation_ids

    finally:
        db.close()
