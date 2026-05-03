from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from enum import Enum
import random

from entities.player import Player
from entities.monster import Monster, MonsterSystem
from items.code_items import CodeWeapon
from core.code_sandbox import CodeFeature
from core.events import event_bus, GameEvent, EventType
from config.settings import GameSettings


class CombatPhase(Enum):
    START = "start"
    PLAYER_TURN = "player_turn"
    ENEMY_TURN = "enemy_turn"
    END = "end"


class CombatAction(Enum):
    ATTACK = "attack"
    USE_ITEM = "use_item"
    SWITCH_WEAPON = "switch_weapon"
    EDIT_SOUL_CODE = "edit_soul_code"
    FLEE = "flee"


@dataclass
class CombatLog:
    messages: List[str] = field(default_factory=list)
    
    def add(self, message: str):
        self.messages.append(message)
    
    def add_many(self, messages: List[str]):
        self.messages.extend(messages)
    
    def clear(self):
        self.messages.clear()
    
    def get_recent(self, count: int = 10) -> List[str]:
        return self.messages[-count:]
    
    def __str__(self) -> str:
        return "\n".join(self.messages)


class CombatSystem:
    def __init__(self, player: Player):
        self.player = player
        self.enemies: List[Monster] = []
        self.phase: CombatPhase = CombatPhase.START
        self.turn_count: int = 0
        self.is_active: bool = False
        self.log: CombatLog = CombatLog()
        self.combat_result: Optional[Dict[str, Any]] = None
    
    def start_combat(self, enemies: List[Monster]) -> Dict[str, Any]:
        self.enemies = enemies
        self.phase = CombatPhase.START
        self.turn_count = 0
        self.is_active = True
        self.log.clear()
        self.combat_result = None
        
        self.log.add("=" * 50)
        self.log.add("战斗开始！")
        self.log.add(f"敌人数量: {len(self.enemies)}")
        
        for enemy in self.enemies:
            self.log.add(f"  - {enemy.name} (HP: {enemy.health}/{enemy.max_health})")
            for shield_info in enemy.get_shield_info():
                self.log.add(f"    {shield_info}")
        
        self.log.add("=" * 50)
        
        event_bus.emit(GameEvent(
            EventType.COMBAT_STARTED,
            {"player": self.player, "enemies": self.enemies}
        ))
        
        self.phase = CombatPhase.PLAYER_TURN
        
        return {
            "success": True,
            "message": "战斗已开始",
            "enemies": self.enemies
        }
    
    def get_player_actions(self) -> List[CombatAction]:
        actions = [CombatAction.ATTACK]
        
        if self.player.inventory.list_items():
            actions.append(CombatAction.USE_ITEM)
        
        if len(self.player.inventory.list_items()) > 1:
            actions.append(CombatAction.SWITCH_WEAPON)
        
        actions.append(CombatAction.EDIT_SOUL_CODE)
        actions.append(CombatAction.FLEE)
        
        return actions
    
    def execute_player_action(self, action: CombatAction, **kwargs) -> Dict[str, Any]:
        if not self.is_active or self.phase != CombatPhase.PLAYER_TURN:
            return {
                "success": False,
                "message": "现在不是玩家回合"
            }
        
        result = {"success": False, "message": ""}
        
        if action == CombatAction.ATTACK:
            result = self._execute_attack()
        
        elif action == CombatAction.USE_ITEM:
            item_index = kwargs.get("item_index")
            if item_index is not None:
                result = self._use_item(item_index)
            else:
                result = {"success": False, "message": "请指定要使用的物品"}
        
        elif action == CombatAction.SWITCH_WEAPON:
            weapon_index = kwargs.get("weapon_index")
            if weapon_index is not None:
                result = self._switch_weapon(weapon_index)
            else:
                result = {"success": False, "message": "请指定要装备的武器"}
        
        elif action == CombatAction.FLEE:
            result = self._attempt_flee()
        
        elif action == CombatAction.EDIT_SOUL_CODE:
            result = {"success": True, "message": "进入代码编辑器", "open_editor": True}
        
        if result.get("success") and action in [CombatAction.ATTACK, CombatAction.USE_ITEM, CombatAction.FLEE]:
            if result.get("combat_ended"):
                self._end_combat(result.get("victory", False))
            else:
                self.phase = CombatPhase.ENEMY_TURN
        
        return result
    
    def _execute_attack(self) -> Dict[str, Any]:
        weapon = self.player.equipped_weapon
        if not weapon:
            return {
                "success": False,
                "message": "没有装备武器！"
            }
        
        alive_enemies = [e for e in self.enemies if e.is_alive]
        if not alive_enemies:
            return {
                "success": True,
                "message": "所有敌人已被击败",
                "combat_ended": True,
                "victory": True
            }
        
        target_idx = self.player.choose_target(alive_enemies)
        if target_idx >= len(alive_enemies):
            target_idx = 0
        
        target = alive_enemies[target_idx]
        
        attack_result = self.player.execute_weapon_attack()
        base_damage = attack_result["damage"]
        is_critical = attack_result.get("is_critical", False)
        
        weapon_features = []
        if weapon.get_analysis():
            weapon_features = weapon.get_analysis().features
        
        crit_text = " (暴击!)" if is_critical else ""
        self.log.add(f"\n你使用 {weapon.name} 攻击 {target.name}{crit_text}")
        self.log.add(f"  基础伤害: {base_damage}")
        self.log.add(f"  代码特征: {[f.value for f in weapon_features]}")
        
        damage_result = target.take_damage(base_damage, weapon_features)
        
        for msg in damage_result["messages"]:
            self.log.add(f"  {msg}")
        
        actual_damage = damage_result["damage_taken"]
        counter_damage = damage_result["counter_damage"]
        
        if actual_damage > 0:
            self.log.add(f"  {target.name} 受到 {actual_damage} 点伤害")
        
        if counter_damage > 0:
            self.player.take_damage(counter_damage)
            self.log.add(f"  你受到 {counter_damage} 点反击伤害")
        
        event_bus.emit(GameEvent(
            EventType.ENEMY_DAMAGED,
            {
                "enemy": target,
                "damage": actual_damage,
                "player": self.player
            }
        ))
        
        if damage_result["killed"]:
            event_bus.emit(GameEvent(
                EventType.ENEMY_KILLED,
                {
                    "enemy": target,
                    "player": self.player,
                    "experience": target.experience_value
                }
            ))
        
        if self.player.health <= 0:
            return {
                "success": True,
                "message": "你被击败了",
                "combat_ended": True,
                "victory": False
            }
        
        alive_enemies = [e for e in self.enemies if e.is_alive]
        if not alive_enemies:
            return {
                "success": True,
                "message": "所有敌人已被击败",
                "combat_ended": True,
                "victory": True
            }
        
        return {
            "success": True,
            "message": "攻击完成",
            "combat_ended": False
        }
    
    def _use_item(self, item_index: int) -> Dict[str, Any]:
        from items.decorators import DecoratorItem, ConsumableItem
        from items.code_items import CodeWeapon
        
        item = self.player.inventory.get_item(item_index)
        if not item:
            return {
                "success": False,
                "message": "物品不存在"
            }
        
        if isinstance(item, ConsumableItem):
            use_result = item.use(self.player)
            if use_result["success"]:
                for msg in use_result["messages"]:
                    self.log.add(f"  使用 {item.name}: {msg}")
                if use_result["uses_remaining"] <= 0:
                    self.player.inventory.remove_item(item)
            else:
                return use_result
        
        elif isinstance(item, DecoratorItem):
            weapon = self.player.equipped_weapon
            if weapon:
                apply_result = item.apply_to(weapon)
                if apply_result["success"]:
                    self.log.add(f"  应用装饰器 {item.name}: {apply_result['message']}")
                    if apply_result.get("transformation"):
                        self.log.add(f"  复杂度变化: {apply_result['original_complexity']} → {apply_result['new_complexity']}")
                    self.player.inventory.remove_item(item)
                else:
                    return {
                        "success": False,
                        "message": apply_result["message"]
                    }
            else:
                return {
                    "success": False,
                    "message": "请先装备武器再使用装饰器"
                }
        
        else:
            return {
                "success": False,
                "message": "该物品无法在战斗中使用"
            }
        
        return {
            "success": True,
            "message": f"使用了 {item.name}",
            "combat_ended": False
        }
    
    def _switch_weapon(self, weapon_index: int) -> Dict[str, Any]:
        from items.code_items import CodeWeapon
        
        weapons = self.player.inventory.list_items()
        available_weapons = [w for w in weapons if isinstance(w, CodeWeapon)]
        
        if weapon_index < 0 or weapon_index >= len(available_weapons):
            return {
                "success": False,
                "message": "无效的武器索引"
            }
        
        new_weapon = available_weapons[weapon_index]
        
        if new_weapon.is_equipped:
            return {
                "success": False,
                "message": "该武器已经装备"
            }
        
        self.player.inventory.equip_item(new_weapon)
        self.log.add(f"  切换武器为: {new_weapon.name}")
        
        analysis = new_weapon.get_analysis()
        if analysis:
            self.log.add(f"    复杂度: {analysis.complexity_estimate}")
            self.log.add(f"    特征: {new_weapon.get_feature_description()}")
        
        return {
            "success": True,
            "message": f"已装备 {new_weapon.name}",
            "combat_ended": False
        }
    
    def _attempt_flee(self) -> Dict[str, Any]:
        flee_chance = 0.3
        
        if random.random() < flee_chance:
            self.log.add("  你成功逃跑了！")
            return {
                "success": True,
                "message": "成功逃跑",
                "combat_ended": True,
                "victory": False,
                "fled": True
            }
        else:
            self.log.add("  逃跑失败！")
            return {
                "success": True,
                "message": "逃跑失败",
                "combat_ended": False
            }
    
    def execute_enemy_turn(self) -> Dict[str, Any]:
        if not self.is_active or self.phase != CombatPhase.ENEMY_TURN:
            return {
                "success": False,
                "message": "现在不是敌人回合"
            }
        
        self.log.add("\n--- 敌人回合 ---")
        
        alive_enemies = [e for e in self.enemies if e.is_alive]
        
        for enemy in alive_enemies:
            if self.player.health <= 0:
                break
            
            damage = enemy.attack(self.player)
            actual_damage = self.player.take_damage(damage)
            
            self.log.add(f"  {enemy.name} 攻击你，造成 {actual_damage} 点伤害")
            
            if self.player.health <= 0:
                self.log.add("  你被击败了！")
                break
        
        self.turn_count += 1
        self.player.update_buffs()
        
        if self.player.health <= 0:
            self._end_combat(False)
            return {
                "success": True,
                "message": "战斗结束 - 你被击败了",
                "combat_ended": True,
                "victory": False
            }
        
        self.phase = CombatPhase.PLAYER_TURN
        
        return {
            "success": True,
            "message": "敌人回合结束",
            "combat_ended": False
        }
    
    def _end_combat(self, victory: bool):
        self.is_active = False
        self.phase = CombatPhase.END
        self.combat_result = {
            "victory": victory,
            "turn_count": self.turn_count
        }
        
        self.log.add("\n" + "=" * 50)
        if victory:
            self.log.add("战斗胜利！")
        else:
            self.log.add("战斗失败...")
        self.log.add(f"回合数: {self.turn_count}")
        self.log.add("=" * 50)
        
        event_bus.emit(GameEvent(
            EventType.COMBAT_ENDED,
            {
                "player": self.player,
                "victory": victory,
                "turn_count": self.turn_count
            }
        ))
    
    def get_combat_status(self) -> Dict[str, Any]:
        alive_enemies = [e for e in self.enemies if e.is_alive]
        
        return {
            "is_active": self.is_active,
            "phase": self.phase.value if self.phase else None,
            "turn_count": self.turn_count,
            "player_health": self.player.health,
            "player_max_health": self.player.max_health,
            "player_mana": self.player.mana,
            "player_max_mana": self.player.max_mana,
            "enemies_alive": len(alive_enemies),
            "enemies": [
                {
                    "name": e.name,
                    "health": e.health,
                    "max_health": e.max_health,
                    "is_alive": e.is_alive,
                    "shields": e.get_shield_info()
                }
                for e in self.enemies
            ],
            "equipped_weapon": self.player.equipped_weapon.name if self.player.equipped_weapon else None,
        }
    
    def get_log(self) -> List[str]:
        return self.log.messages.copy()
