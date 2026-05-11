import asyncio
import aiohttp
import time
from .config import TELEGRAM_BOT_TOKEN
from .agents import (
    MarketAgent, WhaleAgent, SentimentAgent, SignalAgent,
    PortfolioAgent, ChatAgent, get_usage_stats,
)
from .agents.alert_agent import subscribe

market = MarketAgent()
whale = WhaleAgent()
sentiment = SentimentAgent()
signal = SignalAgent()
portfolio = PortfolioAgent()
chat_agent = ChatAgent()

BOT_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


async def send_message(chat_id: int, text: str, parse_mode: str = "HTML"):
    async with aiohttp.ClientSession() as session:
        payload = {"chat_id": chat_id, "text": text[:4096], "parse_mode": parse_mode}
        async with session.post(f"{BOT_URL}/sendMessage", json=payload) as resp:
            return resp.status == 200


async def handle_start(chat_id: int):
    subscribe(chat_id)
    text = (
        "<b>Welcome to CryptoFlow AI!</b>\n\n"
        "Multi-Agent Crypto Intelligence Platform\n\n"
        "<b>Commands:</b>\n"
        "/prices — Real-time crypto prices\n"
        "/signals — AI trading signals\n"
        "/sentiment — Market sentiment analysis\n"
        "/whales — Recent whale activity\n"
        "/portfolio &lt;address&gt; — Wallet portfolio\n"
        "/report — Full market report\n"
        "/stats — System statistics\n"
        "/chat &lt;message&gt; — Chat with AI\n"
        "/help — Show this help\n\n"
        "You are now subscribed to whale alerts!"
    )
    await send_message(chat_id, text)


async def handle_prices(chat_id: int):
    await send_message(chat_id, "Fetching prices...")
    result = await market.execute()
    if result.data:
        tokens = result.data.get("tokens", [])
        lines = ["<b>Crypto Prices (Real-time)</b>\n"]
        for t in tokens:
            price = t.get("price", 0)
            change = t.get("change_24h", 0) or 0
            mcap = t.get("market_cap", 0) or 0
            arrow = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
            price_str = f"${price:,.2f}" if price > 1 else f"${price:,.8f}"
            mcap_str = f"${mcap/1e9:.2f}B" if mcap > 1e9 else f"${mcap/1e6:.1f}M" if mcap > 1e6 else f"${mcap:,.0f}"
            lines.append(f"{arrow} <b>{t['symbol']}</b>: {price_str} ({change:+.1f}%) | MCap: {mcap_str}")
        await send_message(chat_id, "\n".join(lines))
    else:
        await send_message(chat_id, "Failed to fetch prices.")


async def handle_signals(chat_id: int):
    await send_message(chat_id, "Generating signals (analyzing market + sentiment + whale data)...")
    market_res, sentiment_res, whale_res = await asyncio.gather(
        market.execute(), sentiment.execute(), whale.execute()
    )
    signal_res = await signal.execute(
        market_data=market_res.data,
        sentiment_data=sentiment_res.data,
        whale_data=whale_res.data,
    )
    if signal_res.data:
        sigs = signal_res.data.get("signals", [])
        summary = signal_res.data.get("summary", {})
        lines = [
            "<b>Trading Signals</b>",
            f"BUY: {summary.get('buy',0)} | SELL: {summary.get('sell',0)} | HOLD: {summary.get('hold',0)}\n",
        ]
        for s in sigs:
            lines.append(f"{s['emoji']} <b>{s['symbol']}</b>: {s['signal']} ({s['score']}/100)")
            if s.get("reasons"):
                for r in s["reasons"][:2]:
                    lines.append(f"   → {r}")
        await send_message(chat_id, "\n".join(lines))
    else:
        await send_message(chat_id, "Failed to generate signals.")


async def handle_sentiment(chat_id: int):
    result = await sentiment.execute()
    if result.data:
        fng = result.data.get("fear_greed", {})
        trending = result.data.get("trending", [])[:5]
        overall = result.data.get("overall_label", "N/A")
        lines = [
            "<b>Market Sentiment</b>\n",
            f"Fear & Greed: <b>{fng.get('value','?')}</b> ({fng.get('classification','?')})",
            f"Overall: <b>{overall}</b>\n",
            "<b>Trending Coins:</b>",
        ]
        for t in trending:
            lines.append(f"🔥 {t['symbol']} ({t['name']}) — Rank #{t.get('market_cap_rank','?')}")
        await send_message(chat_id, "\n".join(lines))
    else:
        await send_message(chat_id, "Failed to fetch sentiment.")


async def handle_whales(chat_id: int):
    await send_message(chat_id, "Scanning whale wallets...")
    result = await whale.execute()
    if result.data:
        holdings = result.data.get("holdings", [])[:10]
        lines = [f"<b>Whale Activity</b> ({result.data.get('total_transfers',0)} transfers)\n"]
        for h in holdings:
            status_emoji = "📈" if h["status"] == "accumulating" else "📉"
            lines.append(
                f"{status_emoji} <b>{h['wallet']}</b> — {h['token']}: "
                f"{'Accumulating' if h['status']=='accumulating' else 'Distributing'} "
                f"(net: {h['net_flow']:+,.0f})"
            )
        await send_message(chat_id, "\n".join(lines))
    else:
        await send_message(chat_id, "Failed to fetch whale data.")


