from collections import deque

class LevelEvaluator:
    def is_solvable(self, level):
        if not level or not level[0]:
            return False

        rows, cols = len(level), len(level[0])
        start_pos = None

        for r in range(rows):
            for c in range(cols):
                if level[r][c] == 2:
                    start_pos = (r, c)
                    break
            if start_pos:
                break

        if not start_pos:
            return False  # No player start found

        # State: (row, col, has_key)
        queue = deque([(start_pos[0], start_pos[1], False)])
        visited = set([(start_pos[0], start_pos[1], False)])

        while queue:
            r, c, has_key = queue.popleft()

            # Check for exit
            if level[r][c] == 3:
                return True

            # Explore neighbors
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nr, nc = r + dr, c + dc

                if 0 <= nr < rows and 0 <= nc < cols:
                    cell = level[nr][nc]
                    new_has_key = has_key or cell == 4

                    if (nr, nc, new_has_key) in visited:
                        continue

                    # Movement rules
                    if cell in [0, 3, 4]:  # Empty floor, exit, or key
                        visited.add((nr, nc, new_has_key))
                        queue.append((nr, nc, new_has_key))
                    elif cell == 5 and has_key:  # Locked door with key
                        visited.add((nr, nc, new_has_key))
                        queue.append((nr, nc, new_has_key))

        return False
