#!/usr/bin/env python3
"""
Project: Text Adventure Game
============================

A comprehensive text-based adventure game that demonstrates:
- Object-oriented programming with inheritance
- State management and game logic
- Command parsing and user interaction
- Save/load game functionality
- Event system and game mechanics
- Inventory and item management
- Combat system
- Rich text output and ASCII art
"""

import json
import random
import time
import sys
from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum
import argparse
from pathlib import Path

# ============================================================================
# ENUMS AND CONSTANTS
# ============================================================================

class Direction(Enum):
    NORTH = "north"
    SOUTH = "south"
    EAST = "east"
    WEST = "west"
    UP = "up"
    DOWN = "down"

class ItemType(Enum):
    WEAPON = "weapon"
    ARMOR = "armor"
    CONSUMABLE = "consumable"
    KEY = "key"
    TREASURE = "treasure"
    MISC = "misc"

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    INVENTORY = "inventory"
    COMBAT = "combat"
    GAME_OVER = "game_over"
    PAUSED = "paused"

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class GameStats:
    """Player statistics."""
    health: int = 100
    max_health: int = 100
    attack: int = 10
    defense: int = 5
    experience: int = 0
    level: int = 1
    gold: int = 0

    def level_up(self):
        """Level up the player."""
        self.level += 1
        self.max_health += 10
        self.health = self.max_health
        self.attack += 2
        self.defense += 1

@dataclass
class SaveData:
    """Game save data."""
    player_stats: GameStats
    current_location: str
    inventory: List[str]
    game_flags: Dict[str, bool]
    timestamp: str

# ============================================================================
# GAME ITEMS
# ============================================================================

class Item:
    """Base class for game items."""

    def __init__(self, name: str, description: str, item_type: ItemType, value: int = 0):
        self.name = name
        self.description = description
        self.item_type = item_type
        self.value = value

    def use(self, player: 'Player') -> str:
        """Use the item. Return result message."""
        return f"You can't use {self.name}."

    def __str__(self):
        return self.name

class Weapon(Item):
    """Weapon item that increases attack power."""

    def __init__(self, name: str, description: str, damage: int, value: int = 0):
        super().__init__(name, description, ItemType.WEAPON, value)
        self.damage = damage

class Armor(Item):
    """Armor item that increases defense."""

    def __init__(self, name: str, description: str, defense: int, value: int = 0):
        super().__init__(name, description, ItemType.ARMOR, value)
        self.defense = defense

class Consumable(Item):
    """Consumable item like potions."""

    def __init__(self, name: str, description: str, effect: str, amount: int, value: int = 0):
        super().__init__(name, description, ItemType.CONSUMABLE, value)
        self.effect = effect
        self.amount = amount

    def use(self, player: 'Player') -> str:
        """Use the consumable item."""
        if self.effect == "heal":
            old_health = player.stats.health
            player.stats.health = min(player.stats.max_health, player.stats.health + self.amount)
            healed = player.stats.health - old_health
            return f"You used {self.name} and recovered {healed} health!"
        elif self.effect == "strength":
            player.stats.attack += self.amount
            return f"You feel stronger! Attack increased by {self.amount}."
        return f"You used {self.name}."

# ============================================================================
# CREATURES AND COMBAT
# ============================================================================

class Creature:
    """Base class for creatures (enemies and NPCs)."""

    def __init__(self, name: str, description: str, health: int, attack: int, defense: int, experience_reward: int = 0, gold_reward: int = 0):
        self.name = name
        self.description = description
        self.max_health = health
        self.health = health
        self.attack = attack
        self.defense = defense
        self.experience_reward = experience_reward
        self.gold_reward = gold_reward
        self.alive = True

    def take_damage(self, damage: int) -> int:
        """Take damage and return actual damage taken."""
        actual_damage = max(1, damage - self.defense)
        self.health -= actual_damage
        if self.health <= 0:
            self.health = 0
            self.alive = False
        return actual_damage

    def attack_player(self, player: 'Player') -> int:
        """Attack the player and return damage dealt."""
        if not self.alive:
            return 0
        damage = max(1, self.attack - player.stats.defense)
        player.stats.health -= damage
        return damage

