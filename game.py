import pygame, sys, os, random
from settings import *
from maze import Maze
from pacman import Pacman
from ghost import Ghost

HIGHSCORE_FILE = "highscore.txt"

class Game:
    def __init__(self, screen, volume=0.5, fullscreen=False):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont(None, 72)
        self.font = pygame.font.SysFont(None, 36)

        self.score = 0
        self.level = 1
        self.lives = DEFAULT_LIVES
        self.highscore = self.load_highscore()

        self.volume = volume
        self.fullscreen = fullscreen
        self.eat = pygame.mixer.Sound("assets/sounds/eat.wav")
        self.death = pygame.mixer.Sound("assets/sounds/death.wav")
        self.power_up_time = 0
        self.power_active = False

        self.load_level()

    def load_highscore(self):
        if not os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE,"w") as f: f.write("0")
        with open(HIGHSCORE_FILE,"r") as f:
            return int(f.read())

    def save_highscore(self):
        if self.score > self.highscore:
            with open(HIGHSCORE_FILE,"w") as f:
                f.write(str(self.score))
            self.highscore = self.score

    def load_level(self):
        rows = BASE_MAZE_ROWS + (self.level-1)*MAZE_GROWTH
        cols = BASE_MAZE_COLS + (self.level-1)*MAZE_GROWTH

        self.maze = Maze(rows, cols)
        self.pacman = Pacman(self.maze)

        # Spawn ghosts
        self.ghosts = []
        ghost_count = 4 + (self.level-1)*2
        ghost_names = ["blinky","pinky","inky","clyde"]
        while len(ghost_names) < ghost_count:
            ghost_names.append(f"ghost{len(ghost_names)}")
        for gname in ghost_names:
            g = Ghost(self.maze, gname)
            while abs(g.col - self.pacman.col) + abs(g.row - self.pacman.row) < 6:
                g.spawn(self.maze)
            g.last_move -= 500
            self.ghosts.append(g)

        self.food = [(c,r) for r in range(rows) for c in range(cols)
                     if self.maze.grid[r][c]=="0"]

    def game_over_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)

        while True:
            self.screen.blit(overlay,(0,0))

            title = self.font_big.render("GAME OVER", True, YELLOW)
            score = self.font.render(f"Score: {self.score}", True, WHITE)
            high = self.font.render(f"High Score: {self.highscore}", True, WHITE)
            hint = self.font.render("ENTER - Restart   ESC - Menu", True, WHITE)

            self.screen.blit(title,(SCREEN_WIDTH//2-160,200))
            self.screen.blit(score,(SCREEN_WIDTH//2-80,300))
            self.screen.blit(high,(SCREEN_WIDTH//2-110,340))
            self.screen.blit(hint,(SCREEN_WIDTH//2-180,420))

            pygame.display.update()

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN:
                        return "restart"
                    if e.key == pygame.K_ESCAPE:
                        return "menu"

            self.clock.tick(60)

    def level_up(self):
        self.level += 1
        self.load_level()

    def run(self):
        while True:
            now = pygame.time.get_ticks()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

            keys = pygame.key.get_pressed()
            self.pacman.move(keys, self.maze, now)

            # Move ghosts
            for g in self.ghosts:
                g.move(self.pacman, self.maze, now)
                if (g.col,g.row)==(self.pacman.col,self.pacman.row):
                    if self.power_active:
                        # Eat ghost for points
                        self.score += 50
                        g.spawn(self.maze)
                    else:
                        self.death.play()
                        self.lives -= 1
                        if self.lives <= 0:
                            self.save_highscore()
                            action = self.game_over_screen()
                            if action == "restart":
                                self.__init__(self.screen, self.volume, self.fullscreen)
                                continue
                            return
                        else:
                            self.pacman.spawn(self.maze)

            # Eat food
            pos = (self.pacman.col,self.pacman.row)
            if pos in self.food:
                self.food.remove(pos)
                self.score += 10
                self.eat.play()

                # Activate power pellet randomly (example: if at corner)
                if random.random() < 0.05:
                    self.power_active = True
                    self.power_up_time = now

            # Power-up timer
            if self.power_active and now - self.power_up_time > POWER_TIME:
                self.power_active = False
                for g in self.ghosts:
                    g.set_frightened(False)
            elif self.power_active:
                for g in self.ghosts:
                    g.set_frightened(True)

            # Level complete
            if not self.food:
                self.level_up()

            # Draw
            self.screen.fill(BLACK)
            self.maze.draw(self.screen)

            for f in self.food:
                pygame.draw.circle(self.screen, WHITE,
                    (f[0]*TILE_SIZE+TILE_SIZE//2,f[1]*TILE_SIZE+TILE_SIZE//2),4)

            self.pacman.draw(self.screen)
            for g in self.ghosts:
                g.draw(self.screen)

            # UI
            ui = self.font.render(
                f"Score: {self.score}  High: {self.highscore}  Lives: {self.lives}  Level: {self.level}", True, WHITE)
            self.screen.blit(ui,(10,10))

            if self.power_active:
                timer_text = self.font.render(
                    f"Power: {max(0,(POWER_TIME - (now - self.power_up_time))//1000)}s", True, YELLOW)
                self.screen.blit(timer_text, (SCREEN_WIDTH-180,10))

            pygame.display.update()
            self.clock.tick(FPS)
