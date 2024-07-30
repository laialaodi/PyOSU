import pygame
from game import Game

class Button:
    def __init__(self, x: int, y: int, x_size: int, y_size: int, color) -> None:
        self.x = x
        self.y = y
        self.x_size = x_size
        self.y_size = y_size
        self.color = color
        
    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.color, [self.x, self.y, self.x_size, self.y_size])
        
    def check(self) -> bool:
        if not pygame.mouse.get_pressed(3)[0]:
            return False
        mouse_coordinate = pygame.mouse.get_pos()
        if mouse_coordinate[0] < self.x:
            return False
        if mouse_coordinate[0] > (self.x + self.x_size):
            return False
        if mouse_coordinate[1] < self.y:
            return False
        if mouse_coordinate[1] > (self.y + self.y_size):
            return False
        return True
