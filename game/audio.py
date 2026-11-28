"""Загрузка и управление музыкой, эффектами и голосами."""
import pygame
from .settings import ASSETS, AUDIO_ENABLED, MUSIC_VOLUME, EFFECTS_VOLUME


class Audio:
    def __init__(self, enabled=AUDIO_ENABLED, music_volume=MUSIC_VOLUME,
                 effects_volume=EFFECTS_VOLUME):
        self.enabled = enabled
        self.music_volume = max(0.0, min(1.0, music_volume))
        self.effects_volume = max(0.0, min(1.0, effects_volume))
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error:
            pass

    def sound(self, name):
        return self.load_sound(ASSETS / 'audio' / name)

    def load_sound(self, path):
        try:
            return pygame.mixer.Sound(str(path))
        except (pygame.error, OSError):
            return None

    def play(self, sound):
        if self.enabled and sound:
            sound.set_volume(self.effects_volume)
            sound.play()

    def music(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.load(ASSETS / 'audio' / 'song.mp3')
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)
        except (pygame.error, OSError):
            pass

    def pause(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.pause()
            pygame.mixer.pause()

    def resume(self):
        if self.enabled and pygame.mixer.get_init():
            pygame.mixer.music.unpause()
            pygame.mixer.unpause()

    def stop_effects(self):
        if pygame.mixer.get_init():
            pygame.mixer.stop()
