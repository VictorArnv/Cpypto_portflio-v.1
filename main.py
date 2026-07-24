from db import AssetDB # импортируем наш Созданный класс работы с БД
from coingecko_api import fetch_prices, fetch_markets 

def show_menu():
    print("\n" + "=" * 40)
    print("💼 КРИПТО-ПОРТФЕЛЬ (упрощённая версия)")
    print("=" * 40)
    print("1. Добавить актив")
    print("2. Показать все активы")
    print("3. Обновить цены активов")
    print("4. Удалить актив")
    print("5. Обновление количества и/или цены покупки для актива")
    print("6. Показать сводку по портфелю")
    print("7. Тест: markets (debug)")
    print("8. Выход")


def add_asset_flow(db: AssetDB):
    """
    Логика добавления актива.
    Здесь мы:
    - спрашиваем у пользователя данные
    - конвертируем количество и цену в числа (float)
    - вызываем db.add_asset(...)
    """
    print("\n ➕ ДОБАВЛЕНИЕ АКТИВА")
    ticker = input("Введите тикер (например, BTC): ").strip().upper()
    name = input("Введите название (например, Bitcoin): ").strip()

    # Запрашиваем количество и цену покупки
    try:
        quantity_str = input("Введите количество (например, 0.5): ").strip()
        quantity = float(quantity_str)
        buy_price_str = input("Введите цену покупки в USD (например, 30000): ").strip()
        buy_price = float (buy_price_str)
    except ValueError:
        print("❌ Ошибка: количество и цена должны быть числами.")
        return
    
    # Вызываем метод созданный в БД
    db.add_asset(ticker, name, quantity, buy_price)
    

def show_assets_flow(db: AssetDB):
    """
    Логика вывода активов.
    Мы:
    - вызываем db.get_all_assets()
    - аккуратно печатаем данные
    """
    assets = db.get_all_assets()
    if not assets:
        print("\n📭 Портфель пуст.")
        return
    
    print("\n📋 АКТИВЫ В ПОРТФЕЛЕ:")
    print("-" * 60)
    for asset in assets:
        asset_id, ticker, name, quantity, buy_price, last_price, last_updated = asset
        
        print(f"ID: {asset_id}")
        print(f"Тикер: {ticker}")
        print(f"Название: {name}")
        print(f"Количество: {quantity}")
        print(f"Цена покупки: {buy_price} USD")

        if last_price is not None:
            print(f"Последняя цена: {last_price} USD (обновлено: {last_updated})")
            profit = (last_price - buy_price) * quantity
            print(f"Прибыль/убыток: {profit:.2f} USD")
        else:
            print("Последняя цена еще не загружена")

        print("-" * 60)


def update_assets_flow(db: AssetDB):
    
    """
    Обновляет last_price для всех активов в базе через CoinGecko API.
    """
    print("\n🌐 ОБНОВЛЕНИЕ ЦЕН С COINGECKO")

    tickers = db.get_all_tickers()
    if not tickers:
        print("📭 В базе нет активов для обновления.")
        return
    
    print(f"Запрашиваем цены для: {', '.join(tickers)}")

    prices = fetch_prices(tickers)
    if not prices:
        print("❌ Не удалось получить цены от CoinGecko.")
        return

    for ticker, price in prices.items():
        db.update_last_price(ticker, price)


def delete_asset_flow(db: AssetDB):
    """
    Логика удаления актива.
    Показываем активы, просим ввести ID, удаляем.
    """
    assets = db.get_all_assets()
    if not assets:
        print("\n📭 Портфель пуст, удалять нечего.")
        return
    show_assets_flow(db)

    try:
        asset_id_str = input("Введите ID актива для удаления: ").strip()
        asset_id = int(asset_id_str)
    except ValueError:
        print("❌ Ошибка: ID должен быть целым числом.")
        return
    
    confirm = input(f"⚠️ Удалить актив с ID {asset_id}? (да/нет): ").strip().lower()
    if confirm not in ("да", "д", "y", "yes"):
        print("❌ Удаление отменено.")
        return
    
    db.delete_asset_by_id(asset_id)


def update_asset_flow(db: AssetDB):
    """
    Обновление количества и/или цены покупки для актива.
    """
    assets = db.get_all_assets()
    if not assets:
        print("\n📭 Портфель пуст, обновлять нечего.")
        return
    
    show_assets_flow(db)

    try:
        asset_id_str = input("Введите ID актива для обновления: ").strip()
        asset_id = int(asset_id_str)
    except ValueError:
        print("❌ Ошибка: ID должен быть целым числом.")
        return
    
    quantity_str = input("Новое количество (оставь пустым, чтобы не менять): ").strip()
    buy_price_str = input("Новая цена покупки (оставь пустым, чтобы не менять): ").strip()

    quantity = float(quantity_str) if quantity_str else None
    buy_price = float(buy_price_str) if buy_price_str else None

    if quantity is None and buy_price is None:
        print("❌ Ничего не изменено.")
        return
    
    db.update_asset_position(asset_id, quantity=quantity, buy_price=buy_price)


