from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass

from items.base_item import Item, ItemType, ItemRarity, ItemStats
from core.code_sandbox import CodeFeature


class ComplexityTransformation:
    TRANSFORMATIONS = {
        ("O(n^3)", "O(n^2)"): "立方优化",
        ("O(n^2)", "O(n)"): "平方优化",
        ("O(n)", "O(1)"): "线性优化",
        ("O(n^3)", "O(n)"): "深度优化",
        ("O(n^2)", "O(1)"): "完美优化",
    }
    
    @classmethod
    def get_transformation_name(cls, from_complexity: str, to_complexity: str) -> str:
        key = (from_complexity, to_complexity)
        return cls.TRANSFORMATIONS.get(key, f"{from_complexity} → {to_complexity}")


class DecoratorItem(Item):
    def __init__(self, item_id: str, name: str, description: str,
                 rarity: ItemRarity, decorator_code: str,
                 target_features: List[CodeFeature] = None,
                 complexity_reduction: Dict[str, str] = None,
                 stats: ItemStats = None):
        super().__init__(item_id, name, description, ItemType.DECORATOR, rarity, stats)
        self.decorator_code = decorator_code
        self.target_features = target_features or []
        self.complexity_reduction = complexity_reduction or {}
        self.is_used = False
    
    def can_apply_to(self, code_item) -> bool:
        if not hasattr(code_item, 'get_analysis'):
            return False
        
        analysis = code_item.get_analysis()
        if not analysis:
            return False
        
        if not self.target_features:
            return True
        
        for feature in self.target_features:
            if feature in analysis.features:
                return True
        
        return False
    
    def apply_to(self, code_item) -> Dict[str, Any]:
        if not self.can_apply_to(code_item):
            return {
                "success": False,
                "message": "该装饰器无法应用于此代码物品"
            }
        
        analysis = code_item.get_analysis()
        original_complexity = analysis.complexity_estimate
        new_complexity = original_complexity
        
        if original_complexity in self.complexity_reduction:
            new_complexity = self.complexity_reduction[original_complexity]
            analysis.complexity_estimate = new_complexity
        
        if self.stats.damage_multiplier != 1.0:
            code_item.stats.damage_multiplier *= self.stats.damage_multiplier
        
        if self.stats.critical_chance > 0:
            code_item.stats.critical_chance += self.stats.critical_chance
        
        self.is_used = True
        
        transformation_name = ComplexityTransformation.get_transformation_name(
            original_complexity, new_complexity
        )
        
        return {
            "success": True,
            "message": f"装饰器 {self.name} 已应用！",
            "transformation": transformation_name,
            "original_complexity": original_complexity,
            "new_complexity": new_complexity,
        }
    
    def get_complexity_description(self) -> str:
        if not self.complexity_reduction:
            return "无复杂度优化"
        
        descriptions = []
        for from_c, to_c in self.complexity_reduction.items():
            name = ComplexityTransformation.get_transformation_name(from_c, to_c)
            descriptions.append(f"{from_c} → {to_c} ({name})")
        
        return "\n".join(descriptions)


class ConsumableItem(Item):
    def __init__(self, item_id: str, name: str, description: str,
                 rarity: ItemRarity, effect: Dict[str, Any],
                 stats: ItemStats = None):
        super().__init__(item_id, name, description, ItemType.CONSUMABLE, rarity, stats)
        self.effect = effect
        self.uses_remaining = effect.get("uses", 1)
    
    def use(self, player) -> Dict[str, Any]:
        if self.uses_remaining <= 0:
            return {
                "success": False,
                "message": "物品已用完"
            }
        
        messages = []
        
        if "heal" in self.effect:
            heal_amount = self.effect["heal"]
            player.health = min(player.max_health, player.health + heal_amount)
            messages.append(f"恢复了 {heal_amount} 点生命值")
        
        if "mana" in self.effect:
            mana_amount = self.effect["mana"]
            player.mana = min(player.max_mana, player.mana + mana_amount)
            messages.append(f"恢复了 {mana_amount} 点法力值")
        
        if "buff" in self.effect:
            buff = self.effect["buff"]
            buff_type = buff.get("type")
            duration = buff.get("duration", 10)
            value = buff.get("value", 0)
            
            if buff_type == "damage":
                player.temp_buffs["damage"] = {"value": value, "duration": duration}
                messages.append(f"攻击力提升 {value}，持续 {duration} 回合")
            elif buff_type == "defense":
                player.temp_buffs["defense"] = {"value": value, "duration": duration}
                messages.append(f"防御力提升 {value}，持续 {duration} 回合")
        
        self.uses_remaining -= 1
        
        return {
            "success": True,
            "messages": messages,
            "uses_remaining": self.uses_remaining
        }