# ============================================================================
# GAME LOCATIONS
# ============================================================================

class Location:
    """Represents a location in the game world."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.exits: Dict[Direction, str] = {}
        self.items: List[Item] = []
        self.creatures: List[Creature] = []
        self.visited = False
        self.special_actions: Dict[str, callable] = {}

    def add_exit(self, direction: Direction, destination: str):
        """Add an exit to another location."""
        self.exits[direction] = destination

    def add_item(self, item: Item):
        """Add an item to this location."""
        self.items.append(item)

    def remove_item(self, item_name: str) -> Optional[Item]:
        """Remove and return an item by name."""
        for item in self.items:
            if item.name.lower() == item_name.lower():
                self.items.remove(item)
                return item
        return None

    def add_creature(self, creature: Creature):
        """Add a creature to this location."""
        self.creatures.append(creature)

    def get_alive_creatures(self) -> List[Creature]:
        """Get all alive creatures in this location."""
        return [creature for creature in self.creatures if creature.alive]

    def describe(self) -> str:
        """Get full description of the location."""
        desc = [self.description]

        if self.items:
            desc.append("\nItems here:")
            for item in self.items:
                desc.append(f"  • {item.name}: {item.description}")

        alive_creatures = self.get_alive_creatures()
        if alive_creatures:
            desc.append("\nCreatures here:")
            for creature in alive_creatures:
                desc.append(f"  • {creature.name}: {creature.description}")

        if self.exits:
            desc.append("\nExits:")
            for direction, destination in self.exits.items():
                desc.append(f"  • {direction.value.title()}")

        return "\n".join(desc)

# ============================================================================
# PLAYER CLASS
# ============================================================================

class Player:
    """Player character class."""

    def __init__(self, name: str):
        self.name = name
        self.stats = GameStats()
        self.inventory: List[Item] = []
        self.equipped_weapon: Optional[Weapon] = None
        self.equipped_armor: Optional[Armor] = None

    def add_item(self, item: Item):
        """Add item to inventory."""
        self.inventory.append(item)

    def remove_item(self, item_name: str) -> Optional[Item]:
        """Remove and return item from inventory."""
        for item in self.inventory:
            if item.name.lower() == item_name.lower():
                self.inventory.remove(item)
                return item
        return None

    def has_item(self, item_name: str) -> bool:
        """Check if player has an item."""
        return any(item.name.lower() == item_name.lower() for item in self.inventory)

    def equip_weapon(self, weapon: Weapon) -> str:
        """Equip a weapon."""
        if self.equipped_weapon:
            self.inventory.append(self.equipped_weapon)
        self.equipped_weapon = weapon
        return f"You equipped {weapon.name}."

    def equip_armor(self, armor: Armor) -> str:
        """Equip armor."""
        if self.equipped_armor:
            self.inventory.append(self.equipped_armor)
        self.equipped_armor = armor
        return f"You equipped {armor.name}."

    def get_attack_power(self) -> int:
        """Get total attack power including weapons."""
        base_attack = self.stats.attack
        weapon_damage = self.equipped_weapon.damage if self.equipped_weapon else 0
        return base_attack + weapon_damage

    def get_defense_power(self) -> int:
        """Get total defense including armor."""
        base_defense = self.stats.defense
        armor_defense = self.equipped_armor.defense if self.equipped_armor else 0
        return base_defense + armor_defense

    def gain_experience(self, amount: int):
        """Gain experience and check for level up."""
        self.stats.experience += amount
        exp_needed = self.stats.level * 100  # Simple leveling formula
        if self.stats.experience >= exp_needed:
            self.stats.level_up()
            return True
        return False

# ============================================================================
# GAME ENGINE
# ============================================================================

class GameEngine:
    """Main game engine that manages the game state."""

    def __init__(self):
        self.player: Optional[Player] = None
        self.current_location: Optional[Location] = None
        self.locations: Dict[str, Location] = {}
        self.game_state = GameState.MENU
        self.running = True
        self.game_flags: Dict[str, bool] = {}
        self.turn_count = 0

        # Initialize game world
        self._initialize_world()

    def _initialize_world(self):
        """Initialize the game world with locations, items, and creatures."""
        # Create locations
        self._create_locations()
        self._create_items()
        self._create_creatures()

    def _create_locations(self):
        """Create all game locations."""
        # Town Square
        town_square = Location(
            "Town Square",
            "You are in the center of a bustling medieval town. A fountain bubbles in the middle of the square, "
            "surrounded by cobblestone paths. Merchants hawk their wares while children play nearby."
        )

        # Forest
        dark_forest = Location(
            "Dark Forest",
            "You stand at the edge of a dark, foreboding forest. Ancient trees tower above you, their branches "
            "blocking out most of the sunlight. Strange sounds echo from the depths."
        )

        # Cave
        cave_entrance = Location(
            "Cave Entrance",
            "A mysterious cave opening yawns before you. Cool air flows from within, carrying an earthy scent. "
            "The darkness beyond seems to swallow light itself."
        )

        cave_depths = Location(
            "Cave Depths",
            "You are deep within the cave. Strange crystals embedded in the walls provide an eerie blue glow. "
            "The air is thick and humid, and you hear the distant sound of dripping water."
        )

        # Tavern
        tavern = Location(
            "The Prancing Pony Tavern",
            "You enter a warm, cozy tavern filled with the aroma of roasted meat and ale. Patrons chat quietly "
            "at wooden tables while a fire crackles in the hearth."
        )

        # Shop
        general_store = Location(
            "General Store",
            "A cluttered shop filled with various goods and supplies. Shelves line the walls, packed with "
            "everything from tools to mysterious potions."
        )

        # Set up exits
        town_square.add_exit(Direction.NORTH, "dark_forest")
        town_square.add_exit(Direction.EAST, "tavern")
        town_square.add_exit(Direction.WEST, "general_store")

        dark_forest.add_exit(Direction.SOUTH, "town_square")
        dark_forest.add_exit(Direction.NORTH, "cave_entrance")

        cave_entrance.add_exit(Direction.SOUTH, "dark_forest")
        cave_entrance.add_exit(Direction.DOWN, "cave_depths")

        cave_depths.add_exit(Direction.UP, "cave_entrance")

        tavern.add_exit(Direction.WEST, "town_square")
        general_store.add_exit(Direction.EAST, "town_square")

        # Add to locations dict
        self.locations = {
            "town_square": town_square,
            "dark_forest": dark_forest,
            "cave_entrance": cave_entrance,
            "cave_depths": cave_depths,
            "tavern": tavern,
            "general_store": general_store
        }

    def _create_items(self):
        """Create and place items in the world."""
        # Weapons
        rusty_sword = Weapon("Rusty Sword", "An old, rusty sword. Better than nothing.", 5, 10)
        steel_sword = Weapon("Steel Sword", "A well-crafted steel sword that gleams in the light.", 12, 50)

        # Armor
        leather_armor = Armor("Leather Armor", "Simple leather armor that provides basic protection.", 3, 20)
        chain_mail = Armor("Chain Mail", "Interlocking metal rings that provide excellent protection.", 8, 100)

        # Consumables
        health_potion = Consumable("Health Potion", "A red potion that restores health.", "heal", 30, 15)
        strength_potion = Consumable("Strength Potion", "A bubbling potion that increases strength.", "strength", 3, 25)

        # Treasures and keys
        golden_key = Item("Golden Key", "A ornate golden key that opens something important.", ItemType.KEY, 100)
        treasure_chest = Item("Treasure Chest", "A locked chest that might contain valuables.", ItemType.TREASURE, 200)

        # Place items in locations
        self.locations["town_square"].add_item(health_potion)
        self.locations["dark_forest"].add_item(rusty_sword)
        self.locations["cave_entrance"].add_item(leather_armor)
        self.locations["cave_depths"].add_item(golden_key)
        self.locations["cave_depths"].add_item(treasure_chest)
        self.locations["general_store"].add_item(Consumable("Health Potion", "Restores health.", "heal", 30, 15))
        self.locations["general_store"].add_item(steel_sword)
        self.locations["general_store"].add_item(chain_mail)

    def _create_creatures(self):
        """Create and place creatures in the world."""
        # Forest creatures
        wolf = Creature("Gray Wolf", "A fierce gray wolf with glowing yellow eyes.", 25, 8, 2, 15, 5)
        bear = Creature("Brown Bear", "A massive brown bear that looks very angry.", 50, 12, 4, 30, 15)

        # Cave creatures
        goblin = Creature("Cave Goblin", "A small, green creature with sharp teeth and claws.", 20, 6, 1, 10, 8)
        troll = Creature("Stone Troll", "A huge troll made of living stone. Its eyes glow with malice.", 80, 15, 6, 50, 25)

        # Place creatures
        self.locations["dark_forest"].add_creature(wolf)
        self.locations["cave_entrance"].add_creature(goblin)
        self.locations["cave_depths"].add_creature(troll)

    def start_new_game(self, player_name: str):
        """Start a new game with the given player name."""
        self.player = Player(player_name)
        self.current_location = self.locations["town_square"]
        self.game_state = GameState.PLAYING
        self.game_flags = {}
        self.turn_count = 0

        # Give player starting items
        starting_dagger = Weapon("Dagger", "A simple but sharp dagger.", 3, 5)
        self.player.add_item(starting_dagger)
        self.player.add_item(Consumable("Bread", "A piece of stale bread.", "heal", 10, 2))

        self._display_welcome()

    def _display_welcome(self):
        """Display welcome message and game instructions."""
        print("\n" + "="*60)
        print("🗡️  WELCOME TO THE ADVENTURE! 🗡️")
        print("="*60)
        print(f"Welcome, {self.player.name}! Your adventure begins now.")
        print("\nCommands you can use:")
        print("  • go <direction> - Move in a direction (north, south, east, west, up, down)")
        print("  • look - Examine your surroundings")
        print("  • take <item> - Pick up an item")
        print("  • use <item> - Use an item from inventory")
        print("  • attack <creature> - Attack a creature")
        print("  • inventory - View your items")
        print("  • stats - View your statistics")
        print("  • save - Save your game")
        print("  • help - Show this help message")
        print("  • quit - Exit the game")
        print("\nType 'look' to examine your surroundings.")
        print("="*60)

    def process_command(self, command: str) -> str:
        """Process a player command and return the result."""
        if not command.strip():
            return "Please enter a command. Type 'help' for available commands."

        parts = command.lower().strip().split()
        action = parts[0]
        args = parts[1:] if len(parts) > 1 else []

        self.turn_count += 1

        # Handle commands based on game state
        if self.game_state == GameState.PLAYING:
            return self._handle_playing_command(action, args)
        elif self.game_state == GameState.COMBAT:
            return self._handle_combat_command(action, args)
        elif self.game_state == GameState.INVENTORY:
            return self._handle_inventory_command(action, args)

        return "Invalid command."

    def _handle_playing_command(self, action: str, args: List[str]) -> str:
        """Handle commands during normal gameplay."""
        if action == "look" or action == "l":
            return self._look()

        elif action == "go" or action == "move":
            if not args:
                return "Go where? Specify a direction (north, south, east, west, up, down)."
            return self._move(args[0])

        elif action == "take" or action == "get":
            if not args:
                return "Take what? Specify an item name."
            return self._take_item(" ".join(args))

        elif action == "use":
            if not args:
                return "Use what? Specify an item name."
            return self._use_item(" ".join(args))

        elif action == "attack" or action == "fight":
            if not args:
                return "Attack what? Specify a creature name."
            return self._attack_creature(" ".join(args))

        elif action == "inventory" or action == "inv" or action == "i":
            return self._show_inventory()

        elif action == "stats" or action == "status":
            return self._show_stats()

        elif action == "equip":
            if not args:
                return "Equip what? Specify an item name."
            return self._equip_item(" ".join(args))

        elif action == "save":
            return self._save_game()

        elif action == "help" or action == "h":
            return self._show_help()

        elif action == "quit" or action == "exit":
            self.running = False
            return "Thanks for playing! Goodbye!"

        else:
            return f"I don't understand '{action}'. Type 'help' for available commands."

    def _look(self) -> str:
        """Look around the current location."""
        if not self.current_location.visited:
            self.current_location.visited = True
            return f"\n🏰 {self.current_location.name}\n{self.current_location.describe()}"
        else:
            return f"\n🏰 {self.current_location.name}\n{self.current_location.describe()}"

    def _move(self, direction_str: str) -> str:
        """Move the player in the specified direction."""
        try:
            direction = Direction(direction_str.lower())
        except ValueError:
            return f"Invalid direction: {direction_str}. Use north, south, east, west, up, or down."

        if direction not in self.current_location.exits:
            return "You can't go that way."

        destination_name = self.current_location.exits[direction]
        self.current_location = self.locations[destination_name]

        # Check for combat
        alive_creatures = self.current_location.get_alive_creatures()
        if alive_creatures and random.random() < 0.3:  # 30% chance of combat
            creature = random.choice(alive_creatures)
            return f"You enter {self.current_location.name}.\n\n⚔️  A {creature.name} blocks your path!\n{self._start_combat(creature)}"

        return f"You travel {direction_str}.\n\n{self._look()}"

    def _take_item(self, item_name: str) -> str:
        """Take an item from the current location."""
        item = self.current_location.remove_item(item_name)
        if item:
            self.player.add_item(item)
            return f"You picked up {item.name}."
        else:
            return f"There is no '{item_name}' here."

    def _use_item(self, item_name: str) -> str:
        """Use an item from inventory."""
        for item in self.player.inventory:
            if item.name.lower() == item_name.lower():
                result = item.use(self.player)
                if item.item_type == ItemType.CONSUMABLE:
                    self.player.inventory.remove(item)
                return result
        return f"You don't have '{item_name}' in your inventory."

    def _equip_item(self, item_name: str) -> str:
        """Equip a weapon or armor."""
        item = self.player.remove_item(item_name)
        if not item:
            return f"You don't have '{item_name}' in your inventory."

        if isinstance(item, Weapon):
            return self.player.equip_weapon(item)
        elif isinstance(item, Armor):
            return self.player.equip_armor(item)
        else:
            self.player.add_item(item)  # Put it back
            return f"You can't equip {item.name}."

    def _attack_creature(self, creature_name: str) -> str:
        """Attack a creature."""
        alive_creatures = self.current_location.get_alive_creatures()
        for creature in alive_creatures:
            if creature.name.lower() == creature_name.lower():
                return self._start_combat(creature)
        return f"There is no '{creature_name}' here to attack."

    def _start_combat(self, creature: Creature) -> str:
        """Start combat with a creature."""
        self.game_state = GameState.COMBAT
        self.current_enemy = creature
        return f"Combat begins with {creature.name}!\n{self._combat_status()}\nWhat do you do? (attack, defend, flee, use <item>)"

    def _handle_combat_command(self, action: str, args: List[str]) -> str:
        """Handle commands during combat."""
        if action == "attack":
            return self._combat_attack()
        elif action == "defend":
            return self._combat_defend()
        elif action == "flee":
            return self._combat_flee()
        elif action == "use":
            if not args:
                return "Use what item?"
            return self._combat_use_item(" ".join(args))
        else:
            return "In combat, you can: attack, defend, flee, or use <item>."

    def _combat_attack(self) -> str:
        """Player attacks in combat."""
        damage = random.randint(1, self.player.get_attack_power())
        actual_damage = self.current_enemy.take_damage(damage)

        result = [f"You attack {self.current_enemy.name} for {actual_damage} damage!"]

        if not self.current_enemy.alive:
            result.append(f"{self.current_enemy.name} is defeated!")

            # Gain experience and gold
            exp_gained = self.current_enemy.experience_reward
            gold_gained = self.current_enemy.gold_reward

            leveled_up = self.player.gain_experience(exp_gained)
            self.player.stats.gold += gold_gained

            result.append(f"You gained {exp_gained} experience and {gold_gained} gold!")

            if leveled_up:
                result.append(f"🎉 Level up! You are now level {self.player.stats.level}!")

            self.game_state = GameState.PLAYING
            return "\n".join(result)

        # Enemy attacks back
        enemy_damage = self.current_enemy.attack_player(self.player)
        result.append(f"{self.current_enemy.name} attacks you for {enemy_damage} damage!")

        if self.player.stats.health <= 0:
            self.game_state = GameState.GAME_OVER
            result.append("💀 You have been defeated! Game Over!")
            return "\n".join(result)

        result.append(self._combat_status())
        result.append("What do you do? (attack, defend, flee, use <item>)")
        return "\n".join(result)

    def _combat_defend(self) -> str:
        """Player defends in combat."""
        defense_bonus = 2
        damage = max(1, self.current_enemy.attack - (self.player.get_defense_power() + defense_bonus))
        self.player.stats.health -= damage

        result = [f"You raise your guard! {self.current_enemy.name} attacks but you defend well, taking only {damage} damage."]

        if self.player.stats.health <= 0:
            self.game_state = GameState.GAME_OVER
            result.append("💀 You have been defeated! Game Over!")
            return "\n".join(result)

        result.append(self._combat_status())
        result.append("What do you do? (attack, defend, flee, use <item>)")
        return "\n".join(result)

    def _combat_flee(self) -> str:
        """Player attempts to flee from combat."""
        if random.random() < 0.7:  # 70% chance to flee successfully
            self.game_state = GameState.PLAYING
            return "You successfully flee from combat!"
        else:
            damage = self.current_enemy.attack_player(self.player)
            result = [f"You fail to escape! {self.current_enemy.name} attacks you for {damage} damage!"]

            if self.player.stats.health <= 0:
                self.game_state = GameState.GAME_OVER
                result.append("💀 You have been defeated! Game Over!")
                return "\n".join(result)

            result.append(self._combat_status())
            result.append("What do you do? (attack, defend, flee, use <item>)")
            return "\n".join(result)

    def _combat_use_item(self, item_name: str) -> str:
        """Use an item during combat."""
        result = self._use_item(item_name)

        # Enemy gets to attack after item use
        if self.game_state == GameState.COMBAT and self.current_enemy.alive:
            damage = self.current_enemy.attack_player(self.player)
            result += f"\n{self.current_enemy.name} attacks you for {damage} damage!"

            if self.player.stats.health <= 0:
                self.game_state = GameState.GAME_OVER
                result += "\n💀 You have been defeated! Game Over!"
                return result

            result += f"\n{self._combat_status()}"
            result += "\nWhat do you do? (attack, defend, flee, use <item>)"

        return result

    def _combat_status(self) -> str:
        """Display combat status."""
        return (f"⚔️  Combat Status:\n"
                f"  Your Health: {self.player.stats.health}/{self.player.stats.max_health}\n"
                f"  {self.current_enemy.name} Health: {self.current_enemy.health}/{self.current_enemy.max_health}")

    def _show_inventory(self) -> str:
        """Show player inventory."""
        if not self.player.inventory:
            return "Your inventory is empty."

        result = ["🎒 Inventory:"]
        for item in self.player.inventory:
            result.append(f"  • {item.name}: {item.description}")

        if self.player.equipped_weapon:
            result.append(f"\n⚔️  Equipped Weapon: {self.player.equipped_weapon.name}")

        if self.player.equipped_armor:
            result.append(f"🛡️  Equipped Armor: {self.player.equipped_armor.name}")

        return "\n".join(result)

    def _show_stats(self) -> str:
        """Show player statistics."""
        stats = self.player.stats
        return (f"📊 {self.player.name}'s Statistics:\n"
                f"  Level: {stats.level}\n"
                f"  Health: {stats.health}/{stats.max_health}\n"
                f"  Attack: {self.player.get_attack_power()} (base: {stats.attack})\n"
                f"  Defense: {self.player.get_defense_power()} (base: {stats.defense})\n"
                f"  Experience: {stats.experience}\n"
                f"  Gold: {stats.gold}\n"
                f"  Turns taken: {self.turn_count}")

    def _save_game(self) -> str:
        """Save the current game state."""
        try:
            save_data = SaveData(
                player_stats=self.player.stats,
                current_location=list(self.locations.keys())[list(self.locations.values()).index(self.current_location)],
                inventory=[item.name for item in self.player.inventory],
                game_flags=self.game_flags,
                timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
            )

            with open("savegame.json", "w") as f:
                json.dump(save_data.__dict__, f, indent=2, default=str)

            return "💾 Game saved successfully!"
        except Exception as e:
            return f"❌ Failed to save game: {e}"

    def _show_help(self) -> str:
        """Show help information."""
        return ("""
