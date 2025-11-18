import unittest
from unittest.mock import Mock, patch
import os
import sys

# Add the root directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from mud_server import Game, Player, Room, Item

class TestGame(unittest.TestCase):

    def setUp(self):
        """Set up a new Game instance before each test."""
        self.game = Game()
        # Initialize the world for the game instance
        creator_room = Room("Creator's Sanctum", "A silent, timeless space. A single pedestal stands in the center.")
        book = Item("book", "A large, leather-bound book titled 'The Book of Genesis'.")
        creator_room.items["book"] = book
        self.game.rooms["Creator's Sanctum"] = creator_room

    def test_initial_state(self):
        """Test the initial state of the game."""
        self.assertEqual(len(self.game.players), 0)
        self.assertFalse(self.game.is_creator_spawned)
        self.assertIn("Creator's Sanctum", self.game.rooms)
        self.assertIn("book", self.game.rooms["Creator's Sanctum"].items)

    def test_first_player_is_creator(self):
        """Test that the first player to connect becomes the creator."""
        self.assertTrue(self.game.spawn_creator())
        self.assertTrue(self.game.is_creator_spawned)

    def test_second_player_is_not_creator(self):
        """Test that subsequent players are not creators."""
        self.game.spawn_creator()  # First player
        self.assertFalse(self.game.spawn_creator()) # Second player
        self.assertTrue(self.game.is_creator_spawned)

    def test_add_and_remove_player(self):
        """Test adding and removing a player from the game."""
        mock_socket = Mock()
        player = Player("TestPlayer", mock_socket)

        self.game.add_player(player)
        self.assertIn("TestPlayer", self.game.players)
        self.assertEqual(self.game.get_player_count(), 1)

        self.game.remove_player("TestPlayer")
        self.assertNotIn("TestPlayer", self.game.players)
        self.assertEqual(self.game.get_player_count(), 0)

if __name__ == '__main__':
    unittest.main()
