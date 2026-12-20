import secrets

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import Message

from database.db import conn, cursor
from utils.gameplay_rules import FOOD_EFFECTS, RECIPES, care_clean, care_play, daily_reward, fishing_catch
from utils.activity_rules import home_upgrade_cost
from utils.values import name_to_id
from utils.contract_progress import record_contract_action

router = Router()


def _add_item(user_id: int, item_id: str, name: str, emoji: str, count: int = 1):
    cursor.execute("SELECT 1 FROM items WHERE user_id = %s AND id = %s", (user_id, item_id))
    if cursor.fetchone():
        cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s", (count, user_id, item_id))
    else:
        cursor.execute(
            "INSERT INTO items (user_id,id,name,emoji,count,usage,usage_max,slot) VALUES (%s,%s,%s,%s,%s,0,0,0)",
            (user_id, item_id, name, emoji, count),
        )


@router.message(Command("home"))
async def home(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT 1 FROM users WHERE user_id=%s", (user_id,))
    if cursor.fetchone() is None:
        return await message.reply("Сначала приручи лисичку через /start")
    parts = (message.text or "").split(maxsplit=1)
    action = parts[1].lower() if len(parts) == 2 else "status"
    if action == "upgrade":
        try:
            cursor.execute("BEGIN")
            cursor.execute("SELECT level FROM fox_homes WHERE user_id=%s FOR UPDATE", (user_id,))
            row = cursor.fetchone()
            level = row[0] if row else 1
            cost = home_upgrade_cost(level)
            cursor.execute("UPDATE users SET balance=balance-%s WHERE user_id=%s AND balance >= %s", (cost,user_id,cost))
            if cursor.rowcount != 1:
                conn.rollback()
                return await message.reply(f"🏡 Улучшение стоит {cost} мани. Не хватает средств или сначала пройди /start.")
            if row:
                cursor.execute("UPDATE fox_homes SET level=level+1 WHERE user_id=%s", (user_id,))
            else:
                cursor.execute("INSERT INTO fox_homes (user_id,level) VALUES (%s,2)", (user_id,))
            conn.commit()
        except ValueError:
            conn.rollback()
            return await message.reply("🏡 Норка уже максимального уровня!")
        except Exception:
            conn.rollback()
            raise
        record_contract_action(user_id, "home")
        return await message.reply(f"🏡 Норка улучшена до уровня {level + 1}! Экспедиции приносят больше ресурсов и мани.")
    cursor.execute("SELECT level FROM fox_homes WHERE user_id=%s", (user_id,))
    row = cursor.fetchone()
    if row is None:
        cursor.execute("INSERT INTO fox_homes (user_id,level) VALUES (%s,1) ON CONFLICT (user_id) DO NOTHING", (user_id,))
        level = 1
    else:
        level = row[0]
    if level >= 10:
        return await message.reply(f"🏡 Уютная норка · уровень {level}/10 — максимальный.")
    cost = home_upgrade_cost(level)
    await message.reply(f"🏡 Норка · уровень {level}/10.\nСледующий уровень стоит {cost} 💰 и усилит награды экспедиции.\nУлучшить: /home upgrade")


@router.message(Command("daily"))
async def daily(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,))
    if cursor.fetchone() is None:
        return await message.reply("Сначала приручи лисичку через /start")
    cursor.execute(
        "WITH claim AS ("
        " INSERT INTO daily_streaks (user_id,last_claim,streak) VALUES (%s,CURRENT_DATE,1)"
        " ON CONFLICT (user_id) DO UPDATE SET"
        " streak = CASE WHEN daily_streaks.last_claim = CURRENT_DATE - 1 THEN daily_streaks.streak + 1 ELSE 1 END,"
        " last_claim = CURRENT_DATE WHERE daily_streaks.last_claim < CURRENT_DATE RETURNING streak"
        ") UPDATE users SET balance = balance + LEAST(25 + 5 * claim.streak, 150)"
        " FROM claim WHERE users.user_id = %s RETURNING claim.streak",
        (user_id, user_id),
    )
    result = cursor.fetchone()
    if result is None:
        return await message.reply("🎁 Ежедневная награда уже получена. Возвращайся завтра!")
    streak = result[0]
    reward = daily_reward(streak)
    record_contract_action(user_id, "daily")
    await message.reply(f"🎁 Серия входов: {streak} дн. Награда: +{reward} 💰")


@router.message(Command("craft"))
async def craft(message: Message):
    user_id = message.from_user.id
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) != 2 or parts[1].lower() not in RECIPES:
        options = ", ".join(f"{key} ({recipe.emoji} {recipe.name})" for key, recipe in RECIPES.items())
        return await message.reply(f"🛠 Рецепты: {options}\nПример: /craft tea")
    recipe = RECIPES[parts[1].lower()]
    ingredients = list(recipe.ingredients.items())
    values_sql = ",".join(["(%s,%s)"] * len(ingredients))
    cursor.execute(
        "WITH required(item_id, amount) AS (VALUES " + values_sql + ") "
        "UPDATE items AS inventory SET count = inventory.count - required.amount "
        "FROM required WHERE inventory.user_id = %s AND inventory.id = required.item_id "
        "AND (SELECT COUNT(*) FROM required r JOIN items i ON i.id = r.item_id AND i.user_id = %s "
        "WHERE i.count >= r.amount) = %s RETURNING inventory.id",
        [*([value for pair in ingredients for value in pair]), user_id, user_id, len(ingredients)],
    )
    consumed = cursor.fetchall()
    if len(consumed) != len(ingredients):
        return await message.reply("Не хватает ингредиентов для этого рецепта.")
    _add_item(user_id, recipe.result_id, recipe.name, recipe.emoji)
    await message.reply(f"🛠 Готово: +1 {recipe.emoji} {recipe.name}")


