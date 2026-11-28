import pygame

class Menu:
    def __init__(self, font):
        self.font = font

    def draw(self, screen, title, lines):
        screen.blit(self.font.render(title, True, 'white'), (370, 170))
        for i, line in enumerate(lines):
            screen.blit(self.font.render(line, True, 'white'), (300, 260 + i * 45))
