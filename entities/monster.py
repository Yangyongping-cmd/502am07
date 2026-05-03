from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import random

from core.code_sandbox import CodeFeature, CodeAnalysis


class ShieldEffect(Enum):
    IMMUNE = "immune"
    REDUCE = "reduce"
    REFLECT = "reflect"
    ABSORB = "absorb"
    COUNTER = "counter"


@dataclass
class CounterShield:
    name: str
    description: str
    target_features: List[CodeFeature]
    effect_type: ShieldEffect
    effect_value: float = 0.0
    counter_damage: int = 0
    
    def can_block(self, attacker_features: List[CodeFeature]) -> bool:
        if not self.target_features:
            return True
        
        for feature in self.target_features:
            if feature in attacker_features:
                return True
        
        return False
    
    def apply_effect(self, incoming_damage: int, attacker_code_features: List[CodeFeature]) -> Dict[str, Any]:
        if not self.can_block(attacker_code_features):
            return {
                "blocked": False,
                "damage_taken": incoming_damage,
                "message": ""
            }
        
        result = {
            "blocked": True,
            "damage_taken": 0,
            "counter_damage": 0,
            "message": "",
            "shield_name": self.name
        }
        
        if self.effect_type == ShieldEffect.IMMUNE:
            result["damage_taken"] = 0
            result["message"] = f"{self.name} 完全免疫了攻击！"
        
        elif self.effect_type == ShieldEffect.REDUCE:
            reduced = int(incoming_damage * (1 - self.effect_value))
            result["damage_taken"] = reduced
            result["message"] = f"{self.name} 减少了 {int(incoming_damage * self.effect_value)} 点伤害！"
        
        elif self.effect_type == ShieldEffect.REFLECT:
            result["damage_taken"] = 0
            result["counter_damage"] = int(incoming_damage * self.effect_value)
            result["message"] = f"{self.name} 反弹了 {result['counter_damage']} 点伤害！"
        
        elif self.effect_type == ShieldEffect.ABSORB:
            result["damage_taken"] = 0
            result["message"] = f"{self.name} 吸收了全部伤害！"
        
        elif self.effect_type == ShieldEffect.COUNTER:
            result["damage_taken"] = incoming_damage
            result["counter_damage"] = self.counter_damage
            result["message"] = f"{self.name} 反击造成 {self.counter_damage} 点伤害！"
        
        return result


PRESET_SHIELDS = [
    {
        "name": "栈溢出护盾",
        "description": "专门吞噬递归函数的护盾",
        "target_features": [CodeFeature.RECURSION, CodeFeature.RECURSION_AND_ITERATION],
        "effect_type": ShieldEffect.IMMUNE,
        "effect_value": 0.0,
        "counter_damage": 0,
    },
    {
        "name": "反迭代屏障",
        "description": "削弱循环和迭代攻击",
        "target_features": [CodeFeature.ITERATION, CodeFeature.LIST_COMPREHENSION, CodeFeature.GENERATOR],
        "effect_type": ShieldEffect.REDUCE,
        "effect_value": 0.7,
        "counter_damage": 0,
    },
    {
        "name": "装饰器消解器",
        "description": "完全免疫带装饰器的攻击",
        "target_features": [CodeFeature.DECORATOR],
        "effect_type": ShieldEffect.IMMUNE,
        "effect_value": 0.0,
        "counter_damage": 0,
    },
    {
        "name": "高阶反弹镜",
        "description": "反弹Lambda和高阶函数攻击",
        "target_features": [CodeFeature.LAMBDA, CodeFeature.BUILTIN_HIGH_ORDER],
        "effect_type": ShieldEffect.REFLECT,
        "effect_value": 0.5,
        "counter_damage": 0,
    },
    {
        "name": "元类反噬",
        "description": "对元类攻击进行强力反击",
        "target_features": [CodeFeature.METACLASS],
        "effect_type": ShieldEffect.COUNTER,
        "effect_value": 0.0,
        "counter_damage": 50,
    },
    {
        "name": "闭包陷阱",
        "description": "吸收闭包攻击并恢复生命",
        "target_features": [CodeFeature.CLOSURE],
        "effect_type": ShieldEffect.ABSORB,
        "effect_value": 0.0,
        "counter_damage": 0,
    },
]


