import random
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum

from core.secure_sandbox import CodeAnalysis, CodeFeature, SecureCodeSandbox
from entities.monster import Monster, MonsterSystem, CounterShield, ShieldEffect


class CodeStyle(Enum):
    ITERATIVE = "iterative"
    RECURSIVE = "recursive"
    FUNCTIONAL = "functional"
    DECORATED = "decorated"
    CONSTANT = "constant"
    MIXED = "mixed"


@dataclass
class PlayerCodeProfile:
    dominant_features: List[CodeFeature] = field(default_factory=list)
    code_style: CodeStyle = CodeStyle.CONSTANT
    complexity_score: float = 1.0
    complexity_estimate: str = "O(1)"
    preferred_loops: int = 0
    uses_recursion: bool = False
    uses_iteration: bool = False
    uses_decorators: bool = False
    uses_lambda: bool = False
    uses_high_order: bool = False
    weapon_analyses: Dict[str, CodeAnalysis] = field(default_factory=dict)
    
    def get_dominant_style(self) -> CodeStyle:
        style_counts = {
            CodeStyle.ITERATIVE: 0,
            CodeStyle.RECURSIVE: 0,
            CodeStyle.FUNCTIONAL: 0,
            CodeStyle.DECORATED: 0,
            CodeStyle.CONSTANT: 0,
        }
        
        for analysis in self.weapon_analyses.values():
            if CodeFeature.RECURSION in analysis.features:
                style_counts[CodeStyle.RECURSIVE] += 1
            if CodeFeature.ITERATION in analysis.features:
                style_counts[CodeStyle.ITERATIVE] += 1
            if CodeFeature.LAMBDA in analysis.features or CodeFeature.BUILTIN_HIGH_ORDER in analysis.features:
                style_counts[CodeStyle.FUNCTIONAL] += 1
            if CodeFeature.DECORATOR in analysis.features:
                style_counts[CodeStyle.DECORATED] += 1
            if CodeFeature.CONSTANT in analysis.features:
                style_counts[CodeStyle.CONSTANT] += 1
        
        max_count = max(style_counts.values())
        if max_count == 0:
            return CodeStyle.CONSTANT
        
        dominant_styles = [s for s, c in style_counts.items() if c == max_count]
        
        if len(dominant_styles) > 1:
            return CodeStyle.MIXED
        
        return dominant_styles[0]


class FeatureCounterShield:
    FEATURE_SHIELD_MAP = {
        CodeFeature.RECURSION: {
            "name": "栈溢出护盾",
            "description": "完全免疫递归攻击",
            "effect": ShieldEffect.IMMUNE,
            "monster_name": "栈溢出兽",
        },
        CodeFeature.ITERATION: {
            "name": "反迭代屏障",
            "description": "大幅削弱迭代攻击",
            "effect": ShieldEffect.REDUCE,
            "effect_value": 0.7,
            "monster_name": "循环巨魔",
        },
        CodeFeature.RECURSION_AND_ITERATION: {
            "name": "算法消解器",
            "description": "削弱混合算法攻击",
            "effect": ShieldEffect.REDUCE,
            "effect_value": 0.5,
            "monster_name": "算法守护者",
        },
        CodeFeature.DECORATOR: {
            "name": "装饰器消解器",
            "description": "完全免疫带装饰器的攻击",
            "effect": ShieldEffect.IMMUNE,
            "monster_name": "装饰器守卫",
        },
        CodeFeature.LAMBDA: {
            "name": "高阶反弹镜",
            "description": "反弹Lambda和高阶函数攻击",
            "effect": ShieldEffect.REFLECT,
            "effect_value": 0.5,
            "monster_name": "Lambda幽灵",
        },
        CodeFeature.BUILTIN_HIGH_ORDER: {
            "name": "高阶反弹镜",
            "description": "反弹高阶函数攻击",
            "effect": ShieldEffect.REFLECT,
            "effect_value": 0.5,
            "monster_name": "Lambda幽灵",
        },
        CodeFeature.LIST_COMPREHENSION: {
            "name": "推导式过滤器",
            "description": "削弱列表推导式攻击",
            "effect": ShieldEffect.REDUCE,
            "effect_value": 0.4,
            "monster_name": "解析精灵",
        },
        CodeFeature.GENERATOR: {
            "name": "生成器陷阱",
            "description": "吸收生成器攻击并恢复生命",
            "effect": ShieldEffect.ABSORB,
            "monster_name": "内存泄漏怪",
        },
        CodeFeature.METACLASS: {
            "name": "元类反噬",
            "description": "对元类攻击强力反击",
            "effect": ShieldEffect.COUNTER,
            "counter_damage": 50,
            "monster_name": "类型恶魔",
        },
        CodeFeature.CLOSURE: {
            "name": "闭包陷阱",
            "description": "完全吸收闭包攻击",
            "effect": ShieldEffect.ABSORB,
            "monster_name": "作用域幽灵",
        },
    }
    
    @classmethod
    def get_shield_for_feature(cls, feature: CodeFeature) -> Optional[Dict[str, Any]]:
        return cls.FEATURE_SHIELD_MAP.get(feature)
    
    @classmethod
    def get_monster_name_for_feature(cls, feature: CodeFeature) -> str:
        shield_data = cls.get_shield_for_feature(feature)
        if shield_data:
            return shield_data.get("monster_name", "未知怪物")
        return "未知怪物"
    
    @classmethod
    def create_shield_for_feature(cls, feature: CodeFeature) -> Optional[CounterShield]:
        shield_data = cls.get_shield_for_feature(feature)
        if not shield_data:
            return None
        
        return CounterShield(
            name=shield_data["name"],
            description=shield_data["description"],
            target_features=[feature],
            effect_type=shield_data["effect"],
            effect_value=shield_data.get("effect_value", 0.0),
            counter_damage=shield_data.get("counter_damage", 0),
        )


