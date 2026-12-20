"""Pure generator for Foxyan's daily contract pool."""
from dataclasses import dataclass
import random

ACTIONS = (
    ("daily", "забрать награду за вход", "🎁"),
    ("home", "улучшить уют норки", "🏡"),
    ("explore", "отправиться в экспедицию", "🧭"),
    ("fish", "выйти на рыбалку", "🎣"),
    ("mine", "добыть руду в шахте", "⛏"),
    ("farm", "собрать урожай", "🌾"),
    ("rest", "восстановить энергию отдыхом", "😴"),
    ("train", "улучшить характеристику", "🏋️"),
    ("walk", "собрать находки на прогулке", "🌿"),
    ("bonus", "забрать ежедневный бонус", "🎁"),
    ("dice", "сыграть в кубик", "🎲"),
    ("shop", "купить вещь в лавке", "🛍"),
    ("hunt", "победить чудовище", "⚔️"),
    ("use", "использовать предмет", "🧺"),
    ("sell", "продать предмет на рынке", "🏷"),
    ("marketbuy", "купить предмет на рынке", "🪙"),
    ("pay", "помочь другу переводом", "🤝"),
    ("gift", "подарить предмет игроку", "🎁"),
    ("inventory", "заглянуть в инвентарь", "🎒"),
    ("name", "обновить имя норки", "🏡"),
)

STORIES = (
    "Лесная тропа", "Записка егеря", "Просьба торговца", "Следы у ручья",
    "Потерянный колокольчик", "Задание совы", "Запах ягод", "Старый указатель",
    "Письмо из норки", "Шёпот дуба", "Сломанная тележка", "Сон лисички",
    "Карта грибника", "Сюрприз у поляны", "Зов колокольчиков", "Тайна пенька",
    "Подарок соседу", "Слова мудрой черепахи", "Праздник в лесу", "Большая просьба",
)

@dataclass(frozen=True)
class Contract:
    code: str
    action: str
    title: str
    target: int
    reward: int


def all_contracts() -> tuple[Contract, ...]:
    """Build a distinct contract for every supported action/story combination."""
    result = []
    for action_index, (action, verb, emoji) in enumerate(ACTIONS):
        for variant, story in enumerate(STORIES):
            target = 1 + variant % 3
            reward = 15 + action_index * 3 + variant * 2
            result.append(Contract(
                code=f"{action}:{variant}", action=action,
                title=f"{emoji} {story}: {verb}", target=target, reward=reward,
            ))
    return tuple(result)


def daily_contracts(user_id: int, day: str, count: int = 3) -> tuple[Contract, ...]:
    """Stable per-player daily selection from the complete 200-contract pool."""
    if not 1 <= count <= len(all_contracts()):
        raise ValueError(f"count must be between 1 and {len(all_contracts())}")
    rng = random.Random(f"foxyan-contracts:{user_id}:{day}")
    return tuple(rng.sample(all_contracts(), count))