class Monster:
    def __init__(self, name: str, description: str,
                 health: int, max_health: int,
                 damage: int, defense: int,
                 experience_value: int,
                 shields: List[CounterShield] = None,
                 level: int = 1):
        self.name = name
        self.description = description
        self.health = health
        self.max_health = max_health
        self.damage = damage
        self.defense = defense
        self.experience_value = experience_value
        self.shields = shields or []
        self.level = level
        self.is_alive = True
    
    def take_damage(self, amount: int, attacker_features: List[CodeFeature] = None) -> Dict[str, Any]:
        if not self.is_alive:
            return {
                "damage_taken": 0,
                "counter_damage": 0,
                "messages": ["目标已死亡"]
            }
        
        attacker_features = attacker_features or []
        actual_damage = max(1, amount - self.defense)
        messages = []
        total_counter_damage = 0
        
        for shield in self.shields:
            shield_result = shield.apply_effect(actual_damage, attacker_features)
            if shield_result["blocked"]:
                actual_damage = shield_result["damage_taken"]
                total_counter_damage += shield_result.get("counter_damage", 0)
                messages.append(shield_result["message"])
                
                if shield.effect_type == ShieldEffect.IMMUNE:
                    actual_damage = 0
                    break
        
        self.health = max(0, self.health - actual_damage)
        
        if self.health <= 0:
            self.is_alive = False
            messages.append(f"{self.name} 被击败了！")
        
        return {
            "damage_taken": actual_damage,
            "counter_damage": total_counter_damage,
            "messages": messages,
            "killed": not self.is_alive
        }
    
    def attack(self, target) -> int:
        return self.damage
    
    def add_shield(self, shield: CounterShield):
        self.shields.append(shield)
    
    def remove_shield(self, shield_name: str) -> bool:
        for i, shield in enumerate(self.shields):
            if shield.name == shield_name:
                self.shields.pop(i)
                return True
        return False
    
    def get_shield_info(self) -> List[str]:
        if not self.shields:
            return ["无特殊护盾"]
        
        info = []
        for shield in self.shields:
            effect_desc = {
                ShieldEffect.IMMUNE: "完全免疫",
                ShieldEffect.REDUCE: f"减少{int(shield.effect_value*100)}%伤害",
                ShieldEffect.REFLECT: f"反弹{int(shield.effect_value*100)}%伤害",
                ShieldEffect.ABSORB: "完全吸收",
                ShieldEffect.COUNTER: f"反击{shield.counter_damage}点伤害",
            }.get(shield.effect_type, "未知效果")
            
            features = ", ".join([f.value for f in shield.target_features])
            info.append(f"【{shield.name}】{effect_desc} (针对: {features})")
        
        return info
    
    def evolve(self, floor_level: int):
        multiplier = 1 + (floor_level - 1) * 0.2
        
        self.max_health = int(self.max_health * multiplier)
        self.health = self.max_health
        self.damage = int(self.damage * multiplier)
        self.defense = int(self.defense * multiplier)
        self.experience_value = int(self.experience_value * multiplier)
        self.level = floor_level
        
        if floor_level >= 3 and random.random() < 0.3:
            if PRESET_SHIELDS:
                shield_data = random.choice(PRESET_SHIELDS)
                new_shield = CounterShield(**shield_data)
                self.add_shield(new_shield)
    
    def __str__(self) -> str:
        status = "存活" if self.is_alive else "已死亡"
        return (
            f"{self.name} (Lv.{self.level}) [{status}]\n"
            f"生命: {self.health}/{self.max_health}\n"
            f"攻击: {self.damage} | 防御: {self.defense}\n"
            f"护盾: {len(self.shields)}个"
        )


