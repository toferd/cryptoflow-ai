import aiohttp
import re
from .base import BaseAgent, record_task


class SentimentAgent(BaseAgent):
    name = "Sentiment Agent"

    async def run(self, tokens: list[str] | None = None, **kwargs):
        self.log("Analyzing market sentiment indicators...")
        tokens = tokens or ["BTC", "ETH", "PEPE", "SHIB", "DOGE", "FLOKI", "BONK", "WIF"]

        sentiment_data = {}
        async with aiohttp.ClientSession() as session:
            try:
                url = "https://api.alternative.me/fng/?limit=7"
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        fng = data.get("data", [])
                        if fng:
                            current = fng[0]
                            sentiment_data["fear_greed"] = {
                                "value": int(current.get("value", 50)),
                                "classification": current.get("value_classification", "Neutral"),
                                "history": [{"value": int(d["value"]), "date": d["timestamp"]} for d in fng],
                            }
                            self.log(f"Fear & Greed Index: {current['value']} ({current.get('value_classification', 'N/A')})")
            except Exception as e:
                self.log(f"Fear & Greed fetch error: {e}", "WARN")
                sentiment_data["fear_greed"] = {"value": 50, "classification": "Neutral", "history": []}

            try:
                url = "https://api.coingecko.com/api/v3/search/trending"
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        trending = []
                        for coin in data.get("coins", [])[:10]:
                            item = coin.get("item", {})
                            trending.append({
                                "name": item.get("name", ""),
                                "symbol": item.get("symbol", ""),
                                "market_cap_rank": item.get("market_cap_rank", 0),
                                "score": item.get("score", 0),
                            })
                        sentiment_data["trending"] = trending
                        self.log(f"Trending coins: {', '.join(t['symbol'] for t in trending[:5])}")
            except Exception as e:
                self.log(f"Trending fetch error: {e}", "WARN")
                sentiment_data["trending"] = []

        token_sentiments = []
        fng_value = sentiment_data.get("fear_greed", {}).get("value", 50)
        for symbol in tokens:
            trending_match = any(t["symbol"].upper() == symbol.upper() for t in sentiment_data.get("trending", []))
            score = min(100, fng_value + (15 if trending_match else 0))
            if score >= 75:
                label = "Bullish"
            elif score >= 55:
                label = "Slightly Bullish"
            elif score >= 45:
                label = "Neutral"
            elif score >= 25:
                label = "Slightly Bearish"
            else:
                label = "Bearish"

            token_sentiments.append({
                "symbol": symbol,
                "score": score,
                "label": label,
                "trending": trending_match,
            })

        sentiment_data["tokens"] = token_sentiments
        overall = sum(t["score"] for t in token_sentiments) / len(token_sentiments) if token_sentiments else 50
        sentiment_data["overall_score"] = round(overall, 1)
        sentiment_data["overall_label"] = "Bullish" if overall >= 60 else "Bearish" if overall < 40 else "Neutral"

        record_task(True, self.name, api_calls=2)
        self.log(f"Sentiment analysis complete: Overall {sentiment_data['overall_label']} ({overall:.0f}/100)")
        return sentiment_data
