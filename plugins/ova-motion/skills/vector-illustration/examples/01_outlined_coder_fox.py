#!/usr/bin/env python3
"""Example 01 (Mode 1: `outlined-cartoon`) — Cozy Coder Fox Mascot & Glowing Laptop.

Demonstrates:
- Warm near-black ink (#1e1b1b) with 3-tier stroke hierarchy (2.8 / 2.0 / 1.4 px)
- `union_outline()` seamless hoodie + sleeves silhouette (zero shoulder/armpit seams)
- `open_root_tube()` ears and anatomically verified waving right paw (`verify_handedness`)
- `tapered_sliver()` eyebrows, clothing folds, fur splits, and glossy highlight dashes
- `audit_cartoon_svg.py --strict` compliant (0 errors, 0 near-kinks, 0 faceted polylines)
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_coder_fox() -> str:
    pal = K.PALETTES["outlined-cartoon"]
    ink = pal["ink"]
    cv = K.CartoonCanvas(prefix="fox", width=480, height=360, title="Cozy Coder Fox — Outlined Cartoon")

    # 1. Corner Decor (drawn behind scene, >= 20px clear of all character/prop contours!)
    decor = [
        K.sparkle_plus_cluster(84, 68, ink=ink),
        K.sparkle_four_point(382, 54, r_outer=10.5, r_inner=2.8, fill=pal["accent_yellow"], ink=ink, stroke_width=1.6),
        K.svg_path(K.ellipse_path(434, 126, 4.4, 4.4), fill="none", stroke=ink, stroke_width=1.6),
        K.svg_path(K.ellipse_path(58, 168, 4.2, 4.2), fill="none", stroke=ink, stroke_width=1.6),
        K.svg_path(K.ellipse_path(108, 102, 3.8, 3.8), fill=pal["primary"], stroke=None),
        K.svg_path(K.ellipse_path(432, 214, 4.6, 4.6), fill=pal["accent_red"], stroke=None),
        K.svg_path(K.ellipse_path(342, 48, 3.5, 3.5), fill=pal["accent_green"], stroke=None),
    ]
    cv.add_group("decor", decor)

    # 2. Grounded Desk Surface (warm rounded plank anchoring fox, laptop & mug)
    desk_d = K.rounded_box_path(54, 294, 372, 16, rx=8.0)
    desk_shadow_d = K.rounded_box_path(54, 303, 372, 7, rx=3.5)
    cv.add(
        cv.cel_shaded_shape(
            desk_d,
            base_fill=pal["cream"],
            shadow_d=desk_shadow_d,
            shadow_fill=pal["grey_light"],
            stroke_width=K.WO,
            ink=ink,
            el_id="fox-desk",
        )
    )

    # 3. Fluffy Fox Tail (behind left hip, sweeping S-curve with clipped cream tip)
    tail_d = K.smooth_closed_path(
        [
            (158, 272),
            (122, 282),
            (86, 266),
            (72, 232),
            (84, 202),
            (112, 206),
            (130, 230),
            (154, 252),
        ],
        tension=0.92,
    )
    tail_cream_d = K.smooth_closed_path(
        [(68, 240), (84, 234), (98, 222), (114, 212), (118, 194), (68, 196)],
        tension=0.85,
    )
    tail_hi = K.tapered_sliver([(86, 214), (92, 208), (100, 208)], max_width=2.2, fill=pal["white"])
    cv.add(
        cv.cel_shaded_shape(
            tail_d,
            base_fill=pal["fur_orange"],
            shadow_d=tail_cream_d,
            shadow_fill=pal["fur_cream"],
            highlight_svg=tail_hi,
            stroke_width=K.WO,
            ink=ink,
            el_id="fox-tail",
        )
    )
    # Tail fur split sliver
    cv.add(K.tapered_sliver([(112, 262), (100, 254), (92, 244)], max_width=1.6, fill=pal["fur_orange_dark"]))

    # 4. Hoodie Torso + Both IK Arms (`union_outline` -> ONE seamless outer contour!)
    # Fox leans slightly right (+6 deg contrapposto) toward the laptop
    torso_d = K.smooth_closed_path(
        [
            (156, 198),
            (180, 186),
            (226, 188),
            (246, 204),
            (254, 252),
            (252, 294),
            (150, 294),
            (148, 248),
        ],
        tension=0.88,
    )
    # Near right arm (viewer's left): cheering upward!
    sh_r = (160.0, 208.0)
    wr_r = (112.0, 156.0)
    el_r = K.ik_natural_elbow(sh_r, wr_r, 38.0, 36.0, prefer_down=True)
    sleeve_r_d = K.tapered_limb_path([sh_r, el_r, wr_r], [26.0, 22.0, 17.0])

    # Far left arm (viewer's right): reaching toward laptop keyboard!
    sh_l = (238.0, 210.0)
    wr_l = (278.0, 268.0)
    el_l = K.ik_natural_elbow(sh_l, wr_l, 38.0, 36.0, prefer_down=True)
    sleeve_l_d = K.tapered_limb_path([sh_l, el_l, wr_l], [24.0, 20.0, 16.0])

    hoodie_back_d = K.ellipse_path(198, 190, 38, 14, rot_deg=-3)
    cv.add(K.svg_path(hoodie_back_d, fill=pal["primary_dark"], stroke=ink, stroke_width=K.WO))
    cv.add(
        K.union_outline(
            [torso_d, sleeve_r_d, sleeve_l_d],
            fill=pal["primary"],
            stroke_width=K.WO,
            ink=ink,
            el_id="fox-hoodie",
        )
    )

    # Hoodie details: kangaroo pocket, elbow folds, rib hem slivers, white drawstrings
    pocket_d = K.smooth_closed_path(
        [(172, 258), (228, 258), (236, 276), (234, 292), (166, 292), (164, 276)],
        tension=0.82,
    )
    cv.add(K.svg_path(pocket_d, fill=pal["primary"], stroke=ink, stroke_width=1.7))
    cv.add(K.tapered_sliver([(156, 286), (198, 287), (242, 285)], max_width=1.7, fill=pal["primary_dark"]))
    cv.add(K.tapered_sliver([(130, 192), (138, 198), (146, 196)], max_width=1.6, fill=pal["primary_dark"]))
    cv.add(K.tapered_sliver([(244, 232), (236, 244), (242, 256)], max_width=1.6, fill=pal["primary_dark"]))
    # White hoodie drawstrings
    cv.add(K.tube_stroke("M192,196 C190,210 189,220 191,228", pal["white"], inner_width=2.6, outline_width=1.3, ink=ink))
    cv.add(K.tube_stroke("M210,196 C213,208 214,217 212,225", pal["white"], inner_width=2.6, outline_width=1.3, ink=ink))

    # Waving Right Fox Paw (viewer's left: character's RIGHT arm, PALM facing viewer)
    cv.add(
        K.cartoon_paw_or_hand(
            wrist=wr_r,
            aim_dir=K.v_unit(el_r, wr_r),
            hand="right",
            view="palm",
            size=20.0,
            fill=pal["fur_orange"],
            shade=pal["fur_orange_dark"],
            ink=ink,
            stroke_width=K.W,
        )
    )
    cv.add(K.emphasis_ticks(102, 136, angle_deg=-130, radius=12, length=8, fill=ink))

    # Typing Left Fox Paw resting on desk/keyboard edge
    typing_paw_d = K.ellipse_path(284, 282, 12.5, 8.5, rot_deg=8)
    cv.add(K.svg_path(typing_paw_d, fill=pal["fur_orange"], stroke=ink, stroke_width=K.W))
    cv.add(K.tapered_sliver([(283, 276), (285, 284)], max_width=1.2, fill=ink))
    cv.add(K.tapered_sliver([(290, 277), (291, 285)], max_width=1.2, fill=ink))

    # 5. 3/4 Expressive Fox Head (turned slightly right toward laptop!)
    # Far right ear & near left ear: bases tucked cleanly inside head silhouette (zero outer notches!)
    ear_r_d = K.smooth_closed_path([(212, 112), (238, 60), (252, 66), (242, 122)], tension=0.72)
    ear_r_in = K.smooth_closed_path([(221, 108), (239, 73), (245, 77), (236, 114)], tension=0.72)
    ear_l_d = K.smooth_closed_path([(160, 120), (146, 62), (162, 56), (190, 106)], tension=0.72)
    ear_l_in = K.smooth_closed_path([(165, 112), (156, 73), (163, 70), (182, 104)], tension=0.72)

    # Dark fox ear tips clipped cleanly inside ears!
    ear_r_tip = "M228,54 H262 V83 Q244,87 228,80 Z"
    ear_l_tip = "M138,52 H174 V79 Q156,84 138,78 Z"
    cv.add(cv.cel_shaded_shape(ear_r_d, pal["fur_orange"], shadow_d=ear_r_tip, shadow_fill=ink, stroke_width=K.WO, ink=ink))
    cv.add(K.svg_path(ear_r_in, fill=pal["fur_cream"]))
    cv.add(cv.cel_shaded_shape(ear_l_d, pal["fur_orange"], shadow_d=ear_l_tip, shadow_fill=ink, stroke_width=K.WO, ink=ink))
    cv.add(K.svg_path(ear_l_in, fill=pal["fur_cream"]))

    # Main 3/4 Fox Head silhouette with fluffy cheek ruffs
    head_d = K.smooth_closed_path(
        [
            (198, 90),    # crown
            (236, 98),    # upper-right temple
            (252, 126),   # far right cheek
            (262, 144),   # far cheek tuft tip
            (246, 168),   # lower-right jaw
            (208, 186),   # chin under muzzle
            (164, 178),   # lower-left jaw
            (136, 154),   # near-left fluffy cheek ruff!
            (148, 128),   # left temple
            (166, 98),    # upper-left forehead
        ],
        tension=0.88,
    )
    # Cream lower-face fox mask (smooth G1 curve meeting between the eyes!)
    cream_mask_d = K.smooth_closed_path(
        [
            (132, 152),
            (164, 142),
            (192, 148),
            (208, 155),
            (224, 146),
            (248, 139),
            (266, 145),
            (266, 194),
            (132, 194),
        ],
        tension=0.85,
    )
    forehead_hi = (
        K.tapered_sliver([(182, 98), (194, 96), (206, 98)], max_width=2.3, fill=pal["white"])
        + K.svg_path(K.ellipse_path(213, 99, 1.8, 1.8), fill=pal["white"])
    )
    cv.add(
        cv.cel_shaded_shape(
            head_d,
            base_fill=pal["fur_orange"],
            shadow_d=cream_mask_d,
            shadow_fill=pal["fur_cream"],
            highlight_svg=forehead_hi,
            stroke_width=K.WO,
            ink=ink,
            el_id="fox-head",
        )
    )

    # Blush ovals (unstroked!), Big Focused Eyes looking at Laptop, Thick Brows, Nose & Grin
    cv.add(K.svg_path(K.ellipse_path(164, 154, 6.2, 3.6), fill=pal["blush"]))
    cv.add(K.svg_path(K.ellipse_path(242, 150, 5.0, 3.2), fill=pal["blush"]))

    cv.add(K.cartoon_eye(182, 134, rx=8.4, ry=9.8, gaze=(2.4, 0.8), ink=ink, stroke_width=K.WI))
    cv.add(K.cartoon_eye(226, 132, rx=7.4, ry=9.0, gaze=(2.2, 0.8), ink=ink, stroke_width=K.WI))

    # Thick expressive happy brows (3.9 and 3.5 px tapered slivers)
    cv.add(K.tapered_sliver([(170, 117), (181, 111), (192, 115)], max_width=3.9, fill=ink))
    cv.add(K.tapered_sliver([(216, 114), (226, 109), (236, 114)], max_width=3.5, fill=ink))

    # Cute rounded-triangle dark fox nose + tiny white specular glint
    nose_d = K.smooth_closed_path([(205, 146), (217, 145), (212, 154)], tension=0.75)
    cv.add(K.svg_path(nose_d, fill=ink))
    cv.add(K.svg_path(K.ellipse_path(209, 147.5, 1.8, 1.1), fill=pal["white"]))

    # Joyful open grin mouth
    cv.add(
        K.cartoon_mouth(
            208,
            160,
            width=20.0,
            height=12.0,
            expression="grin_teeth",
            mouth_fill=pal["mouth"],
            tongue_fill=pal["tongue"],
            ink=ink,
            stroke_width=1.8,
        )
    )

    # 6. Hero Prop: Chunky Tilted Laptop + Floating Approved Code Card + Steaming Red Mug!
    # Floating UI Code Card behind/above laptop
    card_d = K.rounded_box_path(286, 86, 122, 82, rx=10.0)
    card_hdr_d = "M286,96 C286,90 290,86 296,86 H398 C404,86 408,90 408,96 V108 H286 Z"
    cv.add(
        cv.cel_shaded_shape(
            card_d,
            base_fill=pal["white"],
            shadow_d=card_hdr_d,
            shadow_fill=pal["primary_light"],
            stroke_width=K.W,
            ink=ink,
            el_id="fox-code-card",
        )
    )
    cv.add(K.svg_path("M286,108 H408", stroke=ink, stroke_width=1.4))
    # Window traffic dots
    for dx, col in ((298, pal["accent_red"]), (308, pal["accent_yellow"]), (318, pal["accent_green"])):
        cv.add(K.svg_path(K.ellipse_path(dx, 97, 3.0, 3.0), fill=col, stroke=ink, stroke_width=1.1))
    # Abstract code pill rows
    cv.add(K.svg_path(K.rounded_box_path(298, 118, 44, 7, rx=3.5), fill=pal["primary"], stroke=ink, stroke_width=1.1))
    cv.add(K.svg_path(K.rounded_box_path(348, 118, 32, 7, rx=3.5), fill=pal["accent_yellow"], stroke=ink, stroke_width=1.1))
    cv.add(K.svg_path(K.rounded_box_path(308, 132, 62, 7, rx=3.5), fill=pal["grey_light"], stroke=ink, stroke_width=1.1))
    cv.add(K.svg_path(K.rounded_box_path(298, 146, 48, 7, rx=3.5), fill=pal["accent_pink"], stroke=ink, stroke_width=1.1))

    # Green check badge overlapping top-right corner of code card
    cv.add(K.svg_path(K.ellipse_path(406, 90, 11.5, 11.5), fill=pal["accent_green"], stroke=ink, stroke_width=K.W))
    cv.add(K.svg_path("M400.5,90.5 L404.5,94.5 L412,86", stroke=pal["white"], stroke_width=2.4))

    # Laptop lid (tilted trapezoid with rounded corners) & keyboard base resting flat on desk (y=294)
    lid_d = K.smooth_closed_path(
        [(296, 192), (398, 192), (406, 198), (390, 284), (284, 284), (288, 198)],
        tension=0.65,
    )
    cv.add(K.svg_path(lid_d, fill=pal["accent_yellow"], stroke=ink, stroke_width=K.WO, el_id="fox-laptop-lid"))
    # Gloss dash & glowing sticker emblem on back of laptop lid
    cv.add(K.tapered_sliver([(304, 202), (324, 202), (342, 202)], max_width=2.4, fill=pal["white"]))
    cv.add(K.sparkle_four_point(344, 238, r_outer=14.0, r_inner=4.0, fill=pal["white"], ink=ink, stroke_width=1.8))

    base_d = K.rounded_box_path(258, 282, 136, 12, rx=6.0)
    cv.add(K.svg_path(base_d, fill=pal["grey_light"], stroke=ink, stroke_width=K.WO, el_id="fox-laptop-base"))

    # Cozy Tomato-Red Coffee Mug on left side of desk (x=82..116, resting on y=294)
    handle_d = "M84,264 C71,264 71,284 84,284"
    cv.add(K.tube_stroke(handle_d, pal["accent_red"], inner_width=4.0, outline_width=1.9, ink=ink))
    mug_d = K.rounded_box_path(82, 256, 30, 38, rx=6.0)
    mug_hi = K.tapered_sliver([(88, 264), (88, 274), (88, 284)], max_width=2.2, fill=pal["white"])
    cv.add(cv.cel_shaded_shape(mug_d, pal["accent_red"], highlight_svg=mug_hi, stroke_width=K.W, ink=ink, el_id="fox-mug"))
    # Warm steam wisp above mug
    cv.add(K.tapered_sliver([(96, 247), (93, 238), (98, 229)], max_width=1.8, fill=pal["grey"]))

    return cv.to_svg()


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_coder_fox(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
