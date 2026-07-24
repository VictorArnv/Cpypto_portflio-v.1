DB_FILE = "portfolio.db"

# URL запрос по markets
COINGECKO_MARKETS_URL = "https://api.coingecko.com/api/v3/coins/markets"
# Базовый URL CoinGecko API для простого получения цен
COINGECKO_SIMPLE_PRICE_URL = "https://api.coingecko.com/api/v3/simple/price"

# Сопоставление тикеров (как мы их храним) с CoinGecko ID
COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "HYPE": "hyperliquid"
}

# Настройки рынка по умолчанию
DEFAULT_VS_CURRENCY = "usd"
DEFAULT_MARKETS_PER_PAGE = 50   # сколько монет показывать в таблице рынка
DEFAULT_MARKETS_ORDER = "market_cap_desc"
DEFAULT_PRICE_CHANGE_PERIODS = "24h,7d"
MARKET_REFRESH_INTERVAL_MS = 60_000