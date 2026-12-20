"""Distinct player milestones and first-clear rewards."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Achievement:
    key: str
    action: str
    target: int
    title: str
    description: str
    reward: int


ACHIEVEMENTS = (
    Achievement("first_walk", "walk", 1, "Первые шаги", "Заверши первую прогулку", 25),
    Achievement("forest_regular", "walk", 10, "Лесной житель", "Заверши десять прогулок", 90),
    Achievement("first_expedition", "explore", 1, "Следопыт", "Сходи в первую экспедицию", 30),
    Achievement("five_biomes", "explore", 5, "Картограф", "Исследуй пять мест", 100),
    Achievement("first_catch", "fish", 1, "Рыбак", "Поймай первую рыбу", 25),
    Achievement("deep_miner", "mine", 5, "Глубокая шахта", "Проведи пять добыч", 90),
    Achievement("green_paws", "farm", 3, "Зелёные лапки", "Собери три урожая", 70),
    Achievement("daily_regular", "daily", 7, "Недельная серия", "Забери семь ежедневных наград", 120),
    Achievement("pet_friend", "care_play", 5, "Лучшие друзья", "Поиграй с лисичкой пять раз", 60),
    Achievement("clean_den", "care_clean", 3, "Чистая норка", "Прибери норку трижды", 55),
    Achievement("market_buyer", "marketbuy", 3, "Удачная сделка", "Купи три лота у игроков", 75),
    Achievement("skilled_fox", "train", 5, "Упорная тренировка", "Улучши навыки пять раз", 100),
    Achievement("home_builder", "home", 3, "Хозяин норки", "Улучши дом три раза", 90),
    Achievement("generous_friend", "gift", 5, "Щедрая лапка", "Подари предметы пять раз", 75),
)

BY_KEY = {achievement.key: achievement for achievement in ACHIEVEMENTS}
