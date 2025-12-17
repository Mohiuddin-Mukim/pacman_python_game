import pygame
import random
from collections import deque
from settings import TILE_SIZE, GHOST_MOVE_DELAY

SPRITES = {
    "blinky": "assets/sprites/ghosts/red_0.png",
    "pinky":  "assets/sprites/ghosts/pink_0.png",
    "inky":   "assets/sprites/ghosts/cyan_0.png",
    "clyde":  "assets/sprites/ghosts/orange_0.png",
    "default": "assets/sprites/ghosts/blue_0.png" 
}

DIRS = [(1,0), (-1,0), (0,1), (0,-1)]

class Ghost:
    def __init__(self, maze, personality):
        sprite_path = SPRITES.get(personality, SPRITES["default"])
        self.base_image = pygame.transform.scale(pygame.image.load(sprite_path), (36, 36)
        )
        self.image = self.base_image.copy()
        self.spawn(maze)
        self.last_move = 0
        self.frightened = False
        self.mode = "chase"
        self.direction = random.choice(DIRS)
        self.target = None
        self.speed_multiplier = 0.8  # slower than Pacman

    def spawn(self, maze):
        self.col, self.row = maze.get_random_empty_cell()

    def bfs(self, start, target, maze):
        q = deque([start])
        came = {start: None}

        while q:
            c, r = q.popleft()
            if (c, r) == target:
                break

            for dc, dr in DIRS:
                nc, nr = c+dc, r+dr
                if (nc, nr) not in came and not maze.is_wall(nc, nr):
                    came[(nc, nr)] = (c, r)
                    q.append((nc, nr))

        if target not in came:
            return None

        cur = target
        while came[cur] and came[cur] != start:
            cur = came[cur]
        return cur

    def pick_target(self, pacman, maze):
        if self.frightened:
            options = []
            for dc, dr in DIRS:
                nc, nr = self.col+dc, self.row+dr
                if not maze.is_wall(nc, nr):
                    options.append((nc, nr))
            self.target = random.choice(options) if options else (self.col, self.row)
        else:
            corners = {
                "blinky": (1,1),
                "pinky": (maze.cols-2,1),
                "inky": (1, maze.rows-2),
                "clyde": (maze.cols-2, maze.rows-2)
            }
            if self.mode == "scatter":
                self.target = corners[self.personality]
            else:
                self.target = (pacman.col, pacman.row)

    def move(self, pacman, maze, now):
        effective_delay = int(GHOST_MOVE_DELAY / self.speed_multiplier)
        if now - self.last_move < effective_delay:
            return

        if self.target is None or (self.col, self.row) == self.target:
            self.pick_target(pacman, maze)

        if not self.frightened:
            next_cell = self.bfs((self.col, self.row), self.target, maze)
            if next_cell:
                self.col, self.row = next_cell
            else:
                self.random_step(maze)
        else:
            self.col, self.row = self.target

        self.last_move = now

    def random_step(self, maze):
        valid = []
        for dc, dr in DIRS:
            nc, nr = self.col+dc, self.row+dr
            if not maze.is_wall(nc, nr):
                valid.append((nc, nr))
        if valid:
            self.col, self.row = random.choice(valid)

    def set_frightened(self, state):
        self.frightened = state
        if state:
            self.image = self.base_image.copy()
            self.image.fill((0,0,255), special_flags=pygame.BLEND_RGB_ADD)
            self.mode = "scatter"
        else:
            self.image = self.base_image.copy()
            self.mode = "chase"

    def draw(self, screen):
        screen.blit(
            self.image,
            (self.col*TILE_SIZE + 2, self.row*TILE_SIZE + 2)
        )
