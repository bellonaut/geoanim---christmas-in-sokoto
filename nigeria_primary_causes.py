from manim import *

from map_template import MapScene


class SahelInfluenceMap(MapScene):
    def construct(self):
        self.setup_template()

        influences = [
            {
                "anchor": "usa",
                "zoom": 2.5,
                "color": "#FF4444",
                "year": "2011",
                "action": "Libya Intervention",
                "detail": "NATO bombing destabilizes Gaddafi regime,\nflooding Sahel with weapons",
            },
            {
                "anchor": "libya",
                "zoom": 1.8,
                "color": "#FF8800",
                "year": "2011-2014",
                "action": "State Collapse",
                "detail": "Arsenal of 20,000+ surface-to-air missiles\ndisperses across Africa",
            },
            {
                "anchor": "france",
                "zoom": 2.2,
                "color": "#4488FF",
                "year": "2013-2022",
                "action": "Operation Barkhane",
                "detail": "9-year military operation in Sahel,\nthen sudden withdrawal",
            },
            {
                "anchor": "russia",
                "zoom": 2.8,
                "color": "#AA0000",
                "year": "2018-present",
                "action": "Wagner Group",
                "detail": "Mercenaries replace French forces,\nexacerbate violence",
            },
            {
                "anchor": "syria",
                "zoom": 1.5,
                "color": "#CC6600",
                "year": "2014-2019",
                "action": "ISIS Caliphate",
                "detail": "Battle-hardened fighters return to Africa\nwith new tactics",
            },
            {
                "anchor": "gulf",
                "zoom": 1.8,
                "color": "#00AA88",
                "year": "2000s-present",
                "action": "Ideological Export",
                "detail": "Wahhabist funding of mosques and madrasas\nacross West Africa",
            },
        ]

        # Start with Nigeria region framed in
        self.set_view("nigeria_overlay", width=4.5)

        # ===== Loop through each influence =====
        for i, influence in enumerate(influences):
            zoom_duration = 2.2 if i == 0 else 0.8
            anchor = influence["anchor"]

            self.play(self.zoom_to(anchor, width=influence["zoom"]), run_time=zoom_duration, rate_func=smooth)

            highlight = self.ring(anchor, color=influence["color"])
            self.play(highlight.animate.set_stroke(opacity=0.8).scale(1.3), run_time=0.4)
            self.play(highlight.animate.set_fill(opacity=0.15), run_time=0.4)

            self.wait(1.5)

        # ===== Pull back to show full map with all connections =====
        self.play(self.zoom_to("world", width=8.9), run_time=2.0, rate_func=smooth)

        all_highlights = VGroup(
            *[
                self.ring(influence["anchor"], radius=0.4, color=influence["color"], fill_opacity=0.12, stroke_opacity=0.6)
                for influence in influences
            ]
        )

        self.play(LaggedStartMap(FadeIn, all_highlights, lag_ratio=0.15), run_time=3.5)

        sahel_center = "sahel_focus"
        connection_lines = VGroup()
        for influence in influences:
            connection_lines.add(self.connect(influence["anchor"], sahel_center, color=influence["color"], width=1.95, opacity=0.0))

        self.play(
            LaggedStartMap(lambda line: line.animate.set_stroke(opacity=0.4), connection_lines, lag_ratio=0.1),
            run_time=1.8,
        )

        sahel_highlight = self.ring(sahel_center, radius=0.7, color="#FFAA44", stroke_width=5, fill_opacity=0.0)

        self.play(FadeIn(sahel_highlight), sahel_highlight.animate.set_stroke(opacity=0.9).set_fill(opacity=0.08), run_time=0.8)

        self.play(sahel_highlight.animate.set_stroke(opacity=1.0).set_fill(opacity=0.15), run_time=0.8)
        self.play(sahel_highlight.animate.set_stroke(opacity=0.9).set_fill(opacity=0.08), run_time=1.0)

        self.wait(2.5)


# Backward-compatible alias
class RebuttaInfluence(SahelInfluenceMap):
    pass
