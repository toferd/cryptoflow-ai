import aiohttp
from .base import BaseAgent, record_task
from ..config import COINGECKO_BASE, DEXSCREENER_BASE, TRACKED_TOKENS

_price_cache: dict = {}


class MarketAgent(BaseAgent):
    name = "Market Agent"

    async def run(self, tokens: list[str] | None = None, **kwargs):
        self.log("Fetching real-time market data...")
        all_tokens = []
        for cat in TRACKED_TOKENS.values():
            all_tokens.extend(cat)

        if tokens:
            all_tokens = [t for t in all_tokens if t["symbol"] in tokens]

        ids = [t["coingecko_id"] for t in all_tokens if t.get("coingecko_id")]
        ids_str = ",".join(ids)

        market_data = {}
        async with aiohttp.ClientSession() as session:
            try:
                url = f"{COINGECKO_BASE}/coins/markets?vs_currency=usd&ids={ids_str}&order=market_cap_desc&sparkline=false&price_change_percentage=1h,24h,7d"
                self.log(f"Querying CoinGecko for {len(ids)} tokens...")
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        for coin in data:
                            market_data[coin["id"]] = {
                                "price": coin.get("current_price", 0),
                                "market_cap": coin.get("market_cap", 0),
                                "volume_24h": coin.get("total_volume", 0),
                                "change_1h": coin.get("price_change_percentage_1h_in_currency", 0),
                                "change_24h": coin.get("price_change_percentage_24h", 0),
                                "change_7d": coin.get("price_change_percentage_7d_in_currency", 0),
                                "high_24h": coin.get("high_24h", 0),
                                "low_24h": coin.get("low_24h", 0),
                                "circulating_supply": coin.get("circulating_supply", 0),
                                "total_supply": coin.get("total_supply", 0),
                                "ath": coin.get("ath", 0),
                                "ath_change": coin.get("ath_change_percentage", 0),
                            }
                        self.log(f"CoinGecko returned data for {len(data)} tokens")
                    else:
                        self.log(f"CoinGecko rate limited ({resp.status}), trying DexScreener...", "WARN")
            except Exception as e:
                self.log(f"CoinGecko error: {e}, falling back to DexScreener", "WARN")

            missing = [t for t in all_tokens if t.get("coingecko_id") not in market_data and t.get("contract")]
            if missing:
                self.log(f"Fetching {len(missing)} tokens from DexScreener...")
                for token in missing:
                    try:
                        url = f"{DEXSCREENER_BASE}/dex/tokens/{token['contract']}"
                        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                            if resp.status == 200:
                                data = await resp.json()
                                pairs = data.get("pairs", [])
                                if pairs:
                                    p = pairs[0]
                                    market_data[token["coingecko_id"]] = {
                                        "price": float(p.get("priceUsd", 0)),
                                        "market_cap": float(p.get("marketCap", 0) or 0),
                                        "volume_24h": float(p.get("volume", {}).get("h24", 0) or 0),
                                        "change_24h": float(p.get("priceChange", {}).get("h24", 0) or 0),
                                        "change_1h": float(p.get("priceChange", {}).get("h1", 0) or 0),
                                        "change_7d": 0,
                                        "high_24h": 0, "low_24h": 0,
                                        "circulating_supply": 0, "total_supply": 0,
                                        "ath": 0, "ath_change": 0,
                                    }
                    except Exception:
                        pass

        results = []
        for token in all_tokens:
            cg_id = token.get("coingecko_id", "")
            data = market_data.get(cg_id, {})
            entry = {"symbol": token["symbol"], "name": token["name"], "category": "meme", **data}
            results.append(entry)
            _price_cache[token["symbol"]] = data.get("price", 0)

        record_task(True, self.name, api_calls=len(ids))
        self.log(f"Market data ready: {len(results)} tokens, total market cap ${sum(r.get('market_cap',0) for r in results):,.0f}")
        return {"tokens": results, "count": len(results)}


def get_cached_price(symbol: str) -> float:
    return _price_cache.get(symbol, 0)
