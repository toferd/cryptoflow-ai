import asyncio
import time
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from .agents import (
    PlannerAgent, MarketAgent, WhaleAgent, SentimentAgent,
    SignalAgent, PortfolioAgent, AlertAgent, ValidatorAgent,
    ChatAgent, get_global_logs, get_usage_stats,
)
from .agents.alert_agent import subscribe, get_subscribers

app = FastAPI(title="CryptoFlow AI", version="1.0.0")
static_dir = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

planner = PlannerAgent()
market = MarketAgent()
whale = WhaleAgent()
sentiment = SentimentAgent()
signal = SignalAgent()
portfolio = PortfolioAgent()
alert = AlertAgent()
validator = ValidatorAgent()
chat = ChatAgent()

_cache: dict = {}
CACHE_TTL = 60


async def get_cached(key: str, coro, ttl: int = CACHE_TTL):
    if key in _cache and time.time() - _cache[key]["ts"] < ttl:
        return _cache[key]["data"]
    data = await coro
    _cache[key] = {"data": data, "ts": time.time()}
    return data


@app.get("/", response_class=HTMLResponse)
async def index():
    html_file = static_dir / "index.html"
    return HTMLResponse(html_file.read_text())


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0", "agents": 9, "uptime": round(time.time() - get_usage_stats()["start_time"])}


@app.get("/api/market")
async def api_market(tokens: str = ""):
    token_list = [t.strip() for t in tokens.split(",") if t.strip()] if tokens else None
    result = await market.execute(tokens=token_list)
    return result.to_dict()


@app.get("/api/whale")
async def api_whale(address: str = "", chain: str = "ethereum", limit: int = 50):
    result = await whale.execute(address=address or None, chain=chain, limit=limit)
    return result.to_dict()


@app.get("/api/sentiment")
async def api_sentiment(tokens: str = ""):
    token_list = [t.strip() for t in tokens.split(",") if t.strip()] if tokens else None
    result = await sentiment.execute(tokens=token_list)
    return result.to_dict()


@app.get("/api/signals")
async def api_signals():
    market_res, sentiment_res, whale_res = await asyncio.gather(
        market.execute(),
        sentiment.execute(),
        whale.execute(),
    )
    signal_res = await signal.execute(
        market_data=market_res.data,
        sentiment_data=sentiment_res.data,
        whale_data=whale_res.data,
    )
    return signal_res.to_dict()


@app.get("/api/portfolio/{address}")
async def api_portfolio(address: str, chain: str = "ethereum"):
    result = await portfolio.execute(address=address, chain=chain)
    return result.to_dict()


@app.post("/api/chat")
async def api_chat(request: Request):
    body = await request.json()
    msg = body.get("message", "")
    use_context = body.get("use_context", True)

    context = None
    if use_context:
        try:
            market_res, sentiment_res = await asyncio.gather(
                market.execute(), sentiment.execute()
            )
            signal_res = await signal.execute(
                market_data=market_res.data, sentiment_data=sentiment_res.data
            )
            context = {
                "market": market_res.data,
                "sentiment": sentiment_res.data,
                "signals": signal_res.data,
            }
        except Exception:
            pass

    result = await chat.execute(message=msg, context=context)
    return result.to_dict()


@app.get("/api/full-analysis")
async def api_full_analysis():
    plan_res = await planner.execute(task="full_analysis")
    market_res, sentiment_res, whale_res = await asyncio.gather(
        market.execute(), sentiment.execute(), whale.execute()
    )
    signal_res = await signal.execute(
        market_data=market_res.data,
        sentiment_data=sentiment_res.data,
        whale_data=whale_res.data,
    )
    results = {
        "market": market_res.data,
        "sentiment": sentiment_res.data,
        "whale": whale_res.data,
        "signals": signal_res.data,
    }
    val_res = await validator.execute(results=results)
    return {
        "plan": plan_res.to_dict(),
        "market": market_res.to_dict(),
        "sentiment": sentiment_res.to_dict(),
        "whale": whale_res.to_dict(),
        "signals": signal_res.to_dict(),
        "validation": val_res.to_dict(),
    }


@app.get("/api/logs")
async def api_logs(limit: int = 100):
    return {"logs": get_global_logs(limit)}


@app.get("/api/stats")
async def api_stats():
    return get_usage_stats()


@app.post("/api/subscribe")
async def api_subscribe(request: Request):
    body = await request.json()
    chat_id = body.get("chat_id")
    if chat_id:
        subscribe(int(chat_id))
        return {"subscribed": True, "chat_id": chat_id}
    return {"subscribed": False}


@app.post("/api/alert")
async def api_alert(request: Request):
    body = await request.json()
    result = await alert.execute(
        message=body.get("message", ""),
        chat_id=body.get("chat_id"),
        alert_type=body.get("type", "info"),
    )
    return result.to_dict()


@app.get("/api/report")
async def api_generate_report():
    market_res, sentiment_res, whale_res = await asyncio.gather(
        market.execute(), sentiment.execute(), whale.execute()
    )
    signal_res = await signal.execute(
        market_data=market_res.data,
        sentiment_data=sentiment_res.data,
        whale_data=whale_res.data,
    )

    tokens = market_res.data.get("tokens", [])[:5] if market_res.data else []
    fng = sentiment_res.data.get("fear_greed", {}) if sentiment_res.data else {}
    sigs = signal_res.data.get("signals", [])[:5] if signal_res.data else []

    lines = ["<b>CryptoFlow AI — Daily Report</b>\n"]
    lines.append(f"Fear & Greed: {fng.get('value', '?')} ({fng.get('classification', '?')})\n")
    lines.append("<b>Top Tokens:</b>")
    for t in tokens:
        change = t.get("change_24h", 0) or 0
        arrow = "🟢" if change > 0 else "🔴"
        lines.append(f"{arrow} {t['symbol']}: ${t.get('price',0):,.6f} ({change:+.1f}%)")
    lines.append("\n<b>Trading Signals:</b>")
    for s in sigs:
        lines.append(f"{s['emoji']} {s['symbol']}: {s['signal']} (score {s['score']})")

    report_text = "\n".join(lines)

    subscribers = get_subscribers()
    if subscribers:
        await alert.execute(message=report_text, alert_type="report")

    return {"report": report_text, "sent_to": len(subscribers)}
