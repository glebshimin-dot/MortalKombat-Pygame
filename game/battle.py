import pygame
from .fighter import Fighter
from .characters import CHARACTERS
from .arenas import SeasonalArena
from .commentator import Commentator
from .settings import WIDTH, HEIGHT

class Battle:
    def __init__(self, audio, background, characters):
        self.audio, self.background = audio, background
        self.arenas = SeasonalArena(background)
        self.commentator = Commentator()
        self.transition_started = None
        self.paused_at = None
        self.characters = tuple(characters)
        self.score = [0, 0]
        self.round_number = 1
        self.small_font = pygame.font.Font(None, 22)
        self.round_font = pygame.font.Font(None, 30)
        self.reserve = next((character for character in CHARACTERS.values()
                             if character.id not in {c.id for c in self.characters}), None)
        self.stats = {character.id: {'wins': 0, 'losses': 0, 'streak': 0, 'best': 0}
                      for character in CHARACTERS.values()}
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

    def pause(self, now):
        self.paused_at = now

    def resume_after(self, elapsed):
        self.paused_at = None
        # Исключаем время паузы из игровых таймеров.
        if self.round_end is not None:
            self.round_end += elapsed
        if self.transition_started is not None:
            self.transition_started += elapsed
        self.commentator.resume_after(elapsed)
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
            self.round_end = pygame.time.get_ticks()
            self.loser = None if a.health <= 0 and b.health <= 0 else (0 if a.health <= 0 else 1)
            if self.loser is not None:
                winner = 1 - self.loser
                self.score[winner] += 1
                win_stats = self.stats[self.characters[winner].id]
                loss_stats = self.stats[self.characters[self.loser].id]
                win_stats['wins'] += 1
                win_stats['streak'] += 1
                win_stats['best'] = max(win_stats['best'], win_stats['streak'])
                loss_stats['losses'] += 1
                loss_stats['streak'] = 0
        if self.round_end is not None and pygame.time.get_ticks() - self.round_end >= 2000:
            defeated = [fighter for fighter in self.fighters if fighter.health <= 0]
            if all(fighter.death_complete for fighter in defeated):
                if self.loser is not None:
                    if self.reserve is not None:
                        active = list(self.characters)
                        active[self.loser], self.reserve = self.reserve, active[self.loser]
                        self.characters = tuple(active)
                    self.round_number += 1
                    self.transition_started = pygame.time.get_ticks()
                self.reset()
        self.commentator.update(self.round_end is None)
        return None

    def draw(self, screen, font):
        screen.blit(self.arenas.background(self.round_number), (0, 0))
        now = self.paused_at if self.paused_at is not None else pygame.time.get_ticks()
        self.commentator.draw(screen, self.arenas.transform(self.round_number), now)
        for fighter in self.fighters:
            fighter.draw(screen)
        for i, fighter in enumerate(self.fighters):
            x = 20 if i == 0 else 580
            pygame.draw.rect(screen, 'white', (x - 2, 18, 404, 34))
            pygame.draw.rect(screen, 'red', (x, 20, 400, 30))
            pygame.draw.rect(screen, 'green', (x, 20, 400 * fighter.health / fighter.character.health, 30))
            stats = self.stats[fighter.character.id]
            label = f"{fighter.character.name}: {stats['wins']} / {stats['losses']}"
            screen.blit(font.render(label, True, 'black'), (x + 2, 62))
            screen.blit(font.render(label, True, 'white'), (x, 60))
            streak = f"Серия: {stats['streak']}  Макс: {stats['best']}"
            screen.blit(self.small_font.render(streak, True, 'black'), (x + 1, 90))
            screen.blit(self.small_font.render(streak, True, 'white'), (x, 89))
        round_text = self.round_font.render(f'ROUND {self.round_number}', True, 'white')
        screen.blit(round_text, round_text.get_rect(center=(500, 35)))
        if self.transition_started is not None:
            elapsed = now - self.transition_started
            if elapsed < 500:
                fade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                fade.fill((0, 0, 0, round(255 * (1 - elapsed / 500))))
                screen.blit(fade, (0, 0))
            else:
                self.transition_started = None
