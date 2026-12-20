from aiogram import Router
from aiogram.types import Message
from aiogram.filters.command import Command

router = Router()


@router.message(Command("sql"))
async def func(message: Message):
    # Arbitrary SQL over Telegram is unsafe even behind a hard-coded user ID.
    await message.reply("Команда /sql отключена в целях безопасности.")
