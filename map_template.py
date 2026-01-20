from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Union

import numpy as np
from manim import *

# Base paths for shared assets
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
SVG_DIR = ASSETS_DIR / "svg"
IMG_DIR = ASSETS_DIR / "images"

# Global look/feel defaults so every scene feels consistent
BACKGROUND_COLOR = "#0051FFB0"
WORLD_FILL = {"fill_color": WHITE, "fill_opacity": 0.06}
WORLD_STROKE = {"stroke_color": WHITE, "stroke_width": 1.2, "stroke_opacity": 0.25}


@dataclass(frozen=True)
class MapAssets:
    """Convenient access to shared map artwork."""

    world_svg: Path = SVG_DIR / "world.svg"
    world_png: Path = IMG_DIR / "map.png"


MAP_ASSETS = MapAssets()

# Approximate anchor points calibrated against assets/svg/world.svg
DEFAULT_ANCHORS: Dict[str, np.ndarray] = {
    "world": ORIGIN,
    "carrier": DOWN * 0.4 + LEFT * 0.0,
    "sokoto": UP * 0.05 + RIGHT * 0.09,
    "nigeria_center": UP * 0.0 + RIGHT * 0.05,
    # Slightly different offset for scenes that overlay the Nigeria SVG decal
    "nigeria_overlay": RIGHT * 0.25 + DOWN * 0.075,
    "sahel_focus": RIGHT * 0.2 + UP * 0.3,
    # Global influence anchors used by Sahel/causes scenes
    "usa": LEFT * 3.5 + UP * 1.4,
    "libya": RIGHT * 0.6 + UP * 0.65,
    "france": RIGHT * 0.0 + UP * 1.4,
    "russia": RIGHT * 3.2 + UP * 2.5,
    "syria": RIGHT * 1.5 + UP * 1.2,
    "gulf": RIGHT * 1.8 + UP * 0.5,
}


class MapScene(MovingCameraScene):
    """
    Base scene that loads/stylizes the world map and exposes reusable helpers
    for camera motion and anchoring positions on the map.
    """

    background_color = BACKGROUND_COLOR
    anchors: Dict[str, np.ndarray]

    def setup_template(
        self,
        *,
        extra_anchors: Optional[Dict[str, np.ndarray]] = None,
        world_style: Optional[Dict[str, Union[float, str]]] = None,
    ):
        """Call at the top of construct to prep the map/camera/anchors."""
        self.camera.background_color = self.background_color
        self.anchors = dict(DEFAULT_ANCHORS)
        if extra_anchors:
            self.anchors.update(extra_anchors)

        self.world = self.add_world_map(world_style=world_style)
        return self.world

    def add_world_map(self, *, world_style: Optional[Dict[str, Union[float, str]]] = None):
        style = {**WORLD_FILL, **WORLD_STROKE}
        if world_style:
            style.update(world_style)

        try:
            world = SVGMobject(str(MAP_ASSETS.world_svg), should_center=True)
        except Exception:
            world = ImageMobject(str(MAP_ASSETS.world_png))

        world.scale_to_fit_width(config.frame_width)
        world.set_fill(style["fill_color"], opacity=style["fill_opacity"])
        world.set_stroke(
            style["stroke_color"],
            width=style["stroke_width"],
            opacity=style["stroke_opacity"],
        )
        self.add(world)
        return world

    def anchor(self, name_or_point: Union[str, np.ndarray]) -> np.ndarray:
        """Resolve a named anchor or pass through a raw point."""
        if isinstance(name_or_point, str):
            if name_or_point not in self.anchors:
                raise KeyError(f"Anchor '{name_or_point}' not found. Add it via extra_anchors.")
            return self.anchors[name_or_point]
        return name_or_point

    # Camera helpers -----------------------------------------------------
    def set_view(self, anchor: Union[str, np.ndarray] = "world", width: Optional[float] = None):
        self.camera.frame.set(width=width or config.frame_width).move_to(self.anchor(anchor))

    def zoom_to(self, anchor: Union[str, np.ndarray], *, width: float):
        """Return an AnimationBuilder to pass to self.play."""
        return self.camera.frame.animate.set(width=width).move_to(self.anchor(anchor))

    # Drawing helpers ----------------------------------------------------
    def ring(
        self,
        anchor: Union[str, np.ndarray],
        *,
        radius: float = 0.3,
        color=YELLOW,
        stroke_width: float = 4,
        stroke_opacity: float = 0.8,
        fill_opacity: float = 0.1,
        z_index: int = 5,
    ) -> Circle:
        return (
            Circle(radius=radius, color=color, stroke_width=stroke_width, fill_opacity=fill_opacity)
            .set_stroke(opacity=stroke_opacity)
            .move_to(self.anchor(anchor))
            .set_z_index(z_index)
        )

    def marker(
        self,
        anchor: Union[str, np.ndarray],
        *,
        radius: float = 0.04,
        color=RED,
        stroke_width: float = 3,
        fill_opacity: float = 0,
        z_index: int = 6,
    ) -> Circle:
        return (
            Circle(
                radius=radius,
                stroke_color=color,
                stroke_width=stroke_width,
                fill_opacity=fill_opacity,
            )
            .move_to(self.anchor(anchor))
            .set_z_index(z_index)
        )

    def connect(
        self,
        start: Union[str, np.ndarray],
        end: Union[str, np.ndarray],
        *,
        color=WHITE,
        width: float = 2.0,
        opacity: float = 0.5,
        z_index: int = 4,
    ) -> Line:
        return (
            Line(self.anchor(start), self.anchor(end), stroke_color=color, stroke_width=width, stroke_opacity=opacity)
            .set_z_index(z_index)
        )
