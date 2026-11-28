import pygame
from .settings import ASSETS

class Audio:
    def __init__(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error:
            pass

    def sound(self, name):
        try:
            return pygame.mixer.Sound(ASSETS / 'audio' / name)
        except (pygame.error, OSError):
            return None

    def music(self):
        try:
            pygame.mixer.music.load(ASSETS / 'audio' / 'song.mp3')
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError):
            pass
