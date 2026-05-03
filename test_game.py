#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试脚本 - 验证游戏核心模块"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_code_sandbox():
    print("=" * 50)
    print("测试 1: 代码沙箱")
    print("=" * 50)
    
    from core.code_sandbox import CodeSandbox, CodeFeature
    
    sandbox = CodeSandbox()
    
    test_cases = [
        ("递归函数", '''
def test_recursion(n=3):
    if n <= 0:
        return 0
    return 5 + test_recursion(n - 1)
'''),
        ("迭代函数", '''
def test_iteration():
    damage = 0
    for i in range(5):
        damage += 3
    return damage
'''),
        ("带装饰器", '''
def boost(func):
    def wrapper():
        return func() * 2
    return wrapper

@boost
def attack():
    return 10
'''),
        ("Lambda和高阶函数", '''
def lambda_attack():
    numbers = list(range(1, 10))
    doubled = list(map(lambda x: x * 2, numbers))
    filtered = list(filter(lambda x: x % 3 == 0, doubled))
    return sum(filtered)
'''),
    ]
    
    for name, code in test_cases:
        print(f"\n测试: {name}")
        analysis = sandbox.analyze_code(code)
        print(f"  特征: {[f.value for f in analysis.features]}")
        print(f"  复杂度: {analysis.complexity_estimate}")
        print(f"  行数: {analysis.line_count}")
        
        result = sandbox.execute(code, function_name=code.split('def ')[1].split('(')[0] if 'def ' in code else None)
        print(f"  执行成功: {result.success}")
        if result.success:
            print(f"  返回值: {result.return_value}")
    
    return True


def test_items():
    print("\n" + "=" * 50)
    print("测试 2: 物品系统")
    print("=" * 50)
    
    from systems.item_system import ItemSystem
    from items.code_items import CodeWeapon
    from items.base_item import ItemRarity
    
    starter = ItemSystem.get_starter_weapon()
    print(f"\n初始武器: {starter.name}")
    print(f"  稀有度: {starter.get_rarity_name()}")
    print(f"  基础伤害: {starter.stats.damage}")
    
    analysis = starter.get_analysis()
    if analysis:
        print(f"  代码特征: {starter.get_feature_description()}")
        print(f"  时间复杂度: {analysis.complexity_estimate}")
    
    print(f"\n代码预览:\n{starter.get_code_preview()}")
    
    print("\n随机物品生成测试:")
    for floor in [1, 3, 5]:
        item = ItemSystem.generate_random_item(floor_level=floor)
        if item:
            print(f"  第{floor}层: {item.get_colored_name()} ({item.get_rarity_name()})")
    
    return True


def test_player():
    print("\n" + "=" * 50)
    print("测试 3: 角色系统")
    print("=" * 50)
    
    from entities.player import Player
    
    player = Player("代码炼金术师")
    print(f"\n角色: {player.name}")
    print(f"  等级: {player.level}")
    print(f"  生命: {player.health}/{player.max_health}")
    print(f"  法力: {player.mana}/{player.max_mana}")
    print(f"  攻击: {player.effective_damage}")
    print(f"  防御: {player.effective_defense}")
    
    if player.equipped_weapon:
        print(f"\n装备武器: {player.equipped_weapon.name}")
    
    print("\n测试灵魂代码:")
    print(f"  代码有效: {player.soul_code.is_valid}")
    print(f"  代码行数: {player.soul_code.analysis.line_count if player.soul_code.analysis else 0}")
    
    print("\n测试伤害和恢复:")
    player.take_damage(20)
    print(f"  承受20点伤害后: {player.health}/{player.max_health}")
    
    player.heal(15)
    print(f"  恢复15点生命后: {player.health}/{player.max_health}")
    
    print("\n测试经验升级:")
    result = player.gain_experience(150)
    print(f"  获得150经验: 升级{result['levels_gained']}次, 当前等级{result['new_level']}")
    
    return True


def test_monsters():
    print("\n" + "=" * 50)
    print("测试 4: 怪物系统")
    print("=" * 50)
    
    from entities.monster import MonsterSystem
    
    for floor in [1, 3, 5]:
        print(f"\n第 {floor} 层怪物:")
        monster = MonsterSystem.generate_monster(floor_level=floor)
        print(f"  名称: {monster.name}")
        print(f"  等级: {monster.level}")
        print(f"  生命: {monster.health}/{monster.max_health}")
        print(f"  攻击: {monster.damage}")
        print(f"  防御: {monster.defense}")
        print(f"  护盾数量: {len(monster.shields)}")
        
        for shield in monster.shields:
            print(f"    - {shield.name}: 针对{[f.value for f in shield.target_features]}")
    
    return True


def test_inventory():
    print("\n" + "=" * 50)
    print("测试 5: 背包系统")
    print("=" * 50)
    
    from systems.inventory import Inventory
    from systems.item_system import ItemSystem
    
    inventory = Inventory()
    print(f"\n背包容量: {inventory.MAX_ITEMS}")
    print(f"当前物品数: {len(inventory)}")
    
    starter = ItemSystem.get_starter_weapon()
    inventory.add_item(starter)
    print(f"\n添加初始武器后: {len(inventory)}件")
    
    result = inventory.equip_item(starter)
    print(f"装备结果: {result['message']}")
    
    total_stats = inventory.get_total_stats()
    print(f"\n装备加成:")
    print(f"  攻击: +{total_stats['damage']} (x{total_stats['damage_multiplier']})")
    print(f"  防御: +{total_stats['defense']} (x{total_stats['defense_multiplier']})")
    
    return True


def main():
    print("代码炼金术师 - 核心模块测试")
    print("=" * 50)
    
    tests = [
        ("代码沙箱", test_code_sandbox),
        ("物品系统", test_items),
        ("角色系统", test_player),
        ("怪物系统", test_monsters),
        ("背包系统", test_inventory),
    ]
    
    all_passed = True
    for name, test_func in tests:
        try:
            test_func()
        except Exception as e:
            print(f"\n测试 {name} 失败: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("所有测试通过！")
    else:
        print("部分测试失败！")
    print("=" * 50)


if __name__ == "__main__":
    main()
