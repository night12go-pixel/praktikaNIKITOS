# ТехДом — интернет-магазин на Python (Flask + SQLite)

Каталог с картинками, поиск, фильтры, корзина, регистрация и вход, оформление заказа,
личный кабинет с заказами и админ-панель (товары, загрузка фото, статусы заказов, остатки).

## Запуск
```bash
python -m pip install -r requirements.txt
python run.py
```
Открыть: http://127.0.0.1:5001

Администратор по умолчанию: `admin@shop.local` / `admin123`
(смени перед показом: переменные окружения `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `SECRET_KEY`).

## Как показать другим (как с RPG)
Игра и магазин работают на разных портах (5000 и 5001), можно держать оба.
```
.\cloudflared-windows-amd64.exe tunnel --url http://localhost:5001
```
В выводе появится ссылка `https://....trycloudflare.com`, её и отправляй.

## Структура
```
shop/
├── run.py                    # запуск (порт 5001)
├── requirements.txt
├── tools/make_images.py      # генератор SVG-картинок товаров
├── data/                     # здесь создаётся shop.db
├── app/
│   ├── __init__.py           # create_app(): сборка приложения
│   ├── config.py             # настройки, секреты из окружения
│   ├── db.py                 # схема SQLite, подключение, транзакции, начальные данные
│   ├── security.py           # CSRF-защита всех POST-форм
│   ├── data/seed.json        # стартовый каталог: категории и товары
│   ├── repositories/         # весь SQL: users.py, products.py, orders.py
│   ├── services/
│   │   ├── cart.py           # корзина в сессии
│   │   ├── auth.py           # декораторы login_required / admin_required
│   │   └── images.py         # безопасная загрузка картинок
│   ├── routes/               # shop.py (витрина), auth.py (вход), admin.py (админка)
│   ├── templates/            # base, catalog, product, cart, checkout, orders, admin/
│   └── static/
│       ├── css/style.css
│       ├── img/products/     # SVG-картинки товаров
│       └── uploads/          # картинки, загруженные через админку
└── tests/test_shop.py        # 14 автотестов: python -m unittest discover tests
```

## Где что менять
| Хочу изменить...                 | Файл                          |
|----------------------------------|-------------------------------|
| стартовые товары и цены          | `app/data/seed.json`          |
| картинки товаров (рисунки)       | `tools/make_images.py`        |
| SQL-запросы, сортировку, поиск   | `app/repositories/*.py`       |
| логику оформления заказа         | `app/repositories/orders.py`  |
| корзину                          | `app/services/cart.py`        |
| внешний вид                      | `app/static/css`, `templates` |
