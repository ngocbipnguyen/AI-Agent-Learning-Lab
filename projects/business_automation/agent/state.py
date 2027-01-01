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