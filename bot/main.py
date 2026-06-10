import asyncio
import logging
import sys
from pathlib import Path
from typing import Callable, Coroutine, Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from telethon import TelegramClient, events
from telethon.errors import FloodWaitError

from telegram.ext import ApplicationBuilder, CommandHandler

from bot.commands import status_command
from bot.config import Config, load_config
from bot.db import init_db, is_already_sent, mark_as_sent
from bot.filter import matches_keywords
from bot.notifier import Notifier
from bot.server import start_health_server

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

_RECONNECT_DELAY = 10


def _make_handler(
    notifier: Notifier, keywords: list[str]
) -> Callable[[events.NewMessage.Event], Coroutine[Any, Any, None]]:
    async def handler(event: events.NewMessage.Event) -> None:
        text: str = event.message.text or ""
        if not text or not matches_keywords(text, keywords):
            return

        chat = await event.get_chat()
        channel: str = getattr(chat, "username", None) or str(event.chat_id)
        message_id: int = event.message.id

        if is_already_sent(channel, message_id):
            return

        logger.info("Match found: %s/%s", channel, message_id)
        await notifier.send(channel=channel, message_id=message_id, text=text)
        mark_as_sent(channel, message_id)

    return handler


async def _resolve_channels(client: TelegramClient, usernames: list[str]) -> list:
    await client.get_dialogs()  # populate entity cache so private chats resolve by ID

    entities = []
    for username in usernames:
        try:
            peer: int | str = int(username) if username.lstrip("-").isdigit() else username
            entity = await client.get_entity(peer)
            entities.append(entity)
            logger.info("Resolved channel: %s", username)
        except Exception as exc:
            logger.warning("Skipping channel %r — could not resolve: %s", username, exc)
    return entities


async def _telethon_loop(config: Config, notifier: Notifier) -> None:
    handler = _make_handler(notifier, config.keywords)
    while True:
        client = TelegramClient("session", config.api_id, config.api_hash)

        try:
            async with client:
                await client.start()
                entities = await _resolve_channels(client, config.channels)
                if not entities:
                    logger.error("No valid channels to monitor. Check your CHANNELS config.")
                    return
                client.add_event_handler(handler, events.NewMessage(chats=entities))
                names = [getattr(e, "username", None) or str(e.id) for e in entities]
                logger.info("Listening on: %s", ", ".join(names))
                await client.run_until_disconnected()
        except FloodWaitError as exc:
            logger.warning("FloodWait: sleeping %d seconds", exc.seconds)
            await asyncio.sleep(exc.seconds)
        except Exception:
            logger.exception("Connection lost. Reconnecting in %ds...", _RECONNECT_DELAY)
            await asyncio.sleep(_RECONNECT_DELAY)

        logger.info("Reconnecting...")


async def run() -> None:
    config = load_config()
    init_db()
    notifier = Notifier(bot_token=config.bot_token, chat_id=config.my_chat_id)

    tg_app = ApplicationBuilder().token(config.bot_token).build()
    tg_app.add_handler(CommandHandler("status", status_command))

    health_server = await start_health_server(config.health_port)
    async with health_server, tg_app:
        await tg_app.start()
        await tg_app.updater.start_polling()
        await _telethon_loop(config, notifier)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
