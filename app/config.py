import os

ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
COINGECKO_BASE = "https://api.coingecko.com/api/v3"
DEXSCREENER_BASE = "https://api.dexscreener.com/latest"
ETHERSCAN_V2_BASE = "https://api.etherscan.io/v2/api"

SUPPORTED_CHAINS = {
    "ethereum": {"id": 1, "explorer": "etherscan.io", "symbol": "ETH", "coingecko_id": "ethereum"},
    "bsc": {"id": 56, "explorer": "bscscan.com", "symbol": "BNB", "coingecko_id": "binancecoin"},
    "base": {"id": 8453, "explorer": "basescan.org", "symbol": "ETH", "coingecko_id": "ethereum"},
    "solana": {"id": None, "explorer": "solscan.io", "symbol": "SOL", "coingecko_id": "solana"},
}

TRACKED_TOKENS = {
    "meme": [
        {"symbol": "PEPE", "name": "Pepe", "coingecko_id": "pepe", "contract": "0x6982508145454Ce325dDbE47a25d4ec3d2311933"},
        {"symbol": "SHIB", "name": "Shiba Inu", "coingecko_id": "shiba-inu", "contract": "0x95aD61b0a150d79219dCF64E1E6Cc01f0B64C4cE"},
        {"symbol": "DOGE", "name": "Dogecoin", "coingecko_id": "dogecoin", "contract": None},
        {"symbol": "FLOKI", "name": "Floki", "coingecko_id": "floki", "contract": "0xcf0C122c6b73ff809C693DB761e7BaeBe62b6a2E"},
        {"symbol": "BONK", "name": "Bonk", "coingecko_id": "bonk", "contract": None},
        {"symbol": "WIF", "name": "dogwifhat", "coingecko_id": "dogwifchat", "contract": None},
        {"symbol": "TURBO", "name": "Turbo", "coingecko_id": "turbo", "contract": "0xA35923162C49cF95e6BF26623385eb431ad920D3"},
        {"symbol": "MOG", "name": "Mog Coin", "coingecko_id": "mog-coin", "contract": "0xaaeE1A9723aaDB7afA2810263653A34bA2C21C7a"},
        {"symbol": "BRETT", "name": "Brett", "coingecko_id": "brett", "contract": None},
        {"symbol": "MEME", "name": "Memecoin", "coingecko_id": "memecoin-2", "contract": "0xb131f4A55907B10d1F0A50d8ab8FA09EC342cd74"},
    ],
    "defi": [
        {"symbol": "UNI", "name": "Uniswap", "coingecko_id": "uniswap", "contract": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984"},
        {"symbol": "AAVE", "name": "Aave", "coingecko_id": "aave", "contract": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9"},
        {"symbol": "CRV", "name": "Curve DAO", "coingecko_id": "curve-dao-token", "contract": "0xD533a949740bb3306d119CC777fa900bA034cd52"},
        {"symbol": "LINK", "name": "Chainlink", "coingecko_id": "chainlink", "contract": "0x514910771AF9Ca656af840dff83E8264EcF986CA"},
    ],
}

WHALE_WALLETS = {
    "0x28C6c06298d514Db089934071355E5743bf21d60": {"label": "Binance Hot Wallet", "type": "exchange", "chain": "ethereum"},
    "0x21a31Ee1afC51d94C2eFcCAa2092aD1028285549": {"label": "Binance Cold Wallet", "type": "exchange", "chain": "ethereum"},
    "0xDFd5293D8e347dFe59E90eFd55b2956a1343963d": {"label": "Coinbase Prime", "type": "exchange", "chain": "ethereum"},
    "0xA9D1e08C7793af67e9d92fe308d5697FB81d3E43": {"label": "Coinbase Commerce", "type": "exchange", "chain": "ethereum"},
    "0x6cC5F688a315f3dC28A7781717a9A798a59fDA7b": {"label": "OKX Hot Wallet", "type": "exchange", "chain": "ethereum"},
    "0x75e89d5979E4f6Fba9F97c104c2F0AFB3F1dcB88": {"label": "MEXC Hot Wallet", "type": "exchange", "chain": "ethereum"},
    "0x0D0707963952f2fBA59dD06f2b425ace40b492Fe": {"label": "Gate.io Hot Wallet", "type": "exchange", "chain": "ethereum"},
    "0xd24400ae8BfEBb18cA49Be86258a3C749cf46853": {"label": "Gemini Hot Wallet", "type": "exchange", "chain": "ethereum"},
    "0xF977814e90dA44bFA03b6295A0616a897441aceC": {"label": "Binance 8", "type": "exchange", "chain": "ethereum"},
    "0x1Db92e2EeBC8E0c075a02BeA49a2935BcD2dFCF4": {"label": "PEPE Early Buyer", "type": "whale", "chain": "ethereum"},
    "0x73AF3bcf944a6559933396c1577B257e2054D935": {"label": "Smart Money Alpha", "type": "whale", "chain": "ethereum"},
    "0x9B0e1C344E2db0aCA1e0EaC267e3e0dA1a8d8A58": {"label": "Meme Whale #1", "type": "whale", "chain": "ethereum"},
}

WHALE_THRESHOLD_USD = 100_000
MONITOR_INTERVAL = 60
