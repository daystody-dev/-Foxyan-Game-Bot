import psycopg2
from utils.config import password

conn = psycopg2.connect(
    user='postgres',
    password=password,
    database='postgres',
    host='localhost',
    port=5432)
conn.autocommit = True
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS users(
    user_id BIGINT,
    nick TEXT,
    banbot TEXT,
    balance INT,
    donate INT,
    bonus TEXT,
    location TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS bot_time(
    user_id BIGINT,
    bonus_time INT,
    walk_time INT,
    mine_time INT,
    farm_time INT,
    sea_time INT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS promo(
    user_id BIGINT,
    name TEXT,
    money INT,
    act INT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS promold(
    user_id BIGINT,
    name TEXT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS items(
    user_id BIGINT,
    id TEXT,
    name TEXT,
    emoji TEXT,
    count INT,
    usage INT,
    usage_max INT,
    slot INT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS player(
    user_id BIGINT,
    exp INT,
    exp_max INT,
    level INT,
    energy INT,
    energy_max INT,
    food INT,
    food_max INT)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS market(
    user_id BIGINT,
    id TEXT,
    nick TEXT,
    name TEXT,
    emoji TEXT,
    count INT,
    value INT)""")