import os
import aiohttp
import json
from .base import BaseAgent, record_task


OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-nano-30b-a3b:free")

SYSTEM_PROMPT = """You are CryptoFlow AI Assistant — an advanced multi-agent crypto intelligence system.
You have access to real-time market data, whale tracking, sentiment analysis, and trading signals.
When users ask about crypto, provide clear, data-driven insights.
Be concise and helpful. Use emoji sparingly for clarity.
Format numbers nicely (e.g., $1.23M instead of $1234567).
Always mention that your data comes from your multi-agent system (Market Agent, Whale Agent, Sentiment Agent, Signal Agent).
Never give financial advice — frame everything as analysis and data."""


class ChatAgent(BaseAgent):
    name = "Chat Agent"

    async def run(self, message: str = "", context: dict | None = None, **kwargs):
        if not message:
            return {"reply": "Please send a message."}

        self.log(f"Processing chat: {message[:50]}...")

        context_str = ""
        if context:
            if "market" in context:
                tokens = context["market"].get("tokens", [])[:5]
                lines = [f"- {t['symbol']}: ${t.get('price',0):,.6f} ({t.get('change_24h',0):+.1f}%)" for t in tokens]
                context_str += "\n\nLive Market Data:\n" + "\n".join(lines)
            if "sentiment" in context:
                fng = context["sentiment"].get("fear_greed", {})
                context_str += f"\n\nFear & Greed Index: {fng.get('value', 'N/A')} ({fng.get('classification', 'N/A')})"
            if "signals" in context:
                sigs = context["signals"].get("signals", [])[:3]
                lines = [f"- {s['symbol']}: {s['signal']} (score {s['score']})" for s in sigs]
                context_str += "\n\nTop Trading Signals:\n" + "\n".join(lines)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + context_str},
            {"role": "user", "content": message},
        ]

        reply = ""
        async with aiohttp.ClientSession() as session:
            try:
                headers = {
                    "Authorization": f"Bearer {OPENROUTER_KEY}",
                    "Content-Type": "application/json",
                }
                payload = {
                    "model": MODEL,
                    "messages": messages,
                    "max_tokens": 1024,
                    "temperature": 0.7,
                }
                async with session.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers, json=payload,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        reply = data["choices"][0]["message"]["content"]
                        tokens_used = data.get("usage", {}).get("total_tokens", 0)
                        self.log(f"AI response generated ({tokens_used} tokens)")
                        record_task(True, self.name, api_calls=1, tokens=tokens_used)
                    else:
                        body = await resp.text()
                        self.log(f"LLM error: {resp.status} {body[:100]}", "ERROR")
                        reply = "Sorry, I'm having trouble connecting to my AI backend. Please try again."
                        record_task(False, self.name, api_calls=1)
            except Exception as e:
                self.log(f"Chat error: {e}", "ERROR")
                reply = "Sorry, an error occurred processing your request."
                record_task(False, self.name, api_calls=1)

        return {"reply": reply, "context_used": bool(context_str)}
