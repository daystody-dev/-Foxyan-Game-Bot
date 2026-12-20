import secrets

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import Message

from database.db import cursor
from utils.activity_rules import farm_yield, mine_reward, rest_energy, training_cost
from utils.contract_progress import record_contract_action

router = Router()


async def _start_cooldown(user_id: int, activity: str, minutes: int) -> bool:
    cursor.execute(
        "INSERT INTO activity_cooldowns (user_id,activity,ready_at) VALUES (%s,%s,NOW() + (%s * INTERVAL '1 minute')) "
        "ON CONFLICT (user_id,activity) DO UPDATE SET ready_at = NOW() + (%s * INTERVAL '1 minute') "
        "WHERE activity_cooldowns.ready_at <= NOW() RETURNING user_id",
        (user_id, activity, minutes, minutes),
    )
    return cursor.fetchone() is not None


def _add_item(user_id: int, item_id: str, name: str, emoji: str, quantity: int):
    cursor.execute("SELECT 1 FROM items WHERE user_id = %s AND id = %s", (user_id, item_id))
    if cursor.fetchone():
        cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s", (quantity, user_id, item_id))
    else:
        cursor.execute("INSERT INTO items (user_id,id,name,emoji,count,usage,usage_max,slot) VALUES (%s,%s,%s,%s,%s,0,0,0)", (user_id,item_id,name,emoji,quantity))


@router.message(Command("mine"))
async def mine(message: Message):
    user_id = message.from_user.id
    cursor.execute("UPDATE player SET energy = energy - 5 WHERE user_id = %s AND energy >= 5 RETURNING energy", (user_id,))
    if cursor.fetchone() is None:
        return await message.reply("⛏ Для добычи нужно 5 энергии и зарегистрированная лисичка.")
    if not await _start_cooldown(user_id, "mine", 60):
        # Restore the energy spent on an unavailable attempt.
        cursor.execute("UPDATE player SET energy = LEAST(energy_max, energy + 5) WHERE user_id = %s", (user_id,))
        cursor.execute("SELECT CEIL(EXTRACT(EPOCH FROM (ready_at - NOW())) / 60) FROM activity_cooldowns WHERE user_id = %s AND activity = 'mine'", (user_id,))
        return await message.reply(f"⛏ Шахта закрыта ещё на {cursor.fetchone()[0]} мин.")
    item_id, name, emoji, count = mine_reward(secrets.randbelow(20) + 1)
    _add_item(user_id, item_id, name, emoji, count)
    record_contract_action(user_id, "mine")
    await message.reply(f"⛏ Добыча: +{count} {emoji} {name}. Потрачено 5 энергии.")


@router.message(Command("farm"))
async def farm(message: Message):
    user_id = message.from_user.id
    parts = (message.text or "").split(maxsplit=1)
    action = parts[1].lower() if len(parts) == 2 else "status"
    cursor.execute("SELECT planted_at FROM farms WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    if action == "plant":
        if row:
            return await message.reply("🌱 На грядке уже что-то растёт. Сначала собери урожай.")
        cursor.execute("UPDATE items SET count = count - 1 WHERE user_id = %s AND id = 'carrot' AND count > 0 RETURNING count", (user_id,))
        if cursor.fetchone() is None:
            return await message.reply("Для посадки нужна 1 🥕 морковка.")
        cursor.execute("INSERT INTO farms (user_id,planted_at) VALUES (%s,NOW()) ON CONFLICT (user_id) DO NOTHING RETURNING user_id", (user_id,))
        if cursor.fetchone() is None:
            return await message.reply("Грядка уже занята. Проверь /farm status.")
        return await message.reply("🌱 Морковка посажена! Урожай созреет за 30 минут.")
    if action == "harvest":
        cursor.execute("DELETE FROM farms WHERE user_id = %s AND planted_at <= NOW() - INTERVAL '30 minutes' RETURNING user_id", (user_id,))
        if cursor.fetchone() is None:
            return await message.reply("🌱 Урожай ещё не готов (нужно 30 минут) или грядка пуста.")
        count = farm_yield(secrets.randbelow(20) + 1)
        _add_item(user_id, "carrot", "морковка", "🥕", count)
        record_contract_action(user_id, "farm")
        return await message.reply(f"🌾 Урожай собран: +{count} 🥕 морковок!")
    if row:
        cursor.execute("SELECT CEIL(EXTRACT(EPOCH FROM (planted_at + INTERVAL '30 minutes' - NOW())) / 60) FROM farms WHERE user_id = %s", (user_id,))
        minutes = max(0, cursor.fetchone()[0])
        return await message.reply(f"🌱 На грядке растёт морковка. До сбора примерно {minutes} мин. Команда: /farm harvest")
    await message.reply("🌾 Грядка свободна. Посади морковку командой /farm plant.")


@router.message(Command("rest"))
async def rest(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT energy, energy_max FROM player WHERE user_id = %s", (user_id,))
    stats = cursor.fetchone()
    if stats is None:
        return await message.reply("Сначала приручи лисичку через /start")
    if stats[0] >= stats[1]:
        return await message.reply("⚡ Энергия уже полная!")
    if not await _start_cooldown(user_id, "rest", 30):
        cursor.execute("SELECT CEIL(EXTRACT(EPOCH FROM (ready_at - NOW())) / 60) FROM activity_cooldowns WHERE user_id = %s AND activity = 'rest'", (user_id,))
        return await message.reply(f"😴 Отдых снова станет доступен через {cursor.fetchone()[0]} мин.")
    current_energy, energy_max = stats
    energy = rest_energy(current_energy, energy_max)
    cursor.execute("UPDATE player SET energy = %s WHERE user_id = %s", (energy, user_id))
    record_contract_action(user_id, "rest")
    await message.reply(f"😴 Лисичка отдохнула: энергия восстановлена до {energy}/{energy_max}.")


@router.message(Command("train"))
async def train(message: Message):
    user_id = message.from_user.id
    parts = (message.text or "").split(maxsplit=1)
    stat = parts[1].lower() if len(parts) == 2 else ""
    fields = {"strength": ("damage", "Сила", "💪"), "defense": ("defense", "Защита", "🛡"), "speed": ("skill_walk", "Скорость", "🏃")}
    if stat not in fields:
        return await message.reply("🏋️ Тренировка: /train strength, /train defense или /train speed")
    column, label, emoji = fields[stat]
    cursor.execute(f"SELECT {column} FROM player WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    if row is None:
        return await message.reply("Сначала приручи лисичку через /start")
    level = row[0]
    try:
        price = training_cost(level)
    except ValueError:
        return await message.reply("Этот навык уже достиг максимума.")
    cursor.execute("UPDATE users SET balance = balance - %s WHERE user_id = %s AND balance >= %s RETURNING balance", (price, user_id, price))
    if cursor.fetchone() is None:
        return await message.reply(f"💰 Тренировка стоит {price} мани.")
    cursor.execute(f"UPDATE player SET {column} = {column} + 1 WHERE user_id = %s", (user_id,))
    record_contract_action(user_id, "train")
    await message.reply(f"{emoji} {label} улучшена до {level + 1}! Потрачено {price} 💰.")
