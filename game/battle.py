import pygame
from .fighter import Fighter
from .settings import WIDTH, HEIGHT

class Battle:
    def __init__(self, audio, background):
        self.audio, self.background = audio, background
        self.score = [0, 0]
        self.reset()

    def reset(self):
        punch = self.audio.sound('punch.mp3')
        self.fighters = [Fighter(1, 'shaggy', 200, [punch, punch]), Fighter(2, 'horseman', 700, [self.audio.sound('sword.wav'), self.audio.sound('magic.wav')])]
        self.round_end = None

    def update(self, keys):
        a, b = self.fighters
        a.update(keys, b, self.round_end is None)
        b.update(keys, a, self.round_end is None)
        if self.round_end is None and (a.health <= 0 or b.health <= 0):
            winner = 1 if a.health <= 0 else 0
            self.score[winner] += 1
            self.round_end = pygame.time.get_ticks()
        if self.round_end is not None and pygame.time.get_ticks() - self.round_end >= 2000:
            if max(self.score) >= 2:
                return self.score.index(max(self.score)) + 1
            self.reset()
        return None

    def draw(self, screen, font):
        screen.blit(self.background, (0, 0))
        for fighter in self.fighters:
            fighter.draw(screen)
        for i, fighter in enumerate(self.fighters):
            x = 20 if i == 0 else 580
            pygame.draw.rect(screen, 'white', (x - 2, 18, 404, 34))
            pygame.draw.rect(screen, 'red', (x, 20, 400, 30))
            pygame.draw.rect(screen, 'green', (x, 20, 400 * fighter.health / 200, 30))
            screen.blit(font.render(f'P{i + 1}: {self.score[i]}', True, 'white'), (x, 60))
