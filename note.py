import pygame


class Note:
    def __init__(self, channel: int = None, y: int = None) -> None:
        # status: 状态 0存货 1趋势
        self.status = 0
        self.channel = channel
        if channel == 0 or channel == 3:
            self.note_img = pygame.image.load("./image/mania-note1.compressed.png")
        else:
            self.note_img = pygame.image.load("./image/mania-note2.compressed.png")
        self.note_rect = self.note_img.get_rect()
        self.note_rect.x = channel * 105 + 430
        self.note_rect.y = y + 500