PRESET_MONSTERS = [
    {
        "name": "语法虫",
        "description": "地牢中最基础的怪物，以错误代码为食",
        "health": 30,
        "max_health": 30,
        "damage": 8,
        "defense": 2,
        "experience_value": 20,
        "shields": [],
    },
    {
        "name": "栈溢出兽",
        "description": "强大的递归吞噬者，完全免疫递归攻击",
        "health": 80,
        "max_health": 80,
        "damage": 15,
        "defense": 5,
        "experience_value": 50,
        "shields": [
            {
                "name": "栈溢出护盾",
                "description": "专门吞噬递归函数的护盾",
                "target_features": [CodeFeature.RECURSION, CodeFeature.RECURSION_AND_ITERATION],
                "effect_type": ShieldEffect.IMMUNE,
                "effect_value": 0.0,
                "counter_damage": 0,
            }
        ],
    },
    {
        "name": "循环巨魔",
        "description": "削弱迭代攻击的强大怪物",
        "health": 100,
        "max_health": 100,
        "damage": 18,
        "defense": 8,
        "experience_value": 60,
        "shields": [
            {
                "name": "反迭代屏障",
                "description": "削弱循环和迭代攻击",
                "target_features": [CodeFeature.ITERATION, CodeFeature.LIST_COMPREHENSION, CodeFeature.GENERATOR],
                "effect_type": ShieldEffect.REDUCE,
                "effect_value": 0.7,
                "counter_damage": 0,
            }
        ],
    },
    {
        "name": "装饰器守卫",
        "description": "完全免疫装饰器增强的攻击",
        "health": 60,
        "max_health": 60,
        "damage": 20,
        "defense": 3,
        "experience_value": 45,
        "shields": [
            {
                "name": "装饰器消解器",
                "description": "完全免疫带装饰器的攻击",
                "target_features": [CodeFeature.DECORATOR],
                "effect_type": ShieldEffect.IMMUNE,
                "effect_value": 0.0,
                "counter_damage": 0,
            }
        ],
    },
    {
        "name": "Lambda幽灵",
        "description": "会反弹高阶函数攻击的诡异存在",
        "health": 50,
        "max_health": 50,
        "damage": 25,
        "defense": 2,
        "experience_value": 55,
        "shields": [
            {
                "name": "高阶反弹镜",
                "description": "反弹Lambda和高阶函数攻击",
                "target_features": [CodeFeature.LAMBDA, CodeFeature.BUILTIN_HIGH_ORDER],
                "effect_type": ShieldEffect.REFLECT,
                "effect_value": 0.5,
                "counter_damage": 0,
            }
        ],
    },
    {
        "name": "算法守护者",
        "description": "拥有多重护盾的终极Boss",
        "health": 200,
        "max_health": 200,
        "damage": 30,
        "defense": 15,
        "experience_value": 150,
        "shields": [
            {
                "name": "栈溢出护盾",
                "description": "专门吞噬递归函数的护盾",
                "target_features": [CodeFeature.RECURSION, CodeFeature.RECURSION_AND_ITERATION],
                "effect_type": ShieldEffect.IMMUNE,
                "effect_value": 0.0,
                "counter_damage": 0,
            },
            {
                "name": "反迭代屏障",
                "description": "削弱循环和迭代攻击",
                "target_features": [CodeFeature.ITERATION, CodeFeature.LIST_COMPREHENSION, CodeFeature.GENERATOR],
                "effect_type": ShieldEffect.REDUCE,
                "effect_value": 0.5,
                "counter_damage": 0,
            }
        ],
    },
]


class MonsterSystem:
    @classmethod
    def generate_monster(cls, floor_level: int = 1, is_boss: bool = False) -> Monster:
        import random
        
        if is_boss:
            boss_data = PRESET_MONSTERS[-1].copy()
            monster = cls._create_monster_from_data(boss_data)
        else:
            available_monsters = PRESET_MONSTERS[:-1]
            
            weights = []
            for m in available_monsters:
                shield_count = len(m.get("shields", []))
                if floor_level < 3 and shield_count > 0:
                    weights.append(0.1)
                elif floor_level >= 5 and shield_count > 0:
                    weights.append(1.0)
                else:
                    weights.append(0.5)
            
            total_weight = sum(weights)
            weights = [w / total_weight for w in weights]
            
            r = random.random()
            cumulative = 0.0
            selected_data = available_monsters[0]
            for i, w in enumerate(weights):
                cumulative += w
                if r <= cumulative:
                    selected_data = available_monsters[i]
                    break
            
            monster = cls._create_monster_from_data(selected_data)
        
        monster.evolve(floor_level)
        return monster
    
    @classmethod
    def _create_monster_from_data(cls, data: Dict) -> Monster:
        shields = []
        for shield_data in data.get("shields", []):
            shields.append(CounterShield(**shield_data))
        
        return Monster(
            name=data["name"],
            description=data["description"],
            health=data["health"],
            max_health=data["max_health"],
            damage=data["damage"],
            defense=data["defense"],
            experience_value=data["experience_value"],
            shields=shields,
            level=1
        )
    
    @classmethod
    def generate_monster_group(cls, floor_level: int, count: int) -> List[Monster]:
        monsters = []
        for i in range(count):
            is_boss = (i == count - 1 and count >= 3 and floor_level % 5 == 0)
            monsters.append(cls.generate_monster(floor_level, is_boss))
        return monsters