🆘 Available Commands:
  • look/l - Examine your surroundings
  • go <direction> - Move (north, south, east, west, up, down)
  • take <item> - Pick up an item
  • use <item> - Use an item from inventory
  • equip <item> - Equip a weapon or armor
  • attack <creature> - Start combat with a creature
  • inventory/inv/i - View your items
  • stats - View your statistics
  • save - Save your game
  • help/h - Show this help message
  • quit/exit - Exit the game

💡 Tips:
  • Explore thoroughly to find items and treasures
  • Use potions during combat to heal
  • Equip better weapons and armor when you find them
  • Save your game regularly!
""")

# ============================================================================
# MAIN GAME LOOP
# ============================================================================

def main():
    """Main function with game loop."""
    parser = argparse.ArgumentParser(description="Text Adventure Game")
    parser.add_argument('--name', help='Player name for new game')
    parser.add_argument('--demo', action='store_true', help='Run quick demo')

    args = parser.parse_args()

    game = GameEngine()

    if args.demo:
        print("🎮 Adventure Game Demo")
        print("=" * 50)
        print("This is a text-based adventure game showcasing:")
        print("• Object-oriented programming")
        print("• State management")
        print("• Combat system")
        print("• Inventory management")
        print("• Save/load functionality")
        print("\nStarting demo game...")

        game.start_new_game("Demo Hero")
        print(game._look())

        # Demo commands
        demo_commands = [
            "stats",
            "inventory",
            "take health potion",
            "go north",
            "look",
            "take rusty sword",
            "equip rusty sword",
            "attack gray wolf"
        ]

        for cmd in demo_commands:
            print(f"\n> {cmd}")
            result = game.process_command(cmd)
            print(result)
            time.sleep(1)

            if game.game_state == GameState.GAME_OVER or not game.running:
                break

        print("\n🎉 Demo completed! Run without --demo for full game.")
        return

    # Main game
    print("🗡️  WELCOME TO THE ADVENTURE GAME! 🗡️")
    print("=" * 60)

    if args.name:
        player_name = args.name
    else:
        player_name = input("Enter your character's name: ").strip()
        if not player_name:
            player_name = "Adventurer"

    game.start_new_game(player_name)
    print(game._look())

    # Main game loop
    while game.running and game.game_state != GameState.GAME_OVER:
        try:
            command = input("\n> ").strip()
            if command:
                result = game.process_command(command)
                print(result)
        except KeyboardInterrupt:
            print("\n\nGame interrupted. Thanks for playing!")
            break
        except EOFError:
            print("\nThanks for playing!")
            break

    if game.game_state == GameState.GAME_OVER:
        print("\n💀 GAME OVER 💀")
        print("Thanks for playing! Try again to see if you can do better.")

if __name__ == "__main__":
    main()