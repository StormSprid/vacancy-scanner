import logging
from html import escape

from telegram import Bot
from telegram.constants import ParseMode

logger = logging.getLogger(__name__)

_MAX_TEXT_LEN = 3800  # Telegram cap is 4096; leave room for header/footer


class Notifier:
    def __init__(self, bot_token: str, chat_id: int) -> None:
        self._bot = Bot(token=bot_token)
        self._chat_id = chat_id

    async def send(self, channel: str, message_id: int, text: str) -> None:
        # Numeric IDs are private/supergroup chats — use /c/ format
        if channel.lstrip("-").isdigit():
            link = f"https://t.me/c/{abs(int(channel))}/{message_id}"
        else:
            link = f"https://t.me/{channel}/{message_id}"
        body = text if len(text) <= _MAX_TEXT_LEN else text[:_MAX_TEXT_LEN] + "…"
        notification = (
            f"📢 <b>{escape(channel)}</b>\n\n"
            f"{escape(body)}\n\n"
            f'<a href="{link}">Открыть сообщение →</a>'
        )
        try:
            await self._bot.send_message(
                chat_id=self._chat_id,
                text=notification,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            logger.info("Sent notification: %s/%s", channel, message_id)
        except Exception:
            logger.exception("Failed to send notification: %s/%s", channel, message_id)
