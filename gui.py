import sys
import tkinter as tk
from tkinter import ttk  # "themed" widgets: вкладки, таблицы, кнопки
from tkinter import messagebox  # готовые окна сообщений (info, error, warning)

from db import AssetDB  # наш класс работы с SQLite (портфель)
from coingecko_api import fetch_markets, fetch_prices  # функции работы с CoinGecko
from config import MARKET_REFRESH_INTERVAL_MS


class PortfolioApp:
    """
    Графическое приложение с двумя вкладками:
    - 'Рынок' (данные с CoinGecko /coins/markets)
    - 'Портфель' (данные из SQLite)
    """

    def __init__(self, root):
        """
        root — главное окно (tk.Tk), которое создаётся снаружи.
        Здесь мы:
        - настраиваем окно
        - подключаемся к БД
        - создаём вкладки и их содержимое
        - загружаем данные
        - запускаем автообновление рынка
        """
        self.root = root
        self.root.title("Crypto Portfolio")
        self.root.geometry("1000x600") # ширина x высота окна в пикселях

        # Подключение к базе данных: создаём объект AssetDB
        self.db = AssetDB()

        # Создаём Notebook — виджет "вкладок"
        self.notebook = ttk.Notebook(self.root)
        # Располагаем его так, чтобы он занимал всё окно
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Создаём две вкладки: рынок и портфель
        self.create_market_tab()
        self.create_portfolio_tab()

        # Первоначальная загрузка данных
        self.load_market_data()  # загрузить таблицу рынка
        self.load_portfolio_data()  # загрузить таблицу портфеля

        # Запускаем автообновление рынка по таймеру
        self.schedule_market_refresh()


    def load_market_data(self):
        """
        Загружает данные рынка через fetch_markets и заполняет таблицу.
        Вызывается:
        - при старте приложения
        - при автообновлении (таймер)
        """

        # 1. Очищаем таблицу от старых данных
        for row in self.market_tree.get_children():
            self.market_tree.delete(row)

        # 2. Получаем список монет из CoinGecko
        coins = fetch_markets(per_page=50)

        if not coins:
            messagebox.showerror("Ошибка", "Не удалось загрузить данные рынка.")
            return
        
        # 3. Перебираем монеты и вставляем строки в таблицу
        for index, coin in enumerate(coins):
            symbol = coin["symbol"].upper()
            name = coin["name"]
            price = coin.get("current_price")

        # Изменение цены в процентах (данные могут быть None, поэтому .get)
            change_24h = coin.get("price_change_percentage_24h_in_currency")
            change_7d = coin.get("price_change_percentage_7d_in_currency")

            market_cap = coin.get("market_cap")
            volume = coin.get("total_volume")

        # 4. Готовим строки для отображения (форматирование чисел)
            price_str = f"{price:.4f}" if price is not None else ""
            change_24h_str = f"{change_24h:.2f}%" if change_24h is not None else ""
            change_7d_str = f"{change_7d:.2f}%" if change_7d is not None else ""
            market_cap_str = f"{market_cap:,.0f}" if market_cap is not None else ""
            volume_str = f"{volume:,.0f}" if volume is not None else ""

        # тег для чередования строк
            tag = "evenrow" if index % 2 == 0 else "oddrow"

        # 5. Вставляем строку в таблицу
            self.market_tree.insert(
                "",
                tk.END,  # позиция (в конец)
                values=(
                    symbol,
                    name,
                    price_str,
                    change_24h_str,
                    change_7d_str,
                    market_cap_str,
                    volume_str,
                ),
                tags=(tag,)
            )


    def schedule_market_refresh(self):
        """
        Планирует автообновление рынка через заданный интервал.
        Использует метод root.after(ms, callback) из tkinter.
        """
        self.root.after(MARKET_REFRESH_INTERVAL_MS, self._market_refresh_timer)

    def _market_refresh_timer(self):
        """
        Вызывается таймером:
        - обновляет данные рынка
        - снова планирует следующее автообновление
        """
        self.load_market_data()
        self.schedule_market_refresh()



    def create_market_tab(self):
        """
        Создаёт вкладку 'Рынок':
        - создаёт Frame для вкладки
        - внутри него: таблица (Treeview) + вертикальный скроллбар
        - настраивает заголовки, ширину, зебру-строки
        - вешает контекстное меню по правому клику
        """
        # Вкладка "Рынок"
        self.market_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.market_frame, text="Рынок")

        # Колонки таблицы
        columns = ("symbol", "name", "price", "change_24h", "change_7d", "market_cap", "volume")

        # Внутренний frame, в котором лежат таблица и скроллбар
        table_frame = ttk.Frame(self.market_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Таблица рынка
        self.market_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"  # показывать только заголовки колонок (без древовидной колонки)
        )

        # Заголовки колонок
        self.market_tree.heading("symbol", text="Ticker")
        self.market_tree.heading("name", text="Name")
        self.market_tree.heading("price", text="Price (USD)")
        self.market_tree.heading("change_24h", text="24h %")
        self.market_tree.heading("change_7d", text="7d %")
        self.market_tree.heading("market_cap", text="Market Cap")
        self.market_tree.heading("volume", text="Volume 24h")

        # Ширина колонок
        self.market_tree.column("symbol", width=80)
        self.market_tree.column("name", width=180)
        self.market_tree.column("price", width=100)
        self.market_tree.column("change_24h", width=80)
        self.market_tree.column("change_7d", width=80)
        self.market_tree.column("market_cap", width=140)
        self.market_tree.column("volume", width=140)

        # Зебра-строки: чёрно-серые
        self.market_tree.tag_configure("oddrow", background="#a6a6a6")
        self.market_tree.tag_configure("evenrow", background="#7F7F7F")

        # Скроллбар (вертикальный)
        market_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.market_tree.yview
        )
        self.market_tree.configure(yscrollcommand=market_scrollbar.set)

        # Раскладка через grid: таблица слева, скроллбар справа
        self.market_tree.grid(row=0, column=0, sticky="nsew")
        market_scrollbar.grid(row=0, column=1, sticky="ns")

        # Делаем frame растягиваемым
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Контекстное меню (ПКМ по рынку)
        self.market_context_menu = tk.Menu(self.market_frame, tearoff=0)
        self.market_context_menu.add_command(
            label="Добавить монету в портфель",
            command=self.add_market_coin_to_portfolio
        )

        # Привязываем обработчик правого клика
        self.market_tree.bind("<Button-3>", self.on_market_right_click)


    def create_portfolio_tab(self):
        """
        Создаёт вкладку 'Портфель':
        - таблица активов + скроллбар
        - панель кнопок (добавить/удалить/обновить цены/сводка)
        """
        self.portfolio_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.portfolio_frame, text="Портфель")

        columns = ("ticker", "name", "quantity", "buy_price", "last_price", "last_updated")

        # Frame для таблицы + скроллбара
        table_frame = ttk.Frame(self.portfolio_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.portfolio_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )
        self.portfolio_tree.tag_configure("oddrow", background="#a6a6a6")
        self.portfolio_tree.tag_configure("evenrow", background="#7F7F7F")

        # Заголовки
        self.portfolio_tree.heading("ticker", text="Ticker")
        self.portfolio_tree.heading("name", text="Name")
        self.portfolio_tree.heading("quantity", text="Qty")
        self.portfolio_tree.heading("buy_price", text="Buy Price")
        self.portfolio_tree.heading("last_price", text="Last Price")
        self.portfolio_tree.heading("last_updated", text="Last Updated")

        # Ширина
        self.portfolio_tree.column("ticker", width=80)
        self.portfolio_tree.column("name", width=180)
        self.portfolio_tree.column("quantity", width=80)
        self.portfolio_tree.column("buy_price", width=100)
        self.portfolio_tree.column("last_price", width=100)
        self.portfolio_tree.column("last_updated", width=150)

        # Скроллбар
        portfolio_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.portfolio_tree.yview
        )
        self.portfolio_tree.configure(yscrollcommand=portfolio_scrollbar.set)

        # Раскладка
        self.portfolio_tree.grid(row=0, column=0, sticky="nsew")
        portfolio_scrollbar.grid(row=0, column=1, sticky="ns")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # Панель кнопок под таблицей
        button_frame = ttk.Frame(self.portfolio_frame)
        button_frame.pack(fill=tk.X, pady=5)

        add_button = ttk.Button(button_frame, text="Добавить актив", command=self.add_asset_dialog)
        delete_button = ttk.Button(button_frame, text="Удалить актив", command=self.delete_selected_asset)
        update_prices_button = ttk.Button(button_frame, text="Обновить цены", command=self.update_prices)
        summary_button = ttk.Button(button_frame, text="Сводка", command=self.show_summary)

        add_button.pack(side=tk.LEFT, padx=5)
        delete_button.pack(side=tk.LEFT, padx=5)
        update_prices_button.pack(side=tk.LEFT, padx=5)
        summary_button.pack(side=tk.LEFT, padx=5)

    
    def on_market_right_click(self, event):
        """
        Обработчик правого клика по таблице рынка.
        Выделяет строку под курсором и показывает контекстное меню.
        """
        # Получаем идентификатор строки (item) под курсором
        row_id = self.market_tree.identify_row(event.y)
        if not row_id:
            return  # кликнули мимо строк

        # Выделяем эту строку
        self.market_tree.selection_set(row_id)

        # Сохраняем текущий выбранный row_id в атрибут (для дальнейшего использования)
        self._market_selected_row = row_id

        # Показать контекстное меню в позиции курсора
        self.market_context_menu.tk_popup(event.x_root, event.y_root)



    def add_market_coin_to_portfolio(self):
        """
        Вызывается из контекстного меню рынка.
        Берёт выбранную монету и открывает диалог добавления актива в портфель.
        """
        row_id = getattr(self, "_market_selected_row", None)
        if not row_id:
            return

        values = self.market_tree.item(row_id, "values")
        # Порядок values соответствует колонкам:
        # ("symbol", "name", "price", "change_24h", "change_7d", "market_cap", "volume")

        symbol = values[0]
        name = values[1]
        price_str = values[2]

        # Вызываем модифицированный add_asset_dialog, который умеет принимать дефолтные значения
        self.add_asset_dialog(default_ticker=symbol, default_name=name, default_buy_price_str=price_str)


   
    def load_portfolio_data(self):
        """
        Загружает активы из БД в таблицу портфеля.
        """
        # Очищаем таблицу
        for row in self.portfolio_tree.get_children():
            self.portfolio_tree.delete(row)

        # Берём все активы из БД
        assets = self.db.get_all_assets()

        # Каждый asset — это кортеж:
        # (id, ticker, name, quantity, buy_price, last_price, last_updated)
        for index, asset in enumerate(assets):
            asset_id, ticker, name, quantity, buy_price, last_price, last_updated = asset

            # Выбираем тег для зебры
            tag = "evenrow" if index % 2 == 0 else "oddrow"
            # Вставляем строку; asset_id используем как iid (идентификатор строки)
            self.portfolio_tree.insert(
                "",
                tk.END,
                iid=str(asset_id), # это важно для удаления/обновления
                values=(
                    ticker,
                    name,
                    quantity,
                    buy_price,
                    last_price if last_price is not None else "",
                    last_updated if last_updated is not None else "",
                ),
                tags=(tag,)
            )


    def add_asset_dialog(self, default_ticker="", default_name="", default_buy_price_str=""):
        """
        Диалог добавления актива в портфель.
        default_ticker, default_name, default_buy_price_str — значения по умолчанию
        (например, из вкладки рынка).
        """
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить актив")

        tk.Label(dialog, text="Ticker:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        tk.Label(dialog, text="Name:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        tk.Label(dialog, text="Quantity:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        tk.Label(dialog, text="Buy Price (USD):").grid(row=3, column=0, padx=5, pady=5, sticky="e")

        ticker_entry = tk.Entry(dialog)
        name_entry = tk.Entry(dialog)
        qty_entry = tk.Entry(dialog)
        buy_price_entry = tk.Entry(dialog)

        ticker_entry.grid(row=0, column=1, padx=5, pady=5)
        name_entry.grid(row=1, column=1, padx=5, pady=5)
        qty_entry.grid(row=2, column=1, padx=5, pady=5)
        buy_price_entry.grid(row=3, column=1, padx=5, pady=5)

        # Предзаполняем поля
        ticker_entry.insert(0, default_ticker)
        name_entry.insert(0, default_name)
        if default_buy_price_str:
            buy_price_entry.insert(0, default_buy_price_str)

        def on_save():
            ticker = ticker_entry.get().strip().upper()
            name = name_entry.get().strip()
            qty_str = qty_entry.get().strip()
            buy_str = buy_price_entry.get().strip()

            if not ticker or not name:
                messagebox.showerror("Ошибка", "Ticker и Name обязательны.")
                return

            # Разрешаем пустые quantity / buy_price → считаем их 0
            if not qty_str:
                quantity = 0.0
            else:
                try:
                    quantity = float(qty_str)
                except ValueError:
                    messagebox.showerror("Ошибка", "Quantity должен быть числом (или пустым).")
                    return

            if not buy_str:
                buy_price = 0.0
            else:
                try:
                    buy_price = float(buy_str)
                except ValueError:
                    messagebox.showerror("Ошибка", "Buy Price должен быть числом (или пустым).")
                    return

            success = self.db.add_asset(ticker, name, quantity, buy_price)
            if success:
                self.load_portfolio_data()
                dialog.destroy()
            else:
                messagebox.showwarning("Внимание", f"Актив {ticker} не был добавлен (см. консоль).")



        # Кнопка "Сохранить" в окне диалога
        save_button = ttk.Button(dialog, text="Сохранить", command=on_save)
        save_button.grid(row=4, column=0, columnspan=2, pady=10)

    
    def delete_selected_asset(self):
         """
        Удаляет выделенный актив:
        - берёт выделенную строку из таблицы
        - вытаскивает её ID (iid)
        - показывает подтверждение по тикеру/названию
        """
         selected = self.portfolio_tree.selection()
         if not selected:
             messagebox.showinfo("Информация", "Сначала выберите актив.")
             return
        
        # selection() возвращает tuple iid'ов, берём первый
         row_id = selected[0]
         asset_id = int(row_id)

         # Достаём значения строки (в порядке колонок: ticker, name, ...)
         values = self.portfolio_tree.item(row_id, "values")
         ticker = values[0]
         name = values[1]

         confirm = messagebox.askyesno(
             "Подтверждение",
             f"Удалить актив {ticker} ({name})?"
         )
         if not confirm:
             return
         
         self.db.delete_asset_by_id(asset_id)
         self.load_portfolio_data()


    def update_prices(self):
        """
        Обновляет last_price для активов через fetch_prices.
        """
        tickers = self.db.get_all_tickers()
        if not tickers:
            messagebox.showinfo("Информация", "В портфеле нет активов для обновления.")
            return
        
        prices = fetch_prices(tickers)
        if not prices:
            messagebox.showerror("Ошибка", "Не удалось получить цены от CoinGecko.")
            return
        
        for ticker, price in prices.items():
            self.db.update_last_price(ticker, price)

        self.load_portfolio_data()
        messagebox.showinfo("Готово", "Цены портфеля обновлены!")

    
    def show_summary(self):
        """
        Показывает сводку по портфелю:
        - общая стоимость по цене покупки
        - текущая стоимость
        - общая прибыль/убыток
        """
        assets = self.db.get_all_assets()
        if not assets:
            messagebox.showinfo("Информация", "Портфель пуст.")
            return
        
        total_buy_value = 0.0
        total_current_value = 0.0
        total_profit = 0.0

        lines = []

        for asset in assets:
            asset_id, ticker, name, quantity, buy_price, last_price, last_updated = asset
            buy_value = quantity * buy_price
            total_buy_value += buy_value

            if last_price is not None:
                current_value = quantity * last_price
                profit = current_value - buy_value
                total_current_value += current_value
                total_profit += profit
                lines.append(
                    f"{ticker} ({name}): "
                    f"buy={buy_value:.2f} USD, "
                    f"current={current_value:.2f} USD, "
                    f"profit={profit:.2f} USD"
                ) 
            else:
                lines.append(
                  f"{ticker} ({name}):"
                  f"uy={buy_value:.2f} USD" 
                  f"current=нет данных" 
                )
        lines.append("")
        lines.append(f"TOTAL BUY VALUE:     {total_buy_value:.2f} USD")
        if total_current_value > 0:
            lines.append(f"TOTAL CURRENT VALUE: {total_current_value:.2f} USD")
            lines.append(f"TOTAL PROFIT:        {total_profit:.2f} USD")
        else:
            lines.append("CURRENT VALUE: нет данных (обновите цены).")

        summary_text = "\n".join(lines)
        messagebox.showinfo("Сводка по портфелю", summary_text)



    def close(self):
        """
        Закрывает соединение с БД.
        Вызывается при закрытии окна.
        """
        self.db.close()


    
def main():
    """
    Точка входа для GUI-приложения.
    """
    root = tk.Tk()  # создаём главное окно
    if getattr(sys, "frozen", False):
        try:
            root.iconbitmap(default=sys.executable)
        except Exception:
            pass

    style = ttk.Style(root)
    style.theme_use("clam")
    app = PortfolioApp(root)    # создаём наш App и передаём окно в него

    
    def on_close():
        """
        Обработчик закрытия окна:
        - закрыть БД
        - уничтожить окно
        """
        app.close()
        root.destroy()

    # Говорим tkinter: при закрытии окна вызвать on_close, перехват стандартного «крестика»
    root.protocol("WM_DELETE_WINDOW", on_close) 

    # Запускаем главный цикл обработки событий (GUI) бесконечный цикл, который ждёт события (клики, ввод)
    root.mainloop()


if __name__ == "__main__":
    main()




        

