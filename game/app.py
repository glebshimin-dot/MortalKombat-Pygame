import pygame
from .settings import ASSETS, WIDTH, HEIGHT, FPS
from .audio import Audio
from .battle import Battle
from .menu import Menu

class App:
    def run(self):
        pygame.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('ZoinksKombat')
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 36)
        menu = Menu(font)
        try:
            background = pygame.transform.scale(pygame.image.load(ASSETS / 'images' / 'background' / 'background.jpg').convert(), (WIDTH, HEIGHT))
        except (pygame.error, OSError):
            background = pygame.Surface((WIDTH, HEIGHT))
            background.fill((35, 35, 45))
        audio = Audio()
        audio.music()
        state, battle, winner = 'menu', None, None
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if state == 'battle':
                            state = 'pause'
                        elif state == 'pause':
                            state = 'battle'
                        else:
                            running = False
                    elif event.key == pygame.K_RETURN:
                        if state in ('menu', 'winner'):
                            battle = Battle(audio, background)
                            state = 'battle'
                        elif state == 'pause':
                            state = 'battle'
            screen.blit(background, (0, 0))
            if state == 'battle':
                winner = battle.update(pygame.key.get_pressed())
                battle.draw(screen, font)
                if winner is not None:
                    state = 'winner'
            elif state == 'pause':
                battle.draw(screen, font)
                menu.draw(screen, 'PAUSED', ['ENTER / ESC - resume'])
            elif state == 'winner':
                menu.draw(screen, f'PLAYER {winner} WINS', ['ENTER - play again', 'ESC - quit'])
            else:
                menu.draw(screen, 'ZOINKS KOMBAT', ['ENTER - start', 'P1: A D W R T', 'P2: arrows O P', 'ESC - quit'])
            pygame.display.flip()
            clock.tick(FPS)
        pygame.quit()
