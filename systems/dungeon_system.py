from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import random

from entities.monster import Monster, MonsterSystem
from systems.item_system import ItemSystem
from systems.code_driven_game import code_driven_generator, CodeDrivenMonsterGenerator
from config.settings import GameSettings


class RoomType(Enum):
    EMPTY = "empty"
    COMBAT = "combat"
    TREASURE = "treasure"
    SHOP = "shop"
    REST = "rest"
    EXIT = "exit"
    ELITE = "elite"
    BOSS = "boss"


ROOM_TYPE_NAMES = {
    RoomType.EMPTY: "空房间",
    RoomType.COMBAT: "战斗房间",
    RoomType.TREASURE: "宝藏房间",
    RoomType.SHOP: "商店",
    RoomType.REST: "休息点",
    RoomType.EXIT: "出口",
    RoomType.ELITE: "精英战斗",
    RoomType.BOSS: "Boss房间",
}


@dataclass
class Room:
    room_id: int
    room_type: RoomType
    name: str = ""
    description: str = ""
    is_explored: bool = False
    is_completed: bool = False
    enemies: List[Monster] = field(default_factory=list)
    items: List[Any] = field(default_factory=list)
    connections: List[int] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.name:
            self.name = ROOM_TYPE_NAMES.get(self.room_type, "未知房间")
    
    def get_display_name(self) -> str:
        status = ""
        if self.is_completed:
            status = " ✓"
        elif self.is_explored:
            status = " ○"
        else:
            status = " ?"
        return f"{self.name}{status}"


class DungeonFloor:
    def __init__(self, floor_number: int):
        self.floor_number = floor_number
        self.rooms: Dict[int, Room] = {}
        self.current_room_id: int = 0
        self._next_room_id: int = 0
    
    def add_room(self, room_type: RoomType, name: str = "", description: str = "") -> Room:
        room_id = self._next_room_id
        self._next_room_id += 1
        
        room = Room(
            room_id=room_id,
            room_type=room_type,
            name=name,
            description=description
        )
        
        self.rooms[room_id] = room
        return room
    
    def connect_rooms(self, room1_id: int, room2_id: int):
        if room1_id in self.rooms and room2_id in self.rooms:
            if room2_id not in self.rooms[room1_id].connections:
                self.rooms[room1_id].connections.append(room2_id)
            if room1_id not in self.rooms[room2_id].connections:
                self.rooms[room2_id].connections.append(room1_id)
    
    def get_current_room(self) -> Optional[Room]:
        return self.rooms.get(self.current_room_id)
    
    def get_available_rooms(self) -> List[Room]:
        current = self.get_current_room()
        if not current:
            return []
        
        return [self.rooms[rid] for rid in current.connections if rid in self.rooms]
    
    def move_to_room(self, room_id: int) -> bool:
        current = self.get_current_room()
        if not current:
            return False
        
        if room_id in current.connections and room_id in self.rooms:
            self.current_room_id = room_id
            self.rooms[room_id].is_explored = True
            return True
        
        return False
    
    def get_floor_map(self) -> str:
        lines = [f"=== 第 {self.floor_number} 层地牢 ==="]
        
        for room_id, room in self.rooms.items():
            marker = ">" if room_id == self.current_room_id else " "
            connections = ", ".join(str(c) for c in room.connections)
            lines.append(
                f"{marker} [{room_id}] {room.get_display_name()} "
                f"(连接: {connections if connections else '无'})"
            )
        
        return "\n".join(lines)


