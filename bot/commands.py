from datetime import datetime, timezone

from telegram import Update
from telegram.ext import ContextTypes

from bot.server import _start_time


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return

    uptime = datetime.now(timezone.utc) - _start_time
    total = int(uptime.total_seconds())
    text = (
        f"✅ <b>Бот работает</b>\n\n"
        f"⏱ Uptime: {total // 3600}h {(total % 3600) // 60}m {total % 60}s\n"
        f"🕐 Запущен: {_start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}"
    )
    await update.message.reply_text(text, parse_mode="HTML")
