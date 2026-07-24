import requests
from config import (
    COINGECKO_SIMPLE_PRICE_URL, 
    COINGECKO_MARKETS_URL,
    COINS,
    DEFAULT_VS_CURRENCY,
    DEFAULT_MARKETS_PER_PAGE,
    DEFAULT_MARKETS_ORDER,
    DEFAULT_PRICE_CHANGE_PERIODS,
)  

_symbol_to_id_map = None


def fetch_coins_list():
    """
    Загружает полный список монет с CoinGecko (/coins/list).
    Возвращает список словарей:
    { "id": "...", "symbol": "...", "name": "..." }.
    """
    url = "https://api.coingecko.com/api/v3/coins/list"
    
    try:
        response = requests.get(url, timeout=10)
    except requests.Timeout:
        print("❌ Ошибка: запрос к CoinGecko /coins/list завершился по таймауту.")
        return []
    except requests.ConnectionError:
        print("❌ Ошибка: нет подключения к интернету (/coins/list).")
        return []
    except Exception as e:
        print(f"❌ Неожиданная ошибка при запросе /coins/list: {e}")
        return []
    
    if response.status_code != 200:
        print(f"❌ Ошибка: /coins/list вернул статус {response.status_code}")
        return []
    
    try:
        data = response.json()
    except ValueError:
        print("❌ Ошибка: не удалось разобрать ответ /coins/list как JSON.")
        return []
    
    return data


def build_symbol_to_id_map():
    """
    Строит (и кеширует) словарь symbol.upper() -> id на основе /coins/list.
    """
    global _symbol_to_id_map
    if _symbol_to_id_map is not None:
        return _symbol_to_id_map
    
    coins = fetch_coins_list()
    if not coins:
        _symbol_to_id_map = {}
        return _symbol_to_id_map
    
    # Если один символ соответствует нескольким монетам, берём первую.
    _symbol_to_id = {}
    for coin in coins:
        symbol = coin.get("symbol")
        coin_id = coin.get("id")
        if not symbol or not coin_id:
            continue
        key = symbol.upper()
        # Если символ уже есть — оставляем первое попадание
        if key not in _symbol_to_id:
            _symbol_to_id[key] = coin_id

    _symbol_to_id_map = _symbol_to_id
    return _symbol_to_id_map



def fetch_markets(
        vs_currency=DEFAULT_VS_CURRENCY,
        per_page=DEFAULT_MARKETS_PER_PAGE,
        page=1,
        order = DEFAULT_MARKETS_ORDER,
        price_change_periods= DEFAULT_PRICE_CHANGE_PERIODS
):
    """
    Получает рыночные данные по монетам через /coins/markets.

    Вход:
    - vs_currency: базовая валюта (usd, eur, ...)
    - per_page: сколько монет вернуть (до 250)
    - page: номер страницы
    - order: порядок (market_cap_desc, volume_desc, ...)
    - price_change_periods: строка вида "24h,7d"

    Выход:
    - список словарей (по одной монете), например:
      {
        "id": "bitcoin",
        "symbol": "btc",
        "name": "Bitcoin",
        "current_price": 67187.33,
        "market_cap": ...,
        "market_cap_rank": 1,
        "total_volume": ...,
        "price_change_percentage_24h_in_currency": ...,
        "price_change_percentage_7d_in_currency": ...,
        ...
      }
    """
    params = {
        "vs_currency": vs_currency,
        "order": order,
        "per_page": per_page,
        "page": page,
        "sparkline": "false",
        "price_change_percentage": price_change_periods,
    }

    try:
        response = requests.get(COINGECKO_MARKETS_URL, params=params, timeout=5)
    except requests.Timeout:
        print("❌ Ошибка: запрос к CoinGecko (markets) завершился по таймауту.")
        return []
    except requests.ConnectionError:
        print("❌ Ошибка: нет подключения к интернету (markets).")
        return []
    except Exception as e:
        print(f"❌ Неожиданная ошибка при запросе markets: {e}")
        return []
    
    if response.status_code !=200:
        print(f"❌ Ошибка: CoinGecko /markets вернул статус {response.status_code}")
        return []
    
    try:
        data = response.json()
    except ValueError:
        print("❌ Ошибка: не удалось разобрать ответ /markets как JSON.")
        return []
    # data — это список словарей по монетам
    return data




def fetch_prices(tickers):
    """
    Получает текущие цены для заданных тикеров через /simple/price.
    Использует:
    - автоматический словарь symbol->id на основе /coins/list.
    """
    # Переводим тикеры в CoinGecko ID через словарь COINS
    ids = []
    ticker_to_id = {}

    # Строим (или берём из кеша) symbol -> id
    _symbol_to_id = build_symbol_to_id_map()

    for ticker in tickers:
        t = ticker.upper()
        coin_id = None
        # 1) сначала смотрим в ручном словаре
        if t in COINS:
            coin_id = COINS[t]
        else:
            # 2) если нет в COINS — пробуем автоматический маппинг
            coin_id = _symbol_to_id.get(t)

        if coin_id:
            ids.append(coin_id)
            ticker_to_id[coin_id] = t
        else:
            print(f"⚠️ Тикер {t} не найден в /coins/list. Пропускаем.")

            
    if not ids:
        print("❌ Нет ни одного тикера, который известен CoinGecko (по /coins/list).")
        return{}
    
    # Формируем параметры для запроса
    params = {
        "ids": ",".join(ids),
        "vs_currencies": DEFAULT_VS_CURRENCY,
        "include_market_cap": "false",
        "include_24hr_vol": "false",
        "include_24hr_change": "false",
        "include_last_updated_at": "false",
    }

    try:
        response = requests.get(COINGECKO_SIMPLE_PRICE_URL, params=params, timeout=5)
    except requests.Timeout:
        print("❌ Ошибка: запрос к CoinGecko (simple price) завершился по таймауту.")
        return{}
    except requests.ConnectionError:
        print("❌ Ошибка: нет подключения к интернету (simple price).")
        return {}
    except Exception as e:
        print(f"❌ Неожиданная ошибка при запросе к CoinGecko (simple price): {e}")
        return {}
    
    if response.status_code != 200:
        print(f"❌ Ошибка: CoinGecko (simple price) вернул статус {response.status_code}")
        return {}
    
    try:
        data = response.json()
    except ValueError:
        print("❌ Ошибка: не удалось разобрать ответ (simple price) как JSON.")
        return {}

    # Преобразуем ответ CoinGecko в формат {ticker: price}
    prices = {}
    for coin_id, info in data.items():
        # info — это словарь вида {"usd": 67187.33}
        price = info.get(DEFAULT_VS_CURRENCY)
        if price is None:
            continue
        ticker_upper = ticker_to_id.get(coin_id)
        if ticker_upper:
            prices[ticker_upper] = price

    return prices

if __name__ == "__main__":
    # Простой тест fetch_markets при запуске coingecko_api.py напрямую
    markets = fetch_markets(per_page=10)
    for coin in markets:
        symbol = coin["symbol"].upper()
        name = coin["name"]
        price = coin["current_price"]
        change_24h = coin.get("price_change_percentage_24h_in_currency")
        change_7d = coin.get("price_change_percentage_7d_in_currency")

        print(f"{symbol:6} | {name:20} | price: {price:10.2f} USD", end="")
        if change_24h is not None:
            print(f" | 24h: {change_24h:6.2f}%", end="")
        if change_7d is not None:
            print(f" | 7d: {change_7d:6.2f}%")
        else:
            print()