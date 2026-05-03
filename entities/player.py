from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field

from config.settings import GameSettings
from systems.inventory import Inventory
from items.code_items import CodeWeapon
from items.base_item import ItemStats
from systems.item_system import ItemSystem
from core.code_sandbox import CodeSandbox, CodeAnalysis
from core.events import event_bus, GameEvent, EventType


@dataclass
class SoulCode:
    code: str = ""
    function_name: str = "soul_behavior"
    analysis: Optional[CodeAnalysis] = None
    is_valid: bool = False
    compiled_function: Optional[Callable] = None
    
    DEFAULT_SOUL_CODE = '''
def soul_behavior(player, enemies):
    """
    这是你的灵魂代码，定义角色在战斗中的行为。
    
    参数:
        player: 你的角色信息，包含 health, mana, damage 等属性
        enemies: 敌人列表，每个敌人包含 health, damage, name 等属性
    
    返回:
        攻击目标的索引 (从0开始)，或特殊行动字符串
    """
    target_index = 0
    
    for i, enemy in enumerate(enemies):
        if enemy.health < enemies[target_index].health:
            target_index = i
    
    return target_index
'''
    
    def __post_init__(self):
        if not self.code:
            self.code = self.DEFAULT_SOUL_CODE
        self._analyze()
    
    def _analyze(self):
        from core.code_sandbox import code_sandbox
        try:
            self.analysis = code_sandbox.analyze_code(self.code)
            self.compiled_function = code_sandbox.extract_function(
                self.code, self.function_name
            )
            self.is_valid = self.compiled_function is not None
        except:
            self.is_valid = False
            self.analysis = None
    
    def update_code(self, new_code: str) -> Dict[str, Any]:
        self.code = new_code
        self._analyze()
        
        return {
            "success": self.is_valid,
            "message": "灵魂代码已更新" if self.is_valid else "代码无效，请检查语法",
            "analysis": self.analysis
        }
    
    def execute(self, player: 'Player', enemies: List) -> Any:
        if not self.is_valid or not self.compiled_function:
            return 0
        
        try:
            result = self.compiled_function(player, enemies)
            return result
        except Exception as e:
            print(f"灵魂代码执行错误: {e}")
            return 0


