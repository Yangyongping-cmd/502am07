#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简单验证测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    print("测试模块导入...")
    
    from core.code_sandbox import CodeSandbox, CodeFeature
    print("  ✓ core.code_sandbox")
    
    from items.base_item import Item, ItemType, ItemRarity, ItemStats
    from items.code_items import CodeWeapon
    from items.decorators import DecoratorItem
    print("  ✓ items")
    
    from entities.player import Player, SoulCode
    from entities.monster import Monster, MonsterSystem, CounterShield, ShieldEffect
    print("  ✓ entities")
    
    from systems.inventory import Inventory
    from systems.item_system import ItemSystem
    from systems.combat_system import CombatSystem, CombatPhase, CombatAction
    from systems.dungeon_system import DungeonSystem, DungeonGenerator, RoomType
    print("  ✓ systems")
    
    from ui.states import MenuState, GameOverState, VictoryState
    from ui.game_states import DungeonState, CombatState, InventoryState, CodeEditorState
    print("  ✓ ui")
    
    print("\n所有模块导入成功！")
    return True


def test_game_creation():
    print("\n测试游戏创建...")
    
    from entities.player import Player
    from systems.combat_system import CombatSystem
    from systems.dungeon_system import DungeonSystem
    
    player = Player("测试玩家")
    print(f"  ✓ 创建玩家: {player.name}")
    print(f"    - 等级: {player.level}")
    print(f"    - 生命: {player.health}/{player.max_health}")
    print(f"    - 装备武器: {player.equipped_weapon.name if player.equipped_weapon else '无'}")
    
    combat = CombatSystem(player)
    print("  ✓ 创建战斗系统")
    
    dungeon = DungeonSystem()
    floor = dungeon.enter_floor(1)
    print(f"  ✓ 创建地牢系统 (第1层)")
    print(f"    - 房间数量: {len(floor.rooms)}")
    
    print("\n游戏创建成功！")
    return True


def test_combat_mechanics():
    print("\n测试战斗机制...")
    
    from entities.player import Player
    from entities.monster import MonsterSystem
    from systems.combat_system import CombatSystem
    
    player = Player("测试玩家")
    monster = MonsterSystem.generate_monster(floor_level=1)
    
    print(f"  ✓ 玩家: {player.name} (攻击: {player.effective_damage})")
    print(f"  ✓ 敌人: {monster.name} (生命: {monster.health})")
    if monster.shields:
        print(f"    护盾: {[s.name for s in monster.shields]}")
    
    weapon = player.equipped_weapon
    if weapon:
        analysis = weapon.get_analysis()
        print(f"  ✓ 武器: {weapon.name}")
        print(f"    特征: {weapon.get_feature_description()}")
        print(f"    复杂度: {analysis.complexity_estimate if analysis else '?'}")
    
    attack_result = player.execute_weapon_attack()
    print(f"  ✓ 攻击测试: 伤害={attack_result.get('damage', 0)}")
    
    print("\n战斗机制测试完成！")
    return True


def main():
    print("=" * 50)
    print("代码炼金术师 - 验证测试")
    print("=" * 50)
    
    try:
        test_imports()
        test_game_creation()
        test_combat_mechanics()
        
        print("\n" + "=" * 50)
        print("所有验证测试通过！")
        print("=" * 50)
        print("\n游戏可以运行！使用以下命令启动：")
        print("  python main.py")
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
