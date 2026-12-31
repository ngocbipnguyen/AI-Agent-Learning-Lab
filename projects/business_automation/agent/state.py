from dataclasses import dataclass, field


@dataclass
class AgentState:
    messages: list = field(default_factory=list)
    current_iteration: int = 0