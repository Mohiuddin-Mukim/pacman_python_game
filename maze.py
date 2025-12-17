import pygame
import random
from settings import TILE_SIZE, NEON_BLUE, BRICK_RED, BRICK_DARK

class Maze:
    def __init__(self, rows, cols):
        self.rows = rows if rows % 2 else rows + 1
        self.cols = cols if cols % 2 else cols + 1
        self.grid = [["1"] * self.cols for _ in range(self.rows)]
        self.generate()
        self.remove_extra_walls()

    def generate(self):
        stack = [(1, 1)]
        self.grid[1][1] = "0"

        while stack:
            c, r = stack[-1]
            neighbors = []

            for dc, dr in [(2,0),(-2,0),(0,2),(0,-2)]:
                nc, nr = c+dc, r+dr
                if 1 <= nc < self.cols-1 and 1 <= nr < self.rows-1:
                    if self.grid[nr][nc] == "1":
                        neighbors.append((nc, nr))

            if neighbors:
                nc, nr = random.choice(neighbors)
                self.grid[(r+nr)//2][(c+nc)//2] = "0"
                self.grid[nr][nc] = "0"
                stack.append((nc, nr))
            else:
                stack.pop()

        # Slightly open up the maze during generation (optional)
        for r in range(1, self.rows-1):
            for c in range(1, self.cols-1):
                if self.grid[r][c] == "1" and random.random() < 0.15:
                    self.grid[r][c] = "0"

    def remove_extra_walls(self):
        # Increase the chance to remove walls inside maze (more paths)
        for r in range(1, self.rows-1):
            for c in range(1, self.cols-1):
                if self.grid[r][c] == "1" and random.random() < 0.4:
                    self.grid[r][c] = "0"

    def draw_brick(self, screen, x, y):
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, BRICK_RED, rect)
        pygame.draw.line(screen, BRICK_DARK, rect.topleft, rect.topright, 2)
        pygame.draw.line(screen, BRICK_DARK, rect.midleft, rect.midright, 2)

    def draw(self, screen):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == "1":
                    x, y = c*TILE_SIZE, r*TILE_SIZE

                    # BORDER = BRICK
                    if r in (0, self.rows-1) or c in (0, self.cols-1):
                        self.draw_brick(screen, x, y)
                    else:
                        glow = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
                        pygame.draw.rect(glow, (*NEON_BLUE, 50), glow.get_rect(), border_radius=6)
                        screen.blit(glow, (x,y))
                        pygame.draw.rect(
                            screen, NEON_BLUE,
                            (x,y,TILE_SIZE,TILE_SIZE), 2, border_radius=6
                        )

    def is_wall(self, c, r):
        return (
            c < 0 or r < 0 or
            c >= self.cols or r >= self.rows or
            self.grid[r][c] == "1"
        )

    def get_random_empty_cell(self):
        while True:
            c = random.randrange(self.cols)
            r = random.randrange(self.rows)
            if self.grid[r][c] == "0":
                return c, r
