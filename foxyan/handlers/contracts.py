from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import cursor
from utils.contracts import daily_contracts

router = Router()


def _today():
    return datetime.now(timezone.utc).date()


@router.message(Command("quests"))
@router.message(Command("quest"))
@router.message(F.text.lower().startswith("задания"))
async def show_contracts(message: Message):
    user_id = message.from_user.id
    today = _today()
    contracts = daily_contracts(user_id, today.isoformat())
    for slot, quest in enumerate(contracts):
        cursor.execute(
            "INSERT INTO daily_contracts (user_id, day, slot, code, action, title, target, reward) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (user_id, day, slot) DO NOTHING",
            (user_id, today, slot, quest.code, quest.action, quest.title, quest.target, quest.reward),
        )
    cursor.execute(
        "SELECT slot, title, target, progress, reward, claimed FROM daily_contracts "
        "WHERE user_id = %s AND day = %s ORDER BY slot",
        (user_id, today),
    )
    rows = cursor.fetchall()
    keyboard = InlineKeyboardBuilder()
    lines = ["<b>📜 Задания лисички на сегодня</b>", "Выполняй игровые действия — прогресс засчитывается автоматически.", ""]
    has_claims = False
    for slot, title, target, progress, reward, claimed in rows:
        if claimed:
            status = "✅ награда получена"
        elif progress >= target:
            status = "🎉 готово — забери награду"
            keyboard.button(text=f"🎁 Забрать {reward} мани · {slot + 1}", callback_data=f"contract_claim:{today.isoformat()}:{slot}")
            has_claims = True
        else:
            status = f"{progress}/{target}"
        lines.append(f"{title}\n┗ {status} · награда {reward} 💰")
    await message.reply("\n".join(lines), reply_markup=keyboard.adjust(1).as_markup() if has_claims else None)


@router.callback_query(F.data.startswith("contract_claim:"))
async def claim_contract(call: CallbackQuery):
    try:
        _, raw_day, raw_slot = call.data.split(":")
        day, slot = datetime.strptime(raw_day, "%Y-%m-%d").date(), int(raw_slot)
    except (ValueError, AttributeError):
        return await call.answer("Задание не найдено", show_alert=True)
    if day != _today() or not 0 <= slot < 3:
        return await call.answer("Эти задания уже обновились", show_alert=True)
    cursor.execute(
        "WITH completed AS ("
        " UPDATE daily_contracts SET claimed = TRUE WHERE user_id = %s AND day = %s AND slot = %s"
        " AND progress >= target AND claimed = FALSE RETURNING reward"
        ") UPDATE users SET balance = balance + completed.reward FROM completed"
        " WHERE users.user_id = %s RETURNING completed.reward",
        (call.from_user.id, day, slot, call.from_user.id),
    )
    row = cursor.fetchone()
    if row is None:
        return await call.answer("Задание ещё не выполнено или награда уже получена", show_alert=True)
    reward = row[0]
    await call.answer(f"Награда получена: +{reward} 💰", show_alert=True)
