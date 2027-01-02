
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AgentState:
    request_id: str

    messages: list = field(default_factory=list)
    current_iteration: int = 0

    status: str = "running"
    error: Optional[str] = None
    uncertain_operations: set = field(default_factory=set)

    # Tool execution metrics
    total_tool_executions: int = 0
    successful_tool_executions: int = 0
    failed_tool_executions: int = 0
    total_tool_retries: int = 0
    total_tool_execution_time: float = 0.0

    @property
    def average_tool_execution_time(self) -> float:
        if self.total_tool_executions == 0:
            return 0.0

        return self.total_tool_execution_time / self.total_tool_executions
