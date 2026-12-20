from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import cursor
from utils.achievements import ACHIEVEMENTS, BY_KEY

router = Router()


@router.message(Command("achievements"))
@router.message(F.text.lower().startswith("достижения"))
async def show_achievements(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT action,total FROM action_stats WHERE user_id=%s", (user_id,))
    progress = dict(cursor.fetchall())
    cursor.execute("SELECT achievement FROM achievement_claims WHERE user_id=%s", (user_id,))
    claimed = {row[0] for row in cursor.fetchall()}
    keyboard = InlineKeyboardBuilder()
    lines = ["<b>🏅 Достижения</b>", "Награды выдаются один раз. Выполняй разные действия в игре.", ""]
    has_ready = False
    for achievement in ACHIEVEMENTS:
        value = progress.get(achievement.action, 0)
        if achievement.key in claimed:
            state = "✅ получено"
        elif value >= achievement.target:
            state = "🎉 готово — забрать"
            keyboard.button(text=f"🎁 {achievement.title} · +{achievement.reward}", callback_data=f"achievement:{achievement.key}")
            has_ready = True
        else:
            state = f"{min(value, achievement.target)}/{achievement.target}"
        lines.append(f"{achievement.title}: {state} · {achievement.description}")
    await message.reply("\n".join(lines), reply_markup=keyboard.adjust(1).as_markup() if has_ready else None)


@router.callback_query(F.data.startswith("achievement:"))
async def claim_achievement(call: CallbackQuery):
    key = call.data.split(":", 1)[1]
    achievement = BY_KEY.get(key)
    if achievement is None:
        return await call.answer("Такого достижения нет", show_alert=True)
    cursor.execute(
        "WITH earned AS ("
        " INSERT INTO achievement_claims (user_id,achievement,reward)"
        " SELECT %s,%s,%s WHERE COALESCE((SELECT total FROM action_stats WHERE user_id=%s AND action=%s),0) >= %s"
        " ON CONFLICT (user_id,achievement) DO NOTHING RETURNING reward"
        ") UPDATE users SET balance=balance+earned.reward FROM earned"
        " WHERE users.user_id=%s RETURNING earned.reward",
        (call.from_user.id, key, achievement.reward, call.from_user.id, achievement.action, achievement.target, call.from_user.id),
    )
    row = cursor.fetchone()
    if row is None:
        return await call.answer("Ещё не выполнено или награда уже забрана", show_alert=True)
    await call.answer(f"🏅 {achievement.title}: +{row[0]} 💰", show_alert=True)
