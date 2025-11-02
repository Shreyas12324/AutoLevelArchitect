"""
Game visualization for AutoLevel Architect using Pygame.
"""

import sys
import os
import json
import pygame
import random
import math
from typing import List, Tuple, Optional, Dict
from agents.generator import create_generator

# Initialize Pygame mixer for sound
pygame.mixer.init()

class SoundManager:
    def __init__(self):
        """Initialize the sound manager."""
        self.sounds = {}
        self.enabled = True
        
        # Load sound effects
        try:
            self.sounds['jump'] = pygame.mixer.Sound('assets/sounds/jump.wav')
            self.sounds['complete'] = pygame.mixer.Sound('assets/sounds/complete.wav')
        except:
            print("Warning: Could not load some sound files")
    
    def play(self, sound_name: str, volume: float = 1.0) -> None:
        """Play a sound if it exists and sound is enabled."""
        if self.enabled and sound_name in self.sounds:
            try:
                self.sounds[sound_name].set_volume(volume)
                self.sounds[sound_name].play()
            except:
                pass  # Silently fail if sound playback fails
    
    def toggle_sound(self) -> bool:
        """Toggle sound on/off. Returns new state."""
        self.enabled = not self.enabled
        return self.enabled

class Player:
    def __init__(self, x: float, y: float):
        """Initialize the player with position and physics properties."""
        self.x = x
        self.y = y
        self.width = 32
        self.height = 32
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.color = (255, 50, 50)  # Bright red
        self.reached_goal = False
        
    def update(self, level: List[List[int]]) -> None:
        """Update player physics and handle collisions."""
        # Apply gravity
        if not self.on_ground:
            self.vel_y += GRAVITY
        
        # Limit fall speed
        self.vel_y = min(self.vel_y, TERMINAL_VELOCITY)
        
        # Apply horizontal friction
        self.vel_x *= FRICTION
        
        # Update position and check collisions
        self.move_and_collide(level)
        
    def move_and_collide(self, level: List[List[int]]) -> None:
        """Handle movement and collision detection."""
        # Horizontal movement
        new_x = self.x + self.vel_x
        
        # Check horizontal collisions
        grid_x1 = int((new_x - PADDING) // CELL_SIZE)
        grid_x2 = int((new_x + self.width - PADDING) // CELL_SIZE)
        grid_y1 = int((self.y - PADDING) // CELL_SIZE)
        grid_y2 = int((self.y + self.height - PADDING) // CELL_SIZE)
        
        horizontal_collision = False
        for grid_y in range(max(0, grid_y1), min(GRID_SIZE, grid_y2 + 1)):
            for grid_x in range(max(0, grid_x1), min(GRID_SIZE, grid_x2 + 1)):
                if level[grid_y][grid_x] == 1:  # Platform collision
                    if self.vel_x > 0:
                        new_x = grid_x * CELL_SIZE + PADDING - self.width
                    else:
                        new_x = (grid_x + 1) * CELL_SIZE + PADDING
                    self.vel_x = 0
                    horizontal_collision = True
                    break
            if horizontal_collision:
                break
        
        self.x = new_x
        
        # Vertical movement
        new_y = self.y + self.vel_y
        
        # Check vertical collisions
        grid_x1 = int((self.x - PADDING) // CELL_SIZE)
        grid_x2 = int((self.x + self.width - PADDING) // CELL_SIZE)
        grid_y1 = int((new_y - PADDING) // CELL_SIZE)
        grid_y2 = int((new_y + self.height - PADDING) // CELL_SIZE)
        
        self.on_ground = False
        vertical_collision = False
        
        for grid_y in range(max(0, grid_y1), min(GRID_SIZE, grid_y2 + 1)):
            for grid_x in range(max(0, grid_x1), min(GRID_SIZE, grid_x2 + 1)):
                if level[grid_y][grid_x] == 1:  # Platform collision
                    if self.vel_y > 0:  # Landing
                        new_y = grid_y * CELL_SIZE + PADDING - self.height
                        self.on_ground = True
                    else:  # Hitting ceiling
                        new_y = (grid_y + 1) * CELL_SIZE + PADDING
                    self.vel_y = 0
                    vertical_collision = True
                    break
            if vertical_collision:
                break
        
        self.y = new_y
        
        # Check for goal collision
        player_center_x = (self.x + self.width/2 - PADDING) // CELL_SIZE
        player_center_y = (self.y + self.height/2 - PADDING) // CELL_SIZE
        
        if (0 <= player_center_x < GRID_SIZE and 
            0 <= player_center_y < GRID_SIZE and 
            level[int(player_center_y)][int(player_center_x)] == 3):
            self.reached_goal = True
        
    def jump(self, sound_manager=None) -> None:
        """Make the player jump if on ground."""
        if self.on_ground:
            self.vel_y = JUMP_FORCE
            self.on_ground = False
    
    def move_left(self) -> None:
        """Move player left."""
        self.vel_x = -MOVE_SPEED
        
    def move_right(self) -> None:
        """Move player right."""
        self.vel_x = MOVE_SPEED
        
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the player as a simple rectangle."""
        player_rect = pygame.Rect(
            int(self.x), 
            int(self.y), 
            self.width, 
            self.height
        )
        pygame.draw.rect(screen, self.color, player_rect)

# Initialize Pygame
pygame.init()

# Constants
WINDOW_SIZE = 640  # Changed to make it divisible by 64

# Menu constants
BUTTON_WIDTH = 300
BUTTON_HEIGHT = 60
BUTTON_PADDING = 20
MENU_TOP_PADDING = 180  # Distance from top of screen to first button

# Colors for menu
MENU_COLORS = {
    'button': (70, 130, 180),  # Steel blue
    'button_hover': (100, 149, 237),  # Cornflower blue
    'button_text': (255, 255, 255),  # White
    'title': (25, 25, 112),  # Midnight blue
    'background_top': (135, 206, 235),  # Sky blue
    'background_bottom': (176, 226, 255)  # Light sky blue
}

class MenuState:
    def __init__(self, screen: pygame.Surface):
        """Initialize the menu state."""
        self.screen = screen
        self.font_large = pygame.font.Font(None, 74)
        self.font_medium = pygame.font.Font(None, 48)
        
        # Define buttons
        center_x = WINDOW_SIZE // 2
        self.buttons = [
            {
                'text': 'Start Game',
                'rect': pygame.Rect(
                    center_x - BUTTON_WIDTH//2,
                    MENU_TOP_PADDING,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT
                ),
                'action': 'start'
            },
            {
                'text': 'Generate Level',
                'rect': pygame.Rect(
                    center_x - BUTTON_WIDTH//2,
                    MENU_TOP_PADDING + BUTTON_HEIGHT + BUTTON_PADDING,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT
                ),
                'action': 'generate'
            },
            {
                'text': 'Quit',
                'rect': pygame.Rect(
                    center_x - BUTTON_WIDTH//2,
                    MENU_TOP_PADDING + (BUTTON_HEIGHT + BUTTON_PADDING) * 2,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT
                ),
                'action': 'quit'
            }
        ]
        self.hover_button = None
    
    def draw_background(self):
        """Draw gradient background."""
        for y in range(WINDOW_SIZE):
            progress = y / WINDOW_SIZE
            color = tuple(
                int(MENU_COLORS['background_top'][i] * (1 - progress) + 
                    MENU_COLORS['background_bottom'][i] * progress)
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (WINDOW_SIZE, y))
    
    def draw(self):
        """Draw the menu screen."""
        # Draw background
        self.draw_background()
        
        # Draw title
        title = self.font_large.render("AutoLevel Architect", True, MENU_COLORS['title'])
        title_rect = title.get_rect(center=(WINDOW_SIZE//2, MENU_TOP_PADDING - 80))
        self.screen.blit(title, title_rect)
        
        # Draw buttons
        mouse_pos = pygame.mouse.get_pos()
        self.hover_button = None
        
        for button in self.buttons:
            # Check hover state
            if button['rect'].collidepoint(mouse_pos):
                color = MENU_COLORS['button_hover']
                self.hover_button = button
            else:
                color = MENU_COLORS['button']
            
            # Draw button
            pygame.draw.rect(self.screen, color, button['rect'], border_radius=10)
            
            # Draw button text
            text = self.font_medium.render(button['text'], True, MENU_COLORS['button_text'])
            text_rect = text.get_rect(center=button['rect'].center)
            self.screen.blit(text, text_rect)
    
    def handle_click(self, pos) -> str:
        """Handle mouse click in menu. Returns action string."""
        for button in self.buttons:
            if button['rect'].collidepoint(pos):
                return button['action']
        return None

# Constants
GRID_SIZE = 10
CELL_SIZE = 64     # Fixed cell size of 64x64 pixels
PADDING = (WINDOW_SIZE - (GRID_SIZE * CELL_SIZE)) // 2  # Center the grid
FPS = 60

# Physics constants
GRAVITY = 0.8
JUMP_FORCE = -15
MOVE_SPEED = 5
FRICTION = 0.9
TERMINAL_VELOCITY = 15

# Colors and styles
COLORS = {
    0: (135, 206, 235),  # Empty space - Sky blue
    1: (139, 69, 19),    # Platform/ground - Saddle brown
    2: (169, 169, 169),  # Obstacle - Gray
    3: (50, 205, 50),    # Goal - Lime green
    'grid': (169, 169, 169, 40),  # Grid lines - Semi-transparent gray
    'border': (105, 105, 105, 40),  # Cell borders - Semi-transparent dim gray
    'bg_top': (135, 206, 235),  # Sky blue
    'bg_bottom': (176, 226, 255)  # Light sky blue
}

# Visual styles
CELL_PADDING = 2  # Padding inside each cell
BORDER_WIDTH = 1  # Width of cell borders

# Background settings
CLOUD_COUNT = 5
CLOUD_COLOR = (255, 255, 255, 180)  # Semi-transparent white
SCROLL_SPEED = 0.5  # pixels per frame

def create_tile_texture(color: tuple, size: int, style: str = 'platform') -> pygame.Surface:
    """Create a textured tile surface."""
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    if style == 'platform':
        # Main fill
        pygame.draw.rect(surface, color, (0, 0, size, size))
        
        # Add noise texture
        for _ in range(size * 2):
            x = random.randint(0, size-1)
            y = random.randint(0, size-1)
            shade = random.randint(-20, 20)
            new_color = tuple(
                max(0, min(255, c + shade))
                for c in color[:3]
            ) + (255,)
            surface.set_at((x, y), new_color)
        
        # Add some lines for texture
        for i in range(3):
            y = size * (i + 1) // 4
            shade = -40
            line_color = tuple(
                max(0, c + shade)
                for c in color[:3]
            ) + (150,)
            pygame.draw.line(surface, line_color, (5, y), (size-5, y), 2)
            
    elif style == 'obstacle':
        # Main fill with gradient
        for y in range(size):
            shade = -int(20 * (y / size))
            row_color = tuple(
                max(0, c + shade)
                for c in color[:3]
            ) + (255,)
            pygame.draw.line(surface, row_color, (0, y), (size, y))
            
        # Add cross pattern
        pygame.draw.line(surface, (60, 60, 60, 200), (5, 5), (size-5, size-5), 3)
        pygame.draw.line(surface, (60, 60, 60, 200), (size-5, 5), (5, size-5), 3)
        
    elif style == 'goal':
        # Circular goal marker
        pygame.draw.circle(surface, color, (size//2, size//2), size//3)
        pygame.draw.circle(surface, (255, 255, 255, 150), (size//2, size//2), size//3, 4)
        
        # Add sparkle effect
        for _ in range(4):
            angle = random.random() * 2 * math.pi
            dist = size//4
            x = size//2 + int(math.cos(angle) * dist)
            y = size//2 + int(math.sin(angle) * dist)
            pygame.draw.circle(surface, (255, 255, 255, 200), (x, y), 2)
    
    return surface

class Cloud:
    def __init__(self, width: int, height: int):
        """Initialize a cloud with random properties."""
        self.width = random.randint(80, 150)
        self.height = self.width // 2
        self.x = random.randint(0, width)
        self.y = random.randint(20, height // 3)
        self.speed = SCROLL_SPEED * random.uniform(0.5, 1.5)
        
    def update(self, width: int):
        """Update cloud position."""
        self.x -= self.speed
        if self.x + self.width < 0:
            self.x = width
            self.y = random.randint(20, width // 3)
            
    def draw(self, screen: pygame.Surface):
        """Draw the cloud."""
        # Draw multiple overlapping circles for cloud shape
        cloud_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        centers = [
            (self.width * 0.3, self.height * 0.5),
            (self.width * 0.5, self.height * 0.3),
            (self.width * 0.7, self.height * 0.5),
            (self.width * 0.5, self.height * 0.6),
        ]
        for center_x, center_y in centers:
            pygame.draw.circle(
                cloud_surface, 
                CLOUD_COLOR,
                (int(center_x), int(center_y)), 
                min(self.width, self.height) // 3
            )
        screen.blit(cloud_surface, (int(self.x), int(self.y)))

class GameVisualizer:
    def __init__(self):
        """Initialize the game visualizer."""
        self.screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
        pygame.display.set_caption("AutoLevel Architect")
        self.clock = pygame.time.Clock()
        
        # Initialize audio
        self.sound_manager = SoundManager()
        
        # Initialize fonts
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Initialize states
        self.in_menu = True
        self.menu = MenuState(self.screen)
        
        # Initialize game state
        self.levels_completed = 0
        self.current_difficulty = 1
        
        # Initialize game components as None
        self.generator = None
        self.level = None
        self.player = None
        self.clouds = None
        self.tile_textures = None
        self.current_level_id = None
        
    def _initialize_game(self):
        """Initialize or reset the game state."""
        # Create level generator if not exists
        if self.generator is None:
            self.generator = create_generator(
                api_key=, 
                provider="groq"
            )
        
        # Generate initial level
        self.level = self.generator.generate_level(difficulty=self.current_difficulty)
        self.level = self.generator.add_random_start(self.level)
        
        # Create player at a valid starting position
        self.player = self._create_player()
        
        # Create background elements
        self.clouds = [Cloud(WINDOW_SIZE, WINDOW_SIZE) for _ in range(CLOUD_COUNT)]
        self.tile_textures = self._create_tile_textures()
        
        # Ensure the player is properly initialized
        if not hasattr(self.player, 'reached_goal'):
            self.player.reached_goal = False
        
        # UI state
        self.show_help = True
        self.status_message = "Welcome to AutoLevel Architect!"
        self.status_time = pygame.time.get_ticks()
        self.level_complete_time = 0
        self.completing_level = False
        
        # Level logging
        self.current_level_id = None
        self.log_file = "levels_log.json"
        self._ensure_log_file()
        
    def _create_tile_textures(self) -> Dict[int, pygame.Surface]:
        """Create textures for different tile types."""
        return {
            1: create_tile_texture(COLORS[1], CELL_SIZE - 2*CELL_PADDING, 'platform'),
            2: create_tile_texture(COLORS[2], CELL_SIZE - 2*CELL_PADDING, 'obstacle'),
            3: create_tile_texture(COLORS[3], CELL_SIZE - 2*CELL_PADDING, 'goal')
        }
        
    def _ensure_log_file(self):
        """Ensure the log file exists and is properly initialized."""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                json.dump({"levels": []}, f, indent=2)
    
    def _log_level(self, status: str):
        """Log level information to the JSON file."""
        try:
            # Read existing logs
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            
            # Create new level entry
            level_entry = {
                "id": self.current_level_id,
                "timestamp": str(pygame.time.get_ticks()),
                "difficulty": self.current_difficulty,
                "status": status,
                "level_number": self.levels_completed,
                "layout": self.level
            }
            
            # Update or append the entry
            if self.current_level_id is not None:
                # Find and update existing entry if it exists
                for i, entry in enumerate(logs["levels"]):
                    if entry["id"] == self.current_level_id:
                        logs["levels"][i] = level_entry
                        break
                else:
                    logs["levels"].append(level_entry)
            else:
                logs["levels"].append(level_entry)
            
            # Write updated logs
            with open(self.log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            print(f"Error logging level: {str(e)}")
    
    def _create_player(self) -> Player:
        """Create a player at a valid starting position."""
        # Start from the left side in row 8 (one row up from bottom)
        for x in range(GRID_SIZE):
            if (self.level[8][x] == 1 and  # Platform in row 8
                self.level[7][x] == 0):    # Space above for player
                return Player(
                    x * CELL_SIZE + PADDING + (CELL_SIZE - 32) // 2,  # Center on platform
                    7 * CELL_SIZE + PADDING + (CELL_SIZE - 48)        # Align with platform
                )
        
        # Fallback to a safe position on the left side
        self.level[8][1] = 1  # Ensure there's a platform
        self.level[7][1] = 0  # Clear space for player
        return Player(
            CELL_SIZE + PADDING + (CELL_SIZE - 32) // 2,
            7 * CELL_SIZE + PADDING + (CELL_SIZE - 48)
        )
    
    def draw_grid(self):
        """Draw the grid lines."""
        for i in range(GRID_SIZE + 1):
            # Vertical lines
            pygame.draw.line(
                self.screen,
                COLORS['grid'],
                (i * CELL_SIZE, 0),
                (i * CELL_SIZE, WINDOW_SIZE)
            )
            # Horizontal lines
            pygame.draw.line(
                self.screen,
                COLORS['grid'],
                (0, i * CELL_SIZE),
                (WINDOW_SIZE, i * CELL_SIZE)
            )
    
    def draw_background(self):
        """Draw scrolling background with gradient and clouds."""
        # Draw sky gradient
        for y in range(WINDOW_SIZE):
            progress = y / WINDOW_SIZE
            color = tuple(
                int(COLORS['bg_top'][i] * (1 - progress) + COLORS['bg_bottom'][i] * progress)
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (WINDOW_SIZE, y))
        
        # Update and draw clouds
        for cloud in self.clouds:
            cloud.update(WINDOW_SIZE)
            cloud.draw(self.screen)
    
    def draw_level(self, level: List[List[int]], screen: pygame.Surface):
        """
        Draw the level grid with styled cells.
        
        Args:
            level (List[List[int]]): 2D grid of cell types
            screen (pygame.Surface): Pygame surface to draw on
        """
        # Draw background first
        self.draw_background()
        
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                cell_type = level[y][x]
                
                # Skip empty cells (they're part of the background)
                if cell_type == 0:
                    continue
                
                # Calculate cell position with padding to center the grid
                pos_x = PADDING + (x * CELL_SIZE)
                pos_y = PADDING + (y * CELL_SIZE)
                
                # Create the cell rectangle
                main_rect = pygame.Rect(
                    pos_x + CELL_PADDING,
                    pos_y + CELL_PADDING,
                    CELL_SIZE - (2 * CELL_PADDING),
                    CELL_SIZE - (2 * CELL_PADDING)
                )
                
                # Draw textured tile
                if cell_type in self.tile_textures:
                    screen.blit(self.tile_textures[cell_type], main_rect)
                    
    def draw_current_level(self):
        """Draw the current level grid."""
        self.draw_level(self.level, self.screen)
    
    def _render_status(self, message: str):
        """Render a status message and update the display immediately."""
        self.status_message = message
        self.status_time = pygame.time.get_ticks()
        
        # Quick render of the message
        self.screen.fill((255, 255, 255))  # Clear screen
        self.draw_current_level()
        self.draw_grid()
        self.draw_ui()
        pygame.display.flip()
    
    def draw_ui(self):
        """Draw all UI elements including help and status."""
        if self.show_help:
            # Draw semi-transparent background for instructions
            help_surface = pygame.Surface((250, 180))  # Made taller for difficulty info
            help_surface.fill((255, 255, 255))
            help_surface.set_alpha(230)
            self.screen.blit(help_surface, (10, 10))
            
            # Draw difficulty info
            difficulty_text = f"Difficulty: {self.current_difficulty}/5"
            levels_text = f"Levels: {self.levels_completed}"
            difficulty_surface = self.small_font.render(difficulty_text, True, (200, 0, 0))
            levels_surface = self.small_font.render(levels_text, True, (0, 0, 200))
            self.screen.blit(difficulty_surface, (20, 20))
            self.screen.blit(levels_surface, (150, 20))
            
            # Draw instructions
            instructions = [
                ("←/→", "Move"),
                ("SPACE", "Jump"),
                ("G", "Generate level"),
                ("M", "Toggle sound"),
                ("R", "Reset difficulty"),
                ("ESC", "Quit"),
                ("H", "Toggle help")
            ]
            
            for i, (key, text) in enumerate(instructions):
                # Key in bold
                key_surface = self.font.render(key, True, (0, 0, 0))
                # Description in normal weight
                text_surface = self.small_font.render(f"- {text}", True, (40, 40, 40))
                
                self.screen.blit(key_surface, (20, 20 + i * 30))
                self.screen.blit(text_surface, (100, 25 + i * 30))
        else:
            # Just show minimal help
            help_text = self.small_font.render("Press H for help", True, (100, 100, 100))
            self.screen.blit(help_text, (10, 10))
        
        # Draw status message with fade-out
        if self.status_message:
            elapsed = pygame.time.get_ticks() - self.status_time
            if elapsed < 3000:  # Show for 3 seconds
                alpha = 255 * (1 - (elapsed / 3000))  # Fade out
                status_surface = self.font.render(self.status_message, True, (0, 0, 0))
                status_surface.set_alpha(alpha)
                x = (WINDOW_SIZE - status_surface.get_width()) // 2
                self.screen.blit(status_surface, (x, WINDOW_SIZE - 40))
    
    def handle_events(self) -> Tuple[bool, str]:
        """
        Handle pygame events.
        
        Returns:
            Tuple[bool, str]: (continue_running, status_message)
        """
        status_message = ""
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, "Closing window..."
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False, "Exiting (ESC pressed)..."
                elif event.key == pygame.K_g:  # Changed to G for generate
                    try:
                        # Generate new level with feedback
                        status_message = "Generating new level..."
                        self._render_status(status_message)
                        self._generate_new_level()
                        status_message = "New level generated!"
                    except Exception as e:
                        status_message = f"Error generating level: {str(e)}"
                elif event.key == pygame.K_SPACE:
                    # Player jump
                    self.player.jump(self.sound_manager)
                elif event.key == pygame.K_m:
                    # Toggle sound
                    is_enabled = self.sound_manager.toggle_sound()
                    status_message = "Sound: " + ("On" if is_enabled else "Off")
                elif event.key == pygame.K_h:
                    # Toggle help overlay
                    self.show_help = not self.show_help
                    status_message = "Showing help" if self.show_help else "Help hidden"
                elif event.key == pygame.K_r:
                    # Log current level as abandoned before reset
                    if self.current_level_id is not None:
                        self._log_level("abandoned")
                    # Reset difficulty
                    self.current_difficulty = 1
                    self.levels_completed = 0
                    self.current_level_id = None
                    status_message = "Difficulty reset to 1/5"
            
            # Add mouse click feedback
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                grid_x = (x - PADDING) // CELL_SIZE
                grid_y = (y - PADDING) // CELL_SIZE
                if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
                    cell_type = self.level[grid_y][grid_x]
                    type_names = {
                        0: "Empty space",
                        1: "Platform/Ground",
                        2: "Obstacle",
                        3: "Goal"
                    }
                    status_message = f"Selected: {type_names.get(cell_type, 'Unknown')}"
        
        return True, status_message
    
    def _generate_new_level(self) -> None:
        """Generate a new level and reset player."""
        # Log completion of previous level if it exists
        if self.current_level_id is not None:
            self._log_level("abandoned")
        
        # Increment difficulty every 3 levels
        self.levels_completed += 1
        if self.levels_completed % 3 == 0:
            self.current_difficulty = min(5, self.current_difficulty + 1)
            self.status_message = f"Difficulty increased to {self.current_difficulty}/5!"
            self.status_time = pygame.time.get_ticks()
            
        try:
            # Generate new level (will always return a valid level or raise an exception)
            self.level = self.generator.generate_level(difficulty=self.current_difficulty)
            self.level = self.generator.add_random_start(self.level)
            self.player = self._create_player()
            self.player.reached_goal = False
            self.completing_level = False
        except Exception as e:
            print(f"Error generating level: {str(e)}")
            # Create a simple test level
            self.level = [
                [0] * 10,  # Empty sky
                [0] * 10,
                [0] * 10,
                [0] * 10,
                [0] * 10,
                [0] * 10,  # Goal platform level
                [0] * 10,
                [0] * 10,  # Starting platform level
                [0] * 10,
                [1] * 10,  # Ground
            ]
            # Add starting platform
            self.level[8][1] = 1
            self.level[8][2] = 1
            self.level[8][3] = 1
            
            # Add middle platform
            self.level[6][4] = 1
            self.level[6][5] = 1
            self.level[6][6] = 1
            
            # Add goal platform
            self.level[5][7] = 1
            self.level[5][8] = 1
            self.level[5][8] = 3  # Goal
            self.player = self._create_player()
            
            # Generate new level ID and log it
            self.current_level_id = str(pygame.time.get_ticks())
            self._log_level("started")
    
    def _handle_level_complete(self) -> None:
        """Handle level completion sequence."""
        current_time = pygame.time.get_ticks()
        
        if not self.completing_level:
            # Start completion sequence
            self.completing_level = True
            self.level_complete_time = current_time
            self.status_message = "Level Complete!"
            self.status_time = current_time
            
            # Play completion sound
            self.sound_manager.play('complete', 0.8)
            
            # Play completion effect
            completion_surface = pygame.Surface((WINDOW_SIZE, WINDOW_SIZE), pygame.SRCALPHA)
            completion_surface.fill((255, 255, 255, 128))  # Semi-transparent white
            self.screen.blit(completion_surface, (0, 0))
            
            # Draw completion message
            font = pygame.font.Font(None, 72)
            text = font.render("Level Complete!", True, (50, 205, 50))
            text_rect = text.get_rect(center=(WINDOW_SIZE//2, WINDOW_SIZE//2))
            self.screen.blit(text, text_rect)
            pygame.display.flip()
            
        elif current_time - self.level_complete_time >= 2000:  # 2 seconds
            # Log level completion before generating new level
            if self.current_level_id is not None:
                self._log_level("completed")
            # Generate new level
            self._generate_new_level()
    
    def run(self):
        """Main game loop."""
        running = True
        try:
            while running:
                if self.in_menu:
                    # Handle menu events
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            running = False
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            action = self.menu.handle_click(event.pos)
                            if action == 'start':
                                # Initialize game if not already done
                                self._initialize_game()
                                self.in_menu = False
                            elif action == 'generate':
                                self._initialize_game()
                                self._generate_new_level()
                                self.in_menu = False
                            elif action == 'quit':
                                running = False
                    
                    # Draw menu
                    self.menu.draw()
                    
                else:
                    # Handle game events and get status
                    running, status = self.handle_events()
                    if status:
                        self.status_message = status
                        self.status_time = pygame.time.get_ticks()
                    
                    # Ensure we have all required game objects
                    if self.player and self.level:
                        # Check for level completion
                        if self.player.reached_goal:
                            self._handle_level_complete()
                        else:
                            # Handle continuous keyboard input
                            keys = pygame.key.get_pressed()
                            if keys[pygame.K_LEFT]:
                                self.player.move_left()
                            if keys[pygame.K_RIGHT]:
                                self.player.move_right()
                            if keys[pygame.K_SPACE]:
                                self.player.jump()
                            if keys[pygame.K_ESCAPE]:  # Add escape to return to menu
                                self.in_menu = True
                                continue
                            
                            # Update player physics
                            self.player.update(self.level)
                    else:
                        # If game objects aren't initialized, go back to menu
                        self.in_menu = True
                        continue
                    
                    # Clear screen
                    self.screen.fill((255, 255, 255))  # White background
                    
                    # Draw level and UI
                    self.draw_current_level()
                    self.draw_grid()
                    self.player.draw(self.screen)  # Draw player
                    self.draw_ui()
                    
                    if self.completing_level:
                        # Draw completion overlay
                        completion_surface = pygame.Surface((WINDOW_SIZE, WINDOW_SIZE), pygame.SRCALPHA)
                        alpha = max(0, min(128, 128 * (1 - (pygame.time.get_ticks() - self.level_complete_time) / 2000)))
                        completion_surface.fill((255, 255, 255, int(alpha)))
                        self.screen.blit(completion_surface, (0, 0))
                        
                        # Draw completion message with fade
                        font = pygame.font.Font(None, 72)
                        text = font.render("Level Complete!", True, (50, 205, 50))
                        text.set_alpha(int(alpha * 2))
                        text_rect = text.get_rect(center=(WINDOW_SIZE//2, WINDOW_SIZE//2))
                        self.screen.blit(text, text_rect)
                
                # Update display
                pygame.display.flip()
                
                # Control frame rate
                self.clock.tick(FPS)
                
        except Exception as e:
            print(f"Error in game loop: {str(e)}")
        finally:
            print("Shutting down...")
            pygame.quit()
        
        pygame.quit()

def main():
    """Run the game visualizer."""
    visualizer = GameVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()