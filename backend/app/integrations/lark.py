"""飞书机器人通知. Implemented in P2."""

import httpx

from app.config import settings


async def send_lark_text(text: str) -> None:
    if not settings.lark_webhook_url:
        return
    async with httpx.AsyncClient() as client:
        await client.post(
            settings.lark_webhook_url,
            json={"msg_type": "text", "content": {"text": text}},
        )
