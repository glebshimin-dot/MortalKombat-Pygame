import pygame
from .settings import ASSETS, FRAME_MS

ACTIONS = ('idle', 'walk', 'jump', 'attack1', 'attack2', 'hurt', 'death')


def load_animations(name, steps):
    # Отдельные PNG имеют приоритет над исходным спрайт-листом.
    path = ASSETS / 'images' / name / 'Sprites' / (name + '.png')
    try:
        sheet = pygame.image.load(path).convert_alpha()
    except (pygame.error, OSError):
        sheet = None
    animations = {}
    for row, action in enumerate(ACTIONS):
        frames = []
        for file in sorted((ASSETS / 'characters' / name / action).glob('*.png')):
            try:
                frames.append(pygame.transform.scale(pygame.image.load(file).convert_alpha(), (400, 400)))
            except (pygame.error, OSError):
                pass
        if not frames and sheet:
            for col in range(steps[row]):
                rect = pygame.Rect(col * 100, row * 100, 100, 100)
                if sheet.get_rect().contains(rect):
                    frames.append(pygame.transform.scale(sheet.subsurface(rect), (400, 400)))
        if not frames:
            frames = animations.get('idle', [])
        if not frames:
            image = pygame.Surface((400, 400), pygame.SRCALPHA)
            pygame.draw.rect(image, (200, 120, 80), (200, 92, 80, 180))
            frames = [image]
        animations[action] = frames
    return animations


class Animation:
    def __init__(self, frames):
        self.frames = frames
        self.action = 'idle'
        self.index = 0
        self.updated = pygame.time.get_ticks()

    def set(self, action):
        if action != self.action:
            self.action, self.index = action, 0
            self.updated = pygame.time.get_ticks()

    def update(self):
        now = pygame.time.get_ticks()
        finished = False
        if now - self.updated >= FRAME_MS[self.action]:
            self.updated = now
            self.index += 1
            if self.index >= len(self.frames[self.action]):
                finished = True
                self.index = len(self.frames[self.action]) - 1 if self.action == 'death' else 0
        return finished

    @property
    def image(self):
        return self.frames[self.action][self.index]
