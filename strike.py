import random
import numpy as np

from manim import *

from map_template import IMG_DIR, MapScene

CARRIER_IMG = IMG_DIR / "carrier.png"
MISSILE_IMG = IMG_DIR / "missile.png"


class MissileStrike(MapScene):
    def construct(self):
        self.setup_template()

        boat_pos = self.anchor("carrier")  # Carrier position (Ghana coast)
        sokoto_pos = self.anchor("sokoto")  # Target position (Sokoto)
        nigeria_center = self.anchor("nigeria_center")

        carrier = self._load_carrier(boat_pos)
        missile_proto = self._load_missile()
        missile_imgs = Group(*[missile_proto.copy().move_to(boat_pos) for _ in range(6)])
        self.add(carrier)

        missile_paths = self._build_paths(boat_pos, sokoto_pos)

        # ===== Animation sequence =====
        self.set_view("world")
        self.wait(0.5)

        self.play(self.zoom_to("carrier", width=2.5), run_time=5.5, rate_func=smooth)
        self.wait(0.3)

        self._fan_out_missiles(missile_imgs, boat_pos)

        self.play(
            LaggedStart(*[FadeIn(missile_img, scale=0.5) for missile_img in missile_imgs], lag_ratio=0.05),
            run_time=1.2,
        )
        self.wait(0.3)

        missile_group = Group(*missile_imgs)
        self.play(
            Rotate(missile_group, angle=TAU, about_point=boat_pos, rate_func=linear),
            *[Rotate(missile_img, angle=TAU * 2, rate_func=linear) for missile_img in missile_imgs],
            run_time=4.0,
        )
        self.wait(0.5)

        mid_point = (boat_pos + sokoto_pos) / 2
        self.play(self.zoom_to(mid_point, width=1.0), run_time=3.5, rate_func=smooth)

        self.play(
            Rotate(missile_group, angle=TAU, about_point=boat_pos, rate_func=linear),
            *[Rotate(missile_img, angle=TAU * 2, rate_func=linear) for missile_img in missile_imgs],
            run_time=4.0,
        )
        self.wait(0.3)

        self.play(
            LaggedStart(*[Create(path) for path in missile_paths], lag_ratio=0.15),
            run_time=5.0,
            rate_func=smooth,
        )

        durations = [2.5, 3.0, 2.2, 2.8, 3.5, 2.6]
        delays = [0, 0.3, 0.6, 0.2, 0.8, 0.4]

        animations = []
        for i in range(6):
            anim = self._missile_anim(missile_imgs[i], missile_paths[i], durations[i])
            animations.append(Succession(Wait(delays[i]), anim))

        shockwave_anims = self._shockwaves(delays, durations, sokoto_pos)

        self.play(*animations, *shockwave_anims)
        self.wait(0.5)

        self.play(self.zoom_to("sokoto", width=1.5), run_time=3.0, rate_func=smooth)

        final_shockwaves = VGroup()
        for _ in range(5):
            sw = Circle(radius=0.08, color="#D42C20", stroke_width=3, fill_opacity=0).move_to(sokoto_pos)
            final_shockwaves.add(sw)

        self.play(
            LaggedStart(*[sw.animate.scale(4.0).set_stroke(width=1, opacity=0) for sw in final_shockwaves], lag_ratio=0.2),
            run_time=5.0,
            rate_func=rush_from,
        )
        self.wait(2)

    # ===== Helpers =====
    def _load_carrier(self, boat_pos: np.ndarray):
        try:
            return ImageMobject(str(CARRIER_IMG)).scale(0.0999).move_to(boat_pos)
        except OSError:
            hull = RoundedRectangle(
                corner_radius=0.05, width=0.6, height=0.2, fill_color="#4A6FA5", fill_opacity=1, stroke_width=0
            ).move_to(boat_pos + DOWN * 0.05)
            deck = Rectangle(width=0.4, height=0.05, fill_color="#E5E5E5", fill_opacity=1, stroke_width=0).move_to(
                boat_pos + UP * 0.02
            )
            tower = Rectangle(width=0.08, height=0.12, fill_color="#C2C2C2", fill_opacity=1, stroke_width=0).move_to(
                boat_pos + UP * 0.14 + LEFT * 0.12
            )
            return VGroup(hull, deck, tower)

    def _load_missile(self):
        try:
            return ImageMobject(str(MISSILE_IMG)).scale(0.079).rotate(PI / 4 + PI).scale(0.25)
        except OSError:
            return Triangle(color="#F8961E", fill_color="#F8961E", fill_opacity=1).scale(0.08)

    def _build_paths(self, boat_pos: np.ndarray, sokoto_pos: np.ndarray):
        paths = VGroup()

        paths.add(ArcBetweenPoints(boat_pos, sokoto_pos, angle=-TAU / 3).set_color("#FF1E0089").set_stroke(width=0.01))
        paths.add(ArcBetweenPoints(boat_pos, sokoto_pos, angle=-TAU / 6).set_color("#FF1E0089").set_stroke(width=0.01))

        control_right = boat_pos + RIGHT * 0.3 + UP * 0.1
        paths.add(
            CubicBezier(boat_pos, boat_pos + RIGHT * 0.15, control_right, sokoto_pos)
            .set_color("#FF1E0089")
            .set_stroke(width=0.01)
        )

        control_left = boat_pos + LEFT * 0.25 + UP * 0.15
        paths.add(
            CubicBezier(boat_pos, boat_pos + LEFT * 0.12, control_left, sokoto_pos)
            .set_color("#FF1E0089")
            .set_stroke(width=0.01)
        )

        loop_point_1 = boat_pos + UP * 0.25 + RIGHT * 0.05
        loop_point_2 = boat_pos + UP * 0.3 + LEFT * 0.05
        loop_point_3 = boat_pos + UP * 0.2
        paths.add(
            CubicBezier(boat_pos, loop_point_1, loop_point_2, loop_point_3)
            .append_points(
                CubicBezier(loop_point_3, loop_point_3 + RIGHT * 0.1, sokoto_pos + LEFT * 0.1, sokoto_pos).points
            )
            .set_color("#FF1E0089")
            .set_stroke(width=0.01)
        )

        paths.add(ArcBetweenPoints(boat_pos, sokoto_pos, angle=-TAU / 4.5).set_color("#FF1E0089").set_stroke(width=0.01))
        return paths

    def _fan_out_missiles(self, missile_imgs: Group, boat_pos: np.ndarray):
        for i, missile_img in enumerate(missile_imgs):
            angle = (i / 6) * TAU
            radius = 0.09
            offset_x = radius * np.cos(angle)
            offset_y = radius * np.sin(angle)
            missile_img.move_to(boat_pos + RIGHT * offset_x + UP * offset_y)

    def _missile_anim(self, missile_img: Mobject, path: VMobject, duration: float):
        trail = TracedPath(
            missile_img.get_center,
            stroke_color="#AAAAAA",
            stroke_width=2,
            dissipating_time=0.8,
        )
        self.add(trail)

        def update_missile(mob, alpha):
            point = path.point_from_proportion(alpha)
            mob.move_to(point)
            mob.rotate(alpha * PI / 2)

            if alpha >= 0.98:
                mob.set_opacity(0)
            return mob

        return UpdateFromAlphaFunc(
            missile_img,
            update_missile,
            rate_func=smooth,
            run_time=duration,
        )

    def _shockwaves(self, delays, durations, sokoto_pos: np.ndarray):
        shockwave_anims = []
        shockwave_colors = ["#FF4500", "#FF6347", "#FF7F50", "#FFA500", "#FFB347", "#FFCC00"]

        def create_shockwave(delay_time, color="#FF4500", max_radius=0.4):
            base_radius = 0.02
            shape_choice = random.choice(["circle", "star", "hex"])
            if shape_choice == "star":
                shockwave = Star(
                    n=5,
                    outer_radius=base_radius * 2,
                    inner_radius=base_radius,
                    stroke_width=4,
                    color=color,
                    fill_opacity=0,
                ).move_to(sokoto_pos)
                base_radius = base_radius * 2
            elif shape_choice == "hex":
                shockwave = RegularPolygon(
                    n=6,
                    radius=base_radius * 2,
                    stroke_width=4,
                    color=color,
                    fill_opacity=0,
                ).move_to(sokoto_pos)
                base_radius = base_radius * 2
            else:
                shockwave = Circle(radius=base_radius, color=color, stroke_width=4, fill_opacity=0).move_to(sokoto_pos)

            flash = Circle(radius=0.05, fill_color=WHITE, fill_opacity=0.9, stroke_width=0).move_to(sokoto_pos)
            self.add(shockwave, flash)

            return Succession(
                Wait(delay_time),
                AnimationGroup(
                    shockwave.animate.scale(max_radius / base_radius).set_stroke(width=1, opacity=0),
                    flash.animate.scale(6).set_opacity(0),
                    rate_func=rush_from,
                    run_time=0.8,
                ),
            )

        for i in range(6):
            impact_delay = delays[i] + durations[i]
            shockwave_anims.append(create_shockwave(impact_delay, shockwave_colors[i], 0.3))
            shockwave_anims.append(create_shockwave(impact_delay + 0.1, shockwave_colors[i], 0.5))
            shockwave_anims.append(create_shockwave(impact_delay + 0.2, shockwave_colors[i], 0.7))

        return shockwave_anims
