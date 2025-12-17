import pygame, sys
from settings import *
from game import Game

class Button:
    def __init__(self, rect, text, font, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.shadow_offset = 4

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        # Draw shadow
        shadow_rect = self.rect.copy()
        shadow_rect.topleft = (self.rect.left + self.shadow_offset, self.rect.top + self.shadow_offset)
        pygame.draw.rect(screen, (50,50,50), shadow_rect, border_radius=12)

        # Draw button
        if self.rect.collidepoint(mouse):
            pygame.draw.rect(screen, self.hover_color, self.rect, border_radius=12)
        else:
            pygame.draw.rect(screen, self.color, self.rect, border_radius=12)

        # Draw text
        txt_surf = self.font.render(self.text, True, self.text_color)
        screen.blit(txt_surf, (self.rect.centerx - txt_surf.get_width()//2,
                               self.rect.centery - txt_surf.get_height()//2))

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

def main_menu(screen):
    font = pygame.font.SysFont("comicsansms", 60, bold=True)
    clock = pygame.time.Clock()

    pygame.mixer.music.load("assets/sounds/intro.wav")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)

    volume = 0.5
    muted = False
    fullscreen = False

    start_btn = Button((SCREEN_WIDTH//2-140, 250, 280, 60), "Start Game", font, NEON_BLUE, (0,255,180))
    options_btn = Button((SCREEN_WIDTH//2-140, 340, 280, 60), "Options", font, NEON_BLUE, (0,255,180))
    exit_btn = Button((SCREEN_WIDTH//2-140, 430, 280, 60), "Exit", font, NEON_BLUE, (0,255,180))

    while True:
        screen.fill(BLACK)

        # Title with glow effect
        title_font = pygame.font.SysFont("comicsansms", 80, bold=True)
        title_surf = title_font.render("PAC-MAN", True, YELLOW)
        glow = pygame.Surface((title_surf.get_width()+20, title_surf.get_height()+20), pygame.SRCALPHA)
        pygame.draw.rect(glow, (255,255,0,60), glow.get_rect(), border_radius=12)
        screen.blit(glow, (SCREEN_WIDTH//2 - glow.get_width()//2, 140))
        screen.blit(title_surf, (SCREEN_WIDTH//2 - title_surf.get_width()//2, 150))

        for btn in [start_btn, options_btn, exit_btn]:
            btn.draw(screen)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if start_btn.is_clicked(event):
                pygame.mixer.music.stop()
                Game(screen, volume, fullscreen).run()

            if options_btn.is_clicked(event):
                volume, muted, fullscreen = options_menu(screen, volume, muted, fullscreen)

            if exit_btn.is_clicked(event):
                pygame.quit(); sys.exit()

        clock.tick(60)

def options_menu(screen, volume, muted, fullscreen):
    font = pygame.font.SysFont("comicsansms", 40)
    clock = pygame.time.Clock()

    vol_up_btn = Button((SCREEN_WIDTH//2-140, 250, 280, 60), "Volume +", font, NEON_BLUE, (0,255,180))
    vol_down_btn = Button((SCREEN_WIDTH//2-140, 330, 280, 60), "Volume -", font, NEON_BLUE, (0,255,180))
    mute_btn = Button((SCREEN_WIDTH//2-140, 410, 280, 60), "Mute/Unmute", font, NEON_BLUE, (0,255,180))
    fs_btn = Button((SCREEN_WIDTH//2-140, 490, 280, 60), "Toggle Fullscreen", font, NEON_BLUE, (0,255,180))
    back_btn = Button((SCREEN_WIDTH//2-140, 570, 280, 60), "Back", font, NEON_BLUE, (0,255,180))

    while True:
        screen.fill(BLACK)

        # Title
        title_font = pygame.font.SysFont("comicsansms", 60, bold=True)
        title_surf = title_font.render("OPTIONS", True, YELLOW)
        screen.blit(title_surf, (SCREEN_WIDTH//2 - title_surf.get_width()//2, 150))

        vol_text = font.render(f"Volume: {int(volume*100)}%", True, WHITE)
        screen.blit(vol_text, (SCREEN_WIDTH//2 - vol_text.get_width()//2, 200))

        for btn in [vol_up_btn, vol_down_btn, mute_btn, fs_btn, back_btn]:
            btn.draw(screen)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if vol_up_btn.is_clicked(event):
                volume = min(1.0, volume + 0.1)
                pygame.mixer.music.set_volume(0 if muted else volume)

            if vol_down_btn.is_clicked(event):
                volume = max(0.0, volume - 0.1)
                pygame.mixer.music.set_volume(0 if muted else volume)

            if mute_btn.is_clicked(event):
                muted = not muted
                pygame.mixer.music.set_volume(0 if muted else volume)

            if fs_btn.is_clicked(event):
                fullscreen = not fullscreen
                if fullscreen:
                    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
                else:
                    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)

            if back_btn.is_clicked(event):
                return volume, muted, fullscreen

        clock.tick(60)
