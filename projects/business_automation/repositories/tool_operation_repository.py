
from sqlalchemy.orm import Session

from .models import ToolOperation


class ToolOperationRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        operation_id: str,
        operation_key: str,
        job_id: str,
        tool_name: str
    ):
        operation = ToolOperation(
            operation_id=operation_id,
            operation_key=operation_key,
            job_id=job_id,
            tool_name=tool_name,
            status="running"
        )

        self.db.add(operation)
        self.db.commit()
        self.db.refresh(operation)

        return operation
    

    def update_status(
        self,
        operation_id: str,
        status: str,
        result: str = None,
        error: str = None
    ):
        operation = self.db.query(ToolOperation).filter_by(
            operation_id=operation_id
        ).first()

        if operation is None:
            return None

        operation.status = status
        operation.result = result
        operation.error = error

        self.db.commit()
        self.db.refresh(operation)

        return operation

    def get_by_id(self, operation_id: str):
        return self.db.query(ToolOperation).filter_by(
            operation_id=operation_id
        ).first()

    def get_by_operation_key(self, operation_key: str):
        return self.db.query(ToolOperation).filter_by(
            operation_key=operation_key
        ).first()


    def get_all_by_operation_key(self, operation_key: str):
        return self.db.query(ToolOperation).filter_by(
            operation_key=operation_key
        ).order_by(
            ToolOperation.created_at.desc()
        ).all()

    def get_running_operations(self):
        return self.db.query(ToolOperation).filter_by(
            status="running"
        ).order_by(
            ToolOperation.created_at.asc()
        ).all()