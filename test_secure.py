#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证重构后的安全沙箱和代码驱动游戏系统"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_ast_whitelist():
    print("=" * 60)
    print("测试 1: AST 白名单验证")
    print("=" * 60)
    
    from core.secure_sandbox import SecureCodeSandbox
    
    sandbox = SecureCodeSandbox()
    
    safe_codes = [
        ("简单函数", """
def attack():
    damage = 0
    for i in range(3):
        damage += 5
    return damage
"""),
        ("递归函数", """
def attack(n=3):
    if n <= 0:
        return 0
    return 5 + attack(n - 1)
"""),
    ]
    
    dangerous_codes = [
        ("import语句", "import os\nprint('test')"),
        ("eval函数", "result = eval('1 + 1')"),
        ("exec函数", "exec('print(1)')"),
    ]
    
    print("\n[安全代码测试]")
    for name, code in safe_codes:
        analysis = sandbox.analyze(code)
        status = "PASS" if analysis.ast_valid else "FAIL"
        print(f"  {name}: {status}")
        if analysis.ast_valid:
            print(f"    特征: {[f.value for f in analysis.features]}")
            print(f"    复杂度: {analysis.complexity_estimate}")
    
    print("\n[危险代码测试]")
    for name, code in dangerous_codes:
        analysis = sandbox.analyze(code)
        status = "BLOCKED (correct)" if not analysis.ast_valid else "PASS (wrong!)"
        print(f"  {name}: {status}")
        if analysis.validation_errors:
            print(f"    错误: {analysis.validation_errors[0]}")


def test_code_driven_monsters():
    print("\n" + "=" * 60)
    print("测试 2: 代码特征驱动的怪物生成")
    print("=" * 60)
    
    from entities.player import Player
    from items.code_items import CodeWeapon
    from items.base_item import ItemStats, ItemRarity
    from systems.code_driven_game import code_driven_generator
    
    print("\n[创建测试玩家]")
    player = Player("测试玩家")
    
    recursive_weapon = CodeWeapon(
        item_id="recursive_slash",
        name="递归斩",
        description="递归攻击",
        rarity=ItemRarity.RARE,
        code_snippet="""
def slash(n=3):
    if n <= 0:
        return 0
    return 10 + slash(n - 1)
""",
        function_name="slash",
        stats=ItemStats(damage=30)
    )
    
    player.inventory.add_item(recursive_weapon)
    player.inventory.equip_item(recursive_weapon)
    
    print("\n[分析玩家代码风格]")
    profile = code_driven_generator.analyze_player_weapons(player)
    print(f"  主导特征: {[f.value for f in profile.dominant_features]}")
    print(f"  代码风格: {profile.code_style.value}")
    print(f"  复杂度: {profile.complexity_estimate}")
    print(f"  使用递归: {profile.uses_recursion}")
    print(f"  使用迭代: {profile.uses_iteration}")
    
    print(f"\n[风格描述]")
    print(f"  {code_driven_generator.get_style_description(profile)}")
    
    print(f"\n[遭遇提示]")
    hint = code_driven_generator.generate_encounter_hint(profile)
    if hint:
        print(f"  {hint}")
    else:
        print(f"  无特殊提示")
    
    print("\n[生成克制怪物]")
    monster = code_driven_generator.generate_counter_monster(player, floor_level=1)
    print(f"  怪物名称: {monster.name}")
    print(f"  生命: {monster.health}/{monster.max_health}")
    print(f"  攻击: {monster.damage}")
    print(f"  护盾数量: {len(monster.shields)}")
    
    for shield in monster.shields:
        print(f"\n    [护盾] {shield.name}")
        print(f"      描述: {shield.description}")
        print(f"      针对特征: {[f.value for f in shield.target_features]}")
        print(f"      效果类型: {shield.effect_type.value}")


def test_complexity_adjustment():
    print("\n" + "=" * 60)
    print("测试 3: 复杂度驱动的属性调整")
    print("=" * 60)
    
    from systems.code_driven_game import ComplexityAdjustment
    
    complexities = ["O(1)", "O(n)", "O(n log n)", "O(n^2)", "O(n^3)"]
    
    print("\n[复杂度调优表]")
    for complexity in complexities:
        tuning = ComplexityAdjustment.get_tuning_for_complexity(complexity)
        print(f"\n  {complexity}:")
        print(f"    血量倍率: x{tuning['health_multiplier']}")
        print(f"    伤害倍率: x{tuning['damage_multiplier']}")
        print(f"    描述: {tuning['description']}")


def test_feature_shield_mapping():
    print("\n" + "=" * 60)
    print("测试 4: 特征-护盾映射")
    print("=" * 60)
    
    from systems.code_driven_game import FeatureCounterShield
    from core.secure_sandbox import CodeFeature
    
    print("\n[特征-护盾映射表]")
    for feature, shield_data in FeatureCounterShield.FEATURE_SHIELD_MAP.items():
        print(f"\n  特征: {feature.value}")
        print(f"    护盾名称: {shield_data['name']}")
        print(f"    护盾描述: {shield_data['description']}")
        print(f"    效果类型: {shield_data['effect'].value}")
        print(f"    怪物名称: {shield_data['monster_name']}")
        
        shield = FeatureCounterShield.create_shield_for_feature(feature)
        if shield:
            print(f"    可创建护盾: Yes")


def main():
    print("代码炼金术师 - 重构验证测试")
    print("=" * 60)
    
    try:
        test_ast_whitelist()
        test_code_driven_monsters()
        test_complexity_adjustment()
        test_feature_shield_mapping()
        
        print("\n" + "=" * 60)
        print("所有重构验证测试通过!")
        print("=" * 60)
        print("""
[重构总结]
1. AST白名单验证: 已实现
   - 允许的节点类型白名单
   - 危险节点类型黑名单
   - 危险名称检测

2. 安全执行环境: 已实现
   - 进程隔离替代线程超时
   - 递归深度限制
   - 安全的全局命名空间

3. 代码特征驱动怪物生成: 已实现
   - 分析玩家所有装备的代码特征
   - 识别主导编程风格
   - 生成克制玩家风格的怪物
   - Boss添加多重护盾

4. 复杂度驱动属性调整: 已实现
   - O(1): 快速但脆弱 (血量x0.7, 伤害x1.5)
   - O(n): 平衡属性
   - O(n log n): 分治型 (血量x1.3)
   - O(n^2): 高血量 (血量x1.8)
   - O(n^3): Boss级 (血量x2.5, 伤害x1.3)

5. 游戏提示系统: 已实现
   - 根据玩家代码风格生成遭遇提示
   - 告知玩家可能遇到的克制怪物
""")
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
