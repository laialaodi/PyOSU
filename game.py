import pygame
from note import Note

import os


class Game:
    def __init__(self) -> None:
        # pygame初始化
        pygame.mixer.init()
        pygame.init()
        self.screen_img = pygame.display.set_mode((1280, 760))
        self.screen_rect = self.screen_img.get_rect()

        # 窗口标题
        pygame.display.set_caption("PyOSU | Easy OSU!mania by laialaodi")
        # 状态 0=主页 1=打歌 2=结算 3=退出
        self.status = "home"
        self.introduced = False

        self.hello_surf = pygame.Surface((0, 0))

        self.scores = []
        self.score_choice = 0

        self.speed = 0  # 铺面流速
        self.offset = 0  # 铺面偏移
        self.perfect_count = 0
        self.early_count = 0
        self.late_count = 0
        self.bad_count = 0
        self.miss_count = 0
        self.combo = 0
        self.currentJudgement = None

        # 判定线
        self.stage_img = pygame.image.load("./image/mania-stage-hint@2x.png")
        self.stage_rect = self.stage_img.get_rect()
        self.stage_rect.center = self.screen_rect.center
        self.stage_rect.y = 500

        # 背景
        self.bg_img = pygame.Surface((0, 0))
        self.bg_rect = pygame.Rect(0, 0, 0, 0)

        # 判定图像
        self.perfect_img = pygame.image.load("./image/mania-hit300.png")
        self.good_img = pygame.image.load("./image/mania-hit100.png")
        self.bad_img = pygame.image.load("./image/mania-hit50.png")
        self.miss_img = pygame.image.load("./image/mania-hit0.png")
        self.judgement = [self.perfect_img, self.good_img, self.bad_img, self.miss_img]
        self.judgement_rect = [j.get_rect() for j in self.judgement]
        for i in range(len(self.judgement_rect)):
            self.judgement_rect[i].center = self.screen_rect.center
            self.judgement_rect[i].y -= 100

        self.hello_font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 200)
        self.click_to_start_font_obj = pygame.font.Font("./font/Torus-Regular.otf", 50)
        self.introduction_font_obj = pygame.font.Font(
            "./font/AlibabaPuHuiTi-3-55-regular.ttf", 50
        )
        self.combo_font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 50)
        self.notes = []

        self.introduction_alpha = 0

    def read_scores_list(self):
        scores = os.listdir("./score/")
        for score in scores:
            self.scores.append(
                {
                    "osu": f"score/{score}/score.osu",
                    "audio": f"score/{score}/audio.mp3",
                    "bg": f"score/{score}/bg.png",
                }
            )

    def read_score(self, index: int):
        with open(self.scores[index]["osu"], "r", encoding="utf-8") as f:
            for line in f.readlines():
                line = line.strip().split()
                if line[0] == "offset":
                    self.offset = float(line[1])
                    print(self.offset)
                else:
                    self.notes.append(
                        Note(
                            int(line[0]),
                            int((float(line[1]) + self.offset) * self.speed * 60 * -1),
                        )
                    )

    def change_bg_brightness(self):
        # 循环遍历图像的每个像素
        for x in range(self.bg_img.get_width()):
            for y in range(self.bg_img.get_height()):
                # 获取当前像素的颜色值
                color = self.bg_img.get_at((x, y))
                # 修改亮度
                new_color = [min(int(c * 0.5), 255) for c in color[:3]]
                new_color.append(color.a)
                # 设置修改后的颜色值
                self.bg_img.set_at((x, y), tuple(new_color))

    def find_in_channel(self, channel: int) -> Note:
        for note in self.notes:
            if note.channel == channel and note.status == 0:
                return note
        return Note(-1, -1)

    def judge(self, note: Note):
        timing = (note.note_rect.y - 500) / self.speed / 60
        if abs(timing) >= 0.2:
            return
        try:
            note.note_rect.x = 2000
            note.status = 1
        except AttributeError:
            return
        if abs(timing) <= 0.06:
            self.combo += 1
            self.perfect_count += 1
            self.currentJudgement = 0
        elif timing >= -0.1 and timing < 0:
            self.combo += 1
            self.early_count += 1
            self.currentJudgement = 1
        elif timing <= 0.1 and timing > 0:
            self.combo += 1
            self.late_count += 1
            self.currentJudgement = 1
        elif timing < 0:
            self.combo = 0
            self.bad_count += 1
            self.currentJudgement = 2
        else:
            self.combo = 0
            self.miss_count += 1
            self.currentJudgement = 3

    def handle_message(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.status = "quit"
            if self.status == "home":  # 主页
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "introduction1"
                    self.introduction_alpha = 0
            elif self.status == "introduction1":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "introduction2"
                    self.introduction_alpha = 0
            elif self.status == "select":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "playing"

                    self.speed = 18  # 铺面流速
                    self.offset = 0  # 铺面偏移
                    self.perfect_count = 0
                    self.early_count = 0
                    self.late_count = 0
                    self.bad_count = 0
                    self.miss_count = 0
                    self.combo = 0
                    self.currentJudgement = None

                    # 背景
                    self.bg_img = pygame.image.load(
                        self.scores[self.score_choice]["bg"]
                    )
                    self.bg_rect = self.bg_img.get_rect()
                    self.bg_rect.center = self.screen_rect.center
                    self.read_score(self.score_choice)
                    pygame.mixer.music.load(self.scores[self.score_choice]["audio"])
                    pygame.mixer.music.play()
            elif self.status == "playing":  # 打歌
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_d:
                        self.judge(self.find_in_channel(0))
                    elif event.key == pygame.K_f:
                        self.judge(self.find_in_channel(1))
                    elif event.key == pygame.K_j:
                        self.judge(self.find_in_channel(2))
                    elif event.key == pygame.K_k:
                        self.judge(self.find_in_channel(3))
            elif self.status == "result":  # 结算
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.status = "select"

    def cls(self):
        self.screen_img.fill("black")

    def introduction(self, message: str, color: str = "cyan", bg_color: str = 'white'):
        self.introduction_alpha += 1
        self.introduction_alpha = min(255, self.introduction_alpha)
        self.screen_img.fill(bg_color)
        introduction_surf = self.introduction_font_obj.render(message, True, color)
        introduction_surf.set_alpha(self.introduction_alpha)
        introduction_rect = introduction_surf.get_rect()
        introduction_rect.center = self.screen_rect.center
        self.screen_img.blit(introduction_surf, introduction_rect)

    def render(self):
        if self.status == "home":
            self.screen_img.fill("white")
            self.hello_surf = self.hello_font_obj.render("PyOSU", True, "cyan")
            self.hello_rect = self.hello_surf.get_rect()
            self.hello_rect.center = self.screen_rect.center
            self.hello_rect.bottom -= 100
            self.screen_img.blit(self.hello_surf, self.hello_rect)

            self.click_to_start_surf = self.click_to_start_font_obj.render(
                "Click to Play", True, "green"
            )
            self.click_to_start_rect = self.click_to_start_surf.get_rect()
            self.click_to_start_rect.center = self.screen_rect.center
            self.click_to_start_rect.bottom += 100
            self.screen_img.blit(self.click_to_start_surf, self.click_to_start_rect)
        elif self.status == "introduction1":
            self.introduction_alpha += 1
            self.introduction_alpha = min(255, self.introduction_alpha)
            self.screen_img.fill("white")
            introduction1_surf = self.introduction_font_obj.render(
                "Welcome to PyOSU!", True, "cyan"
            )
            introduction1_surf.set_alpha(self.introduction_alpha)
            introduction1_rect = introduction1_surf.get_rect()
            introduction1_rect.center = self.screen_rect.center
            self.screen_img.blit(introduction1_surf, introduction1_rect)
        elif self.status == "introduction2":
            self.introduction_alpha += 1
            self.introduction_alpha = min(255, self.introduction_alpha)
            self.screen_img.fill("white")
            introduction2_surf = self.introduction_font_obj.render(
                "Welcome to 114514!", True, "cyan"
            )
            introduction2_surf.set_alpha(self.introduction_alpha)
            introduction2_rect = introduction2_surf.get_rect()
            introduction2_rect.center = self.screen_rect.center
            self.screen_img.blit(introduction2_surf, introduction2_rect)
        elif self.status == "playing":
            self.screen_img.blit(self.bg_img, self.bg_rect)
            pygame.draw.rect(self.screen_img, (0, 0, 0), (430, 0, 420, 114514))
            self.screen_img.blit(self.stage_img, self.stage_rect)
            for i in range(len(self.notes)):
                if self.notes[i].note_rect.y > 600 and self.notes[i].status == 0:
                    self.notes[i].note_rect.x = 2000
                    self.notes[i].status = 1
                    self.combo = 0
                    self.miss_count += 1
                    self.currentJudgement = 3
                else:
                    self.screen_img.blit(
                        self.notes[i].note_img, self.notes[i].note_rect
                    )
                    self.notes[i].note_rect.y += self.speed
            if self.currentJudgement != None:
                self.screen_img.blit(
                    self.judgement[self.currentJudgement],
                    self.judgement_rect[self.currentJudgement],
                )
            combo_surf = self.combo_font_obj.render(str(self.combo), True, "white")
            combo_rect = combo_surf.get_rect()
            combo_rect.center = self.screen_rect.center
            self.screen_img.blit(combo_surf, combo_rect)
        elif self.status == "select":
            pass
