import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")

from core.code_sandbox import CodeSandbox
print('  ✓ core.code_sandbox')

from items.code_items import CodeWeapon
print('  ✓ items.code_items')

from entities.player import Player
print('  ✓ entities.player')

from entities.monster import MonsterSystem
print('  ✓ entities.monster')

from systems.combat_system import CombatSystem
print('  ✓ systems.combat_system')

from systems.dungeon_system import DungeonSystem
print('  ✓ systems.dungeon_system')

print()
print('Creating player...')
player = Player("Test Player")
print(f'  Player: {player.name}')
print(f'  Level: {player.level}')
print(f'  Health: {player.health}/{player.max_health}')
print(f'  Equipped weapon: {player.equipped_weapon.name if player.equipped_weapon else "None"}')

print()
print('Creating dungeon...')
dungeon = DungeonSystem()
floor = dungeon.enter_floor(1)
print(f'  Floor 1 created with {len(floor.rooms)} rooms')

print()
print('Creating combat system...')
combat = CombatSystem(player)
monster = MonsterSystem.generate_monster(floor_level=1)
print(f'  Monster: {monster.name}')
print(f'  Health: {monster.health}/{monster.max_health}')
print(f'  Shields: {len(monster.shields)}')

print()
print('All tests passed!')
print()
print('You can now run the game with:')
print('  python main.py')
