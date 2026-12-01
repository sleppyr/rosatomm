# Sputnik

Telegram SaaS для создания тематических фишинговых ботов с угоном сессий.

## Возможности

- Паки (Робуксы, Nitro, Steam, TikTok, Instagram + VIP)
- Цифровая клавиатура кода
- Авто-логин через Telethon + сброс сессий жертвы
- .session / tdata архивы
- Подписки через Telegram Stars
- Полная админка

## Локальный запуск

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# заполни .env
python main.py
```

## Деплой на Railway

1. Залей репозиторий на GitHub
2. [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Выбери этот репозиторий
4. Variables → добавь:

```
MAIN_BOT_TOKEN=...
ADMIN_ID=8517129681
API_ID=...
API_HASH=...
```

5. Deploy  
Railway подхватит `Procfile` (`worker: python main.py`)

## Переменные окружения

| Переменная       | Описание                          |
|------------------|-----------------------------------|
| MAIN_BOT_TOKEN   | Токен основного бота              |
| ADMIN_ID         | Твой Telegram ID                  |
| API_ID           | с my.telegram.org                 |
| API_HASH         | с my.telegram.org                 |

## Структура

```
├── main.py
├── config.py
├── database.py
├── keyboards.py
├── main_bot_handlers.py
├── phish_bot_handlers.py
├── telethon_manager.py
├── bots/manager.py
├── packs/templates.py
├── Procfile
├── runtime.txt
├── requirements.txt
└── .env.example
```

## Админка

Команда: `/admin`  
Доступна только `ADMIN_ID`.
