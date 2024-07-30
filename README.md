# PyOSU

用 Python 实现音游 OSU!mania 的 4K 模式。项目已内置一个铺面（Disorder），在 `score` 目录下。4k 默认键位是 DFJK。

## 构建

项目依赖文件已写好，可使用 `python -m pip install -r requirements.txt` 安装依赖。

然后运行 `play.py`，即可运行。

## 谱面文件格式

```
轨道 时间
```

轨道：从 0 开始向右数

时间：自游戏启动后的时间，单位是秒
