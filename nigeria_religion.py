from manim import *

from map_template import MapScene, SVG_DIR


class NigeriaFaithOverlay(MapScene):
    def construct(self):
        self.setup_template()

        NG_SCALE = 0.22
        NG_ROT = 0.0
        NG_SHIFT = self.anchor("nigeria_overlay")

        nigeria = SVGMobject(str(SVG_DIR / "nigeria.svg"), should_center=True)
        nigeria.scale(NG_SCALE).rotate(NG_ROT).shift(NG_SHIFT)

        outline = nigeria.copy().set_fill(opacity=0).set_stroke(WHITE, width=2.8, opacity=0.9)
        nigeria_fill_shape = nigeria.copy().set_fill(WHITE, opacity=1).set_stroke(width=0)

        c = outline.get_center()
        w = outline.width
        h = outline.height

        self.set_view("world")
        self.wait(0.5)

        hint = outline.copy().set_stroke(width=4, opacity=0.0)
        self.add(hint)
        self.play(hint.animate.set_stroke(opacity=0.55), run_time=0.35, rate_func=smooth)
        self.play(hint.animate.set_stroke(opacity=0.0), run_time=0.35, rate_func=smooth)
        self.remove(hint)

        self.play(self.zoom_to(c, width=max(1.8, w * 3.3)), run_time=2.6, rate_func=smooth)
        self.play(FadeIn(outline), run_time=0.4)

        north_mask = Rectangle(width=w * 1.7, height=h * 0.62, stroke_width=0, fill_opacity=1).move_to(c + UP * h * 0.18)
        south_mask = Rectangle(width=w * 1.7, height=h * 0.62, stroke_width=0, fill_opacity=1).move_to(c + DOWN * h * 0.18)

        north_overlay = (
            Intersection(nigeria_fill_shape.copy(), north_mask)
            .set_fill("#14D08A", opacity=0.45)
            .set_stroke(width=0)
            .set_z_index(2)
        )

        south_overlay = (
            Intersection(nigeria_fill_shape.copy(), south_mask)
            .set_fill("#F06FA1", opacity=0.45)
            .set_stroke(width=0)
            .set_z_index(2)
        )

        divider = (
            Line(c + LEFT * w * 0.90, c + RIGHT * w * 0.90, stroke_color=WHITE, stroke_width=3, stroke_opacity=0.55)
            .set_z_index(3)
        )

        north_label = Text("Muslim North", font="Arial", color=WHITE).scale(0.33).set_z_index(5)
        north_label.next_to(c + UP * h * 0.18, UP, buff=0.06)

        south_label = Text("Christian South", font="Arial", color=WHITE).scale(0.33).set_z_index(5)
        south_label.next_to(c + DOWN * h * 0.18, DOWN, buff=0.06)

        self.play(
            LaggedStart(GrowFromCenter(north_overlay), GrowFromCenter(south_overlay), lag_ratio=0.15),
            FadeIn(divider, shift=UP * 0.05),
            run_time=1.9,
            rate_func=smooth,
        )

        self.play(Write(north_label), Write(south_label), run_time=1.3)

        self.play(
            north_overlay.animate.set_fill(opacity=0.55),
            south_overlay.animate.set_fill(opacity=0.55),
            outline.animate.set_stroke(width=3.2, opacity=0.95),
            divider.animate.set_stroke(opacity=0.75),
            run_time=1.2,
            rate_func=smooth,
        )

        self.play(
            north_overlay.animate.set_fill(opacity=0.45),
            south_overlay.animate.set_fill(opacity=0.45),
            outline.animate.set_stroke(width=2.8, opacity=0.9),
            divider.animate.set_stroke(opacity=0.55),
            run_time=1.6,
            rate_func=there_and_back,
        )

        self.wait(2.0)