class ComplexityAdjustment:
    COMPLEXITY_MONSTER_TUNING = {
        "O(1)": {
            "health_multiplier": 0.7,
            "damage_multiplier": 1.5,
            "description": "快速但脆弱的怪物",
            "special_ability": "快速攻击 - 每回合攻击两次",
        },
        "O(n)": {
            "health_multiplier": 1.0,
            "damage_multiplier": 1.0,
            "description": "平衡型怪物",
            "special_ability": "无特殊能力",
        },
        "O(n log n)": {
            "health_multiplier": 1.3,
            "damage_multiplier": 1.1,
            "description": "分治型怪物",
            "special_ability": "分裂攻击 - 每3回合召唤小怪物",
        },
        "O(n^2)": {
            "health_multiplier": 1.8,
            "damage_multiplier": 0.9,
            "description": "高血量怪物",
            "special_ability": "厚皮 - 减少30%受到伤害",
        },
        "O(n^3)": {
            "health_multiplier": 2.5,
            "damage_multiplier": 1.3,
            "description": "Boss级怪物",
            "special_ability": "立方狂暴 - 血量低于30%时伤害翻倍",
        },
    }
    
    @classmethod
    def get_tuning_for_complexity(cls, complexity: str) -> Dict[str, Any]:
        return cls.COMPLEXITY_MONSTER_TUNING.get(
            complexity,
            cls.COMPLEXITY_MONSTER_TUNING["O(n)"]
        )
    
    @classmethod
    def adjust_monster_by_complexity(cls, monster: Monster, complexity: str, complexity_score: float):
        tuning = cls.get_tuning_for_complexity(complexity)
        
        monster.max_health = int(monster.max_health * tuning["health_multiplier"])
        monster.health = monster.max_health
        monster.damage = int(monster.damage * tuning["damage_multiplier"])
        
        if complexity_score >= 4.0:
            monster.experience_value = int(monster.experience_value * 1.5)
        
        return tuning


