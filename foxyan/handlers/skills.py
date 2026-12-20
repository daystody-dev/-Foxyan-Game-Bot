from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import Message

from database.db import cursor

router = Router()


@router.message(Command("skills", "skill"))
@router.message(F.text.lower().startswith(("скиллы", "скилл")))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute(
        "SELECT level, damage, defense, skill_walk, energy, energy_max FROM player WHERE user_id = %s",
        (user_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return await message.reply("Сначала приручи лисичку через /start")
    level, damage, defense, speed, energy, energy_max = row
    await message.reply(
        f"<b>✊ Характеристики лисички · уровень {level}</b>\n"
        f"💪 Сила: {damage} · 🛡 Защита: {defense}\n"
        f"🏃 Скорость сбора: +{min(20, speed * 2)}%\n"
        f"⚡ Энергия: {energy}/{energy_max}\n\n"
        "Тренировка: /train strength, /train defense или /train speed"
    )
