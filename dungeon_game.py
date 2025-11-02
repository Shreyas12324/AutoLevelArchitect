import pygame
import sys
from level_generator import LevelGenerator
from level_evaluator import LevelEvaluator

# --- Constants ---
SCREEN_WIDTH, SCREEN_HEIGHT = 600, 600
MAX_RETRIES = 200 # Increased retries for complex generation

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

# Fallback color map
COLOR_MAP = {
    0: LIGHT_GRAY, # Floor
    1: DARK_GRAY,  # Wall
    2: BLUE,       # Player
    3: GREEN,      # Exit
    4: YELLOW,     # Key
    5: RED,        # Locked Door
}

FOG_COLOR = (50, 50, 50)

def dim_color(color):
    return tuple(c // 2 for c in color)

def find_player_start(level):
    for y, row in enumerate(level):
        for x, tile in enumerate(row):
            if tile == 2:
                return [x, y]
    return None

def generate_solvable_level(screen, grid_size, difficulty):
    # This screen is the only thing the user sees, so we make it clear.
    screen.fill(BLACK)
    draw_message(screen, "Generating Level... Please Wait...", size=30)
    pygame.display.flip()

    generator = LevelGenerator(width=grid_size, height=grid_size)
    evaluator = LevelEvaluator()

    for attempt in range(MAX_RETRIES):
        level = generator.generate_level(difficulty)
        if evaluator.is_solvable(level):
            print(f"✅ Level is solvable after {attempt} retries.")
            return level, attempt
    
    print(f"🚨 Failed to generate a solvable level after {MAX_RETRIES} attempts.")
    return None, MAX_RETRIES

def draw_grid(screen, level, player_pos, visited_tiles, grid_size, cell_size, vision_radius):
    px, py = player_pos
    for y in range(grid_size):
        for x in range(grid_size):
            tile_val = level[y][x]
            rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
            color = COLOR_MAP.get(tile_val, BLACK)
            
            distance = max(abs(x - px), abs(y - py))
            if distance > vision_radius:
                if (x, y) in visited_tiles:
                    color = dim_color(color)
                else:
                    color = FOG_COLOR

            pygame.draw.rect(screen, color, rect)

def draw_message(screen, message, size=74, y_offset=0):
    font = pygame.font.Font(None, size)
    text_surface = font.render(message, True, WHITE)
    text_rect = text_surface.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + y_offset))
    screen.blit(text_surface, text_rect)

def draw_help_screen(screen):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    draw_message(screen, "--- CONTROLS ---", size=50, y_offset=-100)
    draw_message(screen, "Arrow Keys: Move", size=30, y_offset=-50)
    draw_message(screen, "H: Toggle this help", size=30, y_offset=0)
    draw_message(screen, "ESC: Quit game", size=30, y_offset=50)

def draw_summary_screen(screen, stats):
    screen.fill(BLACK)
    draw_message(screen, "--- SUMMARY ---", size=60, y_offset=-200)
    draw_message(screen, f"Levels Completed: {stats['levels']}", size=30, y_offset=-150)
    draw_message(screen, f"Total Time: {stats['time']:.2f}s", size=30, y_offset=-100)
    draw_message(screen, f"Avg. Difficulty: {stats['avg_difficulty']:.2f}", size=30, y_offset=-50)
    draw_message(screen, f"AI Retries: {stats['retries']}", size=30, y_offset=0)
    draw_message(screen, "Press [R] to Restart", size=40, y_offset=100)
    draw_message(screen, "Press [ESC] to Quit", size=40, y_offset=150)

def draw_hud(screen, level, total_levels):
    font = pygame.font.Font(None, 30)
    text_surface = font.render(f"Level: {level}/{total_levels}", True, WHITE)
    screen.blit(text_surface, (10, 10))