class DungeonGenerator:
    @classmethod
    def generate_floor(cls, floor_number: int) -> DungeonFloor:
        floor = DungeonFloor(floor_number)
        
        room_count = GameSettings.ROOMS_PER_FLOOR + floor_number // 3
        
        start_room = floor.add_room(RoomType.EMPTY, "入口", "地牢的入口，空气中弥漫着代码的气息")
        start_room.is_explored = True
        floor.current_room_id = start_room.room_id
        
        previous_room_id = start_room.room_id
        
        for i in range(1, room_count):
            is_last_room = (i == room_count - 1)
            
            if is_last_room:
                if floor_number % 5 == 0:
                    room = floor.add_room(RoomType.BOSS, "Boss房间", "强大的算法守护者在此等候")
                else:
                    room = floor.add_room(RoomType.EXIT, "出口", "通往下一层的传送门")
            else:
                room_type = cls._get_random_room_type(floor_number, i)
                room = floor.add_room(room_type)
                
                if room_type == RoomType.TREASURE:
                    item_count = random.randint(1, 2)
                    for _ in range(item_count):
                        item = ItemSystem.generate_random_item(floor_number)
                        if item:
                            room.items.append(item)
            
            floor.connect_rooms(previous_room_id, room.room_id)
            previous_room_id = room.room_id
            
            if random.random() < 0.3 and i > 1:
                other_room_id = random.choice(list(floor.rooms.keys()))
                if other_room_id != previous_room_id and other_room_id != room.room_id:
                    floor.connect_rooms(room.room_id, other_room_id)
        
        return floor
    
    @classmethod
    def _get_random_room_type(cls, floor_number: int, room_index: int) -> RoomType:
        weights = {
            RoomType.EMPTY: 0.1,
            RoomType.COMBAT: 0.5,
            RoomType.TREASURE: 0.15,
            RoomType.REST: 0.1,
            RoomType.ELITE: 0.15,
        }
        
        if floor_number >= 3:
            weights[RoomType.ELITE] += 0.1
            weights[RoomType.COMBAT] -= 0.1
        
        total = sum(weights.values())
        r = random.random() * total
        
        cumulative = 0.0
        for room_type, weight in weights.items():
            cumulative += weight
            if r <= cumulative:
                return room_type
        
        return RoomType.COMBAT
    
    @classmethod
    def generate_enemies_for_room(cls, room_type: RoomType, floor_number: int, player) -> List[Monster]:
        if room_type == RoomType.BOSS:
            return [code_driven_generator.generate_boss(player, floor_number)]
        
        elif room_type == RoomType.ELITE:
            enemy_count = random.randint(2, 3)
            return code_driven_generator.generate_monster_group(player, floor_number, enemy_count)
        
        elif room_type == RoomType.COMBAT:
            enemy_count = random.randint(
                GameSettings.ENEMIES_PER_ROOM_MIN,
                GameSettings.ENEMIES_PER_ROOM_MAX
            )
            
            if random.random() < 0.4:
                return code_driven_generator.generate_monster_group(player, floor_number, enemy_count)
            else:
                return MonsterSystem.generate_monster_group(floor_number, enemy_count)
        
        return []
    
    @classmethod
    def get_encounter_hint(cls, player) -> str:
        profile = code_driven_generator.analyze_player_weapons(player)
        return code_driven_generator.generate_encounter_hint(profile)


class DungeonSystem:
    def __init__(self):
        self.current_floor: Optional[DungeonFloor] = None
        self.floor_number: int = 1
    
    def enter_floor(self, floor_number: int) -> DungeonFloor:
        self.floor_number = floor_number
        self.current_floor = DungeonGenerator.generate_floor(floor_number)
        return self.current_floor
    
    def get_current_room(self) -> Optional[Room]:
        if self.current_floor:
            return self.current_floor.get_current_room()
        return None
    
    def get_available_rooms(self) -> List[Room]:
        if self.current_floor:
            return self.current_floor.get_available_rooms()
        return []
    
    def move_to_room(self, room_id: int) -> Dict[str, Any]:
        if not self.current_floor:
            return {
                "success": False,
                "message": "当前没有在任何地牢楼层"
            }
        
        room = self.current_floor.rooms.get(room_id)
        if not room:
            return {
                "success": False,
                "message": "房间不存在"
            }
        
        if self.current_floor.move_to_room(room_id):
            return {
                "success": True,
                "message": f"进入了 {room.name}",
                "room": room,
                "room_type": room.room_type
            }
        
        return {
            "success": False,
            "message": "无法移动到该房间"
        }
    
    def complete_current_room(self):
        room = self.get_current_room()
        if room:
            room.is_completed = True
    
    def get_floor_map(self) -> str:
        if self.current_floor:
            return self.current_floor.get_floor_map()
        return "没有在地牢中"
    
    def handle_room_entry(self, player) -> Dict[str, Any]:
        room = self.get_current_room()
        if not room:
            return {
                "success": False,
                "message": "没有房间"
            }
        
        result = {
            "success": True,
            "room_type": room.room_type,
            "message": f"你进入了 {room.name}",
            "needs_combat": False,
            "enemies": [],
            "items": [],
            "can_rest": False,
            "can_shop": False,
            "is_exit": False,
            "code_hint": "",
        }
        
        if room.is_completed:
            result["message"] += " (已探索完毕)"
            return result
        
        if room.room_type == RoomType.COMBAT or room.room_type == RoomType.ELITE or room.room_type == RoomType.BOSS:
            if not room.enemies:
                room.enemies = DungeonGenerator.generate_enemies_for_room(
                    room.room_type,
                    self.floor_number,
                    player
                )
            
            if room.enemies:
                result["needs_combat"] = True
                result["enemies"] = room.enemies
                
                hint = DungeonGenerator.get_encounter_hint(player)
                if hint:
                    result["code_hint"] = hint
                    result["message"] += f" - 遭遇 {len(room.enemies)} 个敌人！"
                else:
                    result["message"] += f" - 遭遇 {len(room.enemies)} 个敌人！"
        
        elif room.room_type == RoomType.TREASURE:
            if room.items:
                result["items"] = room.items
                result["message"] += f" - 发现 {len(room.items)} 个物品！"
                room.is_completed = True
        
        elif room.room_type == RoomType.REST:
            result["can_rest"] = True
            result["message"] += " - 可以在这里休息恢复"
            room.is_completed = True
        
        elif room.room_type == RoomType.SHOP:
            result["can_shop"] = True
            result["message"] += " - 这是一个商店"
        
        elif room.room_type == RoomType.EXIT:
            result["is_exit"] = True
            result["message"] += " - 这是通往下一层的出口"
        
        return result