class CodeDrivenMonsterGenerator:
    def __init__(self, sandbox: SecureCodeSandbox = None):
        self.sandbox = sandbox or SecureCodeSandbox()
        self.player_profile = PlayerCodeProfile()
    
    def analyze_player_weapons(self, player) -> PlayerCodeProfile:
        profile = PlayerCodeProfile()
        
        from items.code_items import CodeWeapon
        
        inventory = player.inventory
        for item in inventory.items:
            if isinstance(item, CodeWeapon):
                analysis = self.sandbox.analyze(item.code_snippet)
                profile.weapon_analyses[item.id] = analysis
                
                profile.dominant_features.extend(analysis.features)
                
                if analysis.has_recursion:
                    profile.uses_recursion = True
                if analysis.has_iteration:
                    profile.uses_iteration = True
                if analysis.has_decorator:
                    profile.uses_decorators = True
        
        if player.soul_code and player.soul_code.code:
            soul_analysis = self.sandbox.analyze(player.soul_code.code)
            profile.weapon_analyses["soul_code"] = soul_analysis
        
        profile.code_style = profile.get_dominant_style()
        
        if profile.weapon_analyses:
            complexities = [a.complexity_estimate for a in profile.weapon_analyses.values()]
            scores = [a.complexity_score for a in profile.weapon_analyses.values()]
            
            from collections import Counter
            complexity_counts = Counter(complexities)
            profile.complexity_estimate = complexity_counts.most_common(1)[0][0]
            profile.complexity_score = sum(scores) / len(scores)
        
        self.player_profile = profile
        return profile
    
    def generate_counter_monster(self, player, floor_level: int = 1) -> Monster:
        profile = self.analyze_player_weapons(player)
        
        if not profile.dominant_features:
            return MonsterSystem.generate_monster(floor_level)
        
        feature_counts = {}
        for feature in profile.dominant_features:
            feature_counts[feature] = feature_counts.get(feature, 0) + 1
        
        if not feature_counts:
            return MonsterSystem.generate_monster(floor_level)
        
        dominant_feature = max(feature_counts.items(), key=lambda x: x[1])[0]
        
        shield = FeatureCounterShield.create_shield_for_feature(dominant_feature)
        
        monster_name = FeatureCounterShield.get_monster_name_for_feature(dominant_feature)
        
        base_monster = MonsterSystem.generate_monster(floor_level)
        
        if shield:
            existing_shield_names = [s.name for s in base_monster.shields]
            if shield.name not in existing_shield_names:
                base_monster.add_shield(shield)
        
        if dominant_feature in [CodeFeature.RECURSION, CodeFeature.ITERATION]:
            base_monster.health = int(base_monster.health * 1.2)
            base_monster.max_health = base_monster.health
        
        tuning = ComplexityAdjustment.adjust_monster_by_complexity(
            base_monster,
            profile.complexity_estimate,
            profile.complexity_score
        )
        
        return base_monster
    
    def generate_monster_group(self, player, floor_level: int, count: int = 1) -> List[Monster]:
        monsters = []
        
        profile = self.analyze_player_weapons(player)
        
        unique_features = set(profile.dominant_features)
        
        for i in range(count):
            if i == 0 and unique_features:
                monster = self.generate_counter_monster(player, floor_level)
            else:
                monster = MonsterSystem.generate_monster(floor_level)
                
                if unique_features and random.random() < 0.5:
                    feature = random.choice(list(unique_features))
                    shield = FeatureCounterShield.create_shield_for_feature(feature)
                    if shield:
                        monster.add_shield(shield)
            
            monsters.append(monster)
        
        return monsters
    
    def generate_boss(self, player, floor_level: int) -> Monster:
        profile = self.analyze_player_weapons(player)
        
        boss = MonsterSystem.generate_monster(floor_level, is_boss=True)
        
        added_shields = set()
        for feature in profile.dominant_features:
            if feature not in added_shields:
                shield = FeatureCounterShield.create_shield_for_feature(feature)
                if shield:
                    existing_names = [s.name for s in boss.shields]
                    if shield.name not in existing_names:
                        boss.add_shield(shield)
                        added_shields.add(feature)
        
        ComplexityAdjustment.adjust_monster_by_complexity(
            boss,
            profile.complexity_estimate,
            profile.complexity_score
        )
        
        boss.health = int(boss.health * 1.5)
        boss.max_health = boss.health
        boss.damage = int(boss.damage * 1.3)
        
        return boss
    
    def get_style_description(self, profile: PlayerCodeProfile) -> str:
        descriptions = {
            CodeStyle.ITERATIVE: "你偏好迭代式编程风格，使用循环来解决问题。",
            CodeStyle.RECURSIVE: "你偏好递归式编程风格，通过分解问题来解决。",
            CodeStyle.FUNCTIONAL: "你偏好函数式编程风格，使用Lambda和高阶函数。",
            CodeStyle.DECORATED: "你善于使用装饰器来增强代码功能。",
            CodeStyle.CONSTANT: "你的代码风格简洁直接，使用常量表达式。",
            CodeStyle.MIXED: "你使用多种编程风格的组合。",
        }
        return descriptions.get(profile.code_style, "未知的编程风格。")
    
    def generate_encounter_hint(self, profile: PlayerCodeProfile) -> str:
        hints = []
        
        if profile.uses_recursion:
            hints.append("注意：地牢中可能有免疫递归攻击的怪物！")
        
        if profile.uses_iteration:
            hints.append("注意：循环巨魔会削弱你的迭代攻击！")
        
        if profile.uses_decorators:
            hints.append("注意：装饰器守卫会免疫带装饰器的攻击！")
        
        if profile.uses_lambda or profile.uses_high_order:
            hints.append("注意：Lambda幽灵会反弹你的高阶函数攻击！")
        
        if profile.complexity_score >= 4.0:
            hints.append("提示：你的算法复杂度较高，Boss会更强但也会掉落更多经验！")
        
        if not hints:
            hints.append("你的代码风格平衡，准备好面对各种挑战吧！")
        
        return "\n".join(hints)


code_driven_generator = CodeDrivenMonsterGenerator()
