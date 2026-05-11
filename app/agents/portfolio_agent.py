import aiohttp
from .base import BaseAgent, record_task
from ..config import ETHERSCAN_V2_BASE, ETHERSCAN_API_KEY, TRACKED_TOKENS

KNOWN_CONTRACTS = {}
for cat in TRACKED_TOKENS.values():
    for t in cat:
        if t.get("contract"):
            KNOWN_CONTRACTS[t["contract"].lower()] = t


class PortfolioAgent(BaseAgent):
    name = "Portfolio Agent"

    async def run(self, address: str = "", chain: str = "ethereum", **kwargs):
        if not address:
            self.log("No address provided", "ERROR")
            return {"error": "Address required"}

        self.log(f"Fetching portfolio for {address[:10]}... on {chain}")

        portfolio = {"address": address, "chain": chain, "eth_balance": 0, "tokens": [], "total_value_usd": 0}

        async with aiohttp.ClientSession() as session:
            try:
                params = {
                    "chainid": 1, "module": "account", "action": "balance",
                    "address": address, "tag": "latest", "apikey": ETHERSCAN_API_KEY,
                }
                async with session.get(ETHERSCAN_V2_BASE, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        balance_wei = int(data.get("result", 0))
                        portfolio["eth_balance"] = balance_wei / 1e18
                        self.log(f"ETH Balance: {portfolio['eth_balance']:.4f} ETH")
            except Exception as e:
                self.log(f"ETH balance error: {e}", "WARN")

            try:
                params = {
                    "chainid": 1, "module": "account", "action": "tokentx",
                    "address": address, "page": 1, "offset": 100,
                    "sort": "desc", "apikey": ETHERSCAN_API_KEY,
                }
                async with session.get(ETHERSCAN_V2_BASE, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        txns = data.get("result", [])
                        if isinstance(txns, list):
                            token_balances = {}
                            for tx in txns:
                                contract = tx.get("contractAddress", "").lower()
                                symbol = tx.get("tokenSymbol", "?")
                                decimals = int(tx.get("tokenDecimal", 18) or 18)
                                value = int(tx.get("value", 0)) / (10 ** decimals)
                                is_incoming = tx.get("to", "").lower() == address.lower()

                                if symbol not in token_balances:
                                    token_balances[symbol] = {
                                        "symbol": symbol,
                                        "name": tx.get("tokenName", ""),
                                        "contract": contract,
                                        "inflow": 0, "outflow": 0,
                                        "is_tracked": contract in KNOWN_CONTRACTS,
                                        "tx_count": 0,
                                    }
                                if is_incoming:
                                    token_balances[symbol]["inflow"] += value
                                else:
                                    token_balances[symbol]["outflow"] += value
                                token_balances[symbol]["tx_count"] += 1

                            for tb in token_balances.values():
                                tb["estimated_balance"] = tb["inflow"] - tb["outflow"]

                            portfolio["tokens"] = sorted(
                                token_balances.values(),
                                key=lambda x: abs(x["estimated_balance"]),
                                reverse=True,
                            )
                            self.log(f"Found {len(portfolio['tokens'])} token types across {len(txns)} transfers")
            except Exception as e:
                self.log(f"Token transfer error: {e}", "WARN")

        record_task(True, self.name, api_calls=2)
        self.log(f"Portfolio analysis complete: {len(portfolio['tokens'])} tokens tracked")
        return portfolio
