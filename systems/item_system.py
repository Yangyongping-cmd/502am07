import random
from typing import Dict, Any, Optional, List, Type
from dataclasses import dataclass

from items.base_item import Item, ItemType, ItemRarity, ItemStats
from items.code_items import CodeWeapon, CodeDefense, CodeUtility
from items.decorators import DecoratorItem, ConsumableItem
from core.code_sandbox import CodeFeature


PRESET_WEAPONS = [
    {
        "id": "slash_basic",
        "name": "基础斩击",
        "description": "一个简单的循环攻击函数",
        "rarity": ItemRarity.COMMON,
        "code": """
def slash():
    damage = 0
    for i in range(3):
        damage += 5
    return damage
""",
        "function_name": "slash",
        "base_stats": ItemStats(damage=15, critical_chance=0.05),
    },
    {
        "id": "slash_recursive",
        "name": "递归斩",
        "description": "使用递归累加伤害",
        "rarity": ItemRarity.UNCOMMON,
        "code": """
def slash(n=3):
    if n <= 0:
        return 0
    return 7 + slash(n - 1)
""",
        "function_name": "slash",
        "base_stats": ItemStats(damage=21, critical_chance=0.1),
    },
    {
        "id": "quick_sort_strike",
        "name": "快排序斩",
        "description": "分治法思想的高效攻击",
        "rarity": ItemRarity.RARE,
        "code": """
def quick_strike(targets):
    if len(targets) <= 1:
        return targets
    
    pivot = targets[0]
    left = [t for t in targets[1:] if t < pivot]
    right = [t for t in targets[1:] if t >= pivot]
    
    return quick_strike(left) + [pivot] + quick_strike(right)

def attack():
    damage = 0
    for i in range(10):
        quick_strike([3, 1, 4, 1, 5, 9, 2, 6])
        damage += 8
    return damage
""",
        "function_name": "attack",
        "base_stats": ItemStats(damage=80, critical_chance=0.15, damage_multiplier=1.2),
    },
    {
        "id": "decorated_strike",
        "name": "带装饰斩",
        "description": "使用装饰器增强的攻击",
        "rarity": ItemRarity.EPIC,
        "code": """
def critical_hit(func):
    def wrapper():
        base_damage = func()
        import random
        if random.random() < 0.3:
            return base_damage * 2
        return base_damage
    return wrapper

@critical_hit
def slash():
    damage = 0
    for i in range(5):
        damage += 8
    return damage
""",
        "function_name": "slash",
        "base_stats": ItemStats(damage=40, critical_chance=0.3, damage_multiplier=1.5),
    },
    {
        "id": "lambda_storm",
        "name": "Lambda风暴",
        "description": "使用高阶函数和Lambda的强力攻击",
        "rarity": ItemRarity.LEGENDARY,
        "code": """
def lambda_storm():
    numbers = list(range(1, 20))
    doubled = list(map(lambda x: x * 2, numbers))
    filtered = list(filter(lambda x: x % 3 == 0, doubled))
    
    damage = sum(filtered)
    return damage
""",
        "function_name": "lambda_storm",
        "base_stats": ItemStats(damage=120, critical_chance=0.25, damage_multiplier=2.0),
    },
]

PRESET_DEFENSES = [
    {
        "id": "basic_shield",
        "name": "基础护盾",
        "description": "简单的防御函数",
        "rarity": ItemRarity.COMMON,
        "code": """
def shield(damage):
    return max(0, damage - 10)
""",
        "function_name": "shield",
        "base_stats": ItemStats(defense=10),
    },
]

PRESET_DECORATORS = [
    {
        "id": "optimize_linear",
        "name": "线性优化器",
        "description": "将O(n²)复杂度优化为O(n)",
        "rarity": ItemRarity.RARE,
        "code": """
def optimize_linear(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
""",
        "target_features": [CodeFeature.ITERATION, CodeFeature.LIST_COMPREHENSION],
        "complexity_reduction": {"O(n^2)": "O(n)"},
        "stats": ItemStats(damage_multiplier=1.3),
    },
    {
        "id": "constant_optimizer",
        "name": "常数优化器",
        "description": "将O(n)复杂度优化为O(1)",
        "rarity": ItemRarity.EPIC,
        "code": """
def constant_time(func):
    cached = {}
    def wrapper(*args):
        key = args
        if key not in cached:
            cached[key] = func(*args)
        return cached[key]
    return wrapper
""",
        "target_features": [CodeFeature.ITERATION, CodeFeature.RECURSION],
        "complexity_reduction": {"O(n)": "O(1)"},
        "stats": ItemStats(damage_multiplier=1.5, critical_chance=0.1),
    },
    {
        "id": "recursion_master",
        "name": "递归大师",
        "description": "增强递归函数的威力",
        "rarity": ItemRarity.RARE,
        "code": """
def recursion_boost(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result * 1.5
    return wrapper
""",
        "target_features": [CodeFeature.RECURSION, CodeFeature.RECURSION_AND_ITERATION],
        "complexity_reduction": {},
        "stats": ItemStats(damage_multiplier=1.8),
    },
]

