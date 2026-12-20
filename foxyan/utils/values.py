from database.db import conn, cursor

def update_item(count, item_id, user_id):
    cursor.execute("UPDATE items SET count = count + %s WHERE id = %s AND user_id = %s", 
                   (count, item_id, user_id))

def insert_item(user_id, item_id, name, emoji, count, usage, usage_max):
    cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)", 
                   (user_id, item_id, name, emoji, count, usage, usage_max))
    
def insert_market(user_id, item_id, nick, name, emoji, count, value):
    cursor.execute("INSERT INTO market (user_id, id, nick, name, emoji, count, value) VALUES (%s,%s,%s,%s,%s,%s,%s)", 
                   (user_id, item_id, nick, name, emoji, count, value))

#----------------VALUES----------------#
is_dice = True

walk_chanche = {
    "leaf": 80, 
    "water": 40, 
    "mushroom": 35, 
    "apple": 35}

bonus_chanche = {
    "leaf": 70, 
    "water": 40, 
    "mushroom": 30, 
    "apple": 20}

C_TEA = {"leaf": 1, "water": 1}
C_SOUP = {"mushroom": 1, "water": 3}

crafts = {
    "tea": {"ress": C_TEA, "desc": "🍵 Чай - 💧x1, 🍃x1"},
    "soup": {"ress": C_SOUP, "desc": "🍲 Суп - 🍄‍🟫x1, 💧x3"}}

name_to_id = {
    "листья": "leaf",
    "вода": "water",
    "гриб": "mushroom",
    "яблоко": "apple",
    "ящик": "box",
    "корзинка": "basket",
    "ведро": "bucket",
    "магнит": "magnet",
    "спаннер": "spanner",
    "камень": "stone",
    "ракушка": "shell",
    "камыш": "reed",
    "льдинка": "ice",
    "реликвия": "relic",
    "рыба": "fish",
    "чай": "tea",
    "суп": "soup",
    "сок": "juice",
    "венок": "crown",
    "наживка": "bait",
    "салат": "salad",
    "морковка": "carrot"}
