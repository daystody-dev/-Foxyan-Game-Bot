"""Content and pure reward rules for 200 unique fox expeditions."""
from dataclasses import dataclass

BIOMES = (
    ("🌲 Лес", "leaf", "листья", "🍃"),
    ("🏞 Ручей", "water", "вода", "💧"),
    ("🌼 Луг", "flower", "цветок", "🌸"),
    ("🍄 Грибная чаща", "mushroom", "гриб", "🍄‍🟫"),
    ("🍎 Сад", "apple", "яблоко", "🍎"),
    ("🪨 Каменоломня", "stone", "камень", "🪨"),
    ("🌊 Побережье", "shell", "ракушка", "🐚"),
    ("🌫 Болото", "reed", "камыш", "🌾"),
    ("❄️ Снежная поляна", "ice", "льдинка", "🧊"),
    ("🏚 Старые руины", "relic", "обломок реликвии", "🔮"),
)

DISCOVERIES = (
    "забытая тропинка", "птенец просит помощи", "тайник под корнями", "следы незнакомца",
    "мостик через ручей", "поляна светлячков", "старый дорожный знак", "запах свежего хлеба",
    "потерянная карта", "шуршание в кустах", "гнездо над тропой", "волшебный гриб",
    "разбитая телега", "письмо в бутылке", "семейство ежей", "сундук без замка",
    "необычный камень", "песню сверчков", "маленький водопад", "секретную поляну",
)

@dataclass(frozen=True)
class Encounter:
    code: str
    biome: str
    discovery: str
    item_id: str
    item_name: str
    emoji: str
    amount: int
    coins: int


def all_encounters() -> tuple[Encounter, ...]:
    """Ten biomes with twenty distinct discoveries each: 200 encounters."""
    encounters = []
    for biome_index, (biome, item_id, item_name, emoji) in enumerate(BIOMES):
        for discovery_index, discovery in enumerate(DISCOVERIES):
            encounters.append(Encounter(
                code=f"{biome_index}:{discovery_index}", biome=biome,
                discovery=discovery, item_id=item_id, item_name=item_name,
                emoji=emoji, amount=1 + (biome_index + discovery_index) % 3,
                coins=5 + (biome_index * 7 + discovery_index * 3) % 26,
            ))
    return tuple(encounters)


def biome_encounters(biome_index: int) -> tuple[Encounter, ...]:
    if not 0 <= biome_index < len(BIOMES):
        raise ValueError("unknown biome")
    return all_encounters()[biome_index * len(DISCOVERIES):(biome_index + 1) * len(DISCOVERIES)]
