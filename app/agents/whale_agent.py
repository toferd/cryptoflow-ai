import aiohttp
from .base import BaseAgent, record_task
from ..config import ETHERSCAN_V2_BASE, ETHERSCAN_API_KEY, WHALE_WALLETS, WHALE_THRESHOLD_USD, TRACKED_TOKENS

KNOWN_TOKENS = {}
for cat in TRACKED_TOKENS.values():
    for t in cat:
        if t.get("contract"):
            KNOWN_TOKENS[t["contract"].lower()] = t


class WhaleAgent(BaseAgent):
    name = "Whale Agent"

    async def run(self, address: str | None = None, chain: str = "ethereum", limit: int = 50, **kwargs):
        wallets = WHALE_WALLETS
        if address:
            wallets = {address: wallets.get(address, {"label": address[:10] + "...", "type": "unknown", "chain": chain})}

        self.log(f"Scanning {len(wallets)} whale wallet(s) on {chain}...")
        all_txns = []

        async with aiohttp.ClientSession() as session:
            for addr, info in wallets.items():
                try:
                    params = {
                        "chainid": 1,
                        "module": "account",
                        "action": "tokentx",
                        "address": addr,
                        "page": 1,
                        "offset": limit,
                        "sort": "desc",
                        "apikey": ETHERSCAN_API_KEY,
                    }
                    async with session.get(ETHERSCAN_V2_BASE, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            txns = data.get("result", [])
                            if isinstance(txns, list):
                                for tx in txns:
                                    contract = tx.get("contractAddress", "").lower()
                                    token_info = KNOWN_TOKENS.get(contract)
                                    decimals = int(tx.get("tokenDecimal", 18) or 18)
                                    value = int(tx.get("value", 0)) / (10 ** decimals)
                                    direction = "outflow" if tx.get("from", "").lower() == addr.lower() else "inflow"

                                    all_txns.append({
                                        "wallet": info["label"],
                                        "wallet_address": addr,
                                        "wallet_type": info["type"],
                                        "token_symbol": token_info["symbol"] if token_info else tx.get("tokenSymbol", "?"),
                                        "token_name": token_info["name"] if token_info else tx.get("tokenName", "Unknown"),
                                        "is_tracked": token_info is not None,
                                        "value": value,
                                        "direction": direction,
                                        "hash": tx.get("hash", ""),
                                        "timestamp": int(tx.get("timeStamp", 0)),
                                        "block": tx.get("blockNumber", ""),
                                    })
                                self.log(f"[{info['label']}] Found {len(txns)} token transfers")
                except Exception as e:
                    self.log(f"Error scanning {info['label']}: {e}", "ERROR")

        whale_txns = [t for t in all_txns if t["is_tracked"]]
        self.log(f"Total: {len(all_txns)} transfers, {len(whale_txns)} tracked token transfers")

        holdings = {}
        for tx in whale_txns:
            key = f"{tx['wallet']}_{tx['token_symbol']}"
            if key not in holdings:
                holdings[key] = {
                    "wallet": tx["wallet"], "wallet_type": tx["wallet_type"],
                    "token": tx["token_symbol"], "inflow": 0, "outflow": 0,
                    "buy_count": 0, "sell_count": 0,
                }
            if tx["direction"] == "inflow":
                holdings[key]["inflow"] += tx["value"]
                holdings[key]["buy_count"] += 1
            else:
                holdings[key]["outflow"] += tx["value"]
                holdings[key]["sell_count"] += 1

        for h in holdings.values():
            h["net_flow"] = h["inflow"] - h["outflow"]
            h["status"] = "accumulating" if h["net_flow"] > 0 else "distributing"

        record_task(True, self.name, api_calls=len(wallets))
        return {
            "transactions": all_txns[:200],
            "holdings": list(holdings.values()),
            "whale_count": len(wallets),
            "total_transfers": len(all_txns),
        }
