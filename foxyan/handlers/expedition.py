from datetime import datetime, timezone
import secrets

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import cursor
from utils.expeditions import BIOMES, biome_encounters
from utils.contract_progress import record_contract_action
from utils.world_rules import WEATHERS, weather_bonus, weather_index

router = Router()


@router.message(Command("weather"))
async def show_weather(message: Message):
    today = datetime.now(timezone.utc).date()
    label, hint = WEATHERS[weather_index(today)]
    await message.reply(f"<b>🌍 Погода сегодня: {label}</b>\n{hint} Погода обновится в полночь UTC.")


def _is_owner(call: CallbackQuery) -> bool:
    source = call.message.reply_to_message if call.message else None
    return bool(source and source.from_user and source.from_user.id == call.from_user.id)


@router.message(Command("expedition"))
@router.message(Command("explore"))
@router.message(F.text.lower().startswith("исследовать"))
async def show_biomes(message: Message):
    keyboard = InlineKeyboardBuilder()
    for index, (biome, _item_id, _name, _emoji) in enumerate(BIOMES):
        keyboard.button(text=biome, callback_data=f"expedition:{index}")
    today = datetime.now(timezone.utc).date()
    weather_label, weather_hint = WEATHERS[weather_index(today)]
    await message.reply(
        f"<b>🧭 Экспедиция · {weather_label}</b>\n{weather_hint}\nВыбери место для исследования. Новая вылазка доступна раз в 2 часа.",
        reply_markup=keyboard.adjust(2).as_markup(),
    )


@router.callback_query(F.data.startswith("expedition:"))
async def start_expedition(call: CallbackQuery):
    if not _is_owner(call):
        return await call.answer("Эта карта экспедиции не твоя", show_alert=True)
    try:
        biome_index = int(call.data.split(":", 1)[1])
        if not 0 <= biome_index < len(BIOMES):
            raise ValueError
    except (ValueError, AttributeError):
        return await call.answer("Такого места нет", show_alert=True)

    cursor.execute("SELECT 1 FROM users WHERE user_id = %s", (call.from_user.id,))
    if cursor.fetchone() is None:
        return await call.answer("Сначала приручи лисичку через /start", show_alert=True)

    # Atomic cooldown claim prevents rapid or simultaneous callback replays.
    cursor.execute(
        "INSERT INTO expedition_cooldowns (user_id, next_at) VALUES (%s, NOW() + INTERVAL '2 hours') "
        "ON CONFLICT (user_id) DO UPDATE SET next_at = NOW() + INTERVAL '2 hours' "
        "WHERE expedition_cooldowns.next_at <= NOW() RETURNING user_id",
        (call.from_user.id,),
    )
    if cursor.fetchone() is None:
        cursor.execute("SELECT next_at FROM expedition_cooldowns WHERE user_id = %s", (call.from_user.id,))
        next_at = cursor.fetchone()[0]
        seconds = max(1, int((next_at - datetime.now(timezone.utc)).total_seconds()))
        minutes = (seconds + 59) // 60
        return await call.answer(f"Лисичка отдыхает ещё примерно {minutes} мин.", show_alert=True)

    encounter = secrets.choice(biome_encounters(biome_index))
    today = datetime.now(timezone.utc).date()
    weather_label, _weather_hint = WEATHERS[weather_index(today)]
    amount, coins = weather_bonus(today, biome_index, encounter.amount, encounter.coins)
    cursor.execute("SELECT level FROM fox_homes WHERE user_id = %s", (call.from_user.id,))
    home = cursor.fetchone()
    home_level = home[0] if home else 1
    amount += home_level // 2
    coins += home_level * 2
    cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (call.from_user.id, encounter.item_id))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s", (amount, call.from_user.id, encounter.item_id))
    else:
        cursor.execute(
            "INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max, slot) "
            "VALUES (%s,%s,%s,%s,%s,0,0,0)",
            (call.from_user.id, encounter.item_id, encounter.item_name, encounter.emoji, amount),
        )
    cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (coins, call.from_user.id))
    cursor.execute("UPDATE player SET cleanliness = GREATEST(0, cleanliness - 5), mood = LEAST(100, mood + 3) WHERE user_id = %s", (call.from_user.id,))
    record_contract_action(call.from_user.id, "explore")
    await call.message.edit_text(
        f"<b>{encounter.biome}: находка!</b>\n"
        f"Лисичка обнаружила {encounter.discovery}.\n"
        f"Погода: {weather_label}. Награда: +{amount} {encounter.emoji} {encounter.item_name} и +{coins} 💰"
    )
    await call.answer("Экспедиция завершена!")
