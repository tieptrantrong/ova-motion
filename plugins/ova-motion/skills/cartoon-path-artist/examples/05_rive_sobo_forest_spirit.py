#!/usr/bin/env python3
"""Example 05 (Rive Mode R1: `rive-clay-plush`) — Sobo-Inspired 2.5D Forest Sprout Spirit.

Inspired by top Featured Rive Marketplace character craft (`Sobo` aesthetic):
- ZERO black outlines — 100% lineless 2.5D sculpted clay/plush `<path>` forms!
- 4-stop off-center spherical clay gradients (`add_clay_sphere_gradient`) with warm coral-peach bounce light
- Clipped blurred subsurface scattering (`subsurface_svg`) on cheeks, belly, hands, and feet
- Translucent veined crown sprout leaves casting soft AO shadows onto the head
- Gnarled wooden twig staff surrounded by additive radial-glow golden fireflies + idle breathing CSS rig!
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_forest_spirit() -> str:
    pal = K.PALETTES["rive-sobo-forest"]
    cv = K.CartoonCanvas(prefix="sobo", width=480, height=360, title="Forest Sprout Spirit — Rive 2.5D Clay Plush")

    # Shared unclipped userSpaceOnUse blur filters
    blur_sub = cv.add_blur_filter("blur-sub", std_dev=11.0)
    blur_ao = cv.add_blur_filter("blur-ao", std_dev=5.5)
    blur_soft = cv.add_blur_filter("blur-soft", std_dev=2.2)

    # Subtle Rive-style idle breathing, leaf sway & firefly pulse (static base frame = 100% visible!)
    rive_idle_css = """
      @media (prefers-reduced-motion: no-preference) {
        #sobo-rig-root {
          transform-origin: 224px 294px;
          animation: soboBreathe 3.4s cubic-bezier(0.45, 0, 0.55, 1) infinite;
        }
        #sobo-crown-leaves {
          transform-origin: 222px 124px;
          animation: soboLeafSway 3.4s cubic-bezier(0.45, 0, 0.55, 1) -0.6s infinite;
        }
        #sobo-fireflies {
          animation: soboGlowPulse 2.4s cubic-bezier(0.45, 0, 0.55, 1) infinite;
        }
      }
      @keyframes soboBreathe {
        0%, 100% { transform: translateY(0px) scale(1, 1); }
        50% { transform: translateY(-3px) scale(1.012, 0.988); }
      }
      @keyframes soboLeafSway {
        0%, 100% { transform: rotate(0deg); }
        50% { transform: rotate(3.2deg); }
      }
      @keyframes soboGlowPulse {
        0%, 100% { opacity: 0.88; }
        50% { opacity: 1; }
      }
    """

    # 1. Atmospheric Olive-to-Amber Sunlit Forest Stage + Warm Staff Glow Halo
    cv.add(
        cv.rive_stage_backdrop(
            top_color=pal["bg_top"],
            mid_color=pal["bg_mid"],
            bottom_color=pal["bg_bot"],
            angle_deg=132.0,
            spotlight_xy=(285.0, 145.0),
            spotlight_color="#fff6b3",
            spotlight_opacity=0.22,
            spotlight_rx=190.0,
            spotlight_ry=155.0,
        )
    )

    # 2. Grounded 2-Tier Feathered Contact Shadows under Feet & Staff Base
    cv.add(cv.rive_contact_shadow(222, 297, rx=58, ry=11, color="#17291e", opacity=0.52, blur_std=7.5))
    cv.add(cv.rive_contact_shadow(286, 304, rx=18, ry=5.5, color="#17291e", opacity=0.48, blur_std=4.5))

    # Gradients for plush body, limbs, leaves & wooden staff
    # Note: Key warm firefly/sun light comes from UPPER-RIGHT (~0.64, 0.28)!
    body_grad = cv.add_clay_sphere_gradient(
        "body-grad",
        light_hex=pal["body_light"],
        mid_hex=pal["body_mid"],
        shadow_hex=pal["body_shadow"],
        bounce_hex="#7c8762",
        light_xy=(0.62, 0.26),
        radius=0.82,
    )
    limb_far_grad = cv.add_clay_sphere_gradient(
        "limb-far",
        light_hex="#ea9882",
        mid_hex="#b56c5c",
        shadow_hex="#5d4d44",
        light_xy=(0.60, 0.30),
    )
    limb_near_grad = cv.add_clay_sphere_gradient(
        "limb-near",
        light_hex="#f2a488",
        mid_hex="#9ab07a",
        shadow_hex="#557052",
        light_xy=(0.55, 0.28),
    )
    leaf_l_grad = cv.add_linear_gradient(
        "leaf-l",
        [(0.0, "#f29b74"), (0.45, pal["leaf_light"]), (1.0, "#5b8553")],
        angle_deg=25.0,
    )
    leaf_r_grad = cv.add_linear_gradient(
        "leaf-r",
        [(0.0, "#5b8553"), (0.55, pal["leaf_light"]), (1.0, "#f49d74")],
        angle_deg=-20.0,
    )
    wood_grad = cv.add_linear_gradient(
        "wood-staff",
        [(0.0, "#b8825c"), (0.45, pal["wood_light"]), (1.0, pal["wood_dark"])],
        angle_deg=15.0,
    )
    firefly_halo = cv.add_radial_glow_gradient(
        "firefly-halo",
        core_hex=pal["firefly_core"],
        mid_hex=pal["firefly_glow"],
        edge_hex="#d49b2a",
        core_opacity=0.95,
        mid_opacity=0.45,
    )

    rig_parts = []

    # 3. Stubby Chubby Feet & Right Arm (Pinless Capsules with Warm Subsurface Tips!)
    foot_l_d = K.pinless_capsule_path((202, 272), (199, 291), r_a=12.5, r_b=11.0)
    foot_r_d = K.pinless_capsule_path((241, 272), (243, 291), r_a=12.5, r_b=11.0)
    foot_grad = cv.add_linear_gradient(
        "foot-grad",
        [(0.0, "#638258"), (0.55, "#9bb37b"), (1.0, "#d9cf96")],
        angle_deg=90.0,
    )
    rig_parts.append(cv.rive_clay_shape(foot_l_d, foot_grad, ao_shadow=((4.0, -3.0), "#243b2c", 0.35, blur_soft)))
    rig_parts.append(cv.rive_clay_shape(foot_r_d, foot_grad, ao_shadow=((4.0, -3.0), "#243b2c", 0.28, blur_soft)))

    # Screen-left stubby arm (hanging gently out with rosy-peach subsurface hand!)
    arm_l_d = K.pinless_capsule_path((172, 224), (156, 256), r_a=11.5, r_b=9.8)
    rig_parts.append(
        K.rive_rig_bone_group(
            "sobo-arm-l",
            pivot=(172, 224),
            children_svg=cv.rive_clay_shape(
                arm_l_d,
                limb_near_grad,
                rim_light=((-1.8, 1.8), "#f7d4b2", 0.55, None),
            ),
        )
    )

    # Screen-right arm reaching out to hold the wooden staff (sage shoulder -> warm coral paw!)
    arm_r_d = K.pinless_capsule_path((268, 226), (291, 238), r_a=11.5, r_b=9.5)
    rig_parts.append(cv.rive_clay_shape(arm_r_d, limb_near_grad))

    # 4. Main Pear-Squash Plush Sprout Body (Zero Outlines — Sculpted via Subsurface + Inner AO + Rim Glow!)
    body_d = K.smooth_closed_path(
        [
            (222, 124),  # crown top
            (262, 136),  # upper-right forehead
            (279, 178),  # right cheek
            (283, 232),  # plump lower-right belly
            (264, 273),  # bottom-right hip
            (222, 281),  # bottom belly curve
            (178, 272),  # bottom-left hip
            (163, 230),  # plump lower-left belly
            (168, 176),  # left cheek
            (184, 136),  # upper-left forehead
        ],
        tension=0.92,
    )

    # Signature Sobo Subsurface Scattering: blurred warm coral-peach blush & belly warmth!
    subsurface_blobs = (
        f'<g filter="url(#{blur_sub})">'
        f'<path d="{K.ellipse_path(184, 206, 22, 16)}" fill="{pal["subsurface_peach"]}" fill-opacity="0.62"/>'
        f'<path d="{K.ellipse_path(258, 205, 24, 17)}" fill="{pal["subsurface_peach"]}" fill-opacity="0.68"/>'
        f'<path d="{K.ellipse_path(224, 260, 48, 24)}" fill="{pal["subsurface_peach"]}" fill-opacity="0.54"/>'
        f'<path d="{K.ellipse_path(272, 184, 18, 26)}" fill="#ffe89e" fill-opacity="0.34"/>'
        f"</g>"
    )
    # Soft cast AO shadow from crown sprout leaves onto top of head!
    crown_cast_ao = (
        f'<g filter="url(#{blur_ao})">'
        f'<path d="{K.ellipse_path(222, 128, 30, 8)}" fill="#2b4531" fill-opacity="0.42"/>'
        f"</g>"
    )

    rig_parts.append(
        cv.rive_clay_shape(
            body_d,
            fill_paint=body_grad,
            subsurface_svg=subsurface_blobs,
            ao_shadow=((8.0, -7.0), "#21382b", 0.34, blur_ao),
            inner_details_svg=crown_cast_ao,
            rim_light=((-2.4, 2.2), "#eef7b8", 0.62, blur_soft),
            el_id="sobo-body",
        )
    )

    # 5. Cute Side Leaf-Ears & Top Crown Sprout Leaves with Translucent Veins!
    # Left & right tiny sprout ear-buds on temples
    ear_l_d = K.smooth_closed_path([(174, 152), (153, 138), (150, 124), (167, 130), (178, 144)], tension=0.82)
    ear_r_d = K.smooth_closed_path([(268, 150), (288, 134), (294, 144), (280, 154)], tension=0.82)
    rig_parts.append(cv.rive_clay_shape(ear_l_d, leaf_l_grad, rim_light=((-1.2, 1.2), "#fff2c2", 0.55, None)))
    rig_parts.append(cv.rive_clay_shape(ear_r_d, leaf_r_grad, rim_light=((-1.2, 1.2), "#fff2c2", 0.65, None)))

    # Crown Sprout Group (stem + drooping left leaf + perky right leaf)
    stem_d = K.tapered_limb_path([(222, 130), (222, 114)], [7.0, 5.0])
    leaf_main_l = K.smooth_closed_path(
        [(221, 115), (202, 99), (182, 102), (195, 118), (214, 121)],
        tension=0.84,
    )
    leaf_main_r = K.smooth_closed_path(
        [(223, 115), (236, 94), (258, 92), (251, 111), (231, 119)],
        tension=0.84,
    )
    vein_l = K.tapered_sliver([(218, 115), (202, 108), (188, 105)], max_width=1.3, fill="#f6f2c4")
    vein_r = K.tapered_sliver([(225, 115), (239, 104), (253, 96)], max_width=1.3, fill="#f6f2c4")
    crown_svg = (
        f'<path d="{stem_d}" fill="#658c5a"/>'
        + cv.rive_clay_shape(leaf_main_l, leaf_l_grad, inner_details_svg=vein_l, rim_light=((-1.4, 1.4), "#fff5c0", 0.6, None))
        + cv.rive_clay_shape(leaf_main_r, leaf_r_grad, inner_details_svg=vein_r, rim_light=((-1.5, 1.5), "#fff8cc", 0.72, None))
    )
    rig_parts.append(f'<g id="sobo-crown-leaves">{crown_svg}</g>')

    # 6. Deep 3D Inset Espresso-Amber Glassy Eyes & Gentle Smile!
    # Look at Sobo: clean white crescent sclera ring around warm chestnut-espresso glossy pupils!
    for key, ex, ey, rx, ry in (("l", 200.0, 189.0, 12.2, 13.0), ("r", 245.0, 188.0, 12.6, 13.4)):
        # Soft recessed olive socket
        rig_parts.append(f'<path d="{K.ellipse_path(ex, ey + 1.2, rx + 2.4, ry + 2.2)}" fill="#466345" fill-opacity="0.38"/>')
        # Clean bright sclera oval
        rig_parts.append(f'<path d="{K.ellipse_path(ex, ey, rx, ry)}" fill="#ffffff"/>')
        # Large warm amber-espresso 3D iris shifted slightly toward the glowing staff!
        rig_parts.append(
            cv.rive_glossy_eye(
                key=f"sobo-{key}",
                cx=ex + 1.5,
                cy=ey + 0.4,
                rx=rx * 0.77,
                ry=ry * 0.78,
                iris_dark=pal["eye_dark"],
                iris_bounce=pal["eye_amber"],
                sclera_visible=False,
            )
        )

    # Tiny gentle content smile between the eyes!
    smile_svg = K.tapered_sliver([(217, 196), (223, 199.2), (229, 195.8)], max_width=2.1, fill="#3c523b")
    rig_parts.append(smile_svg)

    # 7. Gnarled Magic Wooden Staff + Gripping Right Paw + Additive Glowing Fireflies!
    staff_main_d = K.tapered_limb_path(
        [(286, 303), (294, 248), (305, 196), (318, 152)],
        [9.0, 8.2, 6.8, 4.6],
    )
    twig_left_d = K.tapered_limb_path([(302, 206), (297, 176), (300, 154)], [5.2, 3.8, 2.6])
    twig_low_d = K.tapered_limb_path([(299, 224), (315, 208), (325, 196)], [4.6, 3.4, 2.2])
    staff_svg = (
        cv.rive_clay_shape(staff_main_d, wood_grad, rim_light=((-1.5, 1.0), "#ffdca8", 0.55, None))
        + cv.rive_clay_shape(twig_left_d, wood_grad, rim_light=((-1.2, 1.0), "#ffdca8", 0.55, None))
        + cv.rive_clay_shape(twig_low_d, wood_grad, rim_light=((-1.2, 1.0), "#ffdca8", 0.55, None))
    )
    rig_parts.append(f'<g id="sobo-staff">{staff_svg}</g>')

    # Chubby gripping paw overlapping front of the wooden staff!
    paw_r_d = K.ellipse_path(294, 240, 9.5, 8.0, rot_deg=12)
    rig_parts.append(cv.rive_clay_shape(paw_r_d, limb_far_grad, rim_light=((-1.4, 1.2), "#ffd5be", 0.65, None)))

    # 6 Additive Glowing Firefly / Spore Orbs around the magic staff twigs!
    fireflies = []
    for idx, (fx, fy, hr, cr) in enumerate((
        (300, 151, 20.0, 3.2),
        (319, 149, 22.0, 3.6),
        (326, 193, 18.0, 2.9),
        (309, 174, 16.0, 2.5),
        (285, 164, 13.0, 1.9),
        (334, 168, 12.0, 1.7),
    )):
        fireflies.append(f'<path d="{K.ellipse_path(fx, fy, hr, hr)}" fill="{firefly_halo}"/>')
        fireflies.append(f'<path d="{K.ellipse_path(fx, fy, cr, cr)}" fill="{pal["firefly_core"]}"/>')
    rig_parts.append(f'<g id="sobo-fireflies">{"".join(fireflies)}</g>')

    cv.add_group("rig-root", rig_parts)
    return cv.to_svg(style_css=rive_idle_css)


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_forest_spirit(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
