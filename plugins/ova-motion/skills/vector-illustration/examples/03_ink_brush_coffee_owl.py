#!/usr/bin/env python3
"""Example 03 (Mode 3: `ink-brush`) — Night-Coder Owl & Steaming Coral Coffee Mug.

Demonstrates:
- ZERO uniform `stroke=` attributes on the character! Every contour is a variable-width `brush_ribbon`
  or `brush_outline_broken` polygon with pressure swell, lit-side gap, and nib overshoot!
- `slipped_brush_shape()` off-register watercolor/marker fills (-3.2, +2.6 px)
- Clipped `-52 deg` `hatch_fill()` shadows instead of flat black blocks
- Oversized googly owl eyes with lower `#c9d6ea` sclera shade crescent & dual specular glints
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_coffee_owl() -> str:
    pal = K.PALETTES["ink-brush"]
    ink = pal["ink"]
    cv = K.CartoonCanvas(prefix="owl", width=480, height=360, title="Night-Coder Owl — Hand-Inked Brush Doodle")

    # 1. Grounded Wooden Desk Slab (slipped warm wood fill + brush wood-grain lines + hatched contact shadows)
    desk_pts = [(56, 286), (240, 283), (424, 287), (428, 314), (240, 317), (52, 313)]
    cv.add(
        cv.slipped_brush_shape(
            key="desk",
            pts=desk_pts,
            base_fill=pal["wood"],
            slip_offset=(2.6, 2.4),
            shade_fill=pal["wood_dark"],
            hatch=False,
            brush_width=3.6,
            ink=ink,
            gap_angle_deg=-100.0,
            el_id="owl-desk",
        )
    )
    # Wood grain brush streaks
    cv.add(K.brush_ribbon("grain1", [(84, 298), (154, 297), (218, 299)], base_width=1.4, fill=pal["wood_dark"], opacity=0.75))
    cv.add(K.brush_ribbon("grain2", [(292, 302), (356, 301), (406, 303)], base_width=1.4, fill=pal["wood_dark"], opacity=0.75))

    # Hatched contact shadows under owl & coffee mug!
    owl_shadow_d = K.ellipse_path(198, 289, 64, 8)
    sh1_clip = cv.add_clip_path(owl_shadow_d, "shadow-owl")
    cv.add(f'<g clip-path="url(#{sh1_clip})">{K.hatch_fill("sh-owl", (130, 279, 266, 299), spacing=3.8, width=1.1, ink=ink, opacity=0.72)}</g>')

    mug_shadow_d = K.ellipse_path(344, 289, 44, 7)
    sh2_clip = cv.add_clip_path(mug_shadow_d, "shadow-mug")
    cv.add(f'<g clip-path="url(#{sh2_clip})">{K.hatch_fill("sh-mug", (296, 280, 392, 298), spacing=3.8, width=1.1, ink=ink, opacity=0.72)}</g>')

    # 2. Plump Teal Owl Body + Ear Tufts (slipped marker fill + clipped dark shade + -52 deg hatch + gloss!)
    owl_pts = [
        (152, 108),  # left ear tuft base
        (134, 72),   # left ear tuft tip!
        (170, 90),   # crown left
        (202, 86),   # crown center
        (232, 90),   # crown right
        (264, 70),   # right ear tuft tip!
        (250, 108),  # right ear tuft base
        (268, 156),  # right plump flank
        (266, 228),  # lower right hip
        (236, 278),  # right base
        (164, 278),  # left base
        (132, 226),  # lower left hip
        (132, 156),  # left flank
    ]
    cv.add(
        cv.slipped_brush_shape(
            key="owl-body",
            pts=owl_pts,
            base_fill=pal["owl_teal"],
            slip_offset=(-3.4, 2.6),
            shade_fill=pal["owl_teal_dark"],
            hatch=False,
            gloss_pts=[(144, 146), (141, 170), (144, 194)],
            brush_width=4.1,
            ink=ink,
            gap_angle_deg=-162.0,
            el_id="owl-body",
        )
    )
    # Curved crescent shadow hatching along the owl's right flank (no flat vertical bbox cut!)
    owl_hatch_zone = K.smooth_closed_path(
        [(238, 116), (268, 154), (266, 232), (236, 278), (210, 274), (234, 224), (236, 164)],
        tension=0.88,
    )
    oh_clip = cv.add_clip_path(owl_hatch_zone, "owl-flank-hatch")
    cv.add(f'<g clip-path="url(#{oh_clip})">{K.hatch_fill("owl-flank-h", (206, 114, 274, 282), spacing=4.2, width=1.1, ink=ink, opacity=0.45)}</g>')

    # Cream Owl Belly Patch (slipped cream oval + cute hand-brushed U-feather scallops!)
    belly_pts = [(164, 206), (200, 196), (236, 208), (242, 252), (200, 276), (158, 252)]
    cv.add(
        cv.slipped_brush_shape(
            key="owl-belly",
            pts=belly_pts,
            base_fill=pal["belly_cream"],
            slip_offset=(2.2, 2.0),
            shade_fill=pal["belly_dark"],
            hatch=False,
            brush_width=2.8,
            ink=ink,
            gap_angle_deg=-95.0,
            el_id="owl-belly",
        )
    )
    for fx, fy in ((182, 224), (204, 222), (222, 226), (192, 244), (214, 245)):
        cv.add(K.brush_ribbon(f"fth-{fx}-{fy}", [(fx - 6, fy), (fx, fy + 6), (fx + 6, fy)], base_width=1.7, fill=ink, wobble_amp=0.25))

    # Cute Golden Talons Gripping Desk Edge
    for tx in (172, 182, 218, 228):
        toe_d = K.ellipse_path(tx, 281, 5.2, 7.2, wobble_key=f"toe-{tx}", wobble_amp=0.5)
        cv.add(K.svg_path(toe_d, fill=pal["beak_gold"]))
        cv.add(K.brush_ribbon(f"toe-ink-{tx}", [(tx - 4.5, 277), (tx, 288), (tx + 4.5, 277)], base_width=2.3, fill=ink, wobble_amp=0.25))

    # Left Wing Waving Cheerfully!
    wing_l_pts = [(136, 174), (102, 192), (88, 226), (106, 238), (136, 218)]
    cv.add(
        cv.slipped_brush_shape(
            key="wing-l",
            pts=wing_l_pts,
            base_fill=pal["owl_teal"],
            slip_offset=(-2.8, 2.2),
            shade_fill=pal["owl_teal_dark"],
            hatch=True,
            hatch_bbox=(92, 208, 138, 242),
            brush_width=3.6,
            ink=ink,
            gap_angle_deg=-120.0,
        )
    )

    # 3. Signature Huge Round Googly Owl Eyes (12-point circular brush sweep with natural overshoot!)
    import math as _math
    for idx, (ex, ey, er, gx, gy) in enumerate(((177, 144, 21.5, 5.2, 1.4), (223, 142, 20.0, 4.8, 1.4))):
        sclera_d = K.ellipse_path(ex, ey, er, er * 1.04, wobble_key=f"eye-w-{idx}", wobble_amp=0.45)
        cv.add(K.svg_path(sclera_d, fill=pal["white"]))
        # Lower-right cool sclera crescent shade
        cres_d = (
            f"M{K.fmt(ex - er * 0.72)},{K.fmt(ey + er * 0.36)}"
            f"Q{K.fmt(ex + 2)},{K.fmt(ey + er * 1.02)} {K.fmt(ex + er * 0.84)},{K.fmt(ey + er * 0.16)}"
            f"A{K.fmt(er)},{K.fmt(er)} 0 0 1 {K.fmt(ex - er * 0.72)},{K.fmt(ey + er * 0.36)}Z"
        )
        cv.add(K.svg_path(cres_d, fill=pal["eye_shade"], fill_opacity=0.65))
        # 13-point hand-brushed circular eye rim (starts at -130 deg top-left and overshoots by +22 deg!)
        eye_ring = [
            (
                ex + er * _math.cos(_math.radians(-130 + step * 32)),
                ey + er * 1.04 * _math.sin(_math.radians(-130 + step * 32)),
            )
            for step in range(13)
        ]
        cv.add(K.brush_ribbon(f"eye-rim-{idx}", eye_ring, base_width=3.3, fill=ink, wobble_amp=0.28))
        # Big gaze-offset pupil + two crisp white specular dots
        px, py = ex + gx, ey + gy
        cv.add(K.svg_path(K.ellipse_path(px, py, er * 0.46, er * 0.48), fill=ink))
        cv.add(K.svg_path(K.ellipse_path(px - 3.4, py - 3.8, 3.3, 3.3), fill=pal["white"]))
        cv.add(K.svg_path(K.ellipse_path(px + 3.6, py + 3.4, 1.6, 1.6), fill=pal["white"]))

    # Expressive perched brush eyebrows
    cv.add(K.brush_ribbon("brow-l", [(152, 118), (174, 110), (194, 118)], base_width=4.2, fill=ink, wobble_amp=0.3))
    cv.add(K.brush_ribbon("brow-r", [(206, 117), (226, 108), (246, 116)], base_width=4.0, fill=ink, wobble_amp=0.3))

    # Golden Diamond Beak + Blush Discs with 3 Ink Ticks
    beak_pts = [(201, 152), (213, 164), (201, 178), (189, 164)]
    cv.add(cv.slipped_brush_shape("beak", beak_pts, base_fill=pal["beak_gold"], slip_offset=(1.6, 1.6), brush_width=2.8, ink=ink))

    for bx, by in ((152, 172), (248, 168)):
        cv.add(K.svg_path(K.ellipse_path(bx, by, 8.5, 4.8), fill=pal["blush"], fill_opacity=0.65))
        for dx in (-3.5, 0.0, 3.5):
            cv.add(K.brush_ribbon(f"bt-{bx}-{dx}", [(bx + dx - 1, by + 2), (bx + dx + 1, by - 2)], base_width=1.2, fill="#c8303f", wobble_amp=0.1))

    # 4. Giant Steaming Coral Coffee Mug (`</>`) + Owl Right Wing Hugging It!
    # Mug handle on right
    cv.add(K.brush_ribbon("mug-h-fill", [(378, 216), (406, 220), (406, 260), (378, 264)], base_width=8.5, fill=pal["mug_coral"], wobble_amp=0.4))
    cv.add(K.brush_ribbon("mug-h-out", [(378, 212), (410, 218), (410, 262), (378, 268)], base_width=3.6, fill=ink, wobble_amp=0.45))
    cv.add(K.brush_ribbon("mug-h-in", [(380, 223), (398, 226), (398, 254), (380, 257)], base_width=3.0, fill=ink, wobble_amp=0.35))

    mug_pts = [(306, 198), (380, 198), (382, 242), (376, 284), (312, 284), (304, 242)]
    cv.add(
        cv.slipped_brush_shape(
            key="mug-body",
            pts=mug_pts,
            base_fill=pal["mug_coral"],
            slip_offset=(-3.0, 2.6),
            shade_fill=pal["mug_coral_dark"],
            hatch=True,
            hatch_bbox=(352, 206, 384, 286),
            gloss_pts=[(316, 214), (315, 242), (317, 268)],
            brush_width=3.9,
            ink=ink,
            gap_angle_deg=-135.0,
            el_id="owl-mug",
        )
    )
    # Coffee rim ellipse
    rim_d = K.ellipse_path(343, 198, 35, 7.5, wobble_key="mug-rim", wobble_amp=0.5)
    cv.add(K.svg_path(rim_d, fill="#5b3422"))
    cv.add(K.brush_ribbon("rim-ink", [(308, 198), (343, 206), (378, 198), (343, 190), (310, 197)], base_width=2.8, fill=ink, wobble_amp=0.35))

    # Hand-brushed `</>` code badge on the mug!
    sticker_pts = [(324, 226), (364, 225), (365, 258), (323, 259)]
    cv.add(cv.slipped_brush_shape("sticker", sticker_pts, base_fill=pal["paper"], slip_offset=(1.5, 1.5), brush_width=2.2, ink=ink))
    cv.add(K.brush_ribbon("tag-l", [(336, 236), (329, 242), (336, 248)], base_width=2.1, fill=ink, wobble_amp=0.15))
    cv.add(K.brush_ribbon("tag-s", [(346, 234), (341, 250)], base_width=2.0, fill=ink, wobble_amp=0.15))
    cv.add(K.brush_ribbon("tag-r", [(351, 236), (358, 242), (351, 248)], base_width=2.1, fill=ink, wobble_amp=0.15))

    # Owl's right wing reaching across to hug the warm mug!
    wing_r_pts = [(258, 182), (288, 204), (314, 230), (304, 248), (274, 236), (254, 214)]
    cv.add(
        cv.slipped_brush_shape(
            key="wing-r",
            pts=wing_r_pts,
            base_fill=pal["owl_teal"],
            slip_offset=(-2.4, 2.2),
            shade_fill=pal["owl_teal_dark"],
            brush_width=3.5,
            ink=ink,
            gap_angle_deg=-130.0,
        )
    )

    # Curling Aromatic Steam Brush Ribbons + Stray Hand-Ink Flecks
    cv.add(K.brush_ribbon("steam-1", [(332, 182), (324, 162), (338, 142), (330, 120)], base_width=2.6, fill=ink, opacity=0.72))
    cv.add(K.brush_ribbon("steam-2", [(354, 180), (364, 158), (350, 136), (360, 114)], base_width=2.3, fill=ink, opacity=0.65))

    # Stray ink hairs/flecks in empty margins (authentic brush-pen energy)
    for idx, (fx, fy, fr) in enumerate(((82, 118, 1.6), (96, 94, 1.2), (398, 108, 1.5), (414, 134, 1.1), (74, 258, 1.4), (418, 252, 1.3), (294, 82, 1.3))):
        cv.add(K.svg_path(K.ellipse_path(fx, fy, fr, fr * 0.85, wobble_key=f"flk-{idx}", wobble_amp=0.25), fill=ink))

    return cv.to_svg()


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_coffee_owl(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
