import dungeon_game

DIFFICULTY_SETTINGS = {
    "EASY": {"size": 8, "difficulty_val": 1},
    "MEDIUM": {"size": 10, "difficulty_val": 3},
    "HARD": {"size": 12, "difficulty_val": 5}
}

def get_user_settings():
    """Prompts the user for game settings and returns them."""
    while True:
        choice = input("Choose difficulty (Easy, Medium, Hard): ").upper()
        if choice in DIFFICULTY_SETTINGS:
            settings = DIFFICULTY_SETTINGS[choice]
            break
        else:
            print("Invalid choice. Please enter Easy, Medium, or Hard.")

    while True:
        try:
            num_levels = int(input("Enter number of levels to play: "))
            if num_levels > 0:
                break
            else:
                print("Please enter a positive number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            
    return settings, num_levels

if __name__ == '__main__':
    print("--- Dungeon Game Setup ---")
    game_settings, num_levels_to_play = get_user_settings()
    print("\nSettings confirmed. Launching game...")
    dungeon_game.main(game_settings, num_levels_to_play)
