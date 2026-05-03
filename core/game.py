import sys
import time
from typing import Optional

from core.events import event_bus, GameEvent, EventType
from core.state_manager import StateManager, GameState


class Game:
    def __init__(self):
        self.is_running = False
        self.delta_time = 0.0
        self.last_time = 0.0
        
        self.state_manager = StateManager(self)
        self.player = None
        self.current_floor = 1
        self.current_room = None
        self.combat_system = None
        
        self._register_states()
        self._setup_event_listeners()
    
    def _register_states(self):
        from ui.states import (
            MenuState, DungeonState, CombatState, InventoryState,
            CodeEditorState, GameOverState, VictoryState
        )
        
        self.state_manager.register_state(GameState.MENU, MenuState)
        self.state_manager.register_state(GameState.DUNGEON, DungeonState)
        self.state_manager.register_state(GameState.COMBAT, CombatState)
        self.state_manager.register_state(GameState.INVENTORY, InventoryState)
        self.state_manager.register_state(GameState.CODE_EDITOR, CodeEditorState)
        self.state_manager.register_state(GameState.GAME_OVER, GameOverState)
        self.state_manager.register_state(GameState.VICTORY, VictoryState)
    
    def _setup_event_listeners(self):
        event_bus.subscribe(EventType.PLAYER_DAMAGED, self._on_player_damaged)
        event_bus.subscribe(EventType.ENEMY_KILLED, self._on_enemy_killed)
        event_bus.subscribe(EventType.COMBAT_ENDED, self._on_combat_ended)
        event_bus.subscribe(EventType.FLOOR_COMPLETED, self._on_floor_completed)
    
    def _on_player_damaged(self, event: GameEvent):
        player = event.data.get("player")
        if player and player.health <= 0:
            self.game_over()
    
    def _on_enemy_killed(self, event: GameEvent):
        enemy = event.data.get("enemy")
        player = event.data.get("player")
        if enemy and player:
            exp = enemy.experience_value
            player.gain_experience(exp)
            print(f"\n获得 {exp} 经验值！")
    
    def _on_combat_ended(self, event: GameEvent):
        victory = event.data.get("victory", False)
        if victory:
            from systems.item_system import ItemSystem
            from config.settings import GameSettings
            import random
            
            if random.random() < GameSettings.ITEM_DROP_CHANCE:
                item = ItemSystem.generate_random_item(self.current_floor)
                if item:
                    self.player.inventory.add_item(item)
                    print(f"\n掉落物品: {item.name}")
        
        self.state_manager.change_state(GameState.DUNGEON)
    
    def _on_floor_completed(self, event: GameEvent):
        self.current_floor += 1
        if self.current_floor > 10:
            self.victory()
        else:
            print(f"\n进入第 {self.current_floor} 层地牢！")
    
    def start(self):
        from entities.player import Player
        from systems.combat_system import CombatSystem
        
        self.player = Player("代码炼金术师")
        self.combat_system = CombatSystem(self.player)
        self.current_floor = 1
        
        self.is_running = True
        self.last_time = time.time()
        
        self.state_manager.change_state(GameState.MENU)
        
        self._game_loop()
    
    def _game_loop(self):
        while self.is_running:
            current_time = time.time()
            self.delta_time = current_time - self.last_time
            self.last_time = current_time
            
            current_state = self.state_manager.get_current_state()
            if current_state:
                current_state.update(self.delta_time)
                current_state.render()
                
                try:
                    user_input = self._get_input()
                    if user_input is not None:
                        current_state.handle_input(user_input)
                except EOFError:
                    pass
            
            time.sleep(0.05)
    
    def _get_input(self):
        try:
            return input("> ").strip()
        except KeyboardInterrupt:
            self.quit()
            return None
    
    def quit(self):
        print("\n正在退出游戏...")
        self.is_running = False
        sys.exit(0)
    
    def game_over(self):
        self.state_manager.change_state(GameState.GAME_OVER)
    
    def victory(self):
        self.state_manager.change_state(GameState.VICTORY)
