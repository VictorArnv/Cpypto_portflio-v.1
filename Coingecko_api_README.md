# Coins Markets API (GET /api/v3/coins/markets)
# Эндпоинт GET /api/v3/coins/markets возвращает список монет с ценой, рыночной капитализацией, объёмом и другими рыночными метриками за текущий момент.

    Используется, когда нужно получить «срез» рынка: топ монет по капитализации, данные по конкретным монетам, фильтрацию по категориям и т.д.

# Параметры запроса
    Все параметры передаются в query‑строке: ?param=value&param2=value2

# vs_currency: string | ОБЯЗАТЕЛЬНО | по умолчанию: usd
  Валюта, в которой будут возвращены цены и рыночные данные (фиат или крипто).
  Примеры: vs_currency=usd, vs_currency=eur

# ids: string | НЕОБЯЗАТЕЛЬНО | по умолчанию: bitcoin
  ID монет через запятую. Список ID можно получить через /coins/list.
  Пример: ids=bitcoin,ethereum

# names: string | НЕОБЯЗАТЕЛЬНО | по умолчанию: Bitcoin
  Имена монет через запятую. Пробелы нужно кодировать (URL encode).
  Пример: names=Binance%20Coin,Ethereum

# symbols: string | НЕОБЯЗАТЕЛЬНО | по умолчанию: btc
  Символы (тикеры) монет через запятую.
  Пример: symbols=btc,eth

# include_tokens: enum[top,all] | НЕОБЯЗАТЕЛЬНО | по умолчанию: top
  Используется при фильтрации по symbols.
  top  – вернуть только топовые токены по капитализации/объёму;
  all  – вернуть все токены с указанным символом (ограничение: до 50 символов на запрос).

# category: string | НЕОБЯЗАТЕЛЬНО
  Фильтр по категории монет. Список категорий даёт /coins/categories/list.
  Пример: category=layer-1

# order: enum[market_cap_asc,market_cap_desc,volume_asc,volume_desc,id_asc,id_desc]
       | НЕОБЯЗАТЕЛЬНО | по умолчанию: market_cap_desc
  Порядок сортировки результатов.
  Примеры: order=market_cap_desc, order=volume_desc

# per_page: integer(1..250) | НЕОБЯЗАТЕЛЬНО | по умолчанию: 100
  Количество монет на одной странице ответа (максимум 250).
  Пример: per_page=250

# page: integer | НЕОБЯЗАТЕЛЬНО | по умолчанию: 1
  Номер страницы для пагинации.
  Пример: page=1, page=2

# sparkline: boolean | НЕОБЯЗАТЕЛЬНО | по умолчанию: false
  Включить массив цен за последние 7 дней (sparkline) для каждой монеты.
  Пример: sparkline=true

# price_change_percentage: string | НЕОБЯЗАТЕЛЬНО
  Список периодов через запятую, для которых нужно вернуть процент изменения цены.
  Допустимые значения: 1h,24h,7d,14d,30d,200d,1y
  Пример: price_change_percentage=24h,7d

# locale: enum[ar,bg,cs,da,de,el,en,es,fi,fr,he,hi,hr,hu,id,it,ja,ko,lt,nl,no,pl,pt,ro,ru,sk,sl,sv,th,tr,uk,vi,zh,zh-tw]
        | НЕОБЯЗАТЕЛЬНО | по умолчанию: en
  Локаль для текстовых полей в ответе.
  Пример: locale=ru

# precision: enum[full,0..18] | НЕОБЯЗАТЕЛЬНО
  Количество знаков после запятой для цен и рыночных данных.
  Примеры: precision=4, precision=full

# include_rehypothecated: boolean | НЕОБЯЗАТЕЛЬНО | по умолчанию: false
  Если true, в ответ включаются токены с реипотекацией и дополнительное поле ранга по капитализации с учётом этого.
  Пример: include_rehypothecated=true