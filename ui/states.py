import sys
import os
from typing import Dict, Any, Optional, List

from core.state_manager import State
from core.state_manager import GameState
from ui.game_states import (
    DungeonState, CombatState, InventoryState, CodeEditorState
)


class MenuState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        print("\n" + "=" * 60)
        print("          代码炼金术师 (Code Alchemist)")
        print("=" * 60)
        print("\n一款 Roguelike 地牢探险游戏")
        print("你不直接控制角色移动，而是通过编写 Python 函数定义角色的'灵魂'。")
        print("\n核心机制：")
        print("  • 代码即装备：捡到的不是宝剑，而是 def slash(): 函数片段")
        print("  • 装饰器优化：喝下的不是药水，而是 @decorator 时间复杂度优化")
        print("  • 反制护盾：怪物有专门吞噬递归的'栈溢出兽'等")
        print("\n" + "-" * 60)
        print("\n【主菜单】")
        print("1. 开始新游戏")
        print("2. 查看说明")
        print("3. 退出游戏")
        print("\n请输入选项 (1-3): ", end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip()
        
        if choice == "1":
            print("\n正在初始化游戏...")
            from systems.dungeon_system import DungeonSystem
            self.game.dungeon_system = DungeonSystem()
            self.game.dungeon_system.enter_floor(1)
            self.game.state_manager.change_state(GameState.DUNGEON)
        
        elif choice == "2":
            self._show_help()
        
        elif choice == "3":
            self.game.quit()
        
        else:
            print("\n无效选项，请重新输入。")
    
    def _show_help(self):
        print("\n" + "=" * 60)
        print("          游戏说明")
        print("=" * 60)
        print("""
【游戏背景】
你是一名代码炼金术师，被困在由算法构成的地牢中。
你的武器不是利剑，而是你编写的 Python 代码。

【核心玩法】
1. 代码武器
   • 每个武器都是一个 Python 函数
   • 函数的特征（递归、迭代、装饰器等）影响伤害
   • 复杂度越高，基础伤害倍率越大

2. 反制护盾
   • 怪物有针对特定代码特征的护盾
   • '栈溢出兽'完全免疫递归攻击
   • '循环巨魔'削弱迭代攻击
   • 需要切换不同特征的武器来克制

3. 装饰器系统
   • 装饰器可以优化武器的时间复杂度
   • 例如：将 O(n²) 优化为 O(n)
   • 同时提供伤害加成

4. 灵魂代码
   • 你可以编写 soul_behavior 函数
   • 这个函数定义战斗中选择目标的AI策略
   • 可以根据敌人血量、护盾类型智能选择目标

【操作说明】
地牢模式：
  • m - 查看地图
  • i - 打开背包
  • c - 编辑灵魂代码
  • q - 退出游戏

战斗模式：
  • a - 攻击
  • u - 使用物品
  • w - 切换武器
  • c - 编辑灵魂代码
  • f - 尝试逃跑

物品类型：
  • 代码武器 - 函数作为攻击手段
  • 装饰器 - 优化武器复杂度和伤害
  • 消耗品 - 恢复生命、法力、临时buff

【提示】
• 注意观察怪物的护盾信息，选择克制的武器
• 装饰器可以在战斗中使用，当场优化武器
• 合理编辑灵魂代码可以让战斗更高效
• 每5层会遇到强力Boss
""")
        input("\n按回车返回主菜单...")


class GameOverState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        print("\n" + "=" * 60)
        print("          游戏结束")
        print("=" * 60)
        print(f"""
你的代码炼金术之旅结束了...

角色: {self.game.player.name}
等级: {self.game.player.level}
到达层数: {self.game.current_floor}

最终状态:
  生命: {self.game.player.health}/{self.game.player.max_health}
  法力: {self.game.player.mana}/{self.game.player.max_mana}
""")
        print("""
【菜单】
1. 重新开始
2. 返回主菜单
3. 退出游戏

请输入选项 (1-3): """, end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip()
        
        if choice == "1":
            from entities.player import Player
            from systems.combat_system import CombatSystem
            from systems.dungeon_system import DungeonSystem
            
            self.game.player = Player("代码炼金术师")
            self.game.combat_system = CombatSystem(self.game.player)
            self.game.current_floor = 1
            self.game.dungeon_system = DungeonSystem()
            self.game.dungeon_system.enter_floor(1)
            
            self.game.state_manager.change_state(GameState.DUNGEON)
        
        elif choice == "2":
            self.game.state_manager.change_state(GameState.MENU)
        
        elif choice == "3":
            self.game.quit()
        
        else:
            print("\n无效选项，请重新输入。")


class VictoryState(State):
    def enter(self):
        pass
    
    def exit(self):
        pass
    
    def update(self, dt: float):
        pass
    
    def render(self):
        print("\n" + "=" * 60)
        print("          恭喜通关！")
        print("=" * 60)
        print(f"""
你成功征服了代码地牢！

你是真正的代码炼金术师！

角色: {self.game.player.name}
最终等级: {self.game.player.level}
总层数: 10

最终属性:
  生命: {self.game.player.health}/{self.game.player.max_health}
  法力: {self.game.player.mana}/{self.game.player.max_mana}
  攻击: {self.game.player.effective_damage}
  防御: {self.game.player.effective_defense}
""")
        print("""
【菜单】
1. 再玩一次
2. 返回主菜单
3. 退出游戏

请输入选项 (1-3): """, end="")
    
    def handle_input(self, user_input: str):
        choice = user_input.strip()
        
        if choice == "1":
            from entities.player import Player
            from systems.combat_system import CombatSystem
            from systems.dungeon_system import DungeonSystem
            
            self.game.player = Player("代码炼金术师")
            self.game.combat_system = CombatSystem(self.game.player)
            self.game.current_floor = 1
            self.game.dungeon_system = DungeonSystem()
            self.game.dungeon_system.enter_floor(1)
            
            self.game.state_manager.change_state(GameState.DUNGEON)
        
        elif choice == "2":
            self.game.state_manager.change_state(GameState.MENU)
        
        elif choice == "3":
            self.game.quit()
        
        else:
            print("\n无效选项，请重新输入。")
