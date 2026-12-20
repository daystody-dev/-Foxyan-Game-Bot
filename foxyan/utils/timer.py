from database.db import conn, cursor

async def timer():
    cursor.execute("SELECT user_id, food_time, bonus_time, box_time, walk_time FROM bot_time")
    rows = cursor.fetchall()

    for user_id, food_time, bonus_time, box_time, walk_time in rows:
        cursor.execute("SELECT bonus, location, box_open FROM users WHERE user_id = %s", (user_id,))
        bonus, location, box_open = cursor.fetchone()
        cursor.execute("SELECT food FROM player WHERE user_id = %s", (user_id,))
        food = cursor.fetchone()[0]

        if food > 0:
            if food_time > 0:
                cursor.execute("UPDATE bot_time SET food_time = %s WHERE user_id = %s", (food_time - 1, user_id))
            else:
                cursor.execute("UPDATE player SET food = food - %s WHERE user_id = %s", (1, user_id))
                cursor.execute("UPDATE bot_time SET food_time = %s WHERE user_id = %s", (55, user_id))
        
        if bonus == "false":
            if bonus_time > 0:
                cursor.execute("UPDATE bot_time SET bonus_time = %s WHERE user_id = %s", (bonus_time - 1, user_id))
            else:
                cursor.execute("UPDATE users SET bonus = %s WHERE user_id = %s", ("true", user_id))
                cursor.execute("UPDATE bot_time SET bonus_time = %s WHERE user_id = %s", (86400, user_id))

        if location == "in":
            if walk_time > 0:
                cursor.execute("UPDATE bot_time SET walk_time = %s WHERE user_id = %s", (walk_time - 1, user_id))
            else:
                cursor.execute("UPDATE users SET location = %s WHERE user_id = %s", ("ress", user_id))
                cursor.execute("UPDATE bot_time SET walk_time = %s WHERE user_id = %s", (7200, user_id))