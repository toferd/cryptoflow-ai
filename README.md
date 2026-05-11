# CryptoFlow AI — Multi-Agent Crypto Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

**CryptoFlow AI** is a production-ready multi-agent crypto intelligence platform powered by AI. It combines 9 specialized agents to deliver real-time market data, whale tracking, sentiment analysis, auto-trading signals, and conversational AI — all through a polished web dashboard and Telegram bot.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   CryptoFlow AI                      │
│              Multi-Agent Platform v1.0                │
├──────────────┬──────────────────────────────────────┤
│              │                                       │
│  Planner ──► │  Market      Whale      Sentiment     │
│  Agent       │  Agent       Agent      Agent         │
│              │    │           │           │           │
│              │    └─────┬─────┴─────┬─────┘           │
│              │          ▼           ▼                  │
│              │    Signal Agent   Portfolio Agent       │
│              │          │                              │
│              │          ▼                              │
│              │    Validator Agent                      │
│              │          │                              │
│              │     ┌────┴────┐                         │
│              │     ▼         ▼                         │
│              │   Alert     Chat                        │
│              │   Agent     Agent                       │
├──────────────┴──────────────────────────────────────┤
│  Dashboard  │  Telegram Bot  │  REST API  │  Reports │
└─────────────────────────────────────────────────────┘
```

## 9 Specialized Agents

| Agent | Role | Data Sources |
|-------|------|-------------|
| **Planner Agent** | Task decomposition & routing | Internal |
| **Market Agent** | Real-time prices, market cap, volume, 24h/7d changes | CoinGecko, DexScreener |
| **Whale Agent** | Wallet monitoring, token flow analysis | Etherscan V2 |
| **Sentiment Agent** | Fear & Greed Index, trending coins, market mood | Alternative.me, CoinGecko |
| **Signal Agent** | AI trading signals (BUY/SELL/HOLD) with scoring | Multi-agent fusion |
| **Portfolio Agent** | Wallet holdings, token balance analysis | Etherscan V2 |
| **Alert Agent** | Telegram notifications, whale alerts | Telegram API |
| **Validator Agent** | Output verification & data quality checks | Internal |
| **Chat Agent** | Conversational AI with market context | OpenRouter LLM |

## Features

### Dashboard (MiFlow-style)
- Real-time price ticker bar
- Market overview table with all tracked tokens
- Agent runtime logs (terminal view)
- Usage metrics (tasks, API calls, tokens, uptime)
- Interactive charts (Chart.js)

### AI Trading Signals
- Multi-factor scoring (0-100): momentum, trend, volume, sentiment, whale activity
- Signal categories: STRONG BUY / BUY / HOLD / SELL / STRONG SELL
- Score distribution chart
- Detailed reasoning for each signal

### Whale Tracker
- 12+ tracked wallets (exchanges + individual whales)
- Token inflow/outflow analysis
- Accumulation vs distribution detection
- Search any wallet address
- Token flow bar charts

### Sentiment Analysis
- Fear & Greed Index (real-time)
- 7-day Fear & Greed history chart
- Trending coins from CoinGecko
- Per-token sentiment scoring

### AI Chat
- Conversational interface with context-aware responses
- Powered by NVIDIA Nemotron (256K context)
- Auto-fetches live market data for answers

### Telegram Bot Commands
- `/start` — Welcome + subscribe to alerts
- `/prices` — Real-time crypto prices
- `/signals` — AI trading signals
- `/sentiment` — Market sentiment
- `/whales` — Whale activity
- `/portfolio <address>` — Wallet analysis
- `/report` — Full market report
- `/stats` — System statistics
- `/chat <message>` — Chat with AI

### Multi-Chain Support
- **Ethereum** (ETH) — Full support
- **BNB Chain** (BSC) — Via Etherscan V2
- **Base** — Via Etherscan V2
- **Solana** (SOL) — Price tracking

### Tracked Tokens
14 meme & DeFi tokens: PEPE, SHIB, DOGE, FLOKI, BONK, WIF, TURBO, MOG, BRETT, MEME, UNI, AAVE, CRV, LINK

## Tech Stack

- **Backend:** Python 3.12, FastAPI, asyncio, aiohttp
- **Frontend:** HTML5, CSS3, Chart.js (MiFlow-inspired dark UI)
- **AI Model:** NVIDIA Nemotron 3 Nano via OpenRouter
- **APIs:** CoinGecko, DexScreener, Etherscan V2, Alternative.me
- **Bot:** Telegram Bot API (long polling)
- **Deploy:** Docker, Fly.io

## Quick Start

```bash
# Clone
git clone https://github.com/toferd/cryptoflow-ai.git
cd cryptoflow-ai

# Install dependencies
pip install fastapi uvicorn aiohttp pydantic

# Run
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Open http://localhost:8000
```

### Environment Variables
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
ETHERSCAN_API_KEY=your_etherscan_api_key
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/market` | Real-time market data |
| GET | `/api/whale` | Whale activity |
| GET | `/api/sentiment` | Sentiment analysis |
| GET | `/api/signals` | Trading signals |
| GET | `/api/portfolio/{address}` | Portfolio analysis |
| POST | `/api/chat` | AI chat |
| GET | `/api/full-analysis` | Complete analysis (all agents) |
| GET | `/api/report` | Generate market report |
| GET | `/api/logs` | Agent runtime logs |
| GET | `/api/stats` | Usage statistics |

## Project Structure

```
cryptoflow-ai/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py             # Configuration
│   ├── telegram_bot.py       # Telegram bot integration
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py           # BaseAgent class & logging
│   │   ├── planner_agent.py  # Task decomposition
│   │   ├── market_agent.py   # Real-time market data
│   │   ├── whale_agent.py    # Whale wallet monitoring
│   │   ├── sentiment_agent.py # Sentiment analysis
│   │   ├── signal_agent.py   # Trading signal generation
│   │   ├── portfolio_agent.py # Portfolio analysis
│   │   ├── alert_agent.py    # Telegram alerts
│   │   ├── validator_agent.py # Output verification
│   │   └── chat_agent.py     # Conversational AI
│   └── utils/
│       └── __init__.py
├── static/
│   └── index.html            # Dashboard UI
├── Dockerfile
├── pyproject.toml
└── README.md
```

## License

MIT License

---

Built with AI-driven development using Devin AI + Hermes Agent.
