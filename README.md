# DSh2 · 分镜渲染实验

**简体中文** · [English](README.en.md) · [项目详情](https://a279679426.github.io/dsh2-motion-video.html)

## Python 动画怎么只检查某一秒的分镜构图？

用 Python 把时间轴、角色绘制和场景合成分开，方便单独检查某个镜头的位置与切换时间。

```mermaid
flowchart LR
  A["时间点"] --> B["镜头与场景"] --> C["角色图层"] --> D["合成帧"]
```

## 快速开始

先做语法检查，不需要安装渲染依赖或准备媒体。

```sh
python -m py_compile timeline.py shots.py scenes.py characters.py mvlib.py render.py
```

从 `timeline.py` 的 SHOTS 定位时间段，再看 `scenes.py` 和 `characters.py` 如何在 1280 × 720 坐标系中绘制这一帧。

## 使用说明

实际渲染还需要 NumPy、Pillow、FFmpeg 和本机字体。先检查 `mvlib.py` 的字体目录与 `render.py` 指向的上级输出目录。

## 相关文件

[timeline.py](timeline.py) · [scenes.py](scenes.py) · [characters.py](characters.py) · [mvlib.py](mvlib.py) · [render.py](render.py)
