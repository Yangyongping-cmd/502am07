class GameSettings:
    MAX_HEALTH = 100
    MAX_MANA = 100
    BASE_DAMAGE = 10
    BASE_DEFENSE = 5
    CODE_EXECUTION_TIMEOUT = 5  # seconds
    MAX_RECURSION_DEPTH = 100
    MAX_LOOP_ITERATIONS = 10000
    
    LEVEL_EXPERIENCE_MULTIPLIER = 1.5
    BASE_EXPERIENCE_TO_LEVEL = 100
    
    ROOMS_PER_FLOOR = 5
    ENEMIES_PER_ROOM_MIN = 1
    ENEMIES_PER_ROOM_MAX = 3
    ITEM_DROP_CHANCE = 0.3

class GameStates:
    MENU = "menu"
    DUNGEON = "dungeon"
    COMBAT = "combat"
    SHOP = "shop"
    INVENTORY = "inventory"
    CODE_EDITOR = "code_editor"
    GAME_OVER = "game_over"
    VICTORY = "victory"

class EventTypes:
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
