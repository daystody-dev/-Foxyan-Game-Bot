"""Small deterministic rules for added care, crafting, and reward systems."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Recipe:
    result_id: str
    name: str
    emoji: str
    ingredients: dict[str, int]


FOOD_EFFECTS = {
    "apple": (20, 0, 5),
    "juice": (30, 5, 5),
    "soup": (40, 10, 10),
    "tea": (0, 15, 10),
}

RECIPES = {
    "tea": Recipe("tea", "чай", "🍵", {"leaf": 1, "water": 1}),
    "soup": Recipe("soup", "суп", "🍲", {"mushroom": 1, "water": 3}),
    "juice": Recipe("juice", "сок", "🧃", {"apple": 1, "water": 1}),
    "crown": Recipe("crown", "венок", "💐", {"flower": 2, "leaf": 1}),
    "bait": Recipe("bait", "наживка", "🪱", {"mushroom": 1, "leaf": 1}),
    "salad": Recipe("salad", "лесной салат", "🥗", {"apple": 1, "flower": 1, "mushroom": 1}),
}


def daily_reward(streak: int) -> int:
    if streak < 1:
        raise ValueError("streak must be positive")
    return min(25 + 5 * streak, 150)


def care_play(mood: int, energy: int) -> tuple[int, int] | None:
    if energy < 10 or mood >= 100:
        return None
    return min(100, mood + 15), energy - 10


def fishing_catch(roll: int) -> tuple[int, int]:
    if not 0 <= roll < 16:
        raise ValueError("roll must be 0..15")
    return (3, 20) if roll == 0 else (1 + roll % 3, 5 + roll)


def care_clean(cleanliness: int) -> int | None:
    if cleanliness >= 100:
        return None
    return min(100, cleanliness + 20)
