from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from utils.contract_progress import record_contract_action

router = Router()

# id, display name, emoji, price, durability, maximum durability
GOODS = {
    "bucket": ("ведро", "🪣", 650, 40, 40),
    "basket": ("корзинка", "🧺", 420, 30, 30),
    "carrot": ("морковка", "🥕", 100, 0, 0),
    "dice": ("кубик", "🎲", 50, 0, 0),
}


@router.message(Command("shop"))
@router.message(F.text.lower().startswith("магазин"))
async def func(message: Message):
    from keyboards import shop_kb
    await message.reply("<b>✨ Приветики! В моей лавке\nесть крутые вещички для тебя!</b>", reply_markup=shop_kb)


async def purchase(call: CallbackQuery, item_id: str):
    if not call.message or not call.message.reply_to_message or call.message.reply_to_message.from_user.id != call.from_user.id:
        return await call.answer("😴 Не трогай, не твое", show_alert=True)
    name, emoji, price, usage, usage_max = GOODS[item_id]
    user_id = call.from_user.id
    # Debit is conditional, so duplicate taps cannot spend a negative balance.
    cursor.execute("UPDATE users SET balance = balance - %s WHERE user_id = %s AND balance >= %s", (price, user_id, price))
    if cursor.rowcount != 1:
        return await call.answer("💰 Недостаточно мани", show_alert=True)
    cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, item_id))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE items SET count = count + 1 WHERE user_id = %s AND id = %s", (user_id, item_id))
    else:
        cursor.execute(
            "INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max, slot) VALUES (%s,%s,%s,%s,1,%s,%s,0)",
            (user_id, item_id, name, emoji, usage, usage_max),
        )
    record_contract_action(user_id, "shop")
    await call.answer(f"+1 {emoji} {name}")


@router.callback_query(F.data.startswith("sbuy_"))
async def buy_item(call: CallbackQuery):
    item_id = call.data.removeprefix("sbuy_")
    if item_id == "back":
        return await call.answer()
    if item_id not in GOODS:
        return await call.answer("Такого товара нет", show_alert=True)
    await purchase(call, item_id)
