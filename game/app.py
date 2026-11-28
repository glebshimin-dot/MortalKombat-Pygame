import pygame
from .settings import ASSETS, WIDTH, HEIGHT, FPS
from .audio import Audio
from .battle import Battle
from .menu import Menu
from .characters import CHARACTERS
from .selection import Selection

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
        selection = None
        play_button = pygame.Rect(400, 260, 200, 55)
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
                        elif state == 'selection':
                            state = 'menu'
                        else:
                            running = False
                    elif event.key == pygame.K_RETURN:
                        if state in ('menu', 'winner'):
                            selection = Selection(CHARACTERS.values())
                            state = 'selection'
                        elif state == 'pause':
                            state = 'battle'
                        elif state == 'selection' and len(selection.selected) == 2:
                            battle = Battle(audio, background, selection.selected)
                            state = 'battle'
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if state == 'selection':
                        result = selection.click(event.pos)
                        if result == 'back':
                            state = 'menu'
                        elif result == 'start':
                            battle = Battle(audio, background, selection.selected)
                            state = 'battle'
                    elif state in ('menu', 'winner') and play_button.collidepoint(event.pos):
                        selection = Selection(CHARACTERS.values())
                        state = 'selection'
            screen.blit(background, (0, 0))
            if state == 'battle':
                winner = battle.update(pygame.key.get_pressed())
                battle.draw(screen, font)
                if winner is not None:
                    state = 'winner'
            elif state == 'selection':
                selection.draw(screen, font)
            elif state == 'pause':
                battle.draw(screen, font)
                menu.draw(screen, 'PAUSED', ['ENTER / ESC - resume'])
            elif state == 'winner':
                menu.draw(screen, f'PLAYER {winner} WINS', ['PLAY AGAIN', 'ESC - quit'])
                pygame.draw.rect(screen, 'white', play_button, 2)
            else:
                menu.draw(screen, 'ZOINKS KOMBAT', ['PLAY', 'P1: A D W R T', 'P2: arrows O P', 'ESC - quit'])
                pygame.draw.rect(screen, 'white', play_button, 2)
            pygame.display.flip()
            clock.tick(FPS)
        pygame.quit()
