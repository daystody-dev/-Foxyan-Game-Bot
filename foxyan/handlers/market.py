from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import conn, cursor
from utils.contract_progress import record_contract_action
from utils.values import name_to_id

router = Router()


@router.message(Command("market"))
@router.message(F.text.lower().startswith("рынок"))
async def show_market(message: Message):
    cursor.execute("SELECT listing_id, nick, name, emoji, count, value FROM market WHERE count > 0 ORDER BY listing_id")
    rows = cursor.fetchall()
    if not rows:
        return await message.reply("<b>🔆 Рынок</b>\nПока предложений нет. Выставь вещь: /sell предмет количество цена")
    keyboard = InlineKeyboardBuilder()
    for listing_id, nick, name, emoji, count, value in rows:
        keyboard.button(text=f"#{listing_id} {emoji} {name} ×{count} — {value} 💰 · {nick or 'игрок'}", callback_data=f"market_buy:{listing_id}")
    await message.reply("<b>🔆 Рынок игроков</b>\nНажми на предложение, чтобы купить весь лот.", reply_markup=keyboard.adjust(1).as_markup())


@router.message(Command("sell"))
@router.message(F.text.lower().startswith("продать"))
async def sell(message: Message):
    parts = (message.text or "").split()
    if len(parts) != 4:
        return await message.reply("Формат: /sell предмет количество цена\nПример: /sell яблоко 2 40")
    raw_item = parts[1].lower()
    try:
        item_id = name_to_id.get(raw_item, raw_item)
        count, value = int(parts[2]), int(parts[3])
    except (ValueError, TypeError):
        return await message.reply("Количество и цена должны быть целыми числами.")
    if count <= 0 or value <= 0:
        return await message.reply("Количество и цена должны быть больше нуля.")

    user_id = message.from_user.id
    try:
        cursor.execute("BEGIN")
        cursor.execute(
            "SELECT id,name,emoji,count FROM items WHERE user_id=%s AND id=%s AND count >= %s ORDER BY count DESC LIMIT 1 FOR UPDATE",
            (user_id, item_id, count),
        )
        item = cursor.fetchone()
        if item is None:
            conn.rollback()
            return await message.reply("Такого количества предмета у тебя нет.")
        item_id, name, emoji, _have = item
        cursor.execute("UPDATE items SET count=count-%s WHERE ctid=(SELECT ctid FROM items WHERE user_id=%s AND id=%s AND count >= %s LIMIT 1)", (count, user_id, item_id, count))
        if cursor.rowcount != 1:
            conn.rollback()
            return await message.reply("Не удалось зарезервировать предмет. Попробуй ещё раз.")
        cursor.execute(
            "INSERT INTO market (user_id,id,nick,name,emoji,count,value) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (user_id, item_id, message.from_user.username or message.from_user.full_name, name, emoji, count, value),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    record_contract_action(user_id, "sell")
    await message.reply(f"Выставлено: {emoji} {name} ×{count} за {value} 💰. Снять лот можно командой /cancel_sell.")


@router.message(Command("cancel_sell"))
async def cancel_sell(message: Message):
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        return await message.reply("Укажи номер лота из /market: /cancel_sell номер")
    listing_id, user_id = int(parts[1]), message.from_user.id
    try:
        cursor.execute("BEGIN")
        cursor.execute("DELETE FROM market WHERE listing_id=%s AND user_id=%s AND count > 0 RETURNING id,name,emoji,count", (listing_id, user_id))
        listing = cursor.fetchone()
        if listing is None:
            conn.rollback()
            return await message.reply("Лот не найден или уже продан.")
        item_id, name, emoji, count = listing
        cursor.execute("UPDATE items SET count=count+%s WHERE ctid=(SELECT ctid FROM items WHERE user_id=%s AND id=%s LIMIT 1)", (count, user_id, item_id))
        if cursor.rowcount == 0:
            cursor.execute("INSERT INTO items (user_id,id,name,emoji,count,usage,usage_max,slot) VALUES (%s,%s,%s,%s,%s,0,0,0)", (user_id,item_id,name,emoji,count))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    await message.reply(f"Лот снят. Возвращено: {emoji} {name} ×{count}.")


@router.callback_query(F.data.startswith("market_buy:"))
async def buy_listing(call: CallbackQuery):
    try:
        listing_id = int(call.data.split(":", 1)[1])
    except (ValueError, AttributeError):
        return await call.answer("Лот не найден", show_alert=True)
    user_id = call.from_user.id
    try:
        cursor.execute("BEGIN")
        cursor.execute("SELECT user_id,id,name,emoji,count,value FROM market WHERE listing_id=%s AND count>0 FOR UPDATE", (listing_id,))
        listing = cursor.fetchone()
        if listing is None:
            conn.rollback()
            return await call.answer("Лот уже куплен или снят", show_alert=True)
        seller_id, item_id, name, emoji, count, value = listing
        if seller_id == user_id:
            conn.rollback()
            return await call.answer("Нельзя купить собственный лот", show_alert=True)
        cursor.execute("UPDATE users SET balance=balance-%s WHERE user_id=%s AND balance >= %s", (value,user_id,value))
        if cursor.rowcount != 1:
            conn.rollback()
            return await call.answer("Недостаточно мани или сначала зарегистрируйся через /start", show_alert=True)
        cursor.execute("UPDATE users SET balance=balance+%s WHERE user_id=%s", (value,seller_id))
        if cursor.rowcount != 1:
            conn.rollback()
            return await call.answer("Продавец больше не зарегистрирован; покупка отменена", show_alert=True)
        cursor.execute("UPDATE market SET count=0 WHERE listing_id=%s", (listing_id,))
        cursor.execute("UPDATE items SET count=count+%s WHERE ctid=(SELECT ctid FROM items WHERE user_id=%s AND id=%s LIMIT 1)", (count, user_id, item_id))
        if cursor.rowcount == 0:
            cursor.execute("INSERT INTO items (user_id,id,name,emoji,count,usage,usage_max,slot) VALUES (%s,%s,%s,%s,%s,0,0,0)", (user_id,item_id,name,emoji,count))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    record_contract_action(user_id, "marketbuy")
    await call.answer(f"Куплено: {emoji} {name} ×{count}", show_alert=True)
