from aiogram.utils.keyboard import InlineKeyboardBuilder
from random import randint

start1 = InlineKeyboardBuilder()
start1.button(text="🙂 Да", callback_data="start1")
start1.button(text="🤗 Го", callback_data="start1")
start1 = start1.as_markup()

start2 = InlineKeyboardBuilder()
start2.button(text="👀 Давай", callback_data="start2")
start2 = start2.as_markup()

reg = InlineKeyboardBuilder()
reg.button(text="✳ Продолжить", callback_data="register")
reg = reg.as_markup()

walk_ready_kb = InlineKeyboardBuilder()
walk_ready_kb.button(text="🍃 Гулять", callback_data="walk_ready")
walk_ready_kb = walk_ready_kb.as_markup()

shop_kb = InlineKeyboardBuilder()
shop_kb.button(text="🪣 — 650 💰", callback_data="sbuy_bucket")
shop_kb.button(text="🧺 — 420 💰", callback_data="sbuy_basket")
shop_kb.button(text="🥕 — 100 💰", callback_data="sbuy_carrot")
shop_kb.button(text="🎲 — 50 💰", callback_data="sbuy_dice")
#shop.button(text="👈 Назад", callback_data="shop_back")
shop_kb.adjust(2)
shop_kb = shop_kb.as_markup()

shop_bucket = InlineKeyboardBuilder()
shop_bucket.button(text="Купить за 500 💰", callback_data="sbuy_bucket")
shop_bucket.button(text="👈 Назад", callback_data="sbuy_back")
shop_bucket.adjust(1)
shop_bucket = shop_bucket.as_markup()

shop_basket = InlineKeyboardBuilder()
shop_basket.button(text="Купить за 350 💰", callback_data="sbuy_basket")
shop_basket.button(text="👈 Назад", callback_data="sbuy_back")
shop_basket.adjust(1)
shop_basket = shop_basket.as_markup()

shop_carrot = InlineKeyboardBuilder()
shop_carrot.button(text="Купить за 80 💰", callback_data="sbuy_carrot")
shop_carrot.button(text="👈 Назад", callback_data="sbuy_back")
shop_carrot.adjust(1)
shop_carrot = shop_carrot.as_markup()

shop_dice = InlineKeyboardBuilder()
shop_dice.button(text="Купить за 50 💰", callback_data="sbuy_dice")
shop_dice.button(text="👈 Назад", callback_data="sbuy_back")
shop_dice.adjust(1)
shop_dice = shop_dice.as_markup()

skills_kb = InlineKeyboardBuilder()
skills_kb.button(text="💪 0", callback_data="skill_strength")
skills_kb.button(text="💕 0", callback_data="skill_healt")
skills_kb.button(text="🏃‍♂️ 0", callback_data="skill_speed")
skills_kb.button(text="🍀 0", callback_data="skill_lucky")
skills_kb.adjust(2)
skills_kb = skills_kb.as_markup()

skill_back = InlineKeyboardBuilder()
skill_back.button(text="👈 Назад", callback_data="skill_back")
skill_back = skill_back.as_markup()