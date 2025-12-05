#!/usr/bin/env python3
import socket
import threading
import time
from src.core.orchestrator import Orchestrator

# --- Game State ---
# Using a simple dictionary to store our game world for now.
# This will be replaced by a more robust system later.

class Game:
    def __init__(self):
        self.players = {}
        self.rooms = {}
        self.is_creator_spawned = False
        self.lock = threading.Lock()

    def get_player_count(self):
        with self.lock:
            return len(self.players)

    def add_player(self, player):
        with self.lock:
            self.players[player.name] = player

    def remove_player(self, player_name):
        with self.lock:
            if player_name in self.players:
                del self.players[player_name]

    def is_creator_present(self):
        with self.lock:
            return self.is_creator_spawned

    def spawn_creator(self):
        with self.lock:
            if not self.is_creator_spawned:
                self.is_creator_spawned = True
                return True
            return False

# --- Game Objects ---

class Room:
    def __init__(self, name, description):
        self.name = name
        self.description = description
        self.items = {}

    def describe(self):
        description = f"\\n{self.name}\\n{'-' * len(self.name)}\\n{self.description}\\n"
        if self.items:
            description += "You see here: " + ", ".join(self.items.keys()) + "\\n"
        return description

class Item:
    def __init__(self, name, description):
        self.name = name
        self.description = description

class Player:
    def __init__(self, name, client_socket):
        self.name = name
        self.socket = client_socket
        self.room = None
        self.is_creator = False

    def send(self, message):
        self.socket.sendall(message.encode('utf-8'))

# --- Server Logic ---

class ClientThread(threading.Thread):
    def __init__(self, client_socket, client_address, game):
        super().__init__()
        self.client_socket = client_socket
        self.client_address = client_address
        self.game = game
        self.player = None
        self.orchestrator = Orchestrator() # One orchestrator per session for context

    def run(self):
        print(f"Accepted connection from {self.client_address}")
        try:
            self.send_message("Welcome to the MUD! What is your name?\\n> ")

            data = self.client_socket.recv(1024)
            if not data:
                return
            player_name = data.decode('utf-8').strip()

            self.player = Player(player_name, self.client_socket)

            # First player logic
            if self.game.spawn_creator():
                self.player.is_creator = True
                self.player.room = self.game.rooms["Creator's Sanctum"]
                self.game.add_player(self.player)
                self.send_message(f"Hello, {self.player.name}! You are the first. The universe awaits its creator.\\n")
                self.handle_command("look")
            else:
                 # Allow other players for testing AI features
                self.game.add_player(self.player)
                self.send_message(f"Hello, {self.player.name}! Welcome to the MUD.\\n")

            # Main game loop
            while True:
                self.send_message("> ")
                data = self.client_socket.recv(1024)
                if not data:
                    break

                command_input = data.decode('utf-8').strip() # Preserve case for AI
                if not command_input:
                    continue

                parts = command_input.split()
                command = parts[0].lower() # Command is lower for MUD checks
                args = parts[1:]

                if command in ["quit", "exit"]:
                    self.send_message("Goodbye!\\n")
                    self.client_socket.close()
                    break

                if command in ["look", "read"]:
                    self.handle_command(command, args)
                else:
                     # Pass everything else to Orchestrator
                    self.orchestrator.process_user_input(command_input, self.send_message)

        except ConnectionResetError:
            print(f"Connection reset by {self.client_address}")
        except Exception as e:
            print(f"An error occurred with client {self.client_address}: {e}")
        finally:
            if self.player:
                self.game.remove_player(self.player.name)
            print(f"Connection from {self.client_address} closed.")
            self.client_socket.close()

    def send_message(self, message):
        self.client_socket.sendall(message.encode('utf-8'))

    def handle_command(self, command, args=None):
        if args is None:
            args = []

        if command in ["quit", "exit"]:
            self.send_message("Goodbye!\\n")
            self.client_socket.close()
            return

        if command == "look":
            self.send_message(self.player.room.describe())

        elif command == "read":
            if not args:
                self.send_message("Read what?\\n")
                return

            item_name = args[0]
            if item_name in self.player.room.items:
                if item_name == "book" and self.player.is_creator:
                    self.send_message("You open the book. Ancient knowledge floods your mind. You now possess the power to shape this reality.\\nThe book vanishes in a flash of light.\\n(Creator commands unlocked!)\\n")
                    # Remove the book from the room
                    del self.player.room.items["book"]
                else:
                    self.send_message("You can't read that.\\n")
            else:
                self.send_message("You don't see that here.\\n")

        # Placeholder for creator commands
        elif self.player.is_creator and command == "create":
            self.send_message("Create what? (e.g., create room <name>)\\n")

        else:
            self.send_message(f"Unknown command: {command}\\n")

def initialize_world(game):
    """Creates the initial state of the world."""
    creator_room = Room("Creator's Sanctum", "A silent, timeless space. A single pedestal stands in the center.")
    book = Item("book", "A large, leather-bound book titled 'The Book of Genesis'.")
    creator_room.items["book"] = book
    game.rooms["Creator's Sanctum"] = creator_room
    print("World initialized.")

def main():
    host = '0.0.0.0'
    port = 4000

    game = Game()
    initialize_world(game)

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"MUD server listening on {host}:{port}")

        while True:
            client_socket, client_address = server_socket.accept()
            client_thread = ClientThread(client_socket, client_address, game)
            client_thread.start()

    except KeyboardInterrupt:
        print("\\nServer is shutting down.")
    finally:
        server_socket.close()

if __name__ == "__main__":
    main()
