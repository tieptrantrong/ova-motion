#!/usr/bin/env python3
"""Example 08 (Rive Mode R3: `rive-world-scene`) — Interactive Aquarium 5-Plane Rive World.

Inspired by `Interactive Aquarium` (`nickyinprogress`) & `StudioRun` on Rive Marketplace:
- 5 atmospheric parallax depth planes:
  Plane 0: Deep cobalt-to-abyssal ocean gradient stage
  Plane 1: Diagonal volumetric sun god-rays (`linearGradient` + unclipped Gaussian blur)
  Plane 2: Distant low-contrast indigo reef arches & sea silhouettes
  Plane 3: Hero 2.5D clay pufferfish trio + glowing bioluminescent jellyfish with pivot fins
  Plane 4: Sculpted warm sandy seabed, coral clusters, teal kelp & soft fish contact shadows!
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def build_puffer_fish(
    cv: K.CartoonCanvas,
    fid: str,
    cx: float,
    cy: float,
    r: float,
    gaze: K.Point,
    body_grad: str,
    fin_grad: str,
    blur_sub: str,
    blur_ao: str,
) -> str:
    """Build an expressive Rive Marketplace 2.5D geometric pufferfish with pivot pectoral fins!"""
    parts = []
    # Top dorsal spike fin & bottom belly fin
    dorsal_d = K.smooth_closed_path(
        [(cx - r * 0.14, cy - r * 0.94), (cx, cy - r * 1.38), (cx + r * 0.14, cy - r * 0.94)],
        tension=0.72,
    )
    ventral_d = K.smooth_closed_path(
        [(cx - r * 0.12, cy + r * 0.92), (cx, cy + r * 1.24), (cx + r * 0.12, cy + r * 0.92)],
        tension=0.72,
    )
    parts.append(f'<path d="{dorsal_d}" fill="{fin_grad}"/>')
    parts.append(f'<path d="{ventral_d}" fill="{fin_grad}"/>')

    # Side pectoral fins wrapped in pivot bone groups!
    fin_l_d = K.smooth_closed_path(
        [(cx - r * 0.90, cy + r * 0.05), (cx - r * 1.34, cy - r * 0.16), (cx - r * 1.28, cy + r * 0.24), (cx - r * 0.88, cy + r * 0.26)],
        tension=0.80,
    )
    fin_r_d = K.smooth_closed_path(
        [(cx + r * 0.90, cy + r * 0.05), (cx + r * 1.34, cy - r * 0.16), (cx + r * 1.28, cy + r * 0.24), (cx + r * 0.88, cy + r * 0.26)],
        tension=0.80,
    )
    parts.append(K.rive_rig_bone_group(f"aq-{fid}-fin-l", (cx - r * 0.90, cy + r * 0.14), f'<path d="{fin_l_d}" fill="{fin_grad}"/>'))
    parts.append(K.rive_rig_bone_group(f"aq-{fid}-fin-r", (cx + r * 0.90, cy + r * 0.14), f'<path d="{fin_r_d}" fill="{fin_grad}"/>'))

    # Spherical 2.5D Clay Puffer Body + Cream Lower Belly + Blurred Coral Blush!
    body_d = K.ellipse_path(cx, cy, r, r * 0.96)
    belly_cres = K.ellipse_path(cx, cy + r * 0.56, r * 0.82, r * 0.54)
    sub_blush = (
        f'<g filter="url(#{blur_sub})">'
        f'<path d="{K.ellipse_path(cx - r * 0.55, cy + r * 0.24, r * 0.26, r * 0.18)}" fill="#ff6178" fill-opacity="0.58"/>'
        f'<path d="{K.ellipse_path(cx + r * 0.55, cy + r * 0.24, r * 0.26, r * 0.18)}" fill="#ff6178" fill-opacity="0.58"/>'
        f"</g>"
    )
    parts.append(
        cv.rive_clay_shape(
            body_d,
            fill_paint=body_grad,
            subsurface_svg=sub_blush,
            inner_details_svg=f'<path d="{belly_cres}" fill="#fff3cf" fill-opacity="0.78"/>',
            ao_shadow=((-r * 0.16, -r * 0.16), "#7a3b0c", 0.34, blur_ao),
            rim_light=((1.8, 1.8), "#fff7cc", 0.78, None),
        )
    )

    # Big Comical Rive Glassy Eyes + Cute Pink Plump Lips!
    er = r * 0.29
    for side, ex in (("l", cx - r * 0.40), ("r", cx + r * 0.40)):
        parts.append(
            cv.rive_glossy_eye(
                key=f"{fid}-{side}",
                cx=ex,
                cy=cy - r * 0.06,
                rx=er,
                ry=er * 1.08,
                gaze=gaze,
                iris_dark="#141326",
                iris_bounce="#4b3f78",
                sclera_visible=True,
                socket_shadow="#b86b1d",
            )
        )

    # Puffy coral-pink fish lips ("O" / kiss mouth!)
    lip_outer = K.ellipse_path(cx, cy + r * 0.28, r * 0.24, r * 0.16)
    lip_inner = K.ellipse_path(cx, cy + r * 0.28, r * 0.12, r * 0.07)
    parts.append(f'<path d="{lip_outer}" fill="#f26b7a"/>')
    parts.append(f'<path d="{lip_inner}" fill="#701c2d"/>')

    return f'<g id="aq-{fid}">{"".join(parts)}</g>'


def build_aquarium_world() -> str:
    pal = K.PALETTES["rive-aquarium-world"]
    cv = K.CartoonCanvas(prefix="aq", width=480, height=360, title="Interactive Aquarium — Rive 5-Plane Atmospheric World")

    blur_ray = cv.add_blur_filter("ray", std_dev=10.0)
    blur_sub = cv.add_blur_filter("sub", std_dev=6.0)
    blur_ao = cv.add_blur_filter("ao", std_dev=4.0)

    # Plane 0: Deep Ocean Vertical Backdrop + Top Water Surface Shimmer Strip
    cv.add(
        cv.rive_stage_backdrop(
            top_color=pal["water_top"],
            mid_color=pal["water_mid"],
            bottom_color=pal["water_deep"],
            angle_deg=90.0,
            spotlight_xy=(230.0, 55.0),
            spotlight_color="#93c5fd",
            spotlight_opacity=0.28,
            spotlight_rx=240.0,
            spotlight_ry=95.0,
        )
    )
    surface_grad = cv.add_linear_gradient("surf", [(0.0, "#bfdbfe", 0.55), (1.0, "#3b82f6", 0.0)], angle_deg=90.0)
    cv.add(f'<path d="M0,0H480V18C360,24 140,12 0,20Z" fill="{surface_grad}"/>')

    # Plane 1: Diagonal Volumetric Underwater Sun God-Rays!
    ray_grad = cv.add_linear_gradient(
        "god-ray",
        [(0.0, "#bae6fd", 0.24), (0.65, "#60a5fa", 0.08), (1.0, "#1e3a8a", 0.0)],
        angle_deg=102.0,
    )
    rays = [
        "M70,0 L145,0 L85,320 L-10,320 Z",
        "M185,0 L275,0 L210,335 L95,335 Z",
        "M325,0 L390,0 L340,310 L255,310 Z",
    ]
    cv.add(f'<g id="aq-god-rays" filter="url(#{blur_ray})">' + "".join(f'<path d="{rd}" fill="{ray_grad}"/>' for rd in rays) + "</g>")

    # Plane 2: Distant Hazy Reef Ridges (Low-contrast atmospheric perspective!)
    far_reef_1 = "M0,256 C65,222 128,236 184,266 C248,242 318,196 396,214 C432,222 460,238 480,246 V360 H0 Z"
    far_reef_2 = "M0,284 C92,262 164,296 254,274 C332,254 404,264 480,282 V360 H0 Z"
    cv.add(f'<path d="{far_reef_1}" fill="#17255e" fill-opacity="0.72"/>')
    cv.add(f'<path d="{far_reef_2}" fill="#121d4d" fill-opacity="0.88"/>')

    # Plane 3a: Sculpted Warm Sandy Seabed & Midground Corals / Kelp
    sand_grad = cv.add_linear_gradient(
        "sand",
        [(0.0, "#f0cfa8"), (0.48, pal["sand_light"]), (1.0, pal["sand_shadow"])],
        angle_deg=95.0,
    )
    sand_d = "M0,314 C110,298 220,324 345,306 C405,297 448,304 480,312 V360 H0 Z"
    cv.add(f'<path id="aq-seabed" d="{sand_d}" fill="{sand_grad}"/>')

    # Soft caustic ground shadows cast by swimming fish onto the sand
    cv.add(cv.rive_contact_shadow(135, 326, rx=34, ry=6.5, color="#5c3d24", opacity=0.38, blur_std=5.0))
    cv.add(cv.rive_contact_shadow(252, 332, rx=44, ry=7.5, color="#5c3d24", opacity=0.42, blur_std=5.5))

    # Branching Coral & Swaying Teal Kelp Ribbons
    kelp_grad = cv.add_linear_gradient("kelp", [(0.0, "#4fd1c5"), (1.0, "#185a52")], angle_deg=90.0)
    for kx, kh, lean in ((44, 112, 14), (72, 86, -10), (432, 106, -14), (454, 78, 10)):
        kd = K.tapered_limb_path(
            [(kx, 324), (kx + lean, 324 - kh * 0.45), (kx - lean * 0.7, 324 - kh * 0.8), (kx + lean * 0.4, 324 - kh)],
            [13.0, 11.0, 8.0, 3.5],
        )
        cv.add(cv.rive_clay_shape(kd, kelp_grad, rim_light=((1.4, 1.0), "#a7f3d0", 0.55, None)))

    coral_grad = cv.add_linear_gradient("coral", [(0.0, "#ff8fa3"), (1.0, "#9e3150")], angle_deg=90.0)
    for cd in (
        K.tapered_limb_path([(108, 324), (104, 286), (96, 258)], [11.0, 9.0, 7.5]),
        K.tapered_limb_path([(105, 296), (122, 278), (126, 262)], [8.0, 7.0, 6.0]),
        K.tapered_limb_path([(103, 284), (84, 270), (80, 255)], [7.5, 6.5, 5.5]),
        K.tapered_limb_path([(342, 316), (346, 286), (356, 266)], [9.5, 8.0, 6.5]),
        K.tapered_limb_path([(345, 294), (328, 278), (324, 265)], [7.2, 6.2, 5.2]),
    ):
        cv.add(cv.rive_clay_shape(cd, coral_grad, rim_light=((1.4, 1.2), "#ffd1dc", 0.6, None)))

    # Plane 3b: Hero 2.5D Pufferfish Cast + Bioluminescent Jellyfish!
    fish_grad = cv.add_clay_sphere_gradient(
        "fish-body",
        light_hex=pal["fish_light"],
        mid_hex=pal["fish_mid"],
        shadow_hex=pal["fish_shadow"],
        bounce_hex="#e89a3c",
        light_xy=(0.36, 0.24),
    )
    fin_grad = cv.add_linear_gradient("fish-fin", [(0.0, "#ff8c82"), (1.0, "#c93b4b")], angle_deg=90.0)

    # Hero Center Pufferfish, Curious Left Buddy, and Playful Right Mini Puffer!
    cv.add(build_puffer_fish(cv, "puffer-left", 132.0, 178.0, 31.0, (2.2, -0.8), fish_grad, fin_grad, blur_sub, blur_ao))
    cv.add(build_puffer_fish(cv, "puffer-hero", 242.0, 148.0, 40.0, (1.8, -1.6), fish_grad, fin_grad, blur_sub, blur_ao))
    cv.add(build_puffer_fish(cv, "puffer-mini", 322.0, 224.0, 22.0, (-1.8, -1.2), fish_grad, fin_grad, blur_sub, blur_ao))

    # Bioluminescent Pink-Cyan Jellyfish on the upper-right!
    jelly_halo = cv.add_radial_glow_gradient("jelly-glow", "#f472b6", "#38bdf8", core_opacity=0.45, mid_opacity=0.18)
    cv.add(f'<path d="{K.ellipse_path(382, 134, 48, 44)}" fill="{jelly_halo}"/>')
    jelly_grad = cv.add_clay_sphere_gradient("jelly-dome", "#fbcfe8", "#ec4899", "#7e22ce", bounce_hex="#38bdf8", light_xy=(0.38, 0.25))
    for tx_off, sway in ((-12, -8), (-4, 6), (5, -6), (13, 8)):
        tent_d = K.tapered_limb_path(
            [(382 + tx_off, 142), (382 + tx_off + sway, 168), (382 + tx_off - sway * 0.6, 194)],
            [4.2, 3.0, 1.4],
        )
        cv.add(f'<path d="{tent_d}" fill="#f472b6" fill-opacity="0.78"/>')
    jelly_dome_d = K.smooth_closed_path(
        [(354, 140), (356, 114), (382, 102), (408, 114), (410, 140), (396, 145), (382, 141), (368, 145)],
        tension=0.84,
    )
    cv.add(cv.rive_clay_shape(jelly_dome_d, jelly_grad, rim_light=((2.0, 1.8), "#ffffff", 0.82, None), el_id="aq-jelly"))

    # Plane 4: Glossy Rising Underwater Glass Bubbles & Foreground Stones
    bubbles = []
    for bx, by, br in ((188, 118, 7.5), (198, 92, 5.0), (192, 70, 3.2), (308, 112, 8.5), (318, 82, 5.2), (90, 132, 4.5)):
        bubbles.append(f'<path d="{K.ellipse_path(bx, by, br, br)}" fill="#bae6fd" fill-opacity="0.18" stroke="#e0f2fe" stroke-width="1.3"/>')
        bubbles.append(f'<path d="{K.ellipse_path(bx - br * 0.34, by - br * 0.34, br * 0.26, br * 0.20, rot_deg=-30)}" fill="#ffffff" fill-opacity="0.88"/>')
    cv.add_group("bubbles", bubbles)

    # Foreground pebbles anchoring corners
    rock_grad = cv.add_linear_gradient("rock", [(0.0, "#64748b"), (1.0, "#1e293b")], angle_deg=110.0)
    cv.add(cv.rive_clay_shape(K.ellipse_path(58, 338, 28, 14), rock_grad, rim_light=((1.6, 1.4), "#93c5fd", 0.45, None)))
    cv.add(cv.rive_clay_shape(K.ellipse_path(418, 336, 34, 16), rock_grad, rim_light=((1.6, 1.4), "#93c5fd", 0.45, None)))

    return cv.to_svg()


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_aquarium_world(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
