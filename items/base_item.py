from enum import Enum
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass, field

from core.code_sandbox import CodeFeature


class ItemRarity(Enum):
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"


RARITY_COLORS = {
    ItemRarity.COMMON: "\033[0m",
    ItemRarity.UNCOMMON: "\033[32m",
    ItemRarity.RARE: "\033[34m",
    ItemRarity.EPIC: "\033[35m",
    ItemRarity.LEGENDARY: "\033[33m",
}

RARITY_NAMES = {
    ItemRarity.COMMON: "普通",
    ItemRarity.UNCOMMON: "优秀",
    ItemRarity.RARE: "稀有",
    ItemRarity.EPIC: "史诗",
    ItemRarity.LEGENDARY: "传说",
}


class ItemType(Enum):
    CODE_WEAPON = "code_weapon"
    CODE_DEFENSE = "code_defense"
    CODE_UTILITY = "code_utility"
    DECORATOR = "decorator"
    CONSUMABLE = "consumable"
    SOUL_FRAGMENT = "soul_fragment"


@dataclass
class ItemStats:
    damage: int = 0
    defense: int = 0
    health: int = 0
    mana: int = 0
    damage_multiplier: float = 1.0
    defense_multiplier: float = 1.0
    speed_bonus: float = 0.0
    critical_chance: float = 0.0
    code_features: List[CodeFeature] = field(default_factory=list)
    complexity_reduction: str = None
    special_effect: str = None


class Item:
    def __init__(self, item_id: str, name: str, description: str,
                 item_type: ItemType, rarity: ItemRarity,
                 stats: ItemStats = None):
        self.id = item_id
        self.name = name
        self.description = description
        self.type = item_type
        self.rarity = rarity
        self.stats = stats or ItemStats()
        self.is_equipped = False
    
    def get_colored_name(self) -> str:
        color = RARITY_COLORS.get(self.rarity, "\033[0m")
        reset = "\033[0m"
        return f"{color}{self.name}{reset}"
    
    def get_rarity_name(self) -> str:
        return RARITY_NAMES.get(self.rarity, "未知")
    
    def __str__(self) -> str:
        return f"[{self.get_rarity_name()}] {self.name}"
