import pygame
from .fighter import Fighter
from .settings import WIDTH, HEIGHT

class Battle:
    def __init__(self, audio, background, characters):
        self.audio, self.background = audio, background
        self.characters = tuple(characters)
        self.score = [0, 0]
        self.reset()

    def reset(self):
        # Останавливаем реплики предыдущего раунда перед созданием новых бойцов.
        for fighter in getattr(self, 'fighters', []):
            if fighter.voice and fighter.voice.channel:
                fighter.voice.channel.stop()
        self.fighters = [
            Fighter(index + 1, character, 200 if index == 0 else 700,
                    [self.audio.sound(name) for name in character.sounds], self.audio)
            for index, character in enumerate(self.characters)
        ]
        self.round_end = None

    def taunt(self, player):
        if self.round_end is None:
            self.fighters[player - 1].taunt()

    def resume_after(self, elapsed):
        # Исключаем время паузы из игровых таймеров.
        if self.round_end is not None:
            self.round_end += elapsed
        for fighter in self.fighters:
            fighter.animation.updated += elapsed
            if fighter.voice:
                fighter.voice.resume_after(elapsed)
            if fighter.last_taunt is not None:
                fighter.last_taunt += elapsed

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
            pygame.draw.rect(screen, 'green', (x, 20, 400 * fighter.health / fighter.character.health, 30))
            label = f'{fighter.character.name}: {self.score[i]}'
            screen.blit(font.render(label, True, 'black'), (x + 2, 62))
            screen.blit(font.render(label, True, 'white'), (x, 60))
