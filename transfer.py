# 转谱：osu -> PyOsu
file_in = input("In:")
file_out = input("Out:")

with open(file_in, "r", encoding='utf-8') as f:
    lines = f.readlines()

with open(file_out, "w", encoding='utf-8') as f:
    for line in lines:
        line = line.strip().split(":")[0]
        line = line.split(",")
        f.write(f"{int((int(line[0]) - 64) / 128)} {int(line[2]) / 1000.0}\n")