PRESET_CONSUMABLES = [
    {
        "id": "health_potion",
        "name": "生命值药水",
        "description": "恢复30点生命值",
        "rarity": ItemRarity.COMMON,
        "effect": {"heal": 30, "uses": 1},
        "stats": ItemStats(),
    },
    {
        "id": "mana_potion",
        "name": "法力值药水",
        "description": "恢复25点法力值",
        "rarity": ItemRarity.COMMON,
        "effect": {"mana": 25, "uses": 1},
        "stats": ItemStats(),
    },
    {
        "id": "power_elixir",
        "name": "力量药剂",
        "description": "临时提升攻击力",
        "rarity": ItemRarity.UNCOMMON,
        "effect": {"buff": {"type": "damage", "value": 20, "duration": 5}, "uses": 1},
        "stats": ItemStats(),
    },
]


class ItemSystem:
    _weapon_pool: List[Dict[str, Any]] = PRESET_WEAPONS
    _defense_pool: List[Dict[str, Any]] = PRESET_DEFENSES
    _decorator_pool: List[Dict[str, Any]] = PRESET_DECORATORS
    _consumable_pool: List[Dict[str, Any]] = PRESET_CONSUMABLES
    
    @classmethod
    def generate_random_item(cls, floor_level: int = 1) -> Optional[Item]:
        rarity_weights = cls._get_rarity_weights(floor_level)
        item_type_weights = {
            ItemType.CODE_WEAPON: 0.4,
            ItemType.CODE_DEFENSE: 0.15,
            ItemType.DECORATOR: 0.2,
            ItemType.CONSUMABLE: 0.25,
        }
        
        import random
        
        rand = random.random()
        cumulative = 0.0
        selected_type = None
        for item_type, weight in item_type_weights.items():
            cumulative += weight
            if rand <= cumulative:
                selected_type = item_type
                break
        
        if selected_type is None:
            selected_type = ItemType.CONSUMABLE
        
        return cls._generate_item_of_type(selected_type, floor_level)
    
    @classmethod
    def _get_rarity_weights(cls, floor_level: int) -> Dict[ItemRarity, float]:
        base_weights = {
            ItemRarity.COMMON: 0.5,
            ItemRarity.UNCOMMON: 0.3,
            ItemRarity.RARE: 0.15,
            ItemRarity.EPIC: 0.04,
            ItemRarity.LEGENDARY: 0.01,
        }
        
        floor_multiplier = 1 + (floor_level - 1) * 0.1
        
        adjusted = {}
        for rarity, weight in base_weights.items():
            if rarity in [ItemRarity.EPIC, ItemRarity.LEGENDARY]:
                adjusted[rarity] = weight * floor_multiplier
            else:
                adjusted[rarity] = weight
        
        total = sum(adjusted.values())
        return {k: v / total for k, v in adjusted.items()}
    
    @classmethod
    def _generate_item_of_type(cls, item_type: ItemType, floor_level: int) -> Optional[Item]:
        import random
        
        pool = []
        if item_type == ItemType.CODE_WEAPON:
            pool = cls._weapon_pool
        elif item_type == ItemType.CODE_DEFENSE:
            pool = cls._defense_pool
        elif item_type == ItemType.DECORATOR:
            pool = cls._decorator_pool
        elif item_type == ItemType.CONSUMABLE:
            pool = cls._consumable_pool
        
        if not pool:
            return None
        
        selected = random.choice(pool)
        
        if item_type == ItemType.CODE_WEAPON:
            return CodeWeapon(
                item_id=selected["id"],
                name=selected["name"],
                description=selected["description"],
                rarity=selected["rarity"],
                code_snippet=selected["code"],
                function_name=selected["function_name"],
                stats=ItemStats(
                    damage=int(selected["base_stats"].damage * (1 + floor_level * 0.1)),
                    defense=selected["base_stats"].defense,
                    critical_chance=selected["base_stats"].critical_chance,
                    damage_multiplier=selected["base_stats"].damage_multiplier,
                )
            )
        elif item_type == ItemType.DECORATOR:
            return DecoratorItem(
                item_id=selected["id"],
                name=selected["name"],
                description=selected["description"],
                rarity=selected["rarity"],
                decorator_code=selected["code"],
                target_features=selected.get("target_features", []),
                complexity_reduction=selected.get("complexity_reduction", {}),
                stats=selected["stats"],
            )
        elif item_type == ItemType.CONSUMABLE:
            return ConsumableItem(
                item_id=selected["id"],
                name=selected["name"],
                description=selected["description"],
                rarity=selected["rarity"],
                effect=selected["effect"],
                stats=selected["stats"],
            )
        
        return None
    
    @classmethod
    def get_starter_weapon(cls) -> CodeWeapon:
        return CodeWeapon(
            item_id="starter_slash",
            name="初始斩击",
            description="你的第一个攻击函数",
            rarity=ItemRarity.COMMON,
            code_snippet="""
def slash():
    damage = 0
    for i in range(2):
        damage += 5
    return damage
""",
            function_name="slash",
            stats=ItemStats(damage=10, critical_chance=0.05),
        )
