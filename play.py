import pygame
import os

"""音符"""


class Note:
    def __init__(self, channel: int, y: int) -> None:
        # status: 状态 0存活 1趋势
        self.status = 0
        self.channel = channel
        if channel == 0 or channel == 3:
            self.note_img = pygame.image.load("./image/mania-note1.compressed.png")
        else:
            self.note_img = pygame.image.load("./image/mania-note2.compressed.png")
        self.note_rect = self.note_img.get_rect()
        self.note_rect.x = channel * 105 + 430
        self.note_rect.y = y + 600


class Button:
    def __init__(
        self, image: pygame.Surface, text: str, x: int, y: int, x_size: int, y_size: int
    ) -> None:
        self.x = x
        self.y = y
        self.x_size = x_size
        self.y_size = y_size
        # width = image.get_width()
        # height = image.get_height()
        self.image = pygame.transform.scale(image, (self.x_size, self.y_size))
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.font_obj = pygame.font.Font("./font/AlibabaPuHuiTi-3-55-regular.ttf", 50)
        self.text = text
        self.text_img = self.font_obj.render(text, True, "white")
        self.text_rect = self.text_img.get_rect()
        self.text_rect.bottomleft = self.rect.bottomleft
        self.text_rect.x += 7

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.rect)
        surface.blit(self.text_img, self.text_rect)

    def check(self) -> bool:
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


