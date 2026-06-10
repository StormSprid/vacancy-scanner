import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

_DEFAULT_CHANNELS = "workITkz,ithh_kz,kazdevjobs,astana_jobs,it_jobs_almaty"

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
    "data science",
]


@dataclass
class Config:
    api_id: int
    api_hash: str
    bot_token: str
    my_chat_id: int
    channels: list[str]
    keywords: list[str]
    health_port: int = 8080


def _parse_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def load_config() -> Config:
    api_id_str = os.environ.get("TELEGRAM_API_ID", "")
    api_hash = os.environ.get("TELEGRAM_API_HASH", "")
    bot_token = os.environ.get("BOT_TOKEN", "")
    my_chat_id_str = os.environ.get("MY_CHAT_ID", "")

    missing = [
        name
        for name, val in [
            ("TELEGRAM_API_ID", api_id_str),
            ("TELEGRAM_API_HASH", api_hash),
            ("BOT_TOKEN", bot_token),
            ("MY_CHAT_ID", my_chat_id_str),
        ]
        if not val
    ]
    if missing:
        raise ValueError(f"Missing environment variables: {', '.join(missing)}")

    channels = _parse_list(os.environ.get("CHANNELS", _DEFAULT_CHANNELS))
    health_port = int(os.environ.get("HEALTH_PORT", "8080"))

    return Config(
        api_id=int(api_id_str),
        api_hash=api_hash,
        bot_token=bot_token,
        my_chat_id=int(my_chat_id_str),
        channels=channels,
        keywords=list(KEYWORDS),
        health_port=health_port,
    )
