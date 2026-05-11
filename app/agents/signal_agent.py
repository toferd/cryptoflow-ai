from .base import BaseAgent, record_task
from .market_agent import get_cached_price


class SignalAgent(BaseAgent):
    name = "Signal Agent"

    async def run(self, market_data: dict | None = None, sentiment_data: dict | None = None, whale_data: dict | None = None, **kwargs):
        self.log("Generating trading signals from multi-agent data...")

        signals = []
        tokens = market_data.get("tokens", []) if market_data else []
        token_sentiments = {t["symbol"]: t for t in (sentiment_data or {}).get("tokens", [])}
        whale_holdings = {}
        for h in (whale_data or {}).get("holdings", []):
            token = h["token"]
            if token not in whale_holdings:
                whale_holdings[token] = {"total_net": 0, "accumulators": 0, "distributors": 0}
            whale_holdings[token]["total_net"] += h["net_flow"]
            if h["status"] == "accumulating":
                whale_holdings[token]["accumulators"] += 1
            else:
                whale_holdings[token]["distributors"] += 1

        for token in tokens:
            symbol = token.get("symbol", "")
            price = token.get("price", 0)
            change_1h = token.get("change_1h", 0) or 0
            change_24h = token.get("change_24h", 0) or 0
            change_7d = token.get("change_7d", 0) or 0
            volume = token.get("volume_24h", 0) or 0
            market_cap = token.get("market_cap", 0) or 0

            score = 50
            reasons = []

            if change_1h > 5:
                score += 10
                reasons.append(f"Strong 1h momentum (+{change_1h:.1f}%)")
            elif change_1h < -5:
                score -= 10
                reasons.append(f"Weak 1h momentum ({change_1h:.1f}%)")

            if change_24h > 10:
                score += 15
                reasons.append(f"Bullish 24h trend (+{change_24h:.1f}%)")
            elif change_24h < -10:
                score -= 15
                reasons.append(f"Bearish 24h trend ({change_24h:.1f}%)")

            if change_7d > 20:
                score += 10
                reasons.append(f"Strong weekly gain (+{change_7d:.1f}%)")
            elif change_7d < -20:
                score -= 10
                reasons.append(f"Weak weekly ({change_7d:.1f}%)")

            if market_cap > 0 and volume > 0:
                vol_ratio = volume / market_cap
                if vol_ratio > 0.3:
                    score += 10
                    reasons.append(f"High volume/mcap ratio ({vol_ratio:.2f})")

            sent = token_sentiments.get(symbol)
            if sent:
                if sent["score"] > 65:
                    score += 10
                    reasons.append(f"Positive sentiment ({sent['score']}/100)")
                elif sent["score"] < 35:
                    score -= 10
                    reasons.append(f"Negative sentiment ({sent['score']}/100)")
                if sent.get("trending"):
                    score += 5
                    reasons.append("Trending on CoinGecko")

            whale = whale_holdings.get(symbol)
            if whale:
                if whale["accumulators"] > whale["distributors"]:
                    score += 15
                    reasons.append(f"Whale accumulation ({whale['accumulators']} wallets)")
                elif whale["distributors"] > whale["accumulators"]:
                    score -= 15
                    reasons.append(f"Whale distribution ({whale['distributors']} wallets)")

            score = max(0, min(100, score))
            if score >= 75:
                signal = "STRONG BUY"
                emoji = "🟢"
            elif score >= 60:
                signal = "BUY"
                emoji = "🟡"
            elif score >= 40:
                signal = "HOLD"
                emoji = "⚪"
            elif score >= 25:
                signal = "SELL"
                emoji = "🟠"
            else:
                signal = "STRONG SELL"
                emoji = "🔴"

            signals.append({
                "symbol": symbol,
                "name": token.get("name", ""),
                "price": price,
                "signal": signal,
                "emoji": emoji,
                "score": score,
                "reasons": reasons,
                "change_24h": change_24h,
                "volume_24h": volume,
                "market_cap": market_cap,
            })

        signals.sort(key=lambda x: x["score"], reverse=True)

        buy_signals = [s for s in signals if "BUY" in s["signal"]]
        sell_signals = [s for s in signals if "SELL" in s["signal"]]
        self.log(f"Signals generated: {len(buy_signals)} BUY, {len(sell_signals)} SELL, {len(signals)-len(buy_signals)-len(sell_signals)} HOLD")

        record_task(True, self.name, api_calls=0)
        return {
            "signals": signals,
            "summary": {
                "total": len(signals),
                "buy": len(buy_signals),
                "sell": len(sell_signals),
                "hold": len(signals) - len(buy_signals) - len(sell_signals),
                "top_pick": signals[0] if signals else None,
            },
        }
