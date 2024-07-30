import pygame
from game import Game

if __name__ == "__main__":
    clock = pygame.time.Clock()

    game = Game()

    game.read_scores_list()

    # game.change_bg_brightness()
    while game.status != "quit":
        game.handle_message()

        # 用颜色清屏
        game.cls()

        # 渲染
        game.render()

        # 显示
        pygame.display.flip()

        clock.tick(60)  # 限制fps

    pygame.quit()
