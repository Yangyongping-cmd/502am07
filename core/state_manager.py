from abc import ABC, abstractmethod
from typing import Dict, Type, Optional
from enum import Enum


class GameState(Enum):
    MENU = "menu"
    DUNGEON = "dungeon"
    COMBAT = "combat"
    SHOP = "shop"
    INVENTORY = "inventory"
    CODE_EDITOR = "code_editor"
    GAME_OVER = "game_over"
    VICTORY = "victory"


class State(ABC):
    def __init__(self, game):
        self.game = game
    
    @abstractmethod
    def enter(self):
        pass
    
    @abstractmethod
    def exit(self):
        pass
    
    @abstractmethod
    def update(self, dt: float):
        pass
    
    @abstractmethod
    def handle_input(self, user_input):
        pass
    
    @abstractmethod
    def render(self):
        pass


class StateManager:
    def __init__(self, game):
        self.game = game
        self._states: Dict[GameState, Type[State]] = {}
        self._current_state: Optional[State] = None
        self._previous_state: Optional[State] = None
    
    def register_state(self, state_type: GameState, state_class: Type[State]):
        self._states[state_type] = state_class
    
    def change_state(self, state_type: GameState):
        if self._current_state:
            self._current_state.exit()
            self._previous_state = self._current_state
        
        if state_type in self._states:
            self._current_state = self._states[state_type](self.game)
            self._current_state.enter()
    
    def get_current_state(self) -> Optional[State]:
        return self._current_state
    
    def get_previous_state(self) -> Optional[State]:
        return self._previous_state
    
    def return_to_previous(self):
        if self._previous_state:
            current_type = None
            for st, state_class in self._states.items():
                if isinstance(self._previous_state, state_class):
                    current_type = st
                    break
            
            if current_type:
                self.change_state(current_type)
