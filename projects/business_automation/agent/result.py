from dataclasses import dataclass
from typing import Optional


@dataclass
class AgentResult:
    request_id: str
    status: str
    response: Optional[str] = None
    error: Optional[str] = None