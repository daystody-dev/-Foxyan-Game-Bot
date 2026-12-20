from aiogram import Router, F, types
from aiogram.types import ForceReply

router = Router()

# 1. Запрашиваем ставку (например, по команде /bet)
@router.message(F.text == "/bet")
async def ask_bet(message: types.Message):
    await message.answer(
        f"@{message.from_user.username}, введите сумму ставки 💰:",
        # selective=True — вызовет клавиатуру только у того, кому ответили
        reply_markup=ForceReply(selective=True)
    )

# 2. Ловим ответ на это сообщение
@router.message(F.reply_to_message)
async def handle_bet_reply(message: types.Message):
    # Проверяем, что ответили именно на наше сообщение про ставку
    if "введите сумму ставки" in message.reply_to_message.text:
        try:
            stavka = int(message.text)
            user_id = message.from_user.id
            
            # Твоя логика с базой данных (пример):
            # cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
            # balance = cursor.fetchone()[0]
            
            # if stavka > balance:
            #     return await message.reply("Недостаточно средств! 🛑")

            # Если всё ок — списываем
            # cursor.execute("UPDATE users SET balance = balance - %s WHERE user_id = %s", (stavka, user_id))
            
            await message.reply(f"✅ Ставка **{stavka}** принята!")
            
        except ValueError:
            await message.reply("Ошибка! Введите число цифрами. ❌")
