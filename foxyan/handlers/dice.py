import asyncio
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor

router = Router()
_active_games: set[int] = set()


from utils.game_rules import dice_payout, parse_bet
from utils.contract_progress import record_contract_action

@router.message(Command("dice"))
@router.message(F.text.lower().startswith("кубик"))
async def func(message: Message):
    user_id = message.from_user.id
    parsed = parse_bet(message.text)
    if parsed is None:
        return await message.reply("Формат: /dice <число 1–6> <ставка больше 0>")
    face, stake = parsed
    if user_id in _active_games:
        return await message.reply("🙅 Закончи свою прошлую игру")

    # Conditional debit makes simultaneous bets unable to overspend.
    cursor.execute(
        "UPDATE users SET balance = balance - %s WHERE user_id = %s AND balance >= %s",
        (stake, user_id, stake),
    )
    if cursor.rowcount != 1:
        return await message.reply("💰 У тебя недостаточно мани или нет лисички")

    _active_games.add(user_id)
    roll_started = False
    try:
        dice_msg = await message.reply_dice()
        roll_started = True
        await asyncio.sleep(4)
        dice_value = dice_msg.dice.value
        record_contract_action(user_id, "dice")
        if face == dice_value:
            gross_payout = dice_payout(dice_value, stake)
            cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (gross_payout, user_id))
            await message.reply(f"🎉 Удача! Выпало {dice_value}. +{gross_payout} 💰")
        else:
            await message.reply(f"Невезуха 😦 Выпало {dice_value}. −{stake} 💰")
    except Exception:
        # Refund only if Telegram failed before returning a roll.
        if not roll_started:
            cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (stake, user_id))
        raise
    finally:
        _active_games.discard(user_id)
