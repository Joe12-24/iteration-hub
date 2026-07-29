"""阿里百炼 Agent API client. Implemented in P3."""

from app.config import settings


class BailianClient:
    def __init__(self) -> None:
        self.agent_url = settings.bailian_agent_url
        self.token = settings.bailian_token

    async def run_agent(self, question: str, session_id: str | None = None) -> dict:
        raise NotImplementedError("P3: implement Bailian Agent run")
