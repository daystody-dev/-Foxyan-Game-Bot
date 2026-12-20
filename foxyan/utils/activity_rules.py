"""Rules for timed resource and pet progression activities."""


def mine_reward(roll: int) -> tuple[str, str, int, int]:
    """Return (item id, item name, emoji, quantity) for a d20 mining roll."""
    if not 1 <= roll <= 20:
        raise ValueError("roll must be 1..20")
    if roll == 20:
        return "relic", "обломок реликвии", "🔮", 2
    if roll >= 15:
        return "stone", "камень", "🪨", 3
    if roll >= 8:
        return "stone", "камень", "🪨", 2
    return "stone", "камень", "🪨", 1


def farm_yield(roll: int) -> int:
    if not 1 <= roll <= 20:
        raise ValueError("roll must be 1..20")
    return 4 if roll >= 19 else 3 if roll >= 12 else 2


def training_cost(current_level: int) -> int:
    if current_level < 0 or current_level >= 20:
        raise ValueError("training level must be between 0 and 19")
    return 25 * (current_level + 1)


def combat_damage(base_damage: int, defense: int) -> int:
    if base_damage < 0 or defense < 0:
        raise ValueError("combat stats cannot be negative")
    return max(0, base_damage - defense)


def home_upgrade_cost(level: int) -> int:
    if level < 1 or level >= 10:
        raise ValueError("home level must be between 1 and 9")
    return level * 100


def rest_energy(energy: int, energy_max: int) -> int:
    return min(energy_max, energy + 25)