def show_portfolio_summary_flow(db: AssetDB):
    """
    Показывает сводную статистику по портфелю:
    - общая стоимость по ценам покупки
    - общая текущая стоимость (если last_price заполнен)
    - общая прибыль/убыток
    - краткая информация по каждому активу
    """
    assets = db.get_all_assets()
    if not assets:
        print("\n📭 Портфель пуст, сводка недоступна.")
        return
    
    total_buy_value = 0.0  # суммарная стоимость по цене покупки
    total_current_value = 0.0  # суммарная текущая стоимость (там, где есть last_price)
    total_profit = 0.0 # суммарная прибыль/убыток

    print("\n📊 СВОДКА ПО ПОРТФЕЛЮ")
    print("-" * 60)

    for asset in assets:
        asset_id, ticker, name, quantity, buy_price, last_price, last_updated = asset

        buy_value = quantity * buy_price
        total_buy_value += buy_value

        if last_price is not None:
            current_value = quantity * last_price
            profit = current_value - buy_value
            total_current_value += current_value
            total_profit += profit

            print(f"{ticker} ({name}):")
            print(f"  Кол-во: {quantity}")
            print(f"  Цена покупки: {buy_price} USD")
            print(f"  Стоимость по покупке: {buy_value:.2f} USD")
            print(f"  Последняя цена: {last_price} USD (обновлено: {last_updated})")
            print(f"  Текущая стоимость: {current_value:.2f} USD")
            print(f"  Прибыль/убыток: {profit:.2f} USD")
        else:
            print(f"{ticker} ({name}):")
            print(f"  Кол-во: {quantity}")
            print(f"  Цена покупки: {buy_price} USD")
            print(f"  Стоимость по покупке: {buy_value:.2f} USD")
            print(f"  Последняя цена: нет данных (обновите через CoinGecko)")

        print("-" * 60)

    print("\n📈 ИТОГИ ПО ПОРТФЕЛЮ:")
    print(f"  Общая стоимость по цене покупки: {total_buy_value:.2f} USD")

    if total_current_value > 0:
        print(f"  Общая текущая стоимость:      {total_current_value:.2f} USD")
        print(f"  Общая прибыль/убыток:         {total_profit:.2f} USD")
    else:
        print("  Текущая стоимость и прибыль/убыток не рассчитаны (нет last_price).")


def debug_show_markets():
    """
    Вспомогательная функция для проверки fetch_markets.
    Печатает в консоль топ-10 монет по рыночной капитализации.
    """
    print("\n🔍 ТЕСТ: РЫНОЧНЫЕ ДАННЫЕ (TOP 10)")
    markets = fetch_markets(per_page=10)

    if not markets:
        print("❌ Не удалось получить данные markets.")
        return

    for coin in markets:
        symbol = coin["symbol"].upper()
        name = coin["name"]
        price = coin["current_price"]
        market_cap = coin.get("market_cap")
        change_24h = coin.get("price_change_percentage_24h_in_currency")
        change_7d = coin.get("price_change_percentage_7d_in_currency")

        line = f"{symbol:6} | {name:20} | price: {price:10.2f} USD"

        if change_24h is not None:
            line += f" | 24h: {change_24h:6.2f}%"
        if change_7d is not None:
            line += f" | 7d: {change_7d:6.2f}%"
        if market_cap is not None:
            line += f" | mcap: {market_cap:,.0f} USD"

        print(line)



def main():
    """
    Главная функция.
    Здесь мы:
    - создаём объект БД
    - в цикле показываем меню
    - обрабатываем выбор пользователя
    """
    db = AssetDB()

    try:
        while True:
            show_menu()
            choice = input("Выберите действие (1-6): ").strip()

            if choice == "1":
                add_asset_flow(db)
            elif choice == "2":
                show_assets_flow(db)
            elif choice == "3":
                update_assets_flow(db)
            elif choice == "4":
                delete_asset_flow(db)
            elif choice == "5":
                update_asset_flow(db)
            elif choice == "6":
                show_portfolio_summary_flow(db)
            elif choice == "7":
                debug_show_markets()
            elif choice == "8":  
                print("👋 Выход из программы.")
                break
            else:
                print("❌ Неизвестный выбор. Попробуйте снова.")
    finally:
    # Это выполнится даже если случится ошибка или Ctrl+C
        db.close()


if __name__ == "__main__":
    main()

    