@router.message(Command("care"))
async def care(message: Message):
    user_id = message.from_user.id
    parts = (message.text or "").split(maxsplit=1)
    action = parts[1].lower() if len(parts) == 2 else "status"
    cursor.execute("SELECT mood, cleanliness, energy FROM player WHERE user_id = %s", (user_id,))
    stats = cursor.fetchone()
    if stats is None:
        return await message.reply("Сначала приручи лисичку через /start")
    mood, cleanliness, energy = stats
    if action == "play":
        updated = care_play(mood, energy)
        if updated is None:
            return await message.reply("Лисичке нужно отдохнуть или она уже счастлива 💕")
        mood, energy = updated
        cursor.execute("UPDATE player SET mood = %s, energy = %s WHERE user_id = %s", (mood, energy, user_id))
        record_contract_action(user_id, "care_play")
        return await message.reply(f"🎾 Вы поиграли! Настроение {mood}/100, энергия {energy}/100.")
    if action == "clean":
        cleanliness = care_clean(cleanliness)
        if cleanliness is None:
            return await message.reply("🧼 Лисичка уже чистая!")
        cursor.execute("UPDATE player SET cleanliness = %s WHERE user_id = %s", (cleanliness, user_id))
        record_contract_action(user_id, "care_clean")
        return await message.reply(f"🧼 Норка прибрана. Чистота: {cleanliness}/100.")
    if action == "feed":
        cursor.execute("UPDATE items SET count = count - 1 WHERE user_id = %s AND id = 'apple' AND count > 0 RETURNING count", (user_id,))
        if cursor.fetchone() is None:
            return await message.reply("🍎 Нужны яблоки — найди их на прогулке или в экспедиции.")
        cursor.execute("UPDATE player SET food = LEAST(food_max, food + 20), mood = LEAST(100, mood + 5) WHERE user_id = %s", (user_id,))
        record_contract_action(user_id, "care_feed")
        return await message.reply("🍎 Лисичка поела: +20 сытости и +5 настроения!")
    await message.reply(f"🦊 Настроение {mood}/100 · чистота {cleanliness}/100 · энергия {energy}/100\nДействия: /care play, /care feed, /care clean")


@router.message(Command("eat"))
async def eat(message: Message):
    parts = (message.text or "").split(maxsplit=1)
    raw_item = parts[1].lower() if len(parts) == 2 else ""
    item_id = name_to_id.get(raw_item, raw_item)
    effect = FOOD_EFFECTS.get(item_id)
    if effect is None:
        return await message.reply("🍽 Можно съесть: яблоко, сок, суп или чай. Пример: /eat суп")
    user_id = message.from_user.id
    cursor.execute("SELECT 1 FROM player WHERE user_id = %s", (user_id,))
    if cursor.fetchone() is None:
        return await message.reply("Сначала приручи лисичку через /start")
    cursor.execute("UPDATE items SET count=count-1 WHERE user_id=%s AND id=%s AND count>0 RETURNING count", (user_id,item_id))
    if cursor.fetchone() is None:
        return await message.reply("Такого предмета в инвентаре нет.")
    food, energy, mood = effect
    cursor.execute(
        "UPDATE player SET food=LEAST(food_max,food+%s), energy=LEAST(energy_max,energy+%s), mood=LEAST(100,mood+%s) WHERE user_id=%s",
        (food, energy, mood, user_id),
    )
    record_contract_action(user_id, "use")
    await message.reply(f"🍽 Лисичка съела {raw_item}. Сытость +{food}, энергия +{energy}, настроение +{mood} (с учётом максимумов).")


@router.message(Command("fish"))
async def fish(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT 1 FROM users WHERE user_id = %s", (user_id,))
    if cursor.fetchone() is None:
        return await message.reply("Сначала приручи лисичку через /start")
    cursor.execute(
        "INSERT INTO fishing_cooldowns (user_id,next_at) VALUES (%s,NOW() + INTERVAL '30 minutes') "
        "ON CONFLICT (user_id) DO UPDATE SET next_at = NOW() + INTERVAL '30 minutes' "
        "WHERE fishing_cooldowns.next_at <= NOW() RETURNING user_id",
        (user_id,),
    )
    if cursor.fetchone() is None:
        cursor.execute("SELECT CEIL(EXTRACT(EPOCH FROM (next_at - NOW())) / 60) FROM fishing_cooldowns WHERE user_id = %s", (user_id,))
        minutes = cursor.fetchone()[0]
        return await message.reply(f"🎣 Лисичка устала рыбачить. Подожди ещё {minutes} мин.")
    amount, coins = fishing_catch(secrets.randbelow(16))
    _add_item(user_id, "fish", "рыба", "🐟", amount)
    cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (coins, user_id))
    record_contract_action(user_id, "fish")
    await message.reply(f"🎣 Улов: +{amount} 🐟 рыбы и +{coins} 💰")
