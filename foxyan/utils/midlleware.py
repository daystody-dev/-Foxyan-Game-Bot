from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
import traceback
import logging

logger = logging.getLogger(__name__)

class ErrorMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        try:
            return await handler(event, data)
        except Exception as e:
            logger.error("Ошибка при обработке события: %s\n%s", e, traceback.format_exc())
            if isinstance(event, Message):
                await event.reply(f"<b>⚠ Ошибка:</b>\n<i>{e}</i>")
            elif isinstance(event, CallbackQuery):
                await event.answer(f"⚠ Ошибка: {e}", show_alert=True)
            return None


