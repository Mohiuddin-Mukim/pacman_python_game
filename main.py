import pygame
from menu import main_menu
from settings import *

def main():
    pygame.init()
    pygame.display.init()
    pygame.font.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Pac-Man")

    main_menu(screen)

if __name__ == "__main__":
    main()
