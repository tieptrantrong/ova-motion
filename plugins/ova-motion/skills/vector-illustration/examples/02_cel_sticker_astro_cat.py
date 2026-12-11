#!/usr/bin/env python3
"""Example 02 (Mode 2: `cel-sticker`) — Die-Cut Vinyl Sticker: Astro Ginger Cat Jetpack.

Demonstrates:
- Die-cut vinyl sticker halo (`sticker_wrap`) with crisp kiss-cut hairline so it pops on BOTH White & Dark UIs!
- Consistent single top-left key light 3-value cel-shading (`cel_shaded_shape`) across helmet, cat, suit & rocket
- Scalloped thruster exhaust clouds + nested yellow/orange rocket plumes
- Glossy curved space-visor reflection & anatomically handed waving space glove
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_astro_cat() -> str:
    pal = K.PALETTES["cel-sticker"]
    ink = pal["ink"]
    cv = K.CartoonCanvas(prefix="cat", width=480, height=360, title="Astro Ginger Cat — Cel-Shaded Vinyl Sticker")

    # Collect outer silhouette paths so `sticker_wrap()` welds ONE seamless die-cut vinyl border!
    silhouettes = []
    art = []

    # 1. Thruster Exhaust Clouds & Nested Flame Plume (bottom-left diagonal launch trail)
    cloud_d = K.scallop_path(
        [
            (92, 294),
            (116, 272),
            (146, 268),
            (176, 280),
            (194, 304),
            (172, 326),
            (138, 330),
            (104, 320),
        ],
        sweep=1,
        radius_factor=0.62,
        closed=True,
    )
    silhouettes.append(cloud_d)
    cloud_shade = "M88,306 C122,316 158,314 196,298 L202,340 L84,340 Z"
    art.append(
        cv.cel_shaded_shape(
            cloud_d,
            base_fill=pal["white"],
            shadow_d=cloud_shade,
            shadow_fill=pal["suit_shadow"],
            stroke_width=K.WO,
            ink=ink,
        )
    )

    flame_outer_d = K.smooth_closed_path(
        [(188, 232), (218, 248), (192, 292), (144, 302), (154, 258)],
        tension=0.82,
    )
    flame_inner_d = K.smooth_closed_path(
        [(192, 238), (210, 248), (190, 276), (162, 282), (168, 254)],
        tension=0.82,
    )
    silhouettes.append(flame_outer_d)
    art.append(K.svg_path(flame_outer_d, fill=pal["flame_orange"], stroke=ink, stroke_width=K.WO))
    art.append(K.svg_path(flame_inner_d, fill=pal["flame_yellow"]))

    # 2. Coral Jetpack & Curly Space-Suit Tail (behind torso, tilted +22 deg flight angle!)
    pack_d = K.rounded_box_path(170, 170, 48, 72, rx=14.0)
    # Rotate jetpack slightly by constructing tilted smooth capsule
    pack_tilted_d = K.smooth_closed_path(
        [(186, 162), (222, 174), (204, 238), (168, 226)],
        tension=0.75,
    )
    silhouettes.append(pack_tilted_d)
    pack_shad = "M198,160 L232,174 L210,246 L184,236 Z"
    pack_hi = K.tapered_sliver([(184, 174), (178, 194), (174, 212)], max_width=3.0, fill=pal["white"])
    art.append(
        cv.cel_shaded_shape(
            pack_tilted_d,
            base_fill=pal["rocket_red"],
            shadow_d=pack_shad,
            shadow_fill=pal["rocket_red_dark"],
            highlight_svg=pack_hi,
            stroke_width=K.WO,
            ink=ink,
        )
    )

    # Cute ginger cat tail curling cleanly out left ABOVE the thruster plume, with clipped tabby stripes!
    tail_pts = [(194, 232), (156, 228), (132, 206), (136, 180)]
    tail_d = K.tapered_limb_path(tail_pts, [15.5, 14.5, 14.5, 15.5])
    silhouettes.append(tail_d)
    tail_stripes = (
        K.tapered_sliver([(144, 224), (154, 212)], max_width=3.6, fill=pal["cat_shadow"])
        + K.tapered_sliver([(128, 200), (142, 198)], max_width=3.6, fill=pal["cat_shadow"])
    )
    art.append(cv.cel_shaded_shape(tail_d, base_fill=pal["cat_base"], highlight_svg=tail_stripes, stroke_width=K.W, ink=ink))

    # 3. Chubby Space-Suit Body + Kicked-Back Legs & Boots + Waving Right Arm
    leg_l_d = K.tapered_limb_path([(214, 246), (198, 276)], [24.0, 20.0])
    leg_r_d = K.tapered_limb_path([(248, 250), (246, 286)], [24.0, 20.0])
    torso_d = K.smooth_closed_path(
        [(208, 178), (274, 188), (276, 250), (242, 264), (198, 248)],
        tension=0.88,
    )
    # Near waving left-screen arm (character's RIGHT arm, waving up-left!) & far forward arm!
    arm_r_d = K.tapered_limb_path([(206, 192), (172, 168), (150, 138)], [22.0, 19.0, 16.0])
    arm_l_d = K.tapered_limb_path([(272, 200), (306, 194), (334, 174)], [22.0, 19.0, 16.0])

    for d in (leg_l_d, leg_r_d, torso_d, arm_r_d, arm_l_d):
        silhouettes.append(d)

    suit_union = K.union_outline(
        [leg_l_d, leg_r_d, torso_d, arm_r_d, arm_l_d],
        fill=pal["suit_base"],
        stroke_width=K.WO,
        ink=ink,
    )
    art.append(suit_union)

    # Torso cel-shading crescent on bottom-right + chest mission control panel
    art.append(
        K.svg_path(
            "M264,194 C272,222 266,246 234,258 C258,260 272,248 273,218 Z",
            fill=pal["suit_shadow"],
        )
    )
    panel_d = K.rounded_box_path(224, 204, 34, 24, rx=6.0)
    art.append(K.svg_path(panel_d, fill=pal["visor_base"], stroke=ink, stroke_width=1.6))
    art.append(K.svg_path(K.ellipse_path(234, 216, 4.2, 4.2), fill=pal["rocket_red"]))
    art.append(K.svg_path(K.ellipse_path(247, 216, 4.2, 4.2), fill=pal["visor_glow"]))

    # Chunky Coral Space Boots & Gloves
    boot_l = K.ellipse_path(192, 280, 14.0, 10.0, rot_deg=-25)
    boot_r = K.ellipse_path(248, 290, 14.5, 10.0, rot_deg=12)
    glove_r = K.ellipse_path(146, 134, 12.0, 10.5, rot_deg=-32)
    glove_l = K.ellipse_path(338, 170, 12.5, 10.5, rot_deg=25)
    for bd in (boot_l, boot_r, glove_r, glove_l):
        silhouettes.append(bd)
        art.append(K.svg_path(bd, fill=pal["rocket_red"], stroke=ink, stroke_width=K.W))
    # Cute thumb nubs on space mittens (verified handedness!)
    thumb_r = K.ellipse_path(156, 136, 5.5, 4.2, rot_deg=20)
    thumb_l = K.ellipse_path(330, 163, 5.5, 4.2, rot_deg=-25)
    silhouettes.extend([thumb_r, thumb_l])
    art.append(K.svg_path(thumb_r, fill=pal["rocket_red"], stroke=ink, stroke_width=1.7))
    art.append(K.svg_path(thumb_l, fill=pal["rocket_red"], stroke=ink, stroke_width=1.7))

    # 4. Oversized Glass Bubble Helmet with Built-in Cat-Ear Pods!
    ear_pod_l = K.smooth_closed_path([(210, 96), (206, 56), (242, 74)], tension=0.72)
    ear_pod_r = K.smooth_closed_path([(286, 82), (318, 60), (314, 104)], tension=0.72)
    helmet_d = K.ellipse_path(260, 128, 66.0, 60.0, rot_deg=8)
    collar_ring_d = K.ellipse_path(246, 184, 44.0, 11.0, rot_deg=8)
    for hd in (ear_pod_l, ear_pod_r, helmet_d, collar_ring_d):
        silhouettes.append(hd)

    art.append(K.union_outline([ear_pod_l, ear_pod_r, helmet_d], fill=pal["suit_base"], stroke_width=K.WO, ink=ink))
    # Helmet bottom-right cel shadow
    helmet_shad = "M304,84 C328,126 308,176 238,186 C288,192 328,162 324,116 Z"
    art.append(K.svg_path(helmet_shad, fill=pal["suit_shadow"]))
    art.append(K.svg_path(collar_ring_d, fill=pal["rocket_red"], stroke=ink, stroke_width=K.W))

    # Dark Visor Bowl + Ginger Cat Head Inside!
    visor_d = K.ellipse_path(262, 130, 52.0, 46.0, rot_deg=8)
    art.append(K.svg_path(visor_d, fill=pal["visor_base"], stroke=ink, stroke_width=K.W))

    # Ginger Cat Ears + Chubby Face inside visor
    cat_ear_l = K.smooth_closed_path([(224, 112), (222, 84), (246, 98)], tension=0.7)
    cat_ear_r = K.smooth_closed_path([(278, 102), (300, 86), (298, 116)], tension=0.7)
    cat_face_d = K.ellipse_path(262, 134, 40.0, 33.0, rot_deg=6)
    art.append(K.union_outline([cat_ear_l, cat_ear_r, cat_face_d], fill=pal["cat_base"], stroke_width=1.8, ink=ink))
    # Inner pink ears
    art.append(K.svg_path(K.smooth_closed_path([(228, 106), (226, 91), (240, 100)], tension=0.7), fill=pal["blush"]))
    art.append(K.svg_path(K.smooth_closed_path([(283, 104), (295, 93), (294, 110)], tension=0.7), fill=pal["blush"]))

    # Cat forehead tabby stripes + blush + huge starry eyes + W-smile!
    art.append(K.tapered_sliver([(261, 102), (260, 114)], max_width=3.2, fill=pal["cat_shadow"]))
    art.append(K.tapered_sliver([(252, 104), (253, 113)], max_width=2.6, fill=pal["cat_shadow"]))
    art.append(K.tapered_sliver([(270, 104), (268, 113)], max_width=2.6, fill=pal["cat_shadow"]))

    art.append(K.svg_path(K.ellipse_path(236, 142, 6.2, 3.6), fill=pal["blush"]))
    art.append(K.svg_path(K.ellipse_path(290, 144, 5.8, 3.4), fill=pal["blush"]))

    art.append(K.cartoon_eye(245, 130, rx=8.6, ry=9.6, gaze=(2.0, -1.2), ink=ink, stroke_width=1.3))
    art.append(K.cartoon_eye(281, 133, rx=8.2, ry=9.2, gaze=(1.8, -1.2), ink=ink, stroke_width=1.3))

    # Tiny pink cat nose + joyful open mouth + cat whiskers
    art.append(K.svg_path(K.ellipse_path(264, 140, 3.4, 2.3), fill=pal["blush"], stroke=ink, stroke_width=1.1))
    art.append(
        K.cartoon_mouth(
            263,
            146,
            width=15.0,
            height=9.5,
            expression="happy_open",
            mouth_fill=pal["mouth"],
            tongue_fill=pal["tongue"],
            ink=ink,
            stroke_width=1.6,
        )
    )
    # Cute whiskers
    for w_pts in ([(226, 136), (214, 134)], [(226, 143), (213, 145)], [(298, 139), (310, 138)], [(297, 146), (309, 149)]):
        art.append(K.tapered_sliver(w_pts, max_width=1.5, fill=ink))

    # Crisp Glass Visor Specular Reflection Arc (upper-left key light!)
    visor_gloss_d = K.smooth_closed_path(
        [(220, 116), (234, 96), (260, 90), (256, 98), (236, 105), (226, 120)],
        tension=0.85,
    )
    art.append(K.svg_path(visor_gloss_d, fill=pal["white"], fill_opacity=0.82))
    art.append(K.svg_path(K.ellipse_path(219, 128, 3.2, 4.5, rot_deg=20), fill=pal["white"], fill_opacity=0.82))

    # 5. Floating Sticker Sparkle Badges (each gets its own mini die-cut vinyl island!)
    star_big = K.sparkle_four_point(368, 92, r_outer=16.0, r_inner=4.4, fill=pal["flame_yellow"], ink=ink, stroke_width=2.0)
    star_big_d = (
        "M368,76 Q369.8,90.2 384,92 Q369.8,93.8 368,108 Q366.2,93.8 352,92 Q366.2,90.2 368,76 Z"
    )
    silhouettes.append(star_big_d)
    art.append(star_big)

    planet_d = K.ellipse_path(112, 102, 16.0, 16.0)
    ring_band_d = K.tapered_limb_path([(91, 111), (112, 102), (134, 93)], [5.0, 5.2, 5.0])
    silhouettes.extend([planet_d, ring_band_d])
    art.append(K.svg_path(planet_d, fill=pal["visor_glow"], stroke=ink, stroke_width=2.0))
    art.append(K.tube_stroke("M91,111 C104,105 121,98 134,93", pal["flame_yellow"], inner_width=3.2, outline_width=1.5, ink=ink))

    # Kiss-cut outer gray rim (`#cbd5e1` outside `#ffffff` halo) so the white vinyl border pops on pure white too!
    kiss_cut = "".join(
        f'<path d="{d}" fill="#cbd5e1" stroke="#cbd5e1" stroke-width="30.0" stroke-linejoin="round" stroke-linecap="round"/>'
        for d in silhouettes
    )
    wrapped = K.sticker_wrap(
        silhouettes,
        kiss_cut + K.sticker_wrap(silhouettes, "".join(art), border_width=13.8, border_color="#ffffff", shadow_opacity=0.0),
        border_width=15.0,
        border_color="#cbd5e1",
        shadow_offset=(0.0, 6.0),
        shadow_color="#0f172a",
        shadow_opacity=0.22,
        el_id="cat-sticker",
    )
    cv.add(wrapped)
    return cv.to_svg()


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_astro_cat(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
