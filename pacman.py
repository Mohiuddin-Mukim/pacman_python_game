import pygame
from settings import TILE_SIZE, PACMAN_MOVE_DELAY

class Pacman:
    def __init__(self, maze):
        self.frames = [
            pygame.transform.scale(
                pygame.image.load(f"assets/sprites/pacman/pacman_{i}.png"), (36,36)
            ) for i in range(3)
        ]

        self.chomp = pygame.mixer.Sound("assets/sounds/chomp.wav")
        self.frame = 0
        self.last_anim = 0
        self.last_move = 0
        self.direction = (0,0)
        self.spawn(maze)

    def spawn(self, maze):
        self.col, self.row = maze.get_random_empty_cell()

    def move(self, keys, maze, now):
        if now - self.last_move < PACMAN_MOVE_DELAY:
            return

        dx = dy = 0
        if keys[pygame.K_LEFT]: dx = -1
        elif keys[pygame.K_RIGHT]: dx = 1
        elif keys[pygame.K_UP]: dy = -1
        elif keys[pygame.K_DOWN]: dy = 1

        if dx or dy:
            nc, nr = self.col+dx, self.row+dy
            if not maze.is_wall(nc, nr):
                self.col, self.row = nc, nr
                self.direction = (dx, dy)
                self.last_move = now
                self.chomp.play()

    def draw(self, screen):
        if pygame.time.get_ticks() - self.last_anim > 100:
            self.frame = (self.frame + 1) % 3
            self.last_anim = pygame.time.get_ticks()

        screen.blit(
            self.frames[self.frame],
            (self.col*TILE_SIZE + 2, self.row*TILE_SIZE + 2)
        )
