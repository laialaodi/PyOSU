import pygame
from note import Note


class Game:
    def __init__(self) -> None:
        self.speed = 18  # 铺面流速
        self.offset = 0  # 铺面偏移
        self.perfect_count = 0
        self.early_count = 0
        self.late_count = 0
        self.bad_count = 0
        self.miss_count = 0
        self.combo = 0
        self.currentJudgement = None

        self.main_dir = input("输入score.osu所在目录：")
        self.score_dir = f"{self.main_dir}/score.osu"
        self.music_dir = f"{self.main_dir}/audio.mp3"
        self.bg_dir = f"{self.main_dir}/bg.png"

        # pygame初始化
        pygame.mixer.init()
        pygame.init()
        self.screen_img = pygame.display.set_mode((1280, 760))
        self.screen_rect = self.screen_img.get_rect()

        # 窗口标题
        pygame.display.set_caption("PyOSU | Easy OSU!mania by laialaodi")

        # 判定线
        self.stage_img = pygame.image.load("./image/mania-stage-hint@2x.png")
        self.stage_rect = self.stage_img.get_rect()
        self.stage_rect.center = self.screen_rect.center
        self.stage_rect.y = 500

        # 背景
        self.bg_img = pygame.image.load(self.bg_dir)
        self.bg_rect = self.bg_img.get_rect()
        self.bg_rect.center = self.screen_rect.center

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

        self.font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 50)
        self.notes = []

    def read_score(self):
        with open(self.score_dir, "r", encoding="utf-8") as f:
            for line in f.readlines():
                line = line.strip().split()
                if line[0] == "o":
                    self.offset = float(line[1])
                else:
                    self.notes.append(
                        Note(int(line[0]), float(line[1]) * self.speed * 60 * -1)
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

    def handle_message(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_d:
                    self.judge(self.find_in_channel(0))
                elif event.key == pygame.K_f:
                    self.judge(self.find_in_channel(1))
                elif event.key == pygame.K_j:
                    self.judge(self.find_in_channel(2))
                elif event.key == pygame.K_k:
                    self.judge(self.find_in_channel(3))
        return True

    def cls(self):
        self.screen_img.fill("black")

    def render(self):
        if pygame.mixer.music.get_busy():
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
            combo_surf = self.font_obj.render(str(self.combo), True, "white")
            combo_rect = combo_surf.get_rect()
            combo_rect.center = self.screen_rect.center
            self.screen_img.blit(combo_surf, combo_rect)
        else:
            pass
