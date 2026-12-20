"""PostgreSQL connection and baseline schema for Foxyan."""
import psycopg2
from utils.config import db_host, db_name, db_port, db_user, password

conn = psycopg2.connect(
    user=db_user,
    password=password,
    database=db_name,
    host=db_host,
    port=db_port,
)
conn.autocommit = True
cursor = conn.cursor()

# Keep the bootstrap schema aligned with the columns used by registration and
# gameplay. ALTERs make this safe for databases created by earlier revisions.
cursor.execute("""CREATE TABLE IF NOT EXISTS users(
    user_id BIGINT PRIMARY KEY,
    nick TEXT,
    banbot TEXT DEFAULT 'false',
    balance BIGINT DEFAULT 0,
    donate BIGINT DEFAULT 0,
    bonus TEXT DEFAULT 'true',
    location TEXT DEFAULT 'not_in',
    dice_coin BIGINT DEFAULT 0,
    box_open TEXT DEFAULT 'false')""")
for column, definition in (
    ("dice_coin", "BIGINT DEFAULT 0"),
    ("box_open", "TEXT DEFAULT 'false'"),
):
    cursor.execute(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {column} {definition}")

cursor.execute("""CREATE TABLE IF NOT EXISTS bot_time(
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    food_time INT DEFAULT 55,
    bonus_time INT DEFAULT 86400,
    walk_time INT DEFAULT 7200,
    mine_time INT DEFAULT 5400,
    farm_time INT DEFAULT 7200,
    sea_time INT DEFAULT 9000,
    box_time INT DEFAULT 0)""")
for column, definition in (
    ("food_time", "INT DEFAULT 55"), ("box_time", "INT DEFAULT 0"),
    ("bonus_time", "INT DEFAULT 86400"), ("walk_time", "INT DEFAULT 7200"),
    ("mine_time", "INT DEFAULT 5400"), ("farm_time", "INT DEFAULT 7200"),
    ("sea_time", "INT DEFAULT 9000"),
):
    cursor.execute(f"ALTER TABLE bot_time ADD COLUMN IF NOT EXISTS {column} {definition}")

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
    count INT DEFAULT 0,
    usage INT DEFAULT 0,
    usage_max INT DEFAULT 0,
    slot INT DEFAULT 0)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS player(
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    exp INT DEFAULT 0,
    exp_max INT DEFAULT 50,
    level INT DEFAULT 1,
    energy INT DEFAULT 100,
    energy_max INT DEFAULT 100,
    food INT DEFAULT 100,
    food_max INT DEFAULT 100,
    skill_damage INT DEFAULT 0,
    damage INT DEFAULT 2,
    skill_defense INT DEFAULT 0,
    defense INT DEFAULT 0,
    skill_walk INT DEFAULT 0,
    skill_energy INT DEFAULT 0,
    energy_cahnce INT DEFAULT 1,
    skill_twins INT DEFAULT 0,
    twins_change INT DEFAULT 1,
    mood INT DEFAULT 50,
    cleanliness INT DEFAULT 80)""")
# Existing player tables need the columns required by the registration INSERT.
for column, definition in (
    ("skill_damage", "INT DEFAULT 0"), ("damage", "INT DEFAULT 2"),
    ("skill_defense", "INT DEFAULT 0"), ("defense", "INT DEFAULT 0"),
    ("skill_walk", "INT DEFAULT 0"), ("skill_energy", "INT DEFAULT 0"),
    ("energy_cahnce", "INT DEFAULT 1"), ("skill_twins", "INT DEFAULT 0"),
    ("twins_change", "INT DEFAULT 1"), ("mood", "INT DEFAULT 50"),
    ("cleanliness", "INT DEFAULT 80"),
):
    cursor.execute(f"ALTER TABLE player ADD COLUMN IF NOT EXISTS {column} {definition}")

cursor.execute("""CREATE TABLE IF NOT EXISTS market(
    listing_id BIGSERIAL PRIMARY KEY,
    user_id BIGINT,
    id TEXT,
    nick TEXT,
    name TEXT,
    emoji TEXT,
    count INT,
    value INT)""")
cursor.execute("ALTER TABLE market ADD COLUMN IF NOT EXISTS listing_id BIGSERIAL")
cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS market_listing_id_idx ON market(listing_id)")

cursor.execute("""CREATE TABLE IF NOT EXISTS daily_contracts(
    user_id BIGINT NOT NULL,
    day DATE NOT NULL,
    slot SMALLINT NOT NULL,
    code TEXT NOT NULL,
    action TEXT NOT NULL,
    title TEXT NOT NULL,
    target SMALLINT NOT NULL,
    progress SMALLINT NOT NULL DEFAULT 0,
    reward INT NOT NULL,
    claimed BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (user_id, day, slot))""")

cursor.execute("""CREATE TABLE IF NOT EXISTS expedition_cooldowns(
    user_id BIGINT PRIMARY KEY,
    next_at TIMESTAMPTZ NOT NULL)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS fishing_cooldowns(
    user_id BIGINT PRIMARY KEY,
    next_at TIMESTAMPTZ NOT NULL)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS daily_streaks(
    user_id BIGINT PRIMARY KEY,
    last_claim DATE NOT NULL,
    streak INT NOT NULL DEFAULT 0)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS activity_cooldowns(
    user_id BIGINT NOT NULL,
    activity TEXT NOT NULL,
    ready_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (user_id, activity))""")
cursor.execute("""CREATE TABLE IF NOT EXISTS farms(
    user_id BIGINT PRIMARY KEY,
    planted_at TIMESTAMPTZ NOT NULL)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS action_stats(
    user_id BIGINT NOT NULL,
    action TEXT NOT NULL,
    total INT NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, action))""")
cursor.execute("""CREATE TABLE IF NOT EXISTS achievement_claims(
    user_id BIGINT NOT NULL,
    achievement TEXT NOT NULL,
    reward INT NOT NULL,
    claimed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, achievement))""")
cursor.execute("""CREATE TABLE IF NOT EXISTS fox_homes(
    user_id BIGINT PRIMARY KEY,
    level SMALLINT NOT NULL DEFAULT 1 CHECK (level BETWEEN 1 AND 10))""")
