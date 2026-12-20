"""Progress active daily contracts after successful game actions."""
from datetime import datetime, timezone
from database.db import cursor


def record_contract_action(user_id: int, action: str) -> None:
    day = datetime.now(timezone.utc).date()
    cursor.execute(
        "UPDATE daily_contracts SET progress = LEAST(progress + 1, target) "
        "WHERE user_id = %s AND day = %s AND action = %s AND claimed = FALSE",
        (user_id, day, action),
    )
    cursor.execute(
        "INSERT INTO action_stats (user_id, action, total) VALUES (%s,%s,1) "
        "ON CONFLICT (user_id, action) DO UPDATE SET total = action_stats.total + 1",
        (user_id, action),
    )
