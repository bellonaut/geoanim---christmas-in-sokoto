# Geoanim map template

Shared world-map styling and anchor utilities for making multiple manim scenes on the same geography.

## Template basics
- Inherit from `map_template.MapScene` and call `self.setup_template(...)` at the top of `construct`.
- Use `self.set_view(anchor, width)` for instant framing and `self.zoom_to(anchor, width)` inside `self.play(...)` for animated moves.
- Helpers: `self.ring(...)` for pulses, `self.marker(...)` for pins, and `self.connect(...)` for lines between anchors.
- Built-in anchors (relative to `assets/svg/world.svg`): `world`, `carrier`, `sokoto`, `nigeria_center`, `nigeria_overlay`, `sahel_focus`, `usa`, `libya`, `france`, `russia`, `syria`, `gulf`. Add your own via `setup_template(extra_anchors={...})`.
- Shared assets live in `assets/svg` and `assets/images` (with SVG preferred, PNG fallback).

### Minimal new scene
```python
from manim import *
from map_template import MapScene

class NewScene(MapScene):
    def construct(self):
        self.setup_template()
        self.set_view("world")
        self.play(self.zoom_to("nigeria_center", width=1.8), run_time=2)
        focus = self.ring("sokoto", color=YELLOW)
        self.play(FadeIn(focus))
        self.wait()
```
Render with `manim new_scene.py NewScene -pqh` (adjust quality flag as needed).