class Game:
    def __init__(self) -> None:
        # pygame初始化
        pygame.mixer.pre_init(buffer=1024)
        pygame.mixer.init(buffer=1024)
        pygame.init()
        self.screen_img = pygame.display.set_mode((1280, 760))
        self.screen_rect = self.screen_img.get_rect()

        # 窗口标题
        pygame.display.set_caption("PyOSU | Easy OSU!mania by laialaodi")
        # 状态 0=主页 1=打歌 2=结算 3=退出
        self.status = "home"

        self.hello_surf = pygame.Surface((0, 0))

        self.loading = False

        self.loading_msg_img = pygame.font.Font("./font/Torus-Bold.otf", 100).render(
            "Loading...", True, "white"
        )
        self.loading_msg_rect = self.loading_msg_img.get_rect()
        self.loading_msg_rect.bottomright = self.screen_rect.bottomright

        self.scores = []
        self.score_choice = 0

        self.speed = 0  # 谱面流速
        self.offset = 0  # 谱面偏移
        self.name = ""
        self.difficulty = 0
        self.note_count = 0  # 谱面物量
        self.perfect_count = 0
        self.early_count = 0
        self.late_count = 0
        self.bad_count = 0
        self.miss_count = 0
        self.combo = 0
        self.max_combo = 0
        self.currentJudgement = None

        # 判定线
        self.stage_img = pygame.image.load("./image/mania-stage-hint@2x.png")
        self.stage_rect = self.stage_img.get_rect()
        self.stage_rect.center = self.screen_rect.center
        self.stage_rect.y = 600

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
        self.select_title_font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 100)
        self.select_title_img = self.select_title_font_obj.render(
            "Playlist", True, (151, 193, 215)
        )
        self.select_title_rect = self.select_title_img.get_rect()
        self.select_title_rect.center = self.screen_rect.center
        self.select_title_rect.top = self.screen_rect.top

        self.result_font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 50)
        self.rank_font_obj = pygame.font.Font("./font/Torus-Heavy.otf", 400)

        self.playing_score_font_obj = pygame.font.Font("./font/Torus-Bold.otf", 90)
        self.playing_accuracy_font_obj = pygame.font.Font(
            "./font/Torus-SemiBold.otf", 50
        )
        self.notes = []

        self.buttons = []

        self.introduction_alpha = 0
        self.track_alpha = 0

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
                elif line[0] == "name":
                    self.name = line[1:]
                elif line[0] == "difficulty":
                    self.difficulty = line[1]
                else:
                    self.note_count += 1
                    self.notes.append(
                        Note(
                            int(line[0]),
                            round(
                                (float(line[1]) + self.offset) * self.speed * 60 * -1, 2
                            ),
                        )
                    )

    def read_buttons(self):
        i = 0
        for score in self.scores:
            with open(score["osu"], "r", encoding="utf-8") as f:
                while True:
                    line = f.readline().strip().split()
                    if line[0] == "name":
                        name = ""
                        for j in range(1, len(line)):
                            if j > 1:
                                name += " "
                            name += line[j]
                        self.buttons.append(
                            Button(
                                pygame.image.load(score["bg"]),
                                name,
                                (i % 2) * 500 + 150,
                                (i // 2) * 250 + 140,
                                400,
                                200,
                            )
                        )
                        break
                i += 1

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

    # perfect: ±40ms good: ±40~75ms
    def judge(self, note: Note):
        timing = (note.note_rect.y - self.stage_rect.y) / self.speed / 60
        if note.channel == -1:
            return
        if abs(timing) >= 0.2:
            return
        try:
            note.note_rect.x = 2000
            note.status = 1
        except AttributeError:
            return
        if abs(timing) <= 0.04:
            self.combo += 1
            self.perfect_count += 1
            self.currentJudgement = 0
        elif timing >= -0.075 and timing < 0:
            self.combo += 1
            self.early_count += 1
            self.currentJudgement = 1
        elif timing <= 0.075 and timing > 0:
            self.combo += 1
            self.late_count += 1
            self.currentJudgement = 1
        elif timing < 0:
            self.combo = 0
            self.bad_count += 1
            self.currentJudgement = 2

    def search_button(self, name: str):
        for i in range(len(self.buttons)):
            if self.buttons[i].text == name:
                return i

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
            elif self.status == "introduction2":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "introduction3"
                    self.introduction_alpha = 0
            elif self.status == "introduction3":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "introduction4"
                    self.introduction_alpha = 0
            elif self.status == "introduction4":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.status = "select"
            elif self.status == "select":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for button in self.buttons:
                        if button.check():
                            self.loading = True
                            self.status = "playing"
                            self.score_choice = self.search_button(button.text)
                            if self.score_choice == None:
                                raise FileNotFoundError()

                            self.speed = 18  # 谱面流速
                            self.offset = 0  # 谱面偏移
                            self.perfect_count = 0
                            self.early_count = 0
                            self.late_count = 0
                            self.bad_count = 0
                            self.miss_count = 0
                            self.combo = 0
                            self.max_combo = 0
                            self.currentJudgement = None
                            self.track_alpha = 255

                            # 背景
                            self.bg_img = pygame.image.load(
                                self.scores[self.score_choice]["bg"]
                            )
                            self.bg_rect = self.bg_img.get_rect()
                            self.bg_rect.center = self.screen_rect.center
                            self.change_bg_brightness()
                            self.read_score(self.score_choice)
                            pygame.mixer.music.load(
                                self.scores[self.score_choice]["audio"]
                            )
                            pygame.mixer.music.play()
                            self.loading = False
            elif self.status == "playing":  # 打歌
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.mixer.music.stop()
                        self.notes = []
                        self.status = "select"
                    if event.key == pygame.K_d:
                        self.judge(self.find_in_channel(0))
                        self.max_combo = max(self.max_combo, self.combo)
                    if event.key == pygame.K_f:
                        self.judge(self.find_in_channel(1))
                        self.max_combo = max(self.max_combo, self.combo)
                    if event.key == pygame.K_j:
                        self.judge(self.find_in_channel(2))
                        self.max_combo = max(self.max_combo, self.combo)
                    if event.key == pygame.K_k:
                        self.judge(self.find_in_channel(3))
                        self.max_combo = max(self.max_combo, self.combo)
            elif self.status == "result":  # 结算
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.status = "select"

    def cls(self):
        self.screen_img.fill((221, 239, 239))

    def introduction(
        self,
        message: str,
        color: str = "cyan",
        # bg_color: str = "white",
        x: int = 640,
        y: int = 380,
    ):
        self.introduction_alpha = min(255, self.introduction_alpha)
        introduction_surf = self.introduction_font_obj.render(message, True, color)
        introduction_surf.set_alpha(self.introduction_alpha)
        introduction_rect = introduction_surf.get_rect()
        introduction_rect.centerx = x
        introduction_rect.centery = y
        self.screen_img.blit(introduction_surf, introduction_rect)

    def render(self):
        if self.status == "home":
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
            self.introduction("欢迎来到PyOSU!")
            self.introduction_alpha += 2
        elif self.status == "introduction2":
            self.introduction_alpha += 2
            self.introduction("一起来学习游戏玩法吧！")
        elif self.status == "introduction3":
            self.introduction("音符会随机地出现在轨道上", y=330)
            self.introduction("当它与判定线重合时，敲击对应的键")
            self.introduction("四个轨道从左至右依次对应D键、F键、J键、K键", y=430)
            self.introduction_alpha += 2
        elif self.status == "introduction4":
            self.introduction_alpha += 10
            self.introduction("管你听没听懂，玩就完了")
        elif self.status == "select":
            self.screen_img.blit(self.select_title_img, self.select_title_rect)
            for button in self.buttons:
                button.draw(self.screen_img)
            if self.loading:
                self.screen_img.blit(self.loading_msg_img, self.loading_msg_rect)
        elif self.status == "playing":
            self.screen_img.blit(self.bg_img, self.bg_rect)
            pygame.draw.rect(self.screen_img, (0, 0, 0), (430, 0, 420, 1145))  # 轨道
            self.screen_img.blit(self.stage_img, self.stage_rect)
            for i in range(len(self.notes)):
                if self.notes[i].note_rect.y > 700 and self.notes[i].status == 0:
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

            if (
                self.perfect_count
                + self.early_count
                + self.late_count
                + self.bad_count
                + self.miss_count
                == 0
            ):
                current_accuracy = "100.00%"
                score = "0000000"
            else:
                current_accuracy = f"{round((self.perfect_count + 0.65 * (self.early_count + self.late_count)) / (self.perfect_count + self.early_count + self.late_count + self.bad_count + self.miss_count) * 100, 2)}%"
                score = str(
                    round(
                        (
                            (
                                self.perfect_count
                                + 0.65 * (self.early_count + self.late_count)
                            )
                            / self.note_count
                            * 900000
                            + self.max_combo / self.note_count * 100000
                        )
                    )
                )
            score = "0" * (7 - len(score)) + score
            playing_score_img = self.playing_score_font_obj.render(score, True, "white")
            playing_score_rect = playing_score_img.get_rect()
            playing_accuracy_img = self.playing_accuracy_font_obj.render(
                current_accuracy,
                True,
                "white",
            )
            playing_accuracy_rect = playing_accuracy_img.get_rect()
            playing_score_rect.topright = self.screen_rect.topright
            playing_accuracy_rect.topright = self.screen_rect.topright
            playing_accuracy_rect.y += 100
            self.screen_img.blit(playing_score_img, playing_score_rect)
            self.screen_img.blit(playing_accuracy_img, playing_accuracy_rect)

            if not pygame.mixer.music.get_busy():  # TODO
                self.track_alpha -= 4
                self.track_alpha = max(0, self.track_alpha)
            if self.track_alpha <= 0:
                self.status = "result"
        elif self.status == "result":
            self.screen_img.blit(self.bg_img, self.bg_rect)
            ranking_panel_img = pygame.image.load("./image/ranking-panel.png")
            ranking_panel_rect = ranking_panel_img.get_rect()
            self.screen_img.blit(ranking_panel_img, ranking_panel_rect)
            perfect_img = pygame.image.load("./image/mania-hit300.png")
            good_img = pygame.image.load("./image/mania-hit100.png")
            bad_img = pygame.image.load("./image/mania-hit50.png")
            miss_img = pygame.image.load("./image/mania-hit0.png")
            perfect_rect = perfect_img.get_rect()
            good_rect = good_img.get_rect()
            bad_rect = bad_img.get_rect()
            miss_rect = miss_img.get_rect()
            perfect_rect.center = (100, 120)
            good_rect.center = (370, 120)
            # bad_rect.center = (100, 320)
            bad_rect.centery = 270
            bad_rect.centerx = perfect_rect.centerx
            miss_rect.center = (370, 270)

            perfect_num_img = self.result_font_obj.render(
                str(self.perfect_count), True, "white"
            )
            good_num_img = self.result_font_obj.render(
                str(self.early_count + self.late_count), True, "white"
            )
            bad_num_img = self.result_font_obj.render(
                str(self.bad_count), True, "white"
            )
            miss_num_img = self.result_font_obj.render(
                str(self.miss_count), True, "white"
            )
            max_combo_img = self.result_font_obj.render(
                str(self.max_combo), True, "white"
            )
            accuracy_img = self.result_font_obj.render(
                str(
                    round(
                        (
                            self.perfect_count
                            + 0.65 * (self.early_count + self.late_count)
                        )
                        / self.note_count
                        * 100,
                        2,
                    )
                )
                + "%",
                True,
                "white",
            )
            score = str(
                round(
                    (
                        (
                            self.perfect_count
                            + 0.65 * (self.early_count + self.late_count)
                        )
                        / self.note_count
                        * 900000
                        + self.max_combo / self.note_count * 100000
                    )
                )
            )
            score = "0" * (7 - len(score)) + score
            score_img = self.playing_score_font_obj.render(score, True, "white")
            rank = ""
            if score > "0950000":
                rank = "φ"
            elif score > "0950000":
                rank = "V"
            elif score > "0920000":
                rank = "S"
            elif score > "0880000":
                rank = "A"
            elif score > "0800000":
                rank = "B"
            else:
                rank = "F"
            rank_img = self.rank_font_obj.render(
                rank, True, "white" if rank != "φ" else "gold"
            )

            perfect_num_rect = perfect_num_img.get_rect()
            good_num_rect = good_num_img.get_rect()
            bad_num_rect = bad_num_img.get_rect()
            miss_num_rect = miss_num_img.get_rect()
            max_combo_rect = max_combo_img.get_rect()
            accuracy_rect = accuracy_img.get_rect()
            score_rect = score_img.get_rect()
            rank_rect = rank_img.get_rect()

            perfect_num_rect.center = perfect_rect.center
            good_num_rect.center = good_rect.center
            bad_num_rect.center = bad_rect.center
            miss_num_rect.center = miss_rect.center

            perfect_num_rect.top = perfect_rect.bottom
            good_num_rect.top = good_rect.bottom
            bad_num_rect.top = bad_rect.bottom
            miss_num_rect.top = miss_rect.bottom

            max_combo_rect.center = (100, 450)
            accuracy_rect.center = (400, 450)

            score_rect.topleft = self.screen_rect.topleft
            score_rect.y -= 20
            score_rect.x += 120
            
            rank_rect.center = self.screen_rect.center
            rank_rect.right = self.screen_rect.right
            rank_rect.x -= 50

            self.screen_img.blit(perfect_img, perfect_rect)
            self.screen_img.blit(good_img, good_rect)
            self.screen_img.blit(bad_img, bad_rect)
            self.screen_img.blit(miss_img, miss_rect)
            self.screen_img.blit(perfect_num_img, perfect_num_rect)
            self.screen_img.blit(good_num_img, good_num_rect)
            self.screen_img.blit(bad_num_img, bad_num_rect)
            self.screen_img.blit(miss_num_img, miss_num_rect)
            self.screen_img.blit(max_combo_img, max_combo_rect)
            self.screen_img.blit(accuracy_img, accuracy_rect)
            self.screen_img.blit(score_img, score_rect)
            self.screen_img.blit(rank_img, rank_rect)


if __name__ == "__main__":
    clock = pygame.time.Clock()

    game = Game()

    game.read_scores_list()
    game.read_buttons()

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
