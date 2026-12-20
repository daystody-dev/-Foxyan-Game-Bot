"""Deterministic daily world conditions and biome modifiers."""
from datetime import date
import hashlib

WEATHERS = (
    ("☀️ Ясно", "На лугах чаще попадаются цветы."),
    ("🌧 Дождь", "У ручьёв сегодня больше воды."),
    ("🌫 Туман", "В старых руинах проще заметить реликвии."),
    ("❄️ Мороз", "Снежные поляны щедрее на лёд."),
)


def weather_index(day: date) -> int:
    digest = hashlib.sha256(day.isoformat().encode("ascii")).digest()
    return digest[0] % len(WEATHERS)


def weather_bonus(day: date, biome_index: int, amount: int, coins: int) -> tuple[int, int]:
    weather = weather_index(day)
    favored_biome = (2, 1, 9, 8)[weather]
    if biome_index == favored_biome:
        return amount + 1, coins + 3
    return amount, coins
