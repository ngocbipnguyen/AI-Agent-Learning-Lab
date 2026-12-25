from dataclasses import dataclass


@dataclass
class AgentContext:
    authenticated_user_email: str