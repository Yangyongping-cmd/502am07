import sys
import os
from typing import Dict, Any, Optional, List

from core.state_manager import State
from core.state_manager import GameState


class DungeonState(State):
    def enter(self):
        self._show_room_entry()
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        player = self.game.player
        room = self.game.dungeon_system.get_current_room()
        available_rooms = self.game.dungeon_system.get_available_rooms()
        
        print("\n" + "=" * 60)
        print(f"          第 {self.game.current_floor} 层地牢")
        print("=" * 60)
        print(f"""
【角色状态】
{player.name} (Lv.{player.level})
  生命: {player.health}/{player.max_health}  |  法力: {player.mana}/{player.max_mana}
  攻击: {player.effective_damage}  |  防御: {player.effective_defense}
  经验: {player.experience}/{player.experience_to_next}
""")
        if room:
            print(f"【当前位置】{room.name}")
            print(f"  描述: {room.description}")
        
        if player.equipped_weapon:
            weapon = player.equipped_weapon
            analysis = weapon.get_analysis()
            print(f"""
【装备武器】{weapon.name}
  基础伤害: {weapon.stats.damage}  |  复杂度: {analysis.complexity_estimate if analysis else '?'}
  特征: {weapon.get_feature_description()}
""")
        
        if available_rooms:
            print("【可前往的房间】")
            for i, r in enumerate(available_rooms):
                print(f"  [{i+1}] {r.get_display_name()}")
        
        print("""
【操作】
  [数字] - 前往对应房间
  m - 查看地图
  i - 打开背包
  c - 编辑灵魂代码
  q - 退出游戏
""")
        print("请输入指令: ", end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip().lower()
        available_rooms = self.game.dungeon_system.get_available_rooms()
        
        if choice.isdigit():
            room_idx = int(choice) - 1
            if 0 <= room_idx < len(available_rooms):
                target_room = available_rooms[room_idx]
                result = self.game.dungeon_system.move_to_room(target_room.room_id)
                
                if result["success"]:
                    self._handle_room_entry()
            else:
                print("\n无效的房间编号！")
        
        elif choice == "m":
            print("\n" + self.game.dungeon_system.get_floor_map())
            input("\n按回车继续...")
        
        elif choice == "i":
            self.game.state_manager.change_state(GameState.INVENTORY)
        
        elif choice == "c":
            self.game.state_manager.change_state(GameState.CODE_EDITOR)
        
        elif choice == "q":
            self.game.quit()
        
        else:
            print("\n无效指令，请重新输入。")
    
    def _show_room_entry(self):
        self._handle_room_entry()
    
    def _handle_room_entry(self):
        result = self.game.dungeon_system.handle_room_entry(self.game.player)
        
        if result["needs_combat"]:
            print(f"\n{result['message']}")
            
            if result.get("code_hint"):
                print(f"\n【代码风格提示】")
                print(f"  {result['code_hint']}")
            
            self.game.combat_system.start_combat(result["enemies"])
            self.game.state_manager.change_state(GameState.COMBAT)
        
        elif result["items"]:
            print(f"\n{result['message']}")
            for item in result["items"]:
                if self.game.player.inventory.add_item(item):
                    print(f"  获得: {item.get_colored_name()}")
                else:
                    print(f"  背包已满，无法获得: {item.name}")
            self.game.dungeon_system.complete_current_room()
        
        elif result["can_rest"]:
            print(f"\n{result['message']}")
            heal_amount = int(self.game.player.max_health * 0.3)
            mana_amount = int(self.game.player.max_mana * 0.3)
            self.game.player.heal(heal_amount)
            self.game.player.restore_mana(mana_amount)
            print(f"  恢复了 {heal_amount} 点生命和 {mana_amount} 点法力！")
        
        elif result["is_exit"]:
            print(f"\n{result['message']}")
            print("\n是否进入下一层？(y/n): ", end="")
            try:
                confirm = input().strip().lower()
                if confirm == "y":
                    self.game.current_floor += 1
                    if self.game.current_floor > 10:
                        self.game.state_manager.change_state(GameState.VICTORY)
                    else:
                        self.game.dungeon_system.enter_floor(self.game.current_floor)
                        print(f"\n进入第 {self.game.current_floor} 层！")
            except:
                pass


class CombatState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        player = self.game.player
        combat = self.game.combat_system
        status = combat.get_combat_status()
        
        print("\n" + "=" * 60)
        print(f"          战斗中 - 回合 {status['turn_count']}")
        print("=" * 60)
        
        print(f"""
【你的状态】
  生命: {status['player_health']}/{status['player_max_health']}
  法力: {status['player_mana']}/{status['player_max_mana']}
  装备武器: {status['equipped_weapon'] or '无'}
""")
        
        print("【敌人】")
        for i, enemy_data in enumerate(status["enemies"]):
            if enemy_data["is_alive"]:
                hp_bar = "█" * int(enemy_data["health"] / enemy_data["max_health"] * 20)
                hp_bar += "░" * (20 - len(hp_bar))
                print(f"""
  [{i+1}] {enemy_data['name']}
      HP: [{hp_bar}] {enemy_data['health']}/{enemy_data['max_health']}""")
                for shield in enemy_data["shields"]:
                    print(f"      护盾: {shield}")
        
        recent_log = combat.log.get_recent(8)
        if recent_log:
            print("\n【战斗日志】")
            for msg in recent_log:
                print(f"  {msg}")
        
        if combat.phase.value == "player_turn":
            print("""
【你的回合】
  a - 攻击
  u - 使用物品
  w - 切换武器
  c - 编辑灵魂代码
  f - 尝试逃跑
""")
            print("请选择行动: ", end="")
        else:
            print("\n【敌人回合 - 按回车继续】", end="")
    
    def handle_input(self, user_input: str):
        from systems.combat_system import CombatAction
        
        combat = self.game.combat_system
        choice = user_input.strip().lower()
        
        if combat.phase.value == "enemy_turn":
            result = combat.execute_enemy_turn()
            if result.get("combat_ended"):
                if not result.get("victory"):
                    self.game.state_manager.change_state(GameState.GAME_OVER)
            return
        
        if choice == "a":
            result = combat.execute_player_action(CombatAction.ATTACK)
            
            if result.get("combat_ended"):
                if result.get("victory"):
                    self.game.dungeon_system.complete_current_room()
                elif result.get("fled"):
                    pass
                else:
                    self.game.state_manager.change_state(GameState.GAME_OVER)
            else:
                enemy_result = combat.execute_enemy_turn()
                if enemy_result.get("combat_ended"):
                    if not enemy_result.get("victory"):
                        self.game.state_manager.change_state(GameState.GAME_OVER)
        
        elif choice == "u":
            self._show_use_item_menu()
        
        elif choice == "w":
            self._show_switch_weapon_menu()
        
        elif choice == "c":
            self.game.state_manager.change_state(GameState.CODE_EDITOR)
        
        elif choice == "f":
            result = combat.execute_player_action(CombatAction.FLEE)
            if result.get("combat_ended"):
                if result.get("fled"):
                    self.game.state_manager.change_state(GameState.DUNGEON)
                elif not result.get("victory"):
                    self.game.state_manager.change_state(GameState.GAME_OVER)
        
        else:
            print("\n无效选项，请重新输入。")
    
    def _show_use_item_menu(self):
        from items.decorators import DecoratorItem, ConsumableItem
        from items.code_items import CodeWeapon
        
        inventory = self.game.player.inventory
        usable_items = [
            item for item in inventory.items 
            if isinstance(item, (ConsumableItem, DecoratorItem))
        ]
        
        if not usable_items:
            print("\n没有可使用的物品！")
            return
        
        print("\n【可使用的物品】")
        for i, item in enumerate(usable_items):
            print(f"  [{i+1}] {item.get_colored_name()} - {item.description}")
        print("  [0] 取消")
        
        try:
            choice = input("\n请选择物品: ").strip()
            if choice == "0":
                return
            
            idx = int(choice) - 1
            if 0 <= idx < len(usable_items):
                from systems.combat_system import CombatAction
                item = usable_items[idx]
                actual_idx = inventory.items.index(item)
                
                result = self.game.combat_system.execute_player_action(
                    CombatAction.USE_ITEM,
                    item_index=actual_idx
                )
                
                if result.get("success"):
                    enemy_result = self.game.combat_system.execute_enemy_turn()
                    if enemy_result.get("combat_ended"):
                        if not enemy_result.get("victory"):
                            self.game.state_manager.change_state(GameState.GAME_OVER)
                else:
                    print(f"\n{result.get('message', '使用失败')}")
            else:
                print("\n无效选择！")
        except ValueError:
            print("\n无效输入！")
    
    def _show_switch_weapon_menu(self):
        from items.code_items import CodeWeapon
        
        inventory = self.game.player.inventory
        weapons = [item for item in inventory.items if isinstance(item, CodeWeapon)]
        
        if len(weapons) <= 1:
            print("\n没有其他武器可切换！")
            return
        
        print("\n【可用武器】")
        for i, weapon in enumerate(weapons):
            equipped_mark = "★ " if weapon.is_equipped else "  "
            analysis = weapon.get_analysis()
            print(f"{equipped_mark}[{i+1}] {weapon.name}")
            print(f"      伤害: {weapon.stats.damage} | 复杂度: {analysis.complexity_estimate if analysis else '?'}")
            print(f"      特征: {weapon.get_feature_description()}")
        print("  [0] 取消")
        
        try:
            choice = input("\n请选择武器: ").strip()
            if choice == "0":
                return
            
            idx = int(choice) - 1
            if 0 <= idx < len(weapons):
                from systems.combat_system import CombatAction
                weapon = weapons[idx]
                actual_idx = inventory.items.index(weapon)
                
                result = self.game.combat_system.execute_player_action(
                    CombatAction.SWITCH_WEAPON,
                    weapon_index=actual_idx
                )
                
                if not result.get("success"):
                    print(f"\n{result.get('message', '切换失败')}")
            else:
                print("\n无效选择！")
        except ValueError:
            print("\n无效输入！")


class InventoryState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        inventory = self.game.player.inventory
        player = self.game.player
        
        print("\n" + "=" * 60)
        print("          背包")
        print("=" * 60)
        print(f"\n物品: {len(inventory)}/{inventory.MAX_ITEMS}")
        
        equipped = inventory.get_equipped_items()
        if any(equipped.values()):
            print("\n【已装备】")
            for slot_name, item in equipped.items():
                if item:
                    print(f"  [{slot_name}] {item.get_colored_name()}")
        
        if inventory.items:
            print("\n【物品列表】")
            for i, item in enumerate(inventory.items):
                equipped_mark = "*" if item.is_equipped else " "
                print(f"  {equipped_mark}[{i+1}] {item.get_colored_name()} ({item.get_rarity_name()})")
                print(f"      描述: {item.description}")
                if hasattr(item, 'get_feature_description') and item.get_analysis():
                    print(f"      特征: {item.get_feature_description()}")
                    print(f"      复杂度: {item.get_analysis().complexity_estimate}")
        else:
            print("\n背包是空的")
        
        total_stats = inventory.get_total_stats()
        print(f"""
【装备加成】
  攻击: +{total_stats['damage']} (x{total_stats['damage_multiplier']:.1f})
  防御: +{total_stats['defense']} (x{total_stats['defense_multiplier']:.1f})
  暴击: {total_stats['critical_chance']*100:.0f}%
""")
        print("""
【操作】
  [数字] - 查看/装备物品
  b - 返回
""")
        print("请输入指令: ", end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip().lower()
        inventory = self.game.player.inventory
        
        if choice == "b":
            if self.game.combat_system and self.game.combat_system.is_active:
                self.game.state_manager.change_state(GameState.COMBAT)
            else:
                self.game.state_manager.change_state(GameState.DUNGEON)
        
        elif choice.isdigit():
            idx = int(choice) - 1
            item = inventory.get_item(idx)
            
            if item:
                print(f"\n【{item.name}】")
                print(f"稀有度: {item.get_rarity_name()}")
                print(f"类型: {item.type.value}")
                print(f"描述: {item.description}")
                
                if hasattr(item, 'stats') and item.stats:
                    print(f"\n属性:")
                    if item.stats.damage > 0:
                        print(f"  攻击: +{item.stats.damage}")
                    if item.stats.defense > 0:
                        print(f"  防御: +{item.stats.defense}")
                    if item.stats.damage_multiplier != 1.0:
                        print(f"  伤害倍率: x{item.stats.damage_multiplier}")
                    if item.stats.critical_chance > 0:
                        print(f"  暴击: +{item.stats.critical_chance*100:.0f}%")
                
                if hasattr(item, 'get_feature_description') and item.get_analysis():
                    print(f"\n代码特征: {item.get_feature_description()}")
                    print(f"时间复杂度: {item.get_analysis().complexity_estimate}")
                
                if hasattr(item, 'get_code_preview'):
                    print(f"\n代码预览:\n{item.get_code_preview()}")
                
                if not item.is_equipped and hasattr(inventory, 'equip_item'):
                    from items.base_item import ItemType
                    if item.type in [ItemType.CODE_WEAPON, ItemType.CODE_DEFENSE, ItemType.CODE_UTILITY]:
                        equip_choice = input("\n是否装备此物品？(y/n): ").strip().lower()
                        if equip_choice == "y":
                            result = inventory.equip_item(item)
                            print(f"\n{result['message']}")
                elif item.is_equipped:
                    unequip_choice = input("\n是否卸下此物品？(y/n): ").strip().lower()
                    if unequip_choice == "y":
                        result = inventory.unequip_item(item)
                        print(f"\n{result['message']}")
                
                input("\n按回车继续...")
            else:
                print("\n无效的物品编号！")
        
        else:
            print("\n无效指令，请重新输入。")


class CodeEditorState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        soul_code = self.game.player.soul_code
        
        print("\n" + "=" * 60)
        print("          灵魂代码编辑器")
        print("=" * 60)
        print("""
在这里编写你的灵魂代码，定义角色在战斗中的行为。

soul_behavior(player, enemies) 函数:
  参数:
    player - 你的角色信息
    enemies - 敌人列表
  
  返回:
    目标敌人的索引 (从0开始)

当前代码状态: {}
""".format("✓ 有效" if soul_code.is_valid else "✗ 无效"))
        
        print("\n【当前代码】")
        print("-" * 60)
        lines = soul_code.code.split('\n')
        for i, line in enumerate(lines):
            print(f"{i+1:3d} | {line}")
        print("-" * 60)
        
        if soul_code.analysis:
            print(f"\n【代码分析】")
            print(f"  行数: {soul_code.analysis.line_count}")
            if soul_code.analysis.features:
                print(f"  特征: {[f.value for f in soul_code.analysis.features]}")
        
        print("""
【操作】
  e - 编辑代码 (输入多行，空行结束)
  r - 重置为默认代码
  b - 返回
""")
        print("请输入指令: ", end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip().lower()
        soul_code = self.game.player.soul_code
        
        if choice == "b":
            if self.game.combat_system and self.game.combat_system.is_active:
                self.game.state_manager.change_state(GameState.COMBAT)
            else:
                self.game.state_manager.change_state(GameState.DUNGEON)
        
        elif choice == "e":
            print("\n请输入新的灵魂代码（输入空行结束）:")
            print("-" * 60)
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip() == "" and lines:
                        break
                    lines.append(line)
                except EOFError:
                    break
            
            new_code = '\n'.join(lines)
            if new_code.strip():
                result = soul_code.update_code(new_code)
                print(f"\n{result['message']}")
            else:
                print("\n代码不能为空！")
        
        elif choice == "r":
            result = soul_code.update_code(soul_code.DEFAULT_SOUL_CODE)
            print(f"\n{result['message']}")
        
        else:
            print("\n无效指令，请重新输入。")