def main(game_settings, num_levels_to_play):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Dungeon Game")
    clock = pygame.time.Clock()

    GRID_SIZE = game_settings["size"]
    CELL_SIZE = SCREEN_WIDTH // GRID_SIZE
    base_difficulty = game_settings["difficulty_val"]
    vision_radius = 1 if base_difficulty > 4 else 2

    game_state = "PLAYING"
    running = True
    show_help = False
    
    start_time = pygame.time.get_ticks()
    final_time = 0
    total_retries = 0
    total_difficulty = 0

    level_number = 1
    current_difficulty = base_difficulty + level_number - 1
    level, retries = generate_solvable_level(screen, GRID_SIZE, current_difficulty)
    if level is None: pygame.quit(); sys.exit("ERROR: Failed to generate initial level.")

    total_retries += retries
    total_difficulty += current_difficulty
    player_pos = find_player_start(level)
    has_key = False
    visited_tiles = {tuple(player_pos)}
    message_text, message_timer = "", 0

    while running:
        level_complete = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                if event.key == pygame.K_h: show_help = not show_help

                if game_state == "PLAYING" and not show_help:
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP: dy = -1
                    elif event.key == pygame.K_DOWN: dy = 1
                    elif event.key == pygame.K_LEFT: dx = -1
                    elif event.key == pygame.K_RIGHT: dx = 1

                    if dx != 0 or dy != 0:
                        new_x, new_y = player_pos[0] + dx, player_pos[1] + dy
                        if 0 <= new_x < GRID_SIZE and 0 <= new_y < GRID_SIZE:
                            target_cell = level[new_y][new_x]
                            can_move = False
                            if target_cell in [0, 2, 4]: can_move = True
                            elif target_cell == 5:
                                if has_key: can_move = True; message_text, message_timer = "🚪 Door unlocked!", 120
                                else: message_text, message_timer = "Collect the key first!", 120
                            elif target_cell == 3:
                                if has_key: can_move = True; level_complete = True
                                else: can_move = True; message_text, message_timer = "You need the key to exit!", 120

                            if can_move:
                                if target_cell == 4: has_key = True; message_text, message_timer = "🔑 Key collected!", 120
                                level[player_pos[1]][player_pos[0]] = 0
                                player_pos = [new_x, new_y]
                                level[new_y][new_x] = 2
                                visited_tiles.add(tuple(player_pos))
                
                elif game_state == "SUMMARY":
                    if event.key == pygame.K_r: main(game_settings, num_levels_to_play)

        if game_state == "PLAYING":
            screen.fill(BLACK)
            draw_grid(screen, level, player_pos, visited_tiles, GRID_SIZE, CELL_SIZE, vision_radius)
            draw_hud(screen, level_number, num_levels_to_play)
            if message_timer > 0: draw_message(screen, message_text, size=40); message_timer -= 1
            if show_help: draw_help_screen(screen)
        
        elif game_state == "SUMMARY":
            if final_time == 0: final_time = (pygame.time.get_ticks() - start_time) / 1000
            stats = {
                "levels": level_number - 1,
                "time": final_time,
                "avg_difficulty": total_difficulty / (level_number - 1) if (level_number - 1) > 0 else 0,
                "retries": total_retries
            }
            draw_summary_screen(screen, stats)

        pygame.display.flip()

        if game_state == "PLAYING" and level_complete:
            if level_number >= num_levels_to_play:
                game_state = "SUMMARY"
            else:
                screen.fill(BLACK)
                draw_message(screen, f"Level {level_number} Complete!");
                pygame.display.flip()
                pygame.time.wait(2000)

                level_number += 1
                
                screen.fill(BLACK)
                draw_message(screen, f"Loading Level {level_number}...", size=40)
                pygame.display.flip()
                pygame.time.wait(500)

                current_difficulty = base_difficulty + level_number - 1
                level, retries = generate_solvable_level(screen, GRID_SIZE, current_difficulty)
                if level is None: running = False
                else:
                    total_retries += retries; total_difficulty += current_difficulty
                    player_pos = find_player_start(level); has_key = False
                    visited_tiles = {tuple(player_pos)}
        
        clock.tick(60)

    pygame.quit()
    sys.exit()
