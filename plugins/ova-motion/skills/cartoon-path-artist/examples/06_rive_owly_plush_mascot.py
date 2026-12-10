#!/usr/bin/env python3
"""Example 06 (Rive Mode R1 + R4: `rive-clay-plush` + State Badges) — Owly 3D Plush Mascot.

Inspired by `Owly: interactive owl mascot` & `Character poses` on Rive Marketplace:
- Lineless 2.5D lavender-periwinkle spherical plush sculpting with grazing bounce rim
- 3 overlapping rows of 3D embossed scalloped pearl chest feathers with soft elevation shadows
- 5-layer glassy inset 3D eyes (`rive_glossy_eye`) inside a sculpted heart-arch cream face mask
- Puffy 3D gradient golden talons + 3 Rive State-Machine mood selector pills!
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_plush_owly() -> str:
    pal = K.PALETTES["rive-plush-mascot"]
    cv = K.CartoonCanvas(prefix="owly", width=480, height=360, title="Owly 3D Plush Mascot — Rive Marketplace Style")

    blur_ao = cv.add_blur_filter("ao", std_dev=5.0)
    blur_sub = cv.add_blur_filter("sub", std_dev=9.0)
    blur_feath = cv.add_blur_filter("feath", std_dev=2.4)

    # 1. Sleek Rive Dark Midnight Studio Stage + Soft Periwinkle Spotlight
    cv.add(
        cv.rive_stage_backdrop(
            top_color=pal["bg_top"],
            bottom_color=pal["bg_bot"],
            angle_deg=115.0,
            spotlight_xy=(212.0, 175.0),
            spotlight_color="#8fa0ff",
            spotlight_opacity=0.18,
            spotlight_rx=195.0,
            spotlight_ry=155.0,
        )
    )
    cv.add(cv.rive_contact_shadow(208, 314, rx=74, ry=12, color="#05060d", opacity=0.68, blur_std=8.0))

    # 2. 3D Plush Gradients (Key light from upper-left `(0.34, 0.26)`)
    body_grad = cv.add_clay_sphere_gradient(
        "body",
        light_hex=pal["plush_light"],
        mid_hex=pal["plush_mid"],
        shadow_hex=pal["plush_shadow"],
        bounce_hex=pal["plush_bounce"],
        light_xy=(0.34, 0.25),
        radius=0.80,
    )
    wing_far_grad = cv.add_clay_sphere_gradient(
        "wing-far",
        light_hex="#aeb7f8",
        mid_hex="#7380db",
        shadow_hex="#424c9e",
        bounce_hex="#6572cc",
        light_xy=(0.32, 0.26),
    )
    wing_near_grad = cv.add_clay_sphere_gradient(
        "wing-near",
        light_hex="#e0e5ff",
        mid_hex="#99a5f5",
        shadow_hex="#5966bf",
        bounce_hex="#8491eb",
        light_xy=(0.35, 0.25),
    )
    face_cream_grad = cv.add_clay_sphere_gradient(
        "face-cream",
        light_hex="#ffffff",
        mid_hex="#f3f5fd",
        shadow_hex="#c6cfee",
        bounce_hex="#dfe5f8",
        light_xy=(0.38, 0.28),
    )
    feather_scale_grad = cv.add_linear_gradient(
        "feather-scale",
        [(0.0, "#ffffff"), (0.62, "#eef1fc"), (1.0, "#c8d1ee")],
        angle_deg=90.0,
    )
    beak_grad = cv.add_clay_sphere_gradient(
        "beak",
        light_hex=pal["beak_light"],
        mid_hex=pal["beak_mid"],
        shadow_hex=pal["beak_shadow"],
        light_xy=(0.36, 0.25),
    )

    # 3. Back/Left Wing & Perky Scalloped Ear Tufts (Pivot-rigged!)
    wing_l_d = K.smooth_closed_path(
        [(136, 174), (108, 206), (102, 246), (114, 256), (138, 232), (146, 196)],
        tension=0.88,
    )
    cv.add(
        K.rive_rig_bone_group(
            "owly-wing-l",
            pivot=(136, 180),
            children_svg=cv.rive_clay_shape(
                wing_l_d,
                wing_far_grad,
                rim_light=((2.2, 1.8), "#e5e9ff", 0.72, None),
            ),
        )
    )

    # Feathered Ear Tufts: soft mid-periwinkle blend at base so tufts melt seamlessly into plush skull!
    ear_grad = cv.add_linear_gradient(
        "ear-plush",
        [(0.0, "#e4e8ff"), (0.55, "#9ea9f5"), (1.0, "#8a96eb")],
        angle_deg=95.0,
    )
    ear_l_d = K.smooth_closed_path(
        [(146, 102), (138, 66), (154, 54), (168, 68), (174, 62), (188, 92)],
        tension=0.80,
    )
    ear_r_d = K.smooth_closed_path(
        [(240, 94), (264, 68), (282, 68), (278, 84), (285, 88), (270, 112)],
        tension=0.80,
    )
    cv.add(cv.rive_clay_shape(ear_l_d, ear_grad, el_id="owly-ear-l"))
    cv.add(cv.rive_clay_shape(ear_r_d, ear_grad, el_id="owly-ear-r"))

    # 4. Plump 3D Plush Owl Body (tilted slightly +6 deg for charming Rive personality!)
    body_d = K.smooth_closed_path(
        [
            (212, 74),   # crown
            (262, 92),   # upper-right head
            (284, 146),  # right cheek
            (286, 224),  # plump right flank
            (256, 294),  # lower-right base
            (206, 306),  # bottom center
            (152, 292),  # lower-left base
            (126, 222),  # plump left flank
            (134, 142),  # left cheek
            (164, 88),   # upper-left head
        ],
        tension=0.92,
    )

    # Cast AO shadow from right wing onto right flank
    wing_cast_ao = (
        f'<g filter="url(#{blur_ao})">'
        f'<path d="{K.ellipse_path(276, 226, 18, 44, rot_deg=-12)}" fill="#272f6b" fill-opacity="0.46"/>'
        f"</g>"
    )
    cv.add(
        cv.rive_clay_shape(
            body_d,
            fill_paint=body_grad,
            ao_shadow=((-9.0, -9.0), "#2c3475", 0.36, blur_ao),
            inner_details_svg=wing_cast_ao,
            rim_light=((2.2, 2.0), "#eef1ff", 0.62, blur_feath),
            el_id="owly-body",
        )
    )
    # Re-layer ear tufts smoothly over upper crown edge so rim light never cuts across ear bases
    cv.add(cv.rive_clay_shape(ear_l_d, ear_grad, rim_light=((1.6, 1.4), "#ffffff", 0.55, blur_feath), el_id="owly-ear-l-top"))
    cv.add(cv.rive_clay_shape(ear_r_d, ear_grad, rim_light=((1.4, 1.4), "#dce2ff", 0.42, blur_feath), el_id="owly-ear-r-top"))

    # 5. Embossed Pearl Belly & 3 Layered Scalloped Plush Feather Rows!
    belly_d = K.smooth_closed_path(
        [(166, 206), (208, 198), (250, 208), (260, 256), (242, 294), (206, 303), (168, 292), (152, 254)],
        tension=0.90,
    )
    belly_feathers = []
    # Draw bottom-to-top? Wait: in plumage, upper feathers overlap lower feathers!
    # So draw bottom row first, middle row over it (casting soft shadow onto bottom row), top row on top!
    rows = [
        (266, [(168, 266), (187, 268), (206, 269), (225, 268), (244, 266)], 15.5, 18.0),
        (242, [(164, 242), (185, 244), (206, 245), (227, 244), (248, 242)], 16.0, 18.5),
        (219, [(172, 219), (194, 221), (218, 221), (240, 219)], 16.5, 18.0),
    ]
    for r_idx, (_, centers, frx, fry) in enumerate(rows):
        # Soft drop shadow under each feather row
        for cx_f, cy_f in centers:
            belly_feathers.append(
                f'<path d="{K.ellipse_path(cx_f, cy_f + 3.2, frx, fry)}" fill="#9aa6d6" fill-opacity="0.38" filter="url(#{blur_feath})"/>'
            )
        for cx_f, cy_f in centers:
            belly_feathers.append(f'<path d="{K.ellipse_path(cx_f, cy_f, frx, fry)}" fill="{feather_scale_grad}"/>')

    cv.add(
        cv.rive_clay_shape(
            belly_d,
            fill_paint=face_cream_grad,
            inner_details_svg="".join(belly_feathers),
            ao_shadow=((-5.0, -6.0), "#9da8db", 0.34, blur_ao),
            el_id="owly-belly",
        )
    )

    # 6. Sculpted Heart-Arch Cream Owl Face Mask + 5-Layer Glassy 3D Eyes + Open Beak!
    mask_d = K.smooth_closed_path(
        [
            (210, 124),  # center brow dip!
            (236, 104),  # right brow arch
            (266, 118),  # right outer cheek
            (268, 158),  # right lower cheek
            (242, 182),  # right jaw
            (209, 176),  # under-beak bridge
            (174, 180),  # left jaw
            (150, 154),  # left lower cheek
            (156, 114),  # left outer cheek
            (184, 102),  # left brow arch
        ],
        tension=0.88,
    )
    blush_sub = (
        f'<g filter="url(#{blur_sub})">'
        f'<path d="{K.ellipse_path(166, 162, 13, 8)}" fill="#ff8da1" fill-opacity="0.48"/>'
        f'<path d="{K.ellipse_path(252, 164, 13, 8)}" fill="#ff8da1" fill-opacity="0.48"/>'
        f"</g>"
    )
    cv.add(
        cv.rive_clay_shape(
            mask_d,
            fill_paint=face_cream_grad,
            subsurface_svg=blush_sub,
            ao_shadow=((-4.0, -4.0), "#a8b4e4", 0.32, blur_feath),
            el_id="owly-face-mask",
        )
    )

    # 5-Layer 3D Glassy Eyes (left slightly tilted & oversized for irresistible appeal!)
    cv.add(
        cv.rive_glossy_eye(
            "left",
            cx=182.0,
            cy=142.0,
            rx=19.5,
            ry=20.5,
            gaze=(2.6, 0.4),
            iris_dark=pal["eye_dark"],
            iris_bounce="#4f5aa8",
            sclera_visible=True,
            socket_shadow="#9aa6db",
        )
    )
    cv.add(
        cv.rive_glossy_eye(
            "right",
            cx=237.0,
            cy=145.0,
            rx=18.5,
            ry=19.5,
            gaze=(1.8, 0.4),
            iris_dark=pal["eye_dark"],
            iris_bounce="#4f5aa8",
            sclera_visible=True,
            socket_shadow="#9aa6db",
        )
    )

    # Sculpted 3D Open Golden Beak (open mouth cavity + warm tongue + rounded upper beak cap!)
    mouth_cav_d = K.smooth_closed_path([(199, 158), (220, 159), (215, 174), (209, 178), (203, 173)], tension=0.82)
    cv.add(K.svg_path(mouth_cav_d, fill="#8c3318"))
    cv.add(K.svg_path(K.ellipse_path(209.5, 172, 5.5, 4.0), fill="#f26d5b"))
    upper_beak_d = K.smooth_closed_path([(197, 157), (210, 147), (222, 158), (210, 165)], tension=0.82)
    cv.add(cv.rive_clay_shape(upper_beak_d, beak_grad, rim_light=((1.4, 1.4), "#fff3c4", 0.75, None)))

    # 7. Near Right Plush Wing & 6 Puffy 3D Golden Talons (3 per foot!)
    wing_r_d = K.smooth_closed_path(
        [(274, 180), (298, 212), (310, 254), (298, 266), (276, 240), (268, 204)],
        tension=0.88,
    )
    cv.add(
        K.rive_rig_bone_group(
            "owly-wing-r",
            pivot=(274, 186),
            children_svg=cv.rive_clay_shape(
                wing_r_d,
                wing_near_grad,
                ao_shadow=((-4.5, -4.5), "#3e499c", 0.35, blur_feath),
                rim_light=((2.0, 1.8), "#ffffff", 0.80, None),
            ),
        )
    )

    # Puffy 3-Toe Talons (each toe is an individual 3D gradient capsule!)
    talons = []
    for fx, base_y, rot_list in ((174.0, 298.0, (-16, -4, 10)), (234.0, 300.0, (-10, 4, 16))):
        for t_idx, (dx_off, rot_a) in enumerate(zip((-11.0, 0.0, 11.0), rot_list)):
            td = K.ellipse_path(fx + dx_off, base_y + (1.5 if t_idx == 1 else 0.0), 7.4, 9.6, rot_deg=rot_a)
            talons.append(
                cv.rive_clay_shape(
                    td,
                    beak_grad,
                    ao_shadow=((-2.2, -2.5), "#8c3b08", 0.35, None),
                    rim_light=((1.3, 1.3), "#fff0b8", 0.75, None),
                )
            )
    cv.add_group("talons", talons)

    # 8. Rive Interactive State-Machine Mood Selector Dock (right column, authentic Rive showcase UI!)
    dock_bg = K.rounded_box_path(348, 96, 102, 164, rx=18.0)
    cv.add(K.svg_path(dock_bg, fill="#15182c", stroke="#2e355e", stroke_width=1.4, fill_opacity=0.86))

    pills = [
        (114, "#4f46e5", "#ffffff", "HAPPY", True),  # indigo-600: white text 6.3:1 (WCAG AA)
        (158, "#1f2442", "#94a3b8", "CURIOUS", False),
        (202, "#1f2442", "#94a3b8", "SLEEPY", False),
    ]
    ui_els = []
    for py, p_bg, p_fg, label, active in pills:
        pd = K.rounded_box_path(360, py, 78, 32, rx=11.0)
        border = "#a5b4fc" if active else "#2e365f"
        ui_els.append(K.svg_path(pd, fill=p_bg, stroke=border, stroke_width=1.4))
        dot_col = "#38d399" if active else "#475569"
        ui_els.append(K.svg_path(K.ellipse_path(374, py + 16, 4.0, 4.0), fill=dot_col))
        ui_els.append(
            f'<text x="385" y="{py + 20}" fill="{p_fg}" font-family="ui-sans-serif, system-ui, sans-serif" '
            f'font-size="10.5" font-weight="700" letter-spacing="0.04em">{label}</text>'
        )
    cv.add_group("state-machine-ui", ui_els)

    return cv.to_svg()


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_plush_owly(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
