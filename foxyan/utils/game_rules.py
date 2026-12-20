"""Pure game rules that can be tested without Telegram or PostgreSQL."""


def parse_bet(text: str | None) -> tuple[int, int] | None:
    """Return (face, stake) for a valid dice command, otherwise None."""
    parts = (text or "").split()
    if len(parts) != 3:
        return None
    try:
        face, stake = int(parts[1]), int(parts[2])
    except ValueError:
        return None
    if not 1 <= face <= 6 or stake <= 0:
        return None
    return face, stake


def dice_payout(face: int, stake: int) -> int:
    if not 1 <= face <= 6 or stake <= 0:
        raise ValueError("face must be 1..6 and stake must be positive")
    return int(stake * (1.0 + face * 0.2))
