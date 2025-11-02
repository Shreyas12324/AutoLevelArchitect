import random
from collections import deque

class LevelGenerator:
    def __init__(self, width=10, height=10):
        self.width = width
        self.height = height
        self.grid = []

    def generate_level(self, difficulty=1):
        self.grid = [[1 for _ in range(self.width)] for _ in range(self.height)]
        start_pos = (random.randint(1, self.width - 2), random.randint(1, self.height - 2))
        self._carve_path(start_pos[0], start_pos[1])
        self.grid[start_pos[1]][start_pos[0]] = 2

        paths = self._bfs_from(start_pos)
        if not paths or len(paths) < self.width: 
            return self.generate_level(difficulty)

        # 1. Find two distinct, distant endpoints
        endpoints = self._find_dead_ends()
        if len(endpoints) < 2:
            endpoints = self._get_all_floor_tiles()
            if start_pos in endpoints: endpoints.remove(start_pos)
            if len(endpoints) < 2: return self.generate_level(difficulty)

        # 2. Farthest point becomes the door
        door_pos = max(endpoints, key=lambda pos: len(paths.get(pos, [])))
        endpoints.remove(door_pos)
        self.grid[door_pos[1]][door_pos[0]] = 5
        path_to_door = paths[door_pos]

        # 3. Another far point becomes the key
        key_pos = max(endpoints, key=lambda pos: len(paths.get(pos, [])))
        self.grid[key_pos[1]][key_pos[0]] = 4

        # 4. Create a separate exit chamber behind the door
        pre_door_pos = path_to_door[-2] if len(path_to_door) > 1 else start_pos
        dx, dy = door_pos[0] - pre_door_pos[0], door_pos[1] - pre_door_pos[1]
        post_door_pos = (door_pos[0] + dx, door_pos[1] + dy)

        if 0 <= post_door_pos[0] < self.width and 0 <= post_door_pos[1] < self.height:
            self.grid[post_door_pos[1]][post_door_pos[0]] = 0 # Create opening
            self._carve_path(post_door_pos[0], post_door_pos[1], carve_size=max(2, self.width // 4))
            exit_paths = self._bfs_from(post_door_pos)
            if exit_paths:
                exit_pos = max(exit_paths, key=lambda pos: len(exit_paths[pos]))
                self.grid[exit_pos[1]][exit_pos[0]] = 3
            else: # Fallback
                self.grid[post_door_pos[1]][post_door_pos[0]] = 3
        else: # Fallback if door is at edge
            self.grid[pre_door_pos[1]][pre_door_pos[0]] = 3

        return self.grid

    def _get_all_floor_tiles(self, exclude=[]):
        exclude_set = set(exclude)
        tiles = []
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x] not in [1, 2] and (x, y) not in exclude_set:
                    tiles.append((x, y))
        return tiles

    def _get_adjacent_tiles(self, x, y):
        tiles = []
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                tiles.append((nx, ny))
        return tiles

    def _find_dead_ends(self, exclude=[]):
        exclude_set = set(exclude)
        dead_ends = []
        floor_tiles = self._get_all_floor_tiles()
        for x, y in floor_tiles:
            if (x, y) in exclude_set: continue
            walkable_neighbors = 0
            for nx, ny in self._get_adjacent_tiles(x, y):
                if self.grid[ny][nx] != 1: walkable_neighbors += 1
            if walkable_neighbors == 1: dead_ends.append((x, y))
        return dead_ends

    def _carve_path(self, x, y, carve_size=None):
        if carve_size is None: carve_size = self.width * self.height
        stack = [(x, y)]
        self.grid[y][x] = 0
        carved_count = 1
        while stack and carved_count < carve_size:
            cx, cy = stack[-1]
            neighbors = self._get_unvisited_neighbors(cx, cy, 2)
            if neighbors:
                nx, ny = random.choice(neighbors)
                self.grid[ny][nx] = 0
                self.grid[cy + (ny - cy) // 2][cx + (nx - cx) // 2] = 0
                stack.append((nx, ny))
                carved_count += 1
            else: stack.pop()

    def _get_unvisited_neighbors(self, x, y, step):
        neighbors = []
        for dx, dy in [(0, -step), (0, step), (-step, 0), (step, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height and self.grid[ny][nx] == 1:
                neighbors.append((nx, ny))
        return neighbors

    def _bfs_from(self, start_pos, ignore_pos=None):
        queue = deque([start_pos])
        paths = {start_pos: [start_pos]}
        visited = {start_pos}
        if ignore_pos: visited.add(ignore_pos)

        while queue:
            (cx, cy) = queue.popleft()
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and (nx, ny) not in visited:
                    if self.grid[ny][nx] != 1:
                        visited.add((nx, ny)); paths[(nx, ny)] = paths[(cx, cy)] + [(nx, ny)]; queue.append((nx, ny))
        return paths