async def handle_portfolio(chat_id: int, address: str):
    if not address:
        await send_message(chat_id, "Usage: /portfolio &lt;address&gt;")
        return
    await send_message(chat_id, f"Analyzing portfolio for {address[:10]}...")
    result = await portfolio.execute(address=address)
    if result.data and not result.data.get("error"):
        p = result.data
        lines = [
            f"<b>Portfolio: {address[:10]}...</b>\n",
            f"ETH Balance: {p.get('eth_balance',0):.4f} ETH\n",
            "<b>Tokens:</b>",
        ]
        for t in p.get("tokens", [])[:10]:
            bal = t.get("estimated_balance", 0)
            if abs(bal) > 0:
                tracked = "⭐" if t.get("is_tracked") else ""
                lines.append(f"{tracked} <b>{t['symbol']}</b>: {bal:,.2f} ({t['tx_count']} txns)")
        await send_message(chat_id, "\n".join(lines))
    else:
        await send_message(chat_id, f"Error: {result.data.get('error', 'Unknown error')}")


async def handle_stats(chat_id: int):
    stats = get_usage_stats()
    uptime_h = stats["uptime_seconds"] / 3600
    text = (
        f"<b>CryptoFlow AI Stats</b>\n\n"
        f"Uptime: {uptime_h:.1f}h\n"
        f"Total Tasks: {stats['total_tasks']}\n"
        f"Success Rate: {stats['success_rate']}%\n"
        f"API Calls: {stats['total_api_calls']}\n"
        f"Tokens Used: {stats['total_tokens']:,}\n\n"
        f"<b>Agent Calls:</b>\n"
    )
    for agent, count in stats.get("agent_calls", {}).items():
        text += f"  {agent}: {count}\n"
    await send_message(chat_id, text)


async def handle_chat(chat_id: int, message: str):
    if not message:
        await send_message(chat_id, "Usage: /chat &lt;your question&gt;")
        return
    result = await chat_agent.execute(message=message)
    if result.data:
        await send_message(chat_id, result.data.get("reply", "No response"))
    else:
        await send_message(chat_id, "AI chat error. Try again.")


async def process_update(update: dict):
    msg = update.get("message", {})
    chat_id = msg.get("chat", {}).get("id")
    text = msg.get("text", "").strip()
    if not chat_id or not text:
        return

    if text == "/start" or text == "/help":
        await handle_start(chat_id)
    elif text == "/prices":
        await handle_prices(chat_id)
    elif text == "/signals":
        await handle_signals(chat_id)
    elif text == "/sentiment":
        await handle_sentiment(chat_id)
    elif text == "/whales":
        await handle_whales(chat_id)
    elif text.startswith("/portfolio"):
        parts = text.split(maxsplit=1)
        address = parts[1] if len(parts) > 1 else ""
        await handle_portfolio(chat_id, address)
    elif text == "/report":
        await send_message(chat_id, "Generating full report...")
        market_res, sentiment_res, whale_res = await asyncio.gather(
            market.execute(), sentiment.execute(), whale.execute()
        )
        signal_res = await signal.execute(
            market_data=market_res.data,
            sentiment_data=sentiment_res.data,
            whale_data=whale_res.data,
        )
        fng = sentiment_res.data.get("fear_greed", {}) if sentiment_res.data else {}
        tokens = market_res.data.get("tokens", [])[:5] if market_res.data else []
        sigs = signal_res.data.get("signals", [])[:5] if signal_res.data else []

        lines = ["<b>CryptoFlow AI — Full Report</b>\n"]
        lines.append(f"Fear & Greed: {fng.get('value','?')} ({fng.get('classification','?')})\n")
        lines.append("<b>Top Tokens:</b>")
        for t in tokens:
            change = t.get("change_24h", 0) or 0
            arrow = "🟢" if change > 0 else "🔴"
            price = t.get("price", 0)
            price_str = f"${price:,.2f}" if price > 1 else f"${price:,.8f}"
            lines.append(f"{arrow} {t['symbol']}: {price_str} ({change:+.1f}%)")
        lines.append("\n<b>Trading Signals:</b>")
        for s in sigs:
            lines.append(f"{s['emoji']} {s['symbol']}: {s['signal']} (score {s['score']})")
        await send_message(chat_id, "\n".join(lines))
    elif text == "/stats":
        await handle_stats(chat_id)
    elif text.startswith("/chat"):
        parts = text.split(maxsplit=1)
        msg_text = parts[1] if len(parts) > 1 else ""
        await handle_chat(chat_id, msg_text)
    else:
        await handle_chat(chat_id, text)


async def run_polling():
    offset = 0
    print("CryptoFlow AI Telegram Bot — Polling started")
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                url = f"{BOT_URL}/getUpdates"
                params = {"offset": offset, "timeout": 30}
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=35)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        for update in data.get("result", []):
                            offset = update["update_id"] + 1
                            asyncio.create_task(process_update(update))
            except Exception as e:
                print(f"Polling error: {e}")
                await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(run_polling())
