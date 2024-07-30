import pygame
from note import Note
import time

main_dir = input("输入铺面所在目录：")
score_dir = f"{main_dir}/score.osu"
music_dir = f"{main_dir}/audio.mp3"
bg_dir = f"{main_dir}/bg.png"

speed = 18  # 铺面流速
offset = 0  # 铺面偏移

combo = 0
currentJudgement = None

perfect_count, early_count, late_count, bad_count, miss_count = 0, 0, 0, 0, 0


notes = []
with open(score_dir, "r", encoding="utf-8") as f:
    for line in f.readlines():
        line = line.strip().split()
        if line[0] == "o":
            offset = float(line[1])
        else:
            notes.append(Note(int(line[0]), float(line[1]) * speed * 60 * -1))


# pygame初始化
pygame.mixer.init()
pygame.init()
screen_img = pygame.display.set_mode((1280, 760))
screen_rect = screen_img.get_rect()

# 窗口标题
pygame.display.set_caption("PyOSU | Easy OSU!mania by laialaodi")

# 判定线
stage_img = pygame.image.load("./image/mania-stage-hint@2x.png")
stage_rect = stage_img.get_rect()
stage_rect.center = screen_rect.center
stage_rect.y = 500


# 背景
bg_img = pygame.image.load(bg_dir)
bg_rect = bg_img.get_rect()
bg_rect.center = screen_rect.center

clock = pygame.time.Clock()
running = True

# 判定图像
perfect_img = pygame.image.load("./image/mania-hit300.png")
good_img = pygame.image.load("./image/mania-hit100.png")
bad_img = pygame.image.load("./image/mania-hit50.png")
miss_img = pygame.image.load("./image/mania-hit0.png")
judgement = [perfect_img, good_img, bad_img, miss_img]
judgement_rect = [j.get_rect() for j in judgement]
for i in range(len(judgement_rect)):
    judgement_rect[i].center = screen_rect.center
    judgement_rect[i].y -= 100


def change_bg_brightness():
    # 循环遍历图像的每个像素
    for x in range(bg_img.get_width()):
        for y in range(bg_img.get_height()):
            # 获取当前像素的颜色值
            color = bg_img.get_at((x, y))
            # 修改亮度
            new_color = [min(int(c * 0.5), 255) for c in color[:3]]
            new_color.append(color.a)
            # 设置修改后的颜色值
            bg_img.set_at((x, y), tuple(new_color))


def find_in_channel(channel: int) -> Note:
    for note in notes:
        if note.channel == channel and note.status == 0:
            return note


font_obj = pygame.font.Font("./font/Torus-SemiBold.otf", 50)


def judge(note: Note):
    global combo, perfect_count, early_count, late_count, bad_count, miss_count, currentJudgement
    timing = (note.note_rect.y - 500) / speed / 60
    if abs(timing) >= 0.2:
        return
    try:
        note.note_rect.x = 2000
        note.status = 1
    except AttributeError:
        return
    if abs(timing) <= 0.06:
        combo += 1
        perfect_count += 1
        currentJudgement = 0
    elif timing >= -0.1 and timing < 0:
        combo += 1
        early_count += 1
        currentJudgement = 1
    elif timing <= 0.1 and timing > 0:
        combo += 1
        late_count += 1
        currentJudgement = 1
    elif timing < 0:
        combo = 0
        bad_count += 1
        currentJudgement = 2
    else:
        combo = 0
        miss_count += 1
        currentJudgement = 3


change_bg_brightness()
track = pygame.mixer.music.load(music_dir)
pygame.mixer.music.play()
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_d:
                judge(find_in_channel(0))
            elif event.key == pygame.K_f:
                judge(find_in_channel(1))
            elif event.key == pygame.K_j:
                judge(find_in_channel(2))
            elif event.key == pygame.K_k:
                judge(find_in_channel(3))

    # 用颜色清屏
    screen_img.fill("black")

    # 渲染
    if pygame.mixer.music.get_busy():
        screen_img.blit(bg_img, bg_rect)
        pygame.draw.rect(screen_img, (0, 0, 0), (430, 0, 420, 114514))
        screen_img.blit(stage_img, stage_rect)
        for i in range(len(notes)):
            if notes[i].note_rect.y > 600 and notes[i].status == 0:
                notes[i].note_rect.x = 2000
                notes[i].status = 1
                combo = 0
                miss_count += 1
                currentJudgement = 3
            else:
                screen_img.blit(notes[i].note_img, notes[i].note_rect)
                notes[i].note_rect.y += speed
        if currentJudgement != None:
            screen_img.blit(
                judgement[currentJudgement], judgement_rect[currentJudgement]
            )
        combo_surf = font_obj.render(str(combo), True, "white")
        combo_rect = combo_surf.get_rect()
        combo_rect.center = screen_rect.center
        screen_img.blit(combo_surf, combo_rect)
    else:
        pass

    # 显示
    pygame.display.flip()

    clock.tick(60)  # 限制fps

pygame.quit()
