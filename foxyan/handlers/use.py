from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("use"))
@router.message(F.text.lower().startswith("юз"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT id, name, emoji, count, usage, usage_max FROM items WHERE user_id = %s ORDER BY count DESC", (user_id,))
    rows = cursor.fetchall()

    if rows:
        text = ""
        use = InlineKeyboardBuilder()
        button_max = 0

        for item_id, name, emoji, count, usage, max_usage in rows:
            if count <= 0:
                continue
            
            if item_id == "apple":
                use.button(text=f"🍎 {count}", callback_data="use_apple")
                button_max += 1
                continue

            if item_id == "box":
                use.button(text=f"📦 {count}", callback_data="use_box")
                button_max += 1
                continue
            
            if item_id == "spanner":
                pracent = int((usage / max_usage) * 100)
                use.button(text=f"🔧 {pracent}%", callback_data="use_spanner")
                button_max += 1
                continue

        if button_max > 0:
            use.adjust(2)
            use = use.as_markup()
        else:
            use = None

    else:
        text = "Пусто."
        use = None

    await message.reply("<b>🗝 Ресы для юза</b>", reply_markup=use)
    
#button
@router.callback_query(F.data == "use_back")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT id, name, emoji, count, usage, usage_max FROM items WHERE user_id = %s", (user_id,))
        rows = cursor.fetchall()

        if rows:
            text = ""
            use = InlineKeyboardBuilder()
            button_max = 0

            for item_id, name, emoji, count, usage, max_usage in rows:
                if count <= 0:
                    continue
                
                if item_id == "apple":
                    use.button(text=f"🍎 {count}", callback_data="use_apple")
                    button_max += 1
                    continue
                    
                if item_id == "spanner":
                    pracent = int((usage / max_usage) * 100)
                    use.button(text=f"🔧 {pracent}%", callback_data="use_spanner")
                    button_max += 1
                    continue

            if button_max > 0:
                if button_max == 3:
                    use.adjust(3)
                else:
                    use.adjust(button_max)
                    use = use.as_markup()
            else:
                use = None

        else:
            text = "Пусто."
            use = None

        await call.message.edit_text("<b>🗝 Ресы для юза</b>", reply_markup=inv)
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()


@router.callback_query(F.data == "use_apple")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT count FROM items WHERE id = %s and user_id = %s", ("apple", user_id))
        count = cursor.fetchone()[0]
        cursor.execute("SELECT food FROM player WHERE user_id = %s", (user_id,))
        food = cursor.fetchone()[0]
        cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
        nick = cursor.fetchone()[0]
        
        if count <= 0:
            return await call.answer(text="🍎 яблок нету")
        if food >= 100:
            return await call.answer(text="🍭 Ты не хочешь кушать")

        cursor.execute("UPDATE items SET count = count - 1 WHERE id = %s and user_id = %s", ("apple", user_id))
        cursor.execute("UPDATE player SET food = LEAST(food_max, food + 20) WHERE user_id = %s", (user_id,))
        record_contract_action(user_id, "use")
        await call.message.answer(f"""
<i> 🍎 {nick} поел
<code>··············</code>
+20 🍭 хавки</i>""")
        await call.answer()
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()


@router.callback_query(F.data == "use_box")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT count FROM items WHERE id = %s and user_id = %s", ("box", user_id))
        count = cursor.fetchone()[0]
        cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
        nick = cursor.fetchone()[0]
        
        if count <= 0:
            return await call.answer(text="📦 Ящиков нету")
        
        cursor.execute("UPDATE items SET count = count - 1 WHERE id = %s and user_id = %s", ("box", user_id))

        text = ""
        count = 0
        money = randint(15, 50)
        leaf = randint(1, 3)
        tea = 1
        carrot = randint(1, 2)
        mushroom = 1
        apple = 1

        if randint(1, 100) <= 50:
            text += f"+{money} 💰 мани\n"
            count += 1
            cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (money, user_id))

        if randint(1, 100) <= 75:
            text += f"+{leaf} 🍃 листья\n"
            count += 1
            update_item(leaf, "leaf", user_id)

        if randint(1, 100) <= 50:
            text += f"+{carrot} 🥕 морковки\n"
            count += 1
            update_item(carrot, "carrot", user_id)

        if randint(1, 100) <= 35:
            text += f"+{tea} 🍵 чай\n"
            count += 1
            update_item(tea, "tea", user_id)

        if randint(1, 100) <= 40:
            text += f"+{mushroom} 🍄‍🟫 гриб\n"
            count += 1
            update_item(mushroom, "mushroom", user_id)

        if randint(1, 100) <= 40:
            text += f"+{apple} 🍎 яблоко\n"
            count += 1
            update_item(apple, "apple", user_id)
        
        cursor.execute("UPDATE users SET bonus = 'false' WHERE user_id = %s", (user_id,))
        await call.message.answer(f"""
<i>📦 {nick} 
Открыл ящик
<code>··············</code>
{text}</i>""")
    else:
        await call.answer("😴 Не трогай, не твое")
        
    await call.answer()


@router.callback_query(F.data == "use_spanner")
async def choose_item_to_repair(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT id, name, emoji, usage, usage_max FROM items WHERE user_id = %s AND usage < usage_max AND usage_max > 0", (user_id,))
        row = cursor.fetchall()

        kb = InlineKeyboardBuilder()
        text_info = "<b>🔧 Что починим?</b>\n"
        if not row:
            await call.answer("Нет предметов для починки")
            return

        for id, name, emoji, usage, usage_max in row:
            if id == "spanner":
                continue
            perc = int((usage / usage_max) * 100)
            kb.button(text=f"{emoji} {perc}%", callback_data=f"repair_{id}")

        kb.button(text="👈 Назад", callback_data="use_back")
        await call.message.edit_text(text_info, reply_markup=kb.adjust(1).as_markup())
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()


@router.callback_query(F.data.startswith("repair_"))
async def repair_item(call: CallbackQuery):
    _, id = call.data.split("_")
    id = str(id)
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:

    # Проверяем предмет
        cursor.execute("SELECT usage, usage_max, name, emoji FROM items WHERE id = %s AND user_id = %s", (id, user_id))
        row = cursor.fetchone()
        if not row:
            return await call.answer("Предмет не найден", show_alert=True)

        usage, usage_max, name, emoji = row
        if usage >= usage_max:
            return await call.answer("Этот предмет не нуждается в починке", show_alert=True)

        qwe = randint(1, 4)
        qwe2 = int(qwe / usage_max * 100)
        new_usage = min(usage + qwe, usage_max)
        cursor.execute("UPDATE items SET usage = %s WHERE id = %s AND user_id = %s", (new_usage, id, user_id))

        # Тратим прочность спаннера
        cursor.execute("SELECT id, usage, usage_max FROM items WHERE user_id = %s AND id = %s", (user_id, "spanner"))
        spanner = cursor.fetchone()
        if spanner:
            spanner_id, sp_usage, sp_max = spanner
            cursor.execute("UPDATE items SET usage = usage - 1 WHERE id = %s AND user_id = %s", (spanner_id, user_id))
            if sp_usage - 1 <= 0:
                cursor.execute("UPDATE items SET slot = 0 WHERE id = %s AND user_id = %s", (spanner_id, user_id))
                cursor.execute("DELETE FROM items WHERE user_id = %s AND id = %s", (user_id, "spanner") )
                await call.answer(f"🔧 Спаннер сломался!", show_alert=True)

        conn.commit()
        await call.answer(f"{emoji} +{qwe2}%")
        await choose_item_to_repair(call)
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()