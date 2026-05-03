#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
代码炼金术师 (Code Alchemist)
一款 Roguelike 地牢探险游戏

核心玩法：
- 代码即装备：捡到的不是宝剑，而是 def slash(): 函数片段
- 装饰器优化：喝下的不是药水，而是 @decorator 时间复杂度优化
- 反制护盾：怪物有专门吞噬递归的"栈溢出兽"等
"""

import sys
import os


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    try:
        from core.game import Game
        game = Game()
        game.start()
    except KeyboardInterrupt:
        print("\n\n游戏已退出。")
        sys.exit(0)
    except Exception as e:
        print(f"\n游戏发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
