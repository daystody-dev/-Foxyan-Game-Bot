import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from utils.config import *
from utils.logger import setup_logger
from utils.midlleware import ErrorMiddleware
from utils.timer import timer

from handlers import (
    bonus, catalog, dice, foxy, help, 
    hunting, inventory, market, pay, promo, 
    raznoe, register, setname, shop, skills, 
    sql, test, top, use, walk, contracts, expedition, gameplay, activities, achievements, social)

bot = Bot(token=token, default=DefaultBotProperties(parse_mode="html"))
dp = Dispatcher()

dp.include_routers(
    bonus.router, catalog.router, dice.router, foxy.router, help.router, 
    hunting.router, inventory.router, market.router, pay.router, promo.router, 
    raznoe.router, register.router, setname.router, shop.router, skills.router, 
    sql.router, test.router, top.router, use.router, walk.router, contracts.router, expedition.router, gameplay.router, activities.router, achievements.router, social.router)

setup_logger()
dp.message.middleware(ErrorMiddleware())
dp.callback_query.middleware(ErrorMiddleware())

async def main():
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(timer, "interval", seconds=1)
    scheduler.start()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())