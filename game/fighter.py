import pygame
from .animation import Animation, load_animations
from .audio import FighterVoice
from .settings import GRAVITY, GROUND, WIDTH

class Fighter:
    def __init__(self, player, character, x, sounds, audio=None):
        self.player = player
        self.character = character
        width, height = character.hitbox
        self.rect = pygame.Rect(x, GROUND - height, width, height)
        self.animation = Animation(load_animations(character), character.frame_ms)
        self.sounds = sounds
        self.audio = audio
        self.voice = FighterVoice(audio, character, player) if audio else None
        self.taunting = False
        self.last_taunt = None
        self.animation.durations = dict(character.frame_ms, taunt=character.taunt_frame_ms)
        self.health = character.health
        self.velocity = 0
        self.attacking = False
        self.hurt = False
        self.cooldown = 0
        self.attack_type = 0
        self.flip = player == 2

    def taunt(self):
        now = pygame.time.get_ticks()
        if (self.health <= 0 or self.hurt or self.attacking or self.taunting
                or self.rect.bottom < GROUND):
            return False
        if self.last_taunt is not None and now - self.last_taunt < self.character.taunt_cooldown_ms:
            return False
        self.last_taunt = now
        self.taunting = True
        self.animation.set('taunt')
        if self.voice:
            self.voice.stop_walk()
            self.voice.play('taunt', now)
        return True

    def update(self, keys, target, enabled=True):
        left, right, jump, attack1, attack2 = ((pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_r, pygame.K_t) if self.player == 1 else (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_o, pygame.K_p))
        moving = False
        moved = False
        if enabled and self.health > 0 and not self.attacking and not self.hurt and not self.taunting:
            dx = (int(keys[right]) - int(keys[left])) * self.character.speed
            old_x = self.rect.x
            self.rect.x += dx
            self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, GROUND))
            moving = dx != 0
            moved = self.rect.x != old_x
            if keys[jump] and self.rect.bottom >= GROUND:
                if self.voice:
                    self.voice.stop_walk()
                    self.voice.play('jump')
                self.velocity = -30
            if not self.cooldown and (keys[attack1] or keys[attack2]):
                self.attack_type = 1 if keys[attack1] else 2
                self.attacking = True
                if self.voice:
                    self.voice.stop_walk()
                    self.voice.play('attack' + str(self.attack_type))
                sound = self.sounds[self.attack_type - 1]
                if self.audio:
                    self.audio.play(sound)
                area = pygame.Rect(self.rect.centerx - (160 if self.flip else 0), self.rect.y, 160, self.rect.height)
                if area.colliderect(target.rect):
                    old_health = target.health
                    target.health = max(0, target.health - self.character.damage[self.attack_type - 1])
                    target.hurt = True
                    if target.voice and target.health < old_health:
                        target.voice.stop_walk()
                        target.voice.play('death' if target.health == 0 else 'hurt')
        self.velocity += GRAVITY
        self.rect.y += self.velocity
        if self.rect.bottom >= GROUND:
            self.rect.bottom = GROUND
            self.velocity = 0
        self.flip = target.rect.centerx < self.rect.centerx
        self.cooldown = max(0, self.cooldown - 1)
        if self.hurt or self.health <= 0:
            self.taunting = False
        action = ('death' if self.health <= 0 else 'hurt' if self.hurt else 'attack' + str(self.attack_type) if self.attacking else 'taunt' if self.taunting else 'jump' if self.rect.bottom < GROUND else 'walk' if moving else 'idle')
        self.animation.set(action)
        animation_finished = self.animation.update()
        if self.voice:
            if action == 'walk' and enabled and moved:
                if not self.voice.walking or animation_finished:
                    self.voice.play('walk')
                self.voice.walking = True
            else:
                self.voice.stop_walk()
        if animation_finished:
            if action == 'taunt':
                self.taunting = False
                self.animation.set('idle')
            elif action in ('hurt', 'attack1', 'attack2'):
                self.hurt = self.attacking = False
                self.cooldown = 20

    def draw(self, screen):
        image = pygame.transform.flip(self.animation.image, self.flip, False)
        screen.blit(image, (self.rect.x - self.character.offset[0] * self.character.scale,
                            self.rect.y - self.character.offset[1] * self.character.scale))
