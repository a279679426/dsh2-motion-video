# DSh2 Scene Rendering Lab

[简体中文](README.md) · **English** · [Project details](https://a279679426.github.io/en/dsh2-motion-video.html)

## How do I inspect a single frame of a Python animation before rendering the full scene?

Separate timeline, character drawing and scene composition in Python so you can inspect the timing and layout of an individual shot.

```mermaid
flowchart LR
  A["Timestamp"] --> B["Shot and scene"] --> C["Character layers"] --> D["Composited frame"]
```

## Quick start

Start with a syntax check. It requires no renderer dependencies or media.

```sh
python -m py_compile timeline.py shots.py scenes.py characters.py mvlib.py render.py
```

Locate a time range in SHOTS in `timeline.py` and follow how `scenes.py` and `characters.py` draw into a 1280 × 720 coordinate space.

## Usage notes

Rendering also needs NumPy, Pillow, FFmpeg and local fonts. Inspect the font paths in `mvlib.py` and the parent output directory used by `render.py`.

## Files and resources

[timeline.py](timeline.py) · [scenes.py](scenes.py) · [characters.py](characters.py) · [mvlib.py](mvlib.py) · [render.py](render.py)
