import pygame
from game import Game


clock = pygame.time.Clock()
running = True


game = Game()

game.read_score()


# game.change_bg_brightness()
track = pygame.mixer.music.load(game.music_dir)
pygame.mixer.music.play()
while running:
    running = game.handle_message()

    # 用颜色清屏
    game.cls()

    # 渲染
    game.render()

    # 显示
    pygame.display.flip()

    clock.tick(60)  # 限制fps

pygame.quit()
