#!/usr/bin/env python3
"""Example 07 (Rive Mode R2: `rive-neon-rig`) — JcToon-Inspired Pinless Capsule Character Rig.

Inspired by `Marty animation` & `Zombie Character` (`JcToon`) and `Jazz Manouche` on Rive Marketplace:
- 100% Pinless Common-Tangent Capsule Limbs (`pinless_capsule_path`) nested in `rive_rig_bone_group`
  with exact circular joint pivots (`data-pivot="x,y"`) — rotating any joint NEVER pinches or cracks!
- Zero black outlines: overlapping limbs separate via tonal depth steps + clipped cast AO shadows
- Dual Grazing Rim-Lighting: razor-crisp Neon Cyan (`#5ce1e6`) cool rim on left + Warm Amber (`#ffb86c`)
  key rim on right against a moody dusty-plum Rive spotlight stage!
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_neon_rig_character() -> str:
    pal = K.PALETTES["rive-neon-rig"]
    cv = K.CartoonCanvas(prefix="rig", width=480, height=360, title="Marty Synth Runner — Rive 2.5D Pinless Capsule Rig")

    blur_ao = cv.add_blur_filter("ao", std_dev=4.8)
    blur_sub = cv.add_blur_filter("sub", std_dev=8.5)

    # Subtle live bone-rig idle bounce & arm swing!
    rig_motion_css = """
      @media (prefers-reduced-motion: no-preference) {
        #rig-upper-body {
          animation: rigBob 2.2s cubic-bezier(0.45, 0, 0.55, 1) infinite;
        }
        #rig-arm-near {
          animation: rigArmSwing 2.2s cubic-bezier(0.45, 0, 0.55, 1) infinite;
        }
        #rig-head-bone {
          animation: rigHeadNod 2.2s cubic-bezier(0.45, 0, 0.55, 1) -0.3s infinite;
        }
      }
      @keyframes rigBob {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(2.5px); }
      }
      @keyframes rigArmSwing {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(-4.5deg); }
      }
      @keyframes rigHeadNod {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(2.2deg); }
      }
    """

    # 1. Moody Dusty-Plum-to-Obsidian Rive Stage + Diagonal Spotlight Cone + Ground Contact Shadow
    cv.add(
        cv.rive_stage_backdrop(
            top_color=pal["stage_center"],
            bottom_color=pal["stage_edge"],
            angle_deg=120.0,
            spotlight_xy=(240.0, 165.0),
            spotlight_color="#9d7cd8",
            spotlight_opacity=0.20,
            spotlight_rx=210.0,
            spotlight_ry=165.0,
        )
    )
    cv.add(cv.rive_contact_shadow(238, 324, rx=82, ry=11, color="#07060d", opacity=0.72, blur_std=7.5))

    # 2. 2.5D Sculptural Gradients (Far limbs 20% darker than Near limbs for clean lineless separation!)
    skin_grad = cv.add_clay_sphere_gradient(
        "skin",
        light_hex=pal["skin_light"],
        mid_hex=pal["skin_mid"],
        shadow_hex=pal["skin_shadow"],
        bounce_hex="#c97b6d",
        light_xy=(0.64, 0.28),
    )
    vest_grad = cv.add_linear_gradient(
        "vest",
        [(0.0, pal["jacket_light"]), (0.52, pal["jacket_mid"]), (1.0, pal["jacket_shadow"])],
        angle_deg=145.0,
    )
    sleeve_near_grad = cv.add_linear_gradient(
        "sleeve-near",
        [(0.0, "#35334d"), (0.55, pal["sleeve_dark"]), (1.0, "#141320")],
        angle_deg=135.0,
    )
    sleeve_far_grad = cv.add_linear_gradient(
        "sleeve-far",
        [(0.0, "#242236"), (1.0, "#100f1a")],
        angle_deg=135.0,
    )
    jeans_near_grad = cv.add_linear_gradient(
        "jeans-near",
        [(0.0, "#2b8aeb"), (0.6, "#1b59b8"), (1.0, "#132f73")],
        angle_deg=110.0,
    )
    jeans_far_grad = cv.add_linear_gradient(
        "jeans-far",
        [(0.0, "#1c5fb5"), (1.0, "#0f2357")],
        angle_deg=110.0,
    )
    hair_grad = cv.add_clay_sphere_gradient(
        "hair",
        light_hex="#a85a42",
        mid_hex="#693022",
        shadow_hex="#361510",
        light_xy=(0.65, 0.22),
    )
    shoe_grad = cv.add_linear_gradient(
        "shoe",
        [(0.0, "#ffffff"), (0.65, "#dbe4f5"), (1.0, "#94a3b8")],
        angle_deg=90.0,
    )

    # 3. Far Right Arm (Seamless JcToon rubber-hose limb behind torso + Warm Forward Rim Light)
    sh_far = (260.0, 166.0)
    el_far = (288.0, 198.0)
    wr_far = (274.0, 232.0)
    arm_far_d = K.tapered_limb_path([sh_far, el_far, wr_far], [25.0, 22.5, 19.5])
    fist_far = K.ellipse_path(272, 236, 10.5, 9.5, rot_deg=20)
    cv.add(
        K.rive_rig_bone_group(
            "rig-arm-far",
            pivot=sh_far,
            children_svg=(
                cv.rive_clay_shape(arm_far_d, sleeve_far_grad, rim_light=((-2.0, 1.2), pal["rim_warm"], 0.78, None))
                + cv.rive_clay_shape(fist_far, skin_grad)
            ),
        )
    )

    # 4. Seamless JcToon Rubber-Hose Legs & Futuristic High-Top Sneakers (Unbroken Cyan Rim-Light!)
    hip_far = (248.0, 224.0)
    knee_far = (270.0, 272.0)
    ank_far = (256.0, 316.0)
    leg_far_d = K.tapered_limb_path([hip_far, knee_far, ank_far], [24.0, 20.0, 16.5])
    shoe_far_d = K.smooth_closed_path(
        [(246, 310), (266, 310), (284, 320), (282, 327), (244, 327)],
        tension=0.72,
    )
    cv.add(
        K.rive_rig_bone_group(
            "rig-leg-far",
            pivot=hip_far,
            children_svg=(
                cv.rive_clay_shape(leg_far_d, jeans_far_grad, rim_light=((-2.0, 1.0), pal["rim_cyan"], 0.88, None))
                + cv.rive_clay_shape(shoe_far_d, shoe_grad, inner_details_svg=f'<path d="M242,323H285V328H242Z" fill="{pal["jacket_mid"]}"/>')
            ),
        )
    )

    # Near leg (planted left-back, one unbroken neon-cyan outer rim from hip to sneaker!)
    hip_near = (218.0, 224.0)
    knee_near = (224.0, 274.0)
    ank_near = (198.0, 318.0)
    leg_near_d = K.tapered_limb_path([hip_near, knee_near, ank_near], [25.0, 21.0, 17.0])
    shoe_near_d = K.smooth_closed_path(
        [(188, 312), (208, 312), (226, 321), (224, 328), (186, 328)],
        tension=0.72,
    )
    cv.add(
        K.rive_rig_bone_group(
            "rig-leg-near",
            pivot=hip_near,
            children_svg=(
                cv.rive_clay_shape(leg_near_d, jeans_near_grad, rim_light=((2.4, 0.8), pal["rim_cyan"], 0.95, None))
                + cv.rive_clay_shape(shoe_near_d, shoe_grad, inner_details_svg=f'<path d="M184,324H227V329H184Z" fill="{pal["rim_cyan"]}"/>')
            ),
        )
    )

    # 5. Upper Body Bone Group (Puffy Retro Crimson Tech Vest + Neck + Tilted Head + Near Arm!)
    upper_body = []

    # Pelvis/Waist dark belt block + Back Collar + Neck tucked cleanly INSIDE Puffy Vest!
    pelvis_d = K.rounded_box_path(206, 214, 54, 20, rx=9.0)
    upper_body.append(cv.rive_clay_shape(pelvis_d, sleeve_far_grad))

    collar_d = K.smooth_closed_path([(214, 140), (254, 143), (258, 156), (210, 154)], tension=0.78)
    upper_body.append(cv.rive_clay_shape(collar_d, vest_grad, rim_light=((1.6, 1.2), "#ffadc6", 0.7, None)))
    neck_d = K.pinless_capsule_path((234, 134), (233, 152), r_a=10.0, r_b=10.0)
    upper_body.append(cv.rive_clay_shape(neck_d, skin_grad, ao_shadow=((0.0, 5.0), "#7d3c34", 0.45, blur_ao)))

    # Puffy Retro Tech Vest (Marty style! Drawn OVER lower neck base so neck tucks naturally into collar!)
    vest_d = K.smooth_closed_path(
        [
            (204, 152),
            (222, 149),
            (234, 154),
            (248, 149),
            (264, 154),
            (272, 192),
            (266, 222),
            (200, 220),
            (196, 188),
        ],
        tension=0.84,
    )
    # Clipped vest details: dark zipper channel, pocket flaps, cast AO shadow from near arm!
    vest_inner = (
        f'<path d="M236,153 L241,153 L239,224 L234,224 Z" fill="#231829"/>'
        f'<path d="{K.rounded_box_path(208, 192, 21, 14, rx=3.5)}" fill="#8c142e" fill-opacity="0.7"/>'
        f'<path d="{K.rounded_box_path(247, 193, 19, 14, rx=3.5)}" fill="#8c142e" fill-opacity="0.7"/>'
        f'<g filter="url(#{blur_ao})"><path d="{K.ellipse_path(200, 192, 14, 32)}" fill="#180a16" fill-opacity="0.52"/></g>'
    )
    upper_body.append(
        cv.rive_clay_shape(
            vest_d,
            fill_paint=vest_grad,
            ao_shadow=((-6.0, -6.0), "#590a1d", 0.38, blur_ao),
            inner_details_svg=vest_inner,
            rim_light=((2.2, 1.4), "#ff9ebb", 0.78, None),
            el_id="rig-vest",
        )
    )

    # 6. Stylized JcToon 3/4 Capsule Head + Swept Volumetric Hair + Cyan Headphones!
    head_parts = []
    head_d = K.smooth_closed_path(
        [
            (214, 82),
            (256, 86),
            (268, 114),
            (260, 140),
            (234, 146),
            (208, 138),
            (204, 108),
        ],
        tension=0.88,
    )
    cheek_sub = (
        f'<g filter="url(#{blur_sub})">'
        f'<path d="{K.ellipse_path(224, 124, 12, 8)}" fill="#ff5e6c" fill-opacity="0.46"/>'
        f'<path d="{K.ellipse_path(258, 124, 10, 7)}" fill="#ff5e6c" fill-opacity="0.42"/>'
        f"</g>"
    )
    head_parts.append(
        cv.rive_clay_shape(
            head_d,
            fill_paint=skin_grad,
            subsurface_svg=cheek_sub,
            ao_shadow=((6.0, -5.0), "#8f473f", 0.34, blur_ao),
            rim_light=((-2.2, 1.5), "#ffe8d1", 0.78, None),
        )
    )

    # Clean JcToon Pill Eyes + Confident Smirk + Sculpted Nose
    for ex, ey, erx, ery in ((234.0, 114.0, 4.2, 6.4), (253.0, 115.0, 3.8, 6.0)):
        head_parts.append(f'<path d="{K.ellipse_path(ex, ey, erx, ery)}" fill="#1b1524"/>')
        head_parts.append(f'<path d="{K.ellipse_path(ex - 1.1, ey - 2.0, 1.4, 1.8)}" fill="#ffffff"/>')
    # Expressive floating brows
    head_parts.append(K.tapered_sliver([(226, 103), (234, 100.5), (240, 103)], max_width=3.0, fill="#3b1a14"))
    head_parts.append(K.tapered_sliver([(247, 104), (254, 101.5), (259, 104.5)], max_width=2.7, fill="#3b1a14"))
    # Cute rounded 3D nose nub + confident side grin
    head_parts.append(f'<path d="{K.ellipse_path(246, 121, 4.2, 3.0)}" fill="#d97b66"/>')
    head_parts.append(K.tapered_sliver([(234, 129.5), (242, 132.2), (249, 128.2)], max_width=2.3, fill="#6e2a28"))

    # Swept Volumetric Pompadour Hair with Dual Rim-Lights (Warm Amber front, Neon Cyan back!)
    hair_d = K.smooth_closed_path(
        [
            (200, 112),
            (196, 86),
            (214, 68),
            (248, 64),
            (276, 78),
            (274, 96),
            (256, 98),
            (226, 92),
            (212, 104),
        ],
        tension=0.86,
    )
    hair_rim_warm = cv.inner_directional_band(hair_d, (-2.4, 2.0), pal["rim_warm"], opacity=0.88)
    head_parts.append(
        cv.rive_clay_shape(
            hair_d,
            fill_paint=hair_grad,
            inner_details_svg=hair_rim_warm,
            rim_light=((2.2, 1.4), pal["rim_cyan"], 0.85, None),
        )
    )

    # Glowing Neon-Cyan Earcup Headphone on near side of head!
    earcup_d = K.ellipse_path(206, 114, 9.5, 12.5, rot_deg=-8)
    head_parts.append(
        cv.rive_clay_shape(
            earcup_d,
            sleeve_near_grad,
            inner_details_svg=f'<path d="{K.ellipse_path(206, 114, 5.2, 7.5, rot_deg=-8)}" fill="none" stroke="{pal["rim_cyan"]}" stroke-width="2.2"/>',
        )
    )

    upper_body.append(K.rive_rig_bone_group("rig-head-bone", pivot=(234, 142), children_svg="".join(head_parts)))

    # 7. Near Left Arm (Seamless JcToon curved sleeve + Unbroken Neon-Cyan Rim-Light!)
    sh_near = (204.0, 162.0)
    el_near = (178.0, 198.0)
    wr_near = (202.0, 224.0)
    arm_near_d = K.tapered_limb_path([sh_near, el_near, wr_near], [27.0, 24.0, 20.5])
    fist_near = K.ellipse_path(206, 226, 11.0, 9.8, rot_deg=-15)

    arm_near_svg = (
        cv.rive_clay_shape(arm_near_d, sleeve_near_grad, rim_light=((2.4, 1.0), pal["rim_cyan"], 0.95, None))
        + cv.rive_clay_shape(fist_near, skin_grad, rim_light=((-1.6, 1.2), "#ffe8d1", 0.7, None))
    )
    upper_body.append(K.rive_rig_bone_group("rig-arm-near", pivot=sh_near, children_svg=arm_near_svg))

    cv.add(K.rive_rig_bone_group("rig-upper-body", pivot=(234, 222), children_svg="".join(upper_body)))

    # Subtle Rive Rig HUD Badge in top-left showing active state machine & bone count
    hud = (
        f'<g id="rig-hud">'
        f'<path d="{K.rounded_box_path(22, 20, 124, 26, rx=13.0)}" fill="#12111d" fill-opacity="0.72" stroke="#363254" stroke-width="1.2"/>'
        f'<path d="{K.ellipse_path(36, 33, 4.0, 4.0)}" fill="{pal["rim_cyan"]}"/>'
        f'<text x="46" y="36.5" fill="#e2e8f0" font-family="ui-monospace, monospace" font-size="10" font-weight="700">STATE: RUN_IDLE</text>'
        f"</g>"
    )
    cv.add(hud)

    return cv.to_svg(style_css=rig_motion_css)


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_neon_rig_character(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
