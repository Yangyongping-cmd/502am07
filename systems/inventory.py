from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field

from items.base_item import Item, ItemType, ItemRarity
from items.code_items import CodeWeapon, CodeDefense, CodeUtility
from items.decorators import DecoratorItem, ConsumableItem


@dataclass
class EquipmentSlot:
    slot_type: ItemType
    equipped_item: Optional[Item] = None
    slot_name: str = ""


class Inventory:
    MAX_ITEMS = 20
    
    def __init__(self):
        self._items: List[Item] = []
        self._equipment_slots: Dict[ItemType, EquipmentSlot] = {
            ItemType.CODE_WEAPON: EquipmentSlot(ItemType.CODE_WEAPON, slot_name="主武器"),
            ItemType.CODE_DEFENSE: EquipmentSlot(ItemType.CODE_DEFENSE, slot_name="防御装备"),
            ItemType.CODE_UTILITY: EquipmentSlot(ItemType.CODE_UTILITY, slot_name="辅助装备"),
        }
    
    @property
    def items(self) -> List[Item]:
        return self._items.copy()
    
    @property
    def equipped_weapon(self) -> Optional[CodeWeapon]:
        slot = self._equipment_slots.get(ItemType.CODE_WEAPON)
        return slot.equipped_item if slot else None
    
    @property
    def equipped_defense(self) -> Optional[CodeDefense]:
        slot = self._equipment_slots.get(ItemType.CODE_DEFENSE)
        return slot.equipped_item if slot else None
    
    def add_item(self, item: Item) -> bool:
        if len(self._items) >= self.MAX_ITEMS:
            return False
        
        self._items.append(item)
        return True
    
    def remove_item(self, item: Item) -> bool:
        if item in self._items:
            if item.is_equipped:
                self.unequip_item(item)
            self._items.remove(item)
            return True
        return False
    
    def remove_item_by_index(self, index: int) -> Optional[Item]:
        if 0 <= index < len(self._items):
            item = self._items[index]
            return self.remove_item(item)
        return None
    
    def get_item(self, index: int) -> Optional[Item]:
        if 0 <= index < len(self._items):
            return self._items[index]
        return None
    
    def find_item_by_id(self, item_id: str) -> Optional[Item]:
        for item in self._items:
            if item.id == item_id:
                return item
        return None
    
    def equip_item(self, item: Item) -> Dict[str, Any]:
        if item not in self._items:
            return {
                "success": False,
                "message": "物品不在背包中"
            }
        
        if item.type not in self._equipment_slots:
            return {
                "success": False,
                "message": "该物品无法装备"
            }
        
        slot = self._equipment_slots[item.type]
        
        if slot.equipped_item:
            slot.equipped_item.is_equipped = False
        
        slot.equipped_item = item
        item.is_equipped = True
        
        return {
            "success": True,
            "message": f"已装备 {item.name}",
            "slot": slot.slot_name
        }
    
    def unequip_item(self, item: Item) -> Dict[str, Any]:
        if not item.is_equipped:
            return {
                "success": False,
                "message": "该物品未被装备"
            }
        
        if item.type in self._equipment_slots:
            slot = self._equipment_slots[item.type]
            if slot.equipped_item == item:
                slot.equipped_item = None
                item.is_equipped = False
                return {
                    "success": True,
                    "message": f"已卸下 {item.name}"
                }
        
        return {
            "success": False,
            "message": "无法卸下该物品"
        }
    
    def get_equipped_items(self) -> Dict[str, Optional[Item]]:
        return {
            slot.slot_name: slot.equipped_item
            for slot in self._equipment_slots.values()
        }
    
    def get_total_stats(self) -> Dict[str, Any]:
        stats = {
            "damage": 0,
            "defense": 0,
            "health": 0,
            "mana": 0,
            "damage_multiplier": 1.0,
            "defense_multiplier": 1.0,
            "critical_chance": 0.0,
        }
        
        for slot in self._equipment_slots.values():
            if slot.equipped_item and slot.equipped_item.stats:
                s = slot.equipped_item.stats
                stats["damage"] += s.damage
                stats["defense"] += s.defense
                stats["health"] += s.health
                stats["mana"] += s.mana
                stats["damage_multiplier"] *= s.damage_multiplier
                stats["defense_multiplier"] *= s.defense_multiplier
                stats["critical_chance"] += s.critical_chance
        
        return stats
    
    def list_items(self, filter_type: ItemType = None) -> List[Item]:
        if filter_type is None:
            return self._items.copy()
        return [item for item in self._items if item.type == filter_type]
    
    def clear(self):
        self._items.clear()
        for slot in self._equipment_slots.values():
            slot.equipped_item = None
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __str__(self) -> str:
        lines = [f"背包 ({len(self._items)}/{self.MAX_ITEMS}):"]
        
        equipped = self.get_equipped_items()
        if any(equipped.values()):
            lines.append("\n已装备:")
            for name, item in equipped.items():
                if item:
                    lines.append(f"  [{name}] {item.get_colored_name()}")
        
        if self._items:
            lines.append("\n物品列表:")
            for i, item in enumerate(self._items):
                equipped_mark = "*" if item.is_equipped else " "
                lines.append(f"  {equipped_mark}[{i+1}] {item.get_colored_name()}")
        
        return "\n".join(lines)