class Player:
    def __init__(self, name: str = "代码炼金术师"):
        self.name = name
        
        self.max_health = GameSettings.MAX_HEALTH
        self.health = self.max_health
        
        self.max_mana = GameSettings.MAX_MANA
        self.mana = self.max_mana
        
        self.level = 1
        self.experience = 0
        self.experience_to_next = GameSettings.BASE_EXPERIENCE_TO_LEVEL
        
        self.base_damage = GameSettings.BASE_DAMAGE
        self.base_defense = GameSettings.BASE_DEFENSE
        
        self.inventory = Inventory()
        self.soul_code = SoulCode()
        
        self.temp_buffs: Dict[str, Dict[str, Any]] = {}
        
        starter_weapon = ItemSystem.get_starter_weapon()
        self.inventory.add_item(starter_weapon)
        self.inventory.equip_item(starter_weapon)
    
    @property
    def total_stats(self) -> Dict[str, Any]:
        inv_stats = self.inventory.get_total_stats()
        
        base = {
            "damage": self.base_damage,
            "defense": self.base_defense,
            "health": self.max_health,
            "mana": self.max_mana,
            "damage_multiplier": 1.0,
            "defense_multiplier": 1.0,
            "critical_chance": 0.0,
        }
        
        base["damage"] += inv_stats.get("damage", 0)
        base["defense"] += inv_stats.get("defense", 0)
        base["health"] += inv_stats.get("health", 0)
        base["mana"] += inv_stats.get("mana", 0)
        base["damage_multiplier"] *= inv_stats.get("damage_multiplier", 1.0)
        base["defense_multiplier"] *= inv_stats.get("defense_multiplier", 1.0)
        base["critical_chance"] += inv_stats.get("critical_chance", 0.0)
        
        if "damage" in self.temp_buffs:
            base["damage"] += self.temp_buffs["damage"]["value"]
        if "defense" in self.temp_buffs:
            base["defense"] += self.temp_buffs["defense"]["value"]
        
        return base
    
    @property
    def effective_damage(self) -> int:
        stats = self.total_stats
        base_damage = int(stats["damage"] * stats["damage_multiplier"])
        return max(1, base_damage)
    
    @property
    def effective_defense(self) -> int:
        stats = self.total_stats
        base_defense = int(stats["defense"] * stats["defense_multiplier"])
        return base_defense
    
    @property
    def critical_chance(self) -> float:
        return self.total_stats.get("critical_chance", 0.0)
    
    @property
    def equipped_weapon(self) -> Optional[CodeWeapon]:
        return self.inventory.equipped_weapon
    
    def take_damage(self, amount: int) -> int:
        actual_damage = max(1, amount - self.effective_defense)
        self.health = max(0, self.health - actual_damage)
        
        event_bus.emit(GameEvent(
            EventType.PLAYER_DAMAGED,
            {"player": self, "damage": actual_damage}
        ))
        
        return actual_damage
    
    def heal(self, amount: int) -> int:
        healed = min(amount, self.max_health - self.health)
        self.health = min(self.max_health, self.health + healed)
        
        event_bus.emit(GameEvent(
            EventType.PLAYER_HEALED,
            {"player": self, "heal_amount": healed}
        ))
        
        return healed
    
    def restore_mana(self, amount: int) -> int:
        restored = min(amount, self.max_mana - self.mana)
        self.mana = min(self.max_mana, self.mana + restored)
        return restored
    
    def use_mana(self, amount: int) -> bool:
        if self.mana >= amount:
            self.mana -= amount
            return True
        return False
    
    def gain_experience(self, amount: int) -> Dict[str, Any]:
        self.experience += amount
        levels_gained = 0
        
        while self.experience >= self.experience_to_next:
            self.experience -= self.experience_to_next
            self.level += 1
            levels_gained += 1
            
            self.max_health += 10
            self.health = self.max_health
            self.max_mana += 5
            self.mana = self.max_mana
            self.base_damage += 2
            self.base_defense += 1
            
            self.experience_to_next = int(
                self.experience_to_next * GameSettings.LEVEL_EXPERIENCE_MULTIPLIER
            )
            
            event_bus.emit(GameEvent(
                EventType.LEVEL_UP,
                {"player": self, "new_level": self.level}
            ))
        
        return {
            "levels_gained": levels_gained,
            "new_level": self.level,
            "current_experience": self.experience,
            "experience_to_next": self.experience_to_next
        }
    
    def update_buffs(self):
        buffs_to_remove = []
        for buff_name, buff_data in self.temp_buffs.items():
            buff_data["duration"] -= 1
            if buff_data["duration"] <= 0:
                buffs_to_remove.append(buff_name)
        
        for buff_name in buffs_to_remove:
            del self.temp_buffs[buff_name]
    
    def execute_weapon_attack(self, context: Dict[str, Any] = None) -> Dict[str, Any]:
        weapon = self.equipped_weapon
        if not weapon:
            return {
                "success": False,
                "message": "没有装备武器",
                "damage": 0
            }
        
        import random
        
        base_damage = self.effective_damage
        
        is_critical = random.random() < self.critical_chance
        if is_critical:
            base_damage = int(base_damage * 2)
        
        result = weapon.execute(context)
        
        if result.success and result.return_value is not None:
            if isinstance(result.return_value, (int, float)):
                bonus_damage = int(result.return_value * 0.1)
                base_damage += bonus_damage
        
        return {
            "success": True,
            "damage": base_damage,
            "is_critical": is_critical,
            "execution_result": result
        }
    
    def choose_target(self, enemies: List) -> int:
        result = self.soul_code.execute(self, enemies)
        
        if isinstance(result, int):
            if 0 <= result < len(enemies):
                return result
        elif isinstance(result, str):
            pass
        
        return 0
    
    def __str__(self) -> str:
        return (
            f"{self.name} (Lv.{self.level})\n"
            f"生命: {self.health}/{self.max_health}\n"
            f"法力: {self.mana}/{self.max_mana}\n"
            f"攻击: {self.effective_damage} | 防御: {self.effective_defense}\n"
            f"经验: {self.experience}/{self.experience_to_next}"
        )
