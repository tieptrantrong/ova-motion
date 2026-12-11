#!/usr/bin/env python3
"""Example 04 (Mode 5: `draw-on`) — Motion & Whiteboard Stroke-Draw Ready: Idea-Bulb Bot!

Demonstrates:
- Semantic actor `<g id="bot-...">` hierarchy ready for CSS, GSAP, Ova Motion, Lottie, or VideoScribe
- Every stroked contour carries `pathLength="1"` for universal `stroke-dashoffset: 1 -> 0` draw-on
- Literal `cubic-bezier(...)` inside `@keyframes` (avoids Chromium's silent `var()` linear fallback bug!)
- Staggered draw-on -> smooth fill fade-in -> idle bulb glow, with `prefers-reduced-motion: reduce` safety
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import cartoon_path_kit as K


def draw_actor_shape(el_id: str, d: str, fill: str, ink: str, sw: float, cls_fill: str = "bot-fill", cls_stroke: str = "bot-draw") -> str:
    """Emit a paired fill + `pathLength='1'` stroke path so stroke draws on first, then fill blooms in!"""
    f_el = K.svg_path(d, fill=fill, el_id=f"{el_id}-fill", extra=f'class="{cls_fill}"')
    s_el = K.svg_path(d, fill="none", stroke=ink, stroke_width=sw, path_length=1.0, el_id=f"{el_id}-stroke", extra=f'class="{cls_stroke}"')
    return f_el + s_el


def build_idea_bulb_bot() -> str:
    pal = K.PALETTES["draw-on"]
    ink = pal["ink"]
    cv = K.CartoonCanvas(prefix="bot", width=480, height=360, title="Idea-Bulb Bot — Motion & Draw-On Ready Vector")

    # Motion CSS: Base SVG is the 100% finished static frame (so Figma, Illustrator, resvg & reduced-motion
    # users see the complete artwork!). Browsers with motion enabled (`prefers-reduced-motion: no-preference`)
    # run the staggered stroke draw-on -> fill bloom -> ray pop choreography!
    motion_css = """
      @media (prefers-reduced-motion: no-preference) {
        .bot-draw {
          stroke-dasharray: 1;
          stroke-dashoffset: 1;
          animation: botDrawOn 1.3s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }
        .bot-fill {
          opacity: 0;
          animation: botFillIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) 0.85s forwards;
        }
        #bot-stage-1 .bot-draw { animation-delay: 0.05s; }
        #bot-stage-2 .bot-draw { animation-delay: 0.22s; }
        #bot-stage-3 .bot-draw { animation-delay: 0.40s; }
        #bot-stage-4 .bot-draw { animation-delay: 0.62s; }
        #bot-bulb-rays {
          transform-box: fill-box;
          transform-origin: center;
          opacity: 0;
          animation: botRayPop 0.6s cubic-bezier(0.34, 1.56, 0.64, 1) 1.15s forwards;
        }
      }
      @keyframes botDrawOn {
        0% { stroke-dashoffset: 1; animation-timing-function: cubic-bezier(0.22, 1, 0.36, 1); }
        100% { stroke-dashoffset: 0; }
      }
      @keyframes botFillIn {
        0% { opacity: 0; }
        100% { opacity: 1; }
      }
      @keyframes botRayPop {
        0% { opacity: 0; transform: scale(0.65); }
        100% { opacity: 1; transform: scale(1); }
      }
    """

    # Soft ground contact ellipse
    cv.add(K.svg_path(K.ellipse_path(228, 322, 92, 10), fill=pal["bot_blue_light"], el_id="bot-ground-shadow", extra='class="bot-fill"'))

    # Stage 1: Robot Hover Base / Torso & Legs
    leg_l = K.rounded_box_path(188, 286, 22, 30, rx=10.0)
    leg_r = K.rounded_box_path(238, 286, 22, 30, rx=10.0)
    foot_l = K.ellipse_path(196, 316, 17, 8)
    foot_r = K.ellipse_path(249, 316, 17, 8)
    torso_d = K.rounded_box_path(174, 206, 100, 86, rx=24.0)
    chest_screen_d = K.rounded_box_path(192, 224, 64, 42, rx=10.0)
    heart_wave_d = "M200,246 L212,246 L218,233 L226,256 L233,240 L239,246 L248,246"

    stage1 = [
        draw_actor_shape("bot-leg-l", leg_l, pal["slate"], ink, K.WO),
        draw_actor_shape("bot-leg-r", leg_r, pal["slate"], ink, K.WO),
        draw_actor_shape("bot-foot-l", foot_l, pal["bot_blue"], ink, K.WO),
        draw_actor_shape("bot-foot-r", foot_r, pal["bot_blue"], ink, K.WO),
        draw_actor_shape("bot-torso", torso_d, pal["bot_blue"], ink, K.WO),
        draw_actor_shape("bot-chest", chest_screen_d, pal["white"], ink, K.W),
        K.svg_path(heart_wave_d, fill="none", stroke=pal["mint"], stroke_width=2.8, path_length=1.0, el_id="bot-wave", extra='class="bot-draw"'),
    ]
    cv.add_group("stage-1", stage1)

    # Stage 2: Expressive Rounded-TV Robot Head + Friendly Face
    ear_l = K.rounded_box_path(138, 128, 16, 32, rx=7.0)
    ear_r = K.rounded_box_path(294, 128, 16, 32, rx=7.0)
    head_d = K.rounded_box_path(150, 96, 148, 98, rx=30.0)
    visor_d = K.rounded_box_path(168, 114, 112, 64, rx=18.0)

    # Smiling happy arc eyes & smile drawn as clean pathLength="1" strokes!
    eye_l_d = "M186,144 C190,134 202,134 206,144"
    eye_r_d = "M242,144 C246,134 258,134 262,144"
    smile_d = "M212,156 C218,165 230,165 236,156"

    stage2 = [
        draw_actor_shape("bot-ear-l", ear_l, pal["coral"], ink, K.W),
        draw_actor_shape("bot-ear-r", ear_r, pal["coral"], ink, K.W),
        draw_actor_shape("bot-head", head_d, pal["bot_blue"], ink, K.WO),
        draw_actor_shape("bot-visor", visor_d, pal["white"], ink, K.W),
        K.svg_path(K.ellipse_path(184, 155, 6.5, 3.8), fill=pal["coral"], fill_opacity=0.45, extra='class="bot-fill"'),
        K.svg_path(K.ellipse_path(264, 155, 6.5, 3.8), fill=pal["coral"], fill_opacity=0.45, extra='class="bot-fill"'),
        K.svg_path(eye_l_d, fill="none", stroke=ink, stroke_width=3.2, path_length=1.0, el_id="bot-eye-l", extra='class="bot-draw"'),
        K.svg_path(eye_r_d, fill="none", stroke=ink, stroke_width=3.2, path_length=1.0, el_id="bot-eye-r", extra='class="bot-draw"'),
        K.svg_path(smile_d, fill="none", stroke=ink, stroke_width=2.8, path_length=1.0, el_id="bot-smile", extra='class="bot-draw"'),
    ]
    cv.add_group("stage-2", stage2)

    # Stage 3: Articulated Arms + Bezier Vector Art Easel Card!
    arm_l_d = K.tapered_limb_path([(174, 226), (138, 210), (116, 176)], [18.0, 16.0, 14.0])
    claw_l_d = "M104,174 C102,160 124,156 126,170"
    arm_r_d = K.tapered_limb_path([(274, 226), (318, 228), (366, 198)], [18.0, 16.0, 14.0])

    # Floating Bezier Canvas Card being drawn by the robot!
    canvas_d = K.rounded_box_path(326, 124, 118, 100, rx=12.0)
    bezier_demo_d = "M346,198 C350,148 416,192 422,148"
    handle_1_d = "M346,198 L350,148"
    handle_2_d = "M422,148 L416,192"

    # Chunky coral stylus pen held by robot's round hand, finishing the top-right Bezier anchor (422, 148)!
    pen_body_d = K.smooth_closed_path([(410, 156), (416, 164), (382, 196), (374, 188)], tension=0.6)
    pen_tip_d = "M410,156 L421,149 L416,164 Z"
    hand_r_d = K.ellipse_path(374, 194, 10.5, 9.5, rot_deg=-25)

    stage3 = [
        draw_actor_shape("bot-arm-l", arm_l_d, pal["bot_blue_light"], ink, K.W),
        K.svg_path(claw_l_d, fill="none", stroke=ink, stroke_width=3.2, path_length=1.0, el_id="bot-claw-l", extra='class="bot-draw"'),
        draw_actor_shape("bot-canvas", canvas_d, pal["white"], ink, K.W),
        K.svg_path(handle_1_d, fill="none", stroke=pal["slate"], stroke_width=1.6, dash="3 3", el_id="bot-h1", extra='class="bot-fill"'),
        K.svg_path(handle_2_d, fill="none", stroke=pal["slate"], stroke_width=1.6, dash="3 3", el_id="bot-h2", extra='class="bot-fill"'),
        K.svg_path(bezier_demo_d, fill="none", stroke=pal["coral"], stroke_width=3.2, path_length=1.0, el_id="bot-curve", extra='class="bot-draw"'),
        draw_actor_shape("bot-n1", K.ellipse_path(346, 198, 4.5, 4.5), pal["bulb_yellow"], ink, 1.6),
        draw_actor_shape("bot-n2", K.ellipse_path(422, 148, 4.5, 4.5), pal["mint"], ink, 1.6),
        draw_actor_shape("bot-arm-r", arm_r_d, pal["bot_blue_light"], ink, K.W),
        draw_actor_shape("bot-pen-tip", pen_tip_d, pal["bulb_yellow"], ink, 1.5),
        draw_actor_shape("bot-pen", pen_body_d, pal["coral"], ink, 1.8),
        draw_actor_shape("bot-hand-r", hand_r_d, pal["bot_blue"], ink, 1.8),
    ]
    cv.add_group("stage-3", stage3)

    # Stage 4: Glowing Eureka Idea Lightbulb on Antenna!
    stem_d = "M224,96 V82"
    base_screw_d = K.rounded_box_path(215, 72, 18, 10, rx=3.5)
    bulb_d = (
        "M215,72 C215,64 204,58 204,45 "
        "C204,33 213,25 224,25 "
        "C235,25 244,33 244,45 "
        "C244,58 233,64 233,72 Z"
    )
    filament_d = "M219,70 L219,54 L222,49 L226,54 L229,49 L229,70"

    stage4 = [
        K.svg_path(K.ellipse_path(224, 46, 30, 30), fill=pal["bulb_glow"], el_id="bot-bulb-halo", extra='class="bot-fill"'),
        K.svg_path(stem_d, fill="none", stroke=ink, stroke_width=3.0, path_length=1.0, el_id="bot-stem", extra='class="bot-draw"'),
        draw_actor_shape("bot-screw", base_screw_d, pal["slate"], ink, 1.8),
        draw_actor_shape("bot-bulb", bulb_d, pal["bulb_yellow"], ink, K.WO),
        K.svg_path(filament_d, fill="none", stroke=ink, stroke_width=1.8, path_length=1.0, el_id="bot-filament", extra='class="bot-draw"'),
    ]
    cv.add_group("stage-4", stage4)

    # Radiating Eureka Rays around Lightbulb
    rays = []
    for idx, (x0, y0, x1, y1) in enumerate((
        (188, 44, 176, 44),
        (195, 24, 186, 16),
        (224, 16, 224, 6),
        (253, 24, 262, 16),
        (260, 44, 272, 44),
    )):
        rays.append(K.svg_path(f"M{x0},{y0}L{x1},{y1}", fill="none", stroke=pal["bulb_yellow"], stroke_width=3.2, el_id=f"bot-ray-{idx}"))
    cv.add_group("bulb-rays", rays)

    return cv.to_svg(style_css=motion_css)


def main() -> None:
    out = Path(__file__).with_suffix(".svg")
    out.write_text(build_idea_bulb_bot(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
