import asyncio
from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.db import cursor
from utils.contract_progress import record_contract_action
from utils.activity_rules import combat_damage

router = Router()
_fights: dict[tuple[int, int], dict] = {}
MONSTER_HP = 10
MONSTER_DAMAGE = 3
PLAYER_HP = 100


def _key(message: Message) -> tuple[int, int]:
    return message.chat.id, message.message_id


def _fight_text(fight: dict) -> str:
    return (
        f"<b>🧟 Лесной зомби</b>\n"
        f"<i>💕 Монстр: {max(0, fight['monster_hp'])}/{MONSTER_HP}\n"
        f"🛡 Лисичка: {max(0, fight['player_hp'])}/{PLAYER_HP}</i>"
    )


@router.message(Command("hunt"))
async def start_fight(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT damage,defense FROM player WHERE user_id=%s", (user_id,))
    stats = cursor.fetchone()
    if stats is None:
        return await message.reply("Сначала приручи лисичку через /start")
    damage, defense = stats
    keyboard = InlineKeyboardBuilder()
    msg = await message.reply("<b>⚔️ Ищем противника…</b>")
    state = {"user_id": user_id, "monster_hp": MONSTER_HP, "player_hp": PLAYER_HP, "damage": max(1, damage), "defense": max(0, defense), "finished": False}
    fight_key = _key(msg)
    _fights[fight_key] = state
    keyboard.button(text=f"Ударить · {state['damage']} урона", callback_data=f"attack:{msg.message_id}")
    await msg.edit_text(_fight_text(state), reply_markup=keyboard.as_markup())
    asyncio.create_task(_monster_turns(msg, state, keyboard.as_markup()))


async def _monster_turns(message: Message, state: dict, markup):
    try:
        while not state["finished"] and state["player_hp"] > 0 and state["monster_hp"] > 0:
            await asyncio.sleep(1.2)
            if state["finished"] or state["monster_hp"] <= 0:
                break
            state["player_hp"] -= combat_damage(MONSTER_DAMAGE, state["defense"])
            if state["player_hp"] <= 0:
                state["finished"] = True
                cursor.execute("UPDATE player SET energy=GREATEST(0,energy-5) WHERE user_id=%s", (state["user_id"],))
                try:
                    await message.edit_text("💀 Лисичка проиграла бой и потеряла 5 энергии.", reply_markup=None)
                except Exception:
                    pass
                return
            await message.edit_text(_fight_text(state), reply_markup=markup)
    except Exception:
        # A removed/expired Telegram message should not leave an active fight behind.
        state["finished"] = True
    finally:
        if state["finished"]:
            _fights.pop(_key(message), None)


@router.callback_query(F.data.startswith("attack:"))
async def player_attack(call: CallbackQuery):
    try:
        message_id = int(call.data.split(":", 1)[1])
        fight = _fights.get((call.message.chat.id, message_id))
    except (ValueError, AttributeError):
        fight = None
    if fight is None or fight["finished"]:
        return await call.answer("Бой уже закончился", show_alert=True)
    if fight["user_id"] != call.from_user.id:
        return await call.answer("Это не твой бой", show_alert=True)
    fight["monster_hp"] -= fight["damage"]
    if fight["monster_hp"] <= 0:
        fight["finished"] = True
        cursor.execute("UPDATE users SET balance=balance+25 WHERE user_id=%s", (call.from_user.id,))
        cursor.execute(
            "UPDATE player SET "
            "level=level+CASE WHEN exp+20 >= exp_max THEN 1 ELSE 0 END, "
            "exp=CASE WHEN exp+20 >= exp_max THEN exp+20-exp_max ELSE exp+20 END, "
            "exp_max=CASE WHEN exp+20 >= exp_max THEN exp_max+25 ELSE exp_max END "
            "WHERE user_id=%s RETURNING level,exp,exp_max",
            (call.from_user.id,),
        )
        level, experience, experience_max = cursor.fetchone()
        record_contract_action(call.from_user.id, "hunt")
        await call.message.edit_text(
            f"🏆 Победа! +25 💰 и 20 опыта.\n⭐ Уровень {level} · опыт {experience}/{experience_max}",
            reply_markup=None,
        )
        _fights.pop((call.message.chat.id, message_id), None)
        return await call.answer("Победа!")
    await call.message.edit_text(_fight_text(fight), reply_markup=call.message.reply_markup)
    await call.answer("Удар нанесён")
