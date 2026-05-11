import aiohttp
from .base import BaseAgent, record_task
from ..config import TELEGRAM_BOT_TOKEN

_subscribers: set[int] = set()


class AlertAgent(BaseAgent):
    name = "Alert Agent"

    async def run(self, message: str = "", chat_id: int | None = None, alert_type: str = "info", **kwargs):
        if not TELEGRAM_BOT_TOKEN:
            self.log("Telegram bot token not configured", "ERROR")
            return {"sent": False, "error": "No bot token"}

        targets = [chat_id] if chat_id else list(_subscribers)
        if not targets:
            self.log("No subscribers to send alert to", "WARN")
            return {"sent": False, "error": "No subscribers"}

        if not message:
            self.log("No message to send", "ERROR")
            return {"sent": False, "error": "Empty message"}

        emoji = {"whale": "🐋", "signal": "📊", "alert": "🚨", "report": "📋", "info": "ℹ️"}.get(alert_type, "ℹ️")
        formatted = f"{emoji} <b>CryptoFlow AI — {alert_type.upper()}</b>\n\n{message}"

        sent_count = 0
        async with aiohttp.ClientSession() as session:
            for cid in targets:
                try:
                    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                    payload = {"chat_id": cid, "text": formatted, "parse_mode": "HTML"}
                    async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                        if resp.status == 200:
                            sent_count += 1
                        else:
                            body = await resp.text()
                            self.log(f"Send to {cid} failed: {resp.status} {body}", "WARN")
                except Exception as e:
                    self.log(f"Send error to {cid}: {e}", "ERROR")

        self.log(f"Alert sent to {sent_count}/{len(targets)} subscribers")
        record_task(True, self.name, api_calls=len(targets))
        return {"sent": True, "count": sent_count, "total_targets": len(targets)}


def subscribe(chat_id: int):
    _subscribers.add(chat_id)


def unsubscribe(chat_id: int):
    _subscribers.discard(chat_id)


def get_subscribers() -> set[int]:
    return _subscribers
