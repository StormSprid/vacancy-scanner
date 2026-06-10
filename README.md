# Vacancy Bot

Бот мониторит Telegram-каналы с вакансиями и пересылает подходящие сообщения в ваш личный чат.

## Что делает бот

- Подключается к указанным Telegram-каналам от имени пользователя (через Telethon)
- Фильтрует новые сообщения по ключевым словам (Python, Django, FastAPI, junior, intern и др.)
- Отправляет совпавшие сообщения вам в личный чат через отдельного Telegram-бота
- Дедублицирует: одно и то же сообщение не придёт дважды (хранит ID в SQLite)
- Автоматически переподключается при разрыве соединения

## Получение необходимых токенов

### `TELEGRAM_API_ID` и `TELEGRAM_API_HASH`

1. Перейдите на [my.telegram.org](https://my.telegram.org) и войдите в аккаунт
2. Откройте раздел **API development tools**
3. Создайте новое приложение, заполнив форму (название и платформа — произвольные)
4. Скопируйте `api_id` и `api_hash`

### `BOT_TOKEN`

1. Напишите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot` и следуйте инструкциям
3. Скопируйте токен вида `123456789:AAF...`

### `MY_CHAT_ID`

1. Напишите [@userinfobot](https://t.me/userinfobot) в Telegram
2. Бот ответит вашим `id` — это и есть `MY_CHAT_ID`

## Установка и запуск

### Требования

- Python 3.11+
- [Poetry](https://python-poetry.org/docs/#installation)

### Шаги

```bash
# 1. Клонируйте репозиторий
git clone <repo-url>
cd vacancy-bot

# 2. Скопируйте и заполните .env
cp .env.example .env
# Откройте .env и вставьте свои значения

# 3. Установите зависимости
poetry install

# 4. Запустите бота
poetry run python -m bot.main
```

При первом запуске Telethon попросит ввести номер телефона и код подтверждения — это нужно для авторизации пользовательского клиента. После успешного входа создастся файл `session.session`, и повторная авторизация не потребуется.

## Структура проекта

```
vacancy-bot/
├── bot/
│   ├── config.py      # Загрузка переменных окружения
│   ├── filter.py      # Проверка ключевых слов
│   ├── db.py          # SQLite-дедупликация
│   ├── notifier.py    # Отправка уведомлений через Bot API
│   └── main.py        # Telethon event loop, точка входа
├── .env.example
├── pyproject.toml
└── README.md
```

## Как добавить новые каналы

Откройте `.env` и добавьте username канала в переменную `CHANNELS` через запятую:

```env
CHANNELS=workITkz,ithh_kz,kazdevjobs,astana_jobs,it_jobs_almaty,new_channel_username
```

> Бот должен иметь доступ к каналу — то есть ваш аккаунт Telegram должен быть подписан на него (или канал должен быть публичным).

## Как добавить новые ключевые слова

В том же файле `bot/config.py` добавьте слово в список `KEYWORDS`:

```python
KEYWORDS: list[str] = [
    "python",
    "django",
    "fastapi",
    "ai",
    "llm",
    "ml",
    "стажировка",
    "junior",
    "джун",
    "intern",
    "backend",
    "ds",
    "java",
]
```

Сравнение регистронезависимое, поэтому писать в нижнем регистре достаточно.
