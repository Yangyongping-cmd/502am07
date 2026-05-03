from typing import Callable, Dict, List, Any
from dataclasses import dataclass
from enum import Enum


class EventType(Enum):
    PLAYER_DAMAGED = "player_damaged"
    PLAYER_HEALED = "player_healed"
    ENEMY_DAMAGED = "enemy_damaged"
    ENEMY_KILLED = "enemy_killed"
    ITEM_PICKED_UP = "item_picked_up"
    ITEM_EQUIPPED = "item_equipped"
    CODE_EXECUTED = "code_executed"
    COMBAT_STARTED = "combat_started"
    COMBAT_ENDED = "combat_ended"
    LEVEL_UP = "level_up"
    FLOOR_COMPLETED = "floor_completed"


@dataclass
class GameEvent:
    event_type: EventType
    data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.data is None:
            self.data = {}


class EventBus:
    def __init__(self):
        self._listeners: Dict[EventType, List[Callable]] = {}
    
    def subscribe(self, event_type: EventType, listener: Callable) -> None:
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        if listener not in self._listeners[event_type]:
            self._listeners[event_type].append(listener)
    
    def unsubscribe(self, event_type: EventType, listener: Callable) -> None:
        if event_type in self._listeners and listener in self._listeners[event_type]:
            self._listeners[event_type].remove(listener)
    
    def emit(self, event: GameEvent) -> None:
        if event.event_type in self._listeners:
            for listener in self._listeners[event.event_type]:
                try:
                    listener(event)
                except Exception as e:
                    print(f"Error in event listener: {e}")


event_bus = EventBus()
