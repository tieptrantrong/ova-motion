#!/usr/bin/env python3
"""Cartoon Path Kit — Deterministic, zero-dependency Cubic-Bezier SVG engine for AI artists.

Solves the 5 classic LLM SVG failures:
1. Raw Bezier coordinate guessing -> Centripetal Catmull-Rom (alpha=0.5) to exact G1 Cubic Bezier (`C`).
2. Dead uniform marker strokes -> 3-tier stroke hierarchy + variable-width tapered slivers & brush ribbons.
3. Ugly joint/armpit seams -> `union_outline()` under-stroke fusion & `open_root_tube()` seamless attachments.
4. Broken limbs & wrong-side thumbs -> `ik_2bone()` solver + handedness-verified `gripping_fist()` / `cartoon_hand()`.
5. Flat lifeless fills -> 1-light clipped cel-shading crescents, slipped riso/marker plates, 45-deg hatching & sticker halos.

Standard library only (Python 3.9+). Can be imported by scene generators or run directly `--self-test`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape

Point = Tuple[float, float]
CubicSeg = Tuple[Point, Point, Point, Point]

# ---------------------------------------------------------------------------
# Curated Cartoon Palettes (Warm near-black / deep navy inks — NEVER #000000)
# ---------------------------------------------------------------------------

PALETTES = {
    "outlined-cartoon": {
        "ink": "#1e1b1b",
        "white": "#ffffff",
        "cream": "#fff8ed",
        "primary": "#6b7fd4",
        "primary_dark": "#4c5fb6",
        "primary_light": "#dfe4f8",
        "accent_red": "#e5392d",
        "accent_red_dark": "#a91d14",
        "accent_yellow": "#f6c343",
        "accent_yellow_dark": "#d99a1e",
        "accent_green": "#4ea54a",
        "accent_green_dark": "#2f7f2c",
        "accent_pink": "#f6a3b6",
        "accent_pink_dark": "#dc7393",
        "fur_orange": "#f47c3c",
        "fur_orange_dark": "#c8551d",
        "fur_cream": "#fff1dc",
        "mouth": "#7d1922",
        "tongue": "#f07b80",
        "blush": "#f4888a",
        "grey": "#b9b4c4",
        "grey_light": "#e6e3ee",
    },
    "cel-sticker": {
        "ink": "#1b192e",
        "white": "#ffffff",
        "bg_card": "#161829",
        "cat_base": "#ffb84d",
        "cat_shadow": "#df8226",
        "cat_light": "#ffe29e",
        "suit_base": "#f4f6fc",
        "suit_shadow": "#c3cde6",
        "visor_base": "#262b4d",
        "visor_glow": "#5ce1e6",
        "rocket_red": "#ff5468",
        "rocket_red_dark": "#c92a42",
        "flame_yellow": "#ffe055",
        "flame_orange": "#ff7b39",
        "blush": "#ff7a93",
        "mouth": "#6e172b",
        "tongue": "#ff7a93",
    },
    "ink-brush": {
        "ink": "#1d1a18",
        "paper": "#fbf7ef",
        "white": "#ffffff",
        "owl_teal": "#2fb5a7",
        "owl_teal_dark": "#167a71",
        "owl_teal_light": "#9be8dc",
        "belly_cream": "#fff4d6",
        "belly_dark": "#dec692",
        "beak_gold": "#ffc233",
        "beak_dark": "#d98a16",
        "mug_coral": "#f0563d",
        "mug_coral_dark": "#b8311f",
        "wood": "#e5a357",
        "wood_dark": "#a66324",
        "eye_shade": "#c9d6ea",
        "blush": "#ff7f86",
    },
    "bold-pop": {
        "ink": "#1f1c4d",
        "white": "#ffffff",
        "cream": "#fff4d8",
        "pink": "#ff5fa8",
        "lemon": "#ffe36e",
        "orange": "#ffb547",
        "violet": "#8f5cff",
        "mint": "#34e2c4",
        "aqua": "#4fe3ec",
        "sky": "#5bb8f7",
        "lime": "#b9f14d",
    },
    "draw-on": {
        "ink": "#1e2438",
        "white": "#ffffff",
        "paper": "#f7f9fc",
        "bot_blue": "#4f86f7",
        "bot_blue_light": "#d8e6ff",
        "bulb_yellow": "#ffd447",
        "bulb_glow": "#fff3b8",
        "coral": "#ff6b6b",
        "mint": "#38d399",
        "slate": "#94a3b8",
    },
    # Rive Marketplace Signature Palettes (Lineless 2.5D Clay, Rim-Lit Dark Stage, Atmospheric Worlds)
    "rive-sobo-forest": {
        "bg_top": "#b8b46e",
        "bg_mid": "#6f8858",
        "bg_bot": "#314c3c",
        "body_light": "#cce0a6",
        "body_mid": "#88ab75",
        "body_shadow": "#4a6b4e",
        "subsurface_peach": "#ea8572",
        "leaf_light": "#dceaa2",
        "leaf_mid": "#7fa868",
        "leaf_tip": "#f09c75",
        "wood_light": "#9c6b49",
        "wood_dark": "#4a2c1b",
        "firefly_core": "#fffdf0",
        "firefly_glow": "#ffd966",
        "eye_dark": "#231918",
        "eye_amber": "#8c4a27",
    },
    "rive-plush-mascot": {
        "bg_top": "#1c2038",
        "bg_bot": "#0e101d",
        "plush_light": "#d6dcff",
        "plush_mid": "#94a0f2",
        "plush_shadow": "#5965bd",
        "plush_bounce": "#8390e8",
        "cream_light": "#ffffff",
        "cream_mid": "#eef1fc",
        "cream_shadow": "#c8d0ec",
        "beak_light": "#ffd479",
        "beak_mid": "#f59432",
        "beak_shadow": "#bf5b11",
        "eye_dark": "#131528",
        "eye_iris": "#353b6e",
        "rim_cyan": "#a5f3fc",
    },
    "rive-neon-rig": {
        "stage_center": "#3b2d4a",
        "stage_edge": "#171624",
        "skin_light": "#ffcfb8",
        "skin_mid": "#eb9e82",
        "skin_shadow": "#b56254",
        "jacket_light": "#ff4d6d",
        "jacket_mid": "#d92648",
        "jacket_shadow": "#8c142e",
        "sleeve_dark": "#232233",
        "sleeve_Far": "#171624",
        "jeans_light": "#38bdf8",
        "jeans_mid": "#1d7dfa",
        "jeans_shadow": "#173c8c",
        "hair_light": "#8f4c38",
        "hair_dark": "#421e17",
        "rim_cyan": "#5ce1e6",
        "rim_warm": "#ffb86c",
    },
    "rive-aquarium-world": {
        "water_top": "#3559b8",
        "water_mid": "#1e3278",
        "water_deep": "#0f1842",
        "sand_light": "#e3be96",
        "sand_shadow": "#b08662",
        "ray_cyan": "#93c5fd",
        "fish_light": "#ffe484",
        "fish_mid": "#f6ad3c",
        "fish_shadow": "#c46d1b",
        "fin_coral": "#ff6b6b",
        "coral_pink": "#eb6a82",
        "coral_purple": "#6d529e",
        "kelp_teal": "#2d8a78",
    },
    "rive-jctoon-winter": {
        "sky_top": "#19d3f3",
        "sky_mid": "#0ca6d4",
        "sky_bot": "#0a74a6",
        "snow_light": "#f2fcff",
        "snow_mid": "#cbeff9",
        "snow_shadow": "#8ecae0",
        "hat_light": "#9c7055",
        "hat_mid": "#6d4834",
        "hat_shadow": "#42281b",
        "hat_trim": "#f7f3eb",
        "hat_trim_shadow": "#cfc6b8",
        "skin_light": "#ffd8c7",
        "skin_mid": "#f0a38a",
        "skin_shadow": "#bd6958",
        "scarf_light": "#88bf64",
        "scarf_mid": "#578c3d",
        "scarf_shadow": "#315722",
        "jacket_light": "#ff5470",
        "jacket_mid": "#d92348",
        "jacket_shadow": "#8c112e",
        "pocket_cream": "#ffd8df",
        "mitten_light": "#4b5278",
        "mitten_mid": "#2c314f",
        "mitten_shadow": "#171a2e",
        "rim_ice": "#b8f7ff",
        "rim_sun": "#fff0b3",
    },
}

SKIN_TONES = {
    "peach": {"base": "#fbd2c0", "shade": "#e39c86", "blush": "#f2898a"},
    "salmon": {"base": "#f5a39c", "shade": "#d97e77", "blush": "#ec7d78"},
    "warm_tan": {"base": "#e0a37c", "shade": "#b87650", "blush": "#e5756e"},
    "brown": {"base": "#c97a5a", "shade": "#9c5238", "blush": "#e0625a"},
    "deep": {"base": "#8d5238", "shade": "#633420", "blush": "#c4544e"},
}

# Standard 3-tier outline weights (at 480x360 card scale)
WO = 2.8  # Outer silhouette (head, torso, limbs, hero prop)
W = 2.0   # Secondary parts (hands, ears, cuffs, collars, sub-props)
WI = 1.4  # Interior details (eye rims, screen insets, patches)


# ---------------------------------------------------------------------------
# Formatting & Deterministic Seeded RNG
# ---------------------------------------------------------------------------

def fmt(val: float) -> str:
    """Compact 2-decimal number formatting without trailing zeros."""
    if abs(val) < 1e-4:
        return "0"
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def pt_str(p: Point) -> str:
    return f"{fmt(p[0])},{fmt(p[1])}"


def seeded_rng(key: str) -> random.Random:
    """Stable per-feature RNG stream so editing one mark never reshuffles others."""
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    seed = int.from_bytes(digest[:8], "big")
    return random.Random(seed)


# ---------------------------------------------------------------------------
# 2D Vector Math & Kinematics
# ---------------------------------------------------------------------------

def v_add(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def v_sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def v_scale(a: Point, s: float) -> Point:
    return (a[0] * s, a[1] * s)


def v_dist(a: Point, b: Point) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def v_len(a: Point) -> float:
    return math.hypot(a[0], a[1])


def v_unit(a: Point, b: Point) -> Point:
    dx, dy = b[0] - a[0], b[1] - a[1]
    m = math.hypot(dx, dy)
    return (dx / m, dy / m) if m > 1e-9 else (1.0, 0.0)


def v_norm(v: Point) -> Point:
    m = math.hypot(v[0], v[1])
    return (v[0] / m, v[1] / m) if m > 1e-9 else (1.0, 0.0)


def v_perp(u: Point) -> Point:
    """90-degree counter-clockwise normal in math coords (left of travel in SVG y-down)."""
    return (-u[1], u[0])


def v_lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def v_at(p: Point, direction: Point, dist: float) -> Point:
    u = v_norm(direction)
    return (p[0] + u[0] * dist, p[1] + u[1] * dist)


def v_rot(p: Point, deg: float, center: Point = (0.0, 0.0)) -> Point:
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = p[0] - center[0], p[1] - center[1]
    return (center[0] + dx * ca - dy * sa, center[1] + dx * sa + dy * ca)


def ik_2bone(
    shoulder: Point,
    wrist: Point,
    len_upper: float,
    len_lower: float,
    bend_side: int = 1,
) -> Point:
    """2-bone analytical IK solver for elbows & knees.

    `bend_side`: +1 or -1 selects which side of the shoulder->wrist chord the joint bends toward.
    For arms hanging/reaching forward, choose `bend_side` so `elbow[1] >= min(shoulder[1], wrist[1])`
    (elbows drop downward with gravity rather than breaking upward).
    """
    d = v_dist(shoulder, wrist)
    u = v_unit(shoulder, wrist)
    n = v_perp(u)
    max_reach = max(1e-3, len_upper + len_lower - 0.25)
    min_reach = abs(len_upper - len_lower) + 0.25
    dd = min(max(d, min_reach), max_reach)
    x = (len_upper * len_upper - len_lower * len_lower + dd * dd) / (2.0 * dd)
    h = math.sqrt(max(0.0, len_upper * len_upper - x * x))
    sign = 1.0 if bend_side >= 0 else -1.0
    return (
        shoulder[0] + u[0] * x + n[0] * h * sign,
        shoulder[1] + u[1] * x + n[1] * h * sign,
    )


def ik_natural_elbow(
    shoulder: Point,
    wrist: Point,
    len_upper: float,
    len_lower: float,
    prefer_down: bool = True,
) -> Point:
    """Automatically picks the `bend_side` whose elbow drops naturally downward (higher SVG y)."""
    e_pos = ik_2bone(shoulder, wrist, len_upper, len_lower, +1)
    e_neg = ik_2bone(shoulder, wrist, len_upper, len_lower, -1)
    if prefer_down:
        return e_pos if e_pos[1] >= e_neg[1] else e_neg
    return e_pos if e_pos[1] < e_neg[1] else e_neg


# ---------------------------------------------------------------------------
# Centripetal Catmull-Rom -> Exact G1 Cubic Bezier (`C`) Conversion
# ---------------------------------------------------------------------------

def _dedupe_points(pts: Sequence[Point], eps: float = 0.05) -> List[Point]:
    out: List[Point] = []
    for p in pts:
        if not out or v_dist(out[-1], p) > eps:
            out.append((float(p[0]), float(p[1])))
    return out


def catmull_rom_to_beziers(
    pts: Sequence[Point],
    closed: bool = False,
    tension: float = 1.0,
    alpha: float = 0.5,
) -> List[Tuple[Point, Point, Point]]:
    """Convert control points into G1-smooth Cubic Bezier segments `(c1, c2, end)`.

    Uses centripetal parameterization (`alpha=0.5`), guaranteeing zero cusps or self-loops
    even when anchor spacing varies sharply.
    """
    clean = _dedupe_points(pts)
    if closed and len(clean) >= 2 and v_dist(clean[0], clean[-1]) <= 0.1:
        clean.pop()
    n = len(clean)
    if n < 2:
        return []
    if n == 2:
        p0, p1 = clean[0], clean[1]
        c1 = v_lerp(p0, p1, 1.0 / 3.0)
        c2 = v_lerp(p0, p1, 2.0 / 3.0)
        segs = [(c1, c2, p1)]
        if closed:
            segs.append((v_lerp(p1, p0, 1.0 / 3.0), v_lerp(p1, p0, 2.0 / 3.0), p0))
        return segs

    if closed:
        ext = [clean[-1]] + list(clean) + [clean[0], clean[1]]
        seg_count = n
    else:
        # Phantom reflected endpoints preserve natural curvature at ends
        p_start = v_sub(v_scale(clean[0], 2.0), clean[1])
        p_end = v_sub(v_scale(clean[-1], 2.0), clean[-2])
        ext = [p_start] + list(clean) + [p_end]
        seg_count = n - 1

    segs: List[Tuple[Point, Point, Point]] = []
    for i in range(seg_count):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        dt0 = max(v_dist(p0, p1) ** alpha, 1e-4)
        dt1 = max(v_dist(p1, p2) ** alpha, 1e-4)
        dt2 = max(v_dist(p2, p3) ** alpha, 1e-4)

        # Weighted chord velocities -> continuous tangent at every knot
        v1x = (dt1 / (dt0 + dt1)) * ((p1[0] - p0[0]) / dt0) + (dt0 / (dt0 + dt1)) * ((p2[0] - p1[0]) / dt1)
        v1y = (dt1 / (dt0 + dt1)) * ((p1[1] - p0[1]) / dt0) + (dt0 / (dt0 + dt1)) * ((p2[1] - p1[1]) / dt1)
        v2x = (dt2 / (dt1 + dt2)) * ((p2[0] - p1[0]) / dt1) + (dt1 / (dt1 + dt2)) * ((p3[0] - p2[0]) / dt2)
        v2y = (dt2 / (dt1 + dt2)) * ((p2[1] - p1[1]) / dt1) + (dt1 / (dt1 + dt2)) * ((p3[1] - p2[1]) / dt2)

        m1 = (tension * dt1 * v1x, tension * dt1 * v1y)
        m2 = (tension * dt1 * v2x, tension * dt1 * v2y)

        c1 = (p1[0] + m1[0] / 3.0, p1[1] + m1[1] / 3.0)
        c2 = (p2[0] - m2[0] / 3.0, p2[1] - m2[1] / 3.0)
        segs.append((c1, c2, p2))
    return segs


def smooth_open_path(pts: Sequence[Point], tension: float = 1.0) -> str:
    """Return an open `M ... C ...` SVG path string passing smoothly through `pts`."""
    clean = _dedupe_points(pts)
    if len(clean) < 2:
        return ""
    segs = catmull_rom_to_beziers(clean, closed=False, tension=tension)
    parts = [f"M{pt_str(clean[0])}"]
    for c1, c2, end in segs:
        parts.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")
    return "".join(parts)


def smooth_closed_path(pts: Sequence[Point], tension: float = 1.0) -> str:
    """Return a closed `M ... C ... Z` SVG path string passing smoothly through `pts`."""
    clean = _dedupe_points(pts)
    if len(clean) >= 2 and v_dist(clean[0], clean[-1]) <= 0.1:
        clean.pop()
    if len(clean) < 3:
        return ""
    segs = catmull_rom_to_beziers(clean, closed=True, tension=tension)
    parts = [f"M{pt_str(clean[0])}"]
    for c1, c2, end in segs:
        parts.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")
    parts.append("Z")
    return "".join(parts)


def sample_beziers(start: Point, segs: Sequence[Tuple[Point, Point, Point]], steps_per_seg: int = 8) -> List[Point]:
    """Evaluate a cubic Bezier chain at uniform parameter steps."""
    out = [start]
    p0 = start
    for c1, c2, p3 in segs:
        for s in range(1, steps_per_seg + 1):
            t = s / steps_per_seg
            mt = 1.0 - t
            x = (mt**3) * p0[0] + 3 * (mt**2) * t * c1[0] + 3 * mt * (t**2) * c2[0] + (t**3) * p3[0]
            y = (mt**3) * p0[1] + 3 * (mt**2) * t * c1[1] + 3 * mt * (t**2) * c2[1] + (t**3) * p3[1]
            out.append((x, y))
        p0 = p3
    return out


# ---------------------------------------------------------------------------
# Cartoon Primitives: Rounded Rects, Capsules, Scallops, Tapered Tubes & Ribbons
# ---------------------------------------------------------------------------

def rounded_box_path(x: float, y: float, w: float, h: float, rx: float = 10.0, wobble_key: Optional[str] = None, wobble_amp: float = 1.2) -> str:
    """Return a `<path>` rounded box (optionally organically hand-wobbled with Cubic Beziers!)."""
    r = min(rx, w / 2.0, h / 2.0)
    if not wobble_key:
        k = 0.55228475 * r
        return (
            f"M{fmt(x + r)},{fmt(y)}"
            f"L{fmt(x + w - r)},{fmt(y)}"
            f"C{fmt(x + w - r + k)},{fmt(y)} {fmt(x + w)},{fmt(y + r - k)} {fmt(x + w)},{fmt(y + r)}"
            f"L{fmt(x + w)},{fmt(y + h - r)}"
            f"C{fmt(x + w)},{fmt(y + h - r + k)} {fmt(x + w - r + k)},{fmt(y + h)} {fmt(x + w - r)},{fmt(y + h)}"
            f"L{fmt(x + r)},{fmt(y + h)}"
            f"C{fmt(x + r - k)},{fmt(y + h)} {fmt(x)},{fmt(y + h - r + k)} {fmt(x)},{fmt(y + h - r)}"
            f"L{fmt(x)},{fmt(y + r)}"
            f"C{fmt(x)},{fmt(y + r - k)} {fmt(x + r - k)},{fmt(y)} {fmt(x + r)},{fmt(y)}Z"
        )
    # Organic hand-drawn rounded box using smooth closed Beziers (zero rigid straight lines!)
    rng = seeded_rng(wobble_key)
    jit = lambda v: v + rng.uniform(-wobble_amp, wobble_amp)
    anchors = [
        (jit(x + r), jit(y)),
        (jit(x + w * 0.5), jit(y)),
        (jit(x + w - r), jit(y)),
        (jit(x + w), jit(y + r)),
        (jit(x + w), jit(y + h * 0.5)),
        (jit(x + w), jit(y + h - r)),
        (jit(x + w - r), jit(y + h)),
        (jit(x + w * 0.5), jit(y + h)),
        (jit(x + r), jit(y + h)),
        (jit(x), jit(y + h - r)),
        (jit(x), jit(y + h * 0.5)),
        (jit(x), jit(y + r)),
    ]
    return smooth_closed_path(anchors, tension=0.85)


def ellipse_path(cx: float, cy: float, rx: float, ry: float, rot_deg: float = 0.0, wobble_key: Optional[str] = None, wobble_amp: float = 1.0) -> str:
    """Exact 4-cubic-Bezier ellipse `<path>` (easier to boolean/extrude/wobble than `<ellipse>`)."""
    if wobble_key:
        rng = seeded_rng(wobble_key)
        pts = []
        for i in range(8):
            ang = 2.0 * math.pi * i / 8.0
            px = rx * math.cos(ang) + rng.uniform(-wobble_amp, wobble_amp)
            py = ry * math.sin(ang) + rng.uniform(-wobble_amp, wobble_amp)
            p = v_rot((cx + px, cy + py), rot_deg, (cx, cy)) if rot_deg else (cx + px, cy + py)
            pts.append(p)
        return smooth_closed_path(pts, tension=0.95)

    k = 0.55228475
    kx, ky = rx * k, ry * k
    raw = [
        ((cx, cy - ry), (cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy)),
        ((cx + rx, cy), (cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry)),
        ((cx, cy + ry), (cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy)),
        ((cx - rx, cy), (cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry)),
    ]
    if rot_deg:
        raw = [tuple(v_rot(p, rot_deg, (cx, cy)) for p in seg) for seg in raw]  # type: ignore
    d = [f"M{pt_str(raw[0][0])}"]
    for _, c1, c2, end in raw:
        d.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")
    d.append("Z")
    return "".join(d)


def superellipse_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    n: float = 2.8,
    rot_deg: float = 0.0,
    num_anchors: int = 12,
) -> str:
    """G1-smooth Cubic-Bezier squircle / superellipse (`|x/rx|^n + |y/ry|^n = 1`) for Rive heads, visors & badges."""
    exp = 2.0 / max(0.6, n)
    pts: List[Point] = []
    m = max(8, num_anchors)
    for i in range(m):
        ang = 2.0 * math.pi * i / m
        ca, sa = math.cos(ang), math.sin(ang)
        px = rx * (1.0 if ca >= 0 else -1.0) * (abs(ca) ** exp)
        py = ry * (1.0 if sa >= 0 else -1.0) * (abs(sa) ** exp)
        p = v_rot((cx + px, cy + py), rot_deg, (cx, cy)) if rot_deg else (cx + px, cy + py)
        pts.append(p)
    return smooth_closed_path(pts, tension=1.0)


def filleted_polygon_path(
    pts: Sequence[Point],
    radii: Union[float, Sequence[float]] = 10.0,
    closed: bool = True,
) -> str:
    """JcToon-style variable-radius corner-filleted polygon/polyline with exact G1 circular Cubic-Bezier arcs!

    `radii` can be a single float or per-vertex `[r_0, r_1, ...]`. Adjacent setbacks are proportionally
    clamped per edge so fillets NEVER overlap or self-intersect even when radii exceed edge lengths.
    """
    clean = _dedupe_points(pts, eps=0.05)
    if closed and len(clean) >= 2 and v_dist(clean[0], clean[-1]) < 0.05:
        clean.pop()
    m = len(clean)
    if m < 2:
        return ""
    if m == 2:
        return f"M{pt_str(clean[0])}L{pt_str(clean[1])}" + ("Z" if closed else "")

    if isinstance(radii, (int, float)):
        rs = [max(0.0, float(radii))] * m
    else:
        r_list = list(radii)
        rs = [max(0.0, float(r_list[i % len(r_list)])) for i in range(m)] if r_list else [0.0] * m

    u_ins: List[Point] = [(0.0, 0.0)] * m
    u_outs: List[Point] = [(0.0, 0.0)] * m
    alphas: List[float] = [math.pi] * m
    setbacks: List[float] = [0.0] * m

    active_indices = range(m) if closed else range(1, m - 1)
    for i in active_indices:
        p_prev = clean[(i - 1) % m]
        p_cur = clean[i]
        p_next = clean[(i + 1) % m]
        l_in = v_dist(p_cur, p_prev)
        l_out = v_dist(p_cur, p_next)
        if l_in < 1e-4 or l_out < 1e-4 or rs[i] <= 0.05:
            continue
        u_in = ((p_prev[0] - p_cur[0]) / l_in, (p_prev[1] - p_cur[1]) / l_in)
        u_out = ((p_next[0] - p_cur[0]) / l_out, (p_next[1] - p_cur[1]) / l_out)
        dot = max(-1.0, min(1.0, u_in[0] * u_out[0] + u_in[1] * u_out[1]))
        alpha = math.acos(dot)
        if alpha < math.radians(3.0) or alpha > math.radians(177.0):
            continue
        u_ins[i] = u_in
        u_outs[i] = u_out
        alphas[i] = alpha
        setbacks[i] = rs[i] / math.tan(0.5 * alpha)

    # Proportionally clamp setbacks along each edge so adjacent fillets never collide
    edges = [(i, (i + 1) % m) for i in range(m)] if closed else [(i, i + 1) for i in range(m - 1)]
    for i, j in edges:
        e_len = v_dist(clean[i], clean[j])
        need = setbacks[i] + setbacks[j]
        if need > 0.96 * e_len and need > 1e-6:
            scale = (0.96 * e_len) / need
            setbacks[i] *= scale
            setbacks[j] *= scale

    starts: List[Point] = list(clean)
    ends: List[Point] = list(clean)
    corner_cubics: List[List[Tuple[Point, Point, Point]]] = [[] for _ in range(m)]

    for i in active_indices:
        d_i = setbacks[i]
        alpha = alphas[i]
        if d_i <= 0.05 or alpha >= math.radians(177.0):
            continue
        p_cur = clean[i]
        u_in, u_out = u_ins[i], u_outs[i]
        r_eff = d_i * math.tan(0.5 * alpha)
        a_pt = (p_cur[0] + u_in[0] * d_i, p_cur[1] + u_in[1] * d_i)
        b_pt = (p_cur[0] + u_out[0] * d_i, p_cur[1] + u_out[1] * d_i)
        starts[i] = a_pt
        ends[i] = b_pt
        theta = math.pi - alpha
        if theta <= math.radians(105.0):
            h = (4.0 / 3.0) * math.tan(0.25 * theta) * r_eff
            c1 = (a_pt[0] - u_in[0] * h, a_pt[1] - u_in[1] * h)
            c2 = (b_pt[0] - u_out[0] * h, b_pt[1] - u_out[1] * h)
            corner_cubics[i] = [(c1, c2, b_pt)]
        else:
            u_bis = v_norm((u_in[0] + u_out[0], u_in[1] + u_out[1]))
            dist_c = r_eff / max(1e-5, math.sin(0.5 * alpha))
            center = (p_cur[0] + u_bis[0] * dist_c, p_cur[1] + u_bis[1] * dist_c)
            m_arc = (center[0] - u_bis[0] * r_eff, center[1] - u_bis[1] * r_eff)
            t_mid = v_unit(a_pt, b_pt)
            h2 = (4.0 / 3.0) * math.tan(0.125 * theta) * r_eff
            corner_cubics[i] = [
                ((a_pt[0] - u_in[0] * h2, a_pt[1] - u_in[1] * h2), (m_arc[0] - t_mid[0] * h2, m_arc[1] - t_mid[1] * h2), m_arc),
                ((m_arc[0] + t_mid[0] * h2, m_arc[1] + t_mid[1] * h2), (b_pt[0] - u_out[0] * h2, b_pt[1] - u_out[1] * h2), b_pt),
            ]

    parts: List[str] = []
    if closed:
        parts.append(f"M{pt_str(starts[0])}")
        for i in range(m):
            for c1, c2, ep in corner_cubics[i]:
                parts.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(ep)}")
            nxt = (i + 1) % m
            if v_dist(ends[i], starts[nxt]) > 0.05:
                parts.append(f"L{pt_str(starts[nxt])}")
        parts.append("Z")
    else:
        parts.append(f"M{pt_str(clean[0])}")
        for i in range(1, m - 1):
            if v_dist(ends[i - 1], starts[i]) > 0.05:
                parts.append(f"L{pt_str(starts[i])}")
            for c1, c2, ep in corner_cubics[i]:
                parts.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(ep)}")
        if v_dist(ends[m - 2], clean[m - 1]) > 0.05:
            parts.append(f"L{pt_str(clean[m - 1])}")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Pure-Python Cubic Bezier Normalizer, De Casteljau Morphing & 2D Mesh Warp
# ---------------------------------------------------------------------------

_PATH_CMD_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")
_PATH_NUM_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_PATH_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def _arc_to_cubic_segs(
    p0: Point, rx: float, ry: float, phi_deg: float, large: float, sweep: float, p1: Point
) -> List[CubicSeg]:
    if v_dist(p0, p1) < 1e-6:
        return []
    if rx <= 1e-6 or ry <= 1e-6:
        return [(p0, v_lerp(p0, p1, 1.0 / 3.0), v_lerp(p0, p1, 2.0 / 3.0), p1)]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg % 360.0)
    c_phi, s_phi = math.cos(phi), math.sin(phi)
    dx2, dy2 = 0.5 * (p0[0] - p1[0]), 0.5 * (p0[1] - p1[1])
    x1p = c_phi * dx2 + s_phi * dy2
    y1p = -s_phi * dx2 + c_phi * dy2
    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1.0:
        sq = math.sqrt(lam)
        rx *= sq
        ry *= sq
    rx2, ry2 = rx * rx, ry * ry
    num = max(0.0, rx2 * ry2 - rx2 * y1p * y1p - ry2 * x1p * x1p)
    den = rx2 * y1p * y1p + ry2 * x1p * x1p
    sign = -1.0 if (bool(int(large)) == bool(int(sweep))) else 1.0
    coef = sign * math.sqrt(num / den) if den > 1e-12 else 0.0
    cxp = coef * (rx * y1p / ry)
    cyp = coef * (-ry * x1p / rx)
    cx = c_phi * cxp - s_phi * cyp + 0.5 * (p0[0] + p1[0])
    cy = s_phi * cxp + c_phi * cyp + 0.5 * (p0[1] + p1[1])

    def vec_ang(ux: float, uy: float, vx: float, vy: float) -> float:
        dot = max(-1.0, min(1.0, (ux * vx + uy * vy) / max(1e-12, math.hypot(ux, uy) * math.hypot(vx, vy))))
        ang = math.acos(dot)
        return -ang if (ux * vy - uy * vx) < 0 else ang

    th1 = vec_ang(1.0, 0.0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = vec_ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not int(sweep) and dth > 0:
        dth -= 2.0 * math.pi
    elif int(sweep) and dth < 0:
        dth += 2.0 * math.pi

    n_segs = max(1, int(math.ceil(abs(dth) / (0.5 * math.pi))))
    step = dth / n_segs
    alpha = (4.0 / 3.0) * math.tan(0.25 * step)

    def map_pt(px: float, py: float) -> Point:
        return (c_phi * rx * px - s_phi * ry * py + cx, s_phi * rx * px + c_phi * ry * py + cy)

    out: List[CubicSeg] = []
    for i in range(n_segs):
        a0 = th1 + i * step
        a1 = a0 + step
        ca0, sa0 = math.cos(a0), math.sin(a0)
        ca1, sa1 = math.cos(a1), math.sin(a1)
        out.append((
            map_pt(ca0, sa0),
            map_pt(ca0 - alpha * sa0, sa0 + alpha * ca0),
            map_pt(ca1 + alpha * sa1, sa1 - alpha * ca1),
            map_pt(ca1, sa1),
        ))
    return out


def normalize_path_to_cubics(d: str) -> List[Tuple[List[CubicSeg], bool]]:
    """Parse ANY SVG `<path d='...'>` (`M,L,H,V,C,S,Q,T,A,Z`) into normalized pure Cubic Bezier subpaths."""
    matches = list(_PATH_CMD_RE.finditer(d))
    tokens: List[Tuple[str, List[float]]] = []
    for idx, m in enumerate(matches):
        cmd = m.group(0)
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(d)
        nums = [float(x) for x in _PATH_NUM_RE.findall(d[m.end():end])]
        ar = _PATH_ARITY[cmd.upper()]
        if ar == 0:
            tokens.append((cmd, []))
        else:
            for pos in range(0, len(nums), ar):
                chunk = nums[pos:pos + ar]
                if len(chunk) == ar:
                    eff = cmd if pos == 0 else ("L" if cmd == "M" else ("l" if cmd == "m" else cmd))
                    tokens.append((eff, chunk))

    subpaths: List[Tuple[List[CubicSeg], bool]] = []
    cur_segs: List[CubicSeg] = []
    cur = (0.0, 0.0)
    sub_start = (0.0, 0.0)
    prev_c2: Optional[Point] = None
    prev_q1: Optional[Point] = None
    prev_cmd = ""

    def line_cubic(a: Point, b: Point) -> CubicSeg:
        return (a, v_lerp(a, b, 1.0 / 3.0), v_lerp(a, b, 2.0 / 3.0), b)

    for cmd, args in tokens:
        up = cmd.upper()
        rel = cmd.islower()
        if up == "M":
            if cur_segs:
                subpaths.append((cur_segs, False))
                cur_segs = []
            nxt = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            cur = sub_start = nxt
            prev_c2 = prev_q1 = None
        elif up == "L":
            nxt = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            if v_dist(cur, nxt) > 1e-5:
                cur_segs.append(line_cubic(cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "H":
            nx = cur[0] + args[0] if rel else args[0]
            nxt = (nx, cur[1])
            if v_dist(cur, nxt) > 1e-5:
                cur_segs.append(line_cubic(cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "V":
            ny = cur[1] + args[0] if rel else args[0]
            nxt = (cur[0], ny)
            if v_dist(cur, nxt) > 1e-5:
                cur_segs.append(line_cubic(cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "C":
            c1 = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            c2 = (cur[0] + args[2], cur[1] + args[3]) if rel else (args[2], args[3])
            nxt = (cur[0] + args[4], cur[1] + args[5]) if rel else (args[4], args[5])
            cur_segs.append((cur, c1, c2, nxt))
            prev_c2, prev_q1, cur = c2, None, nxt
        elif up == "S":
            c1 = (2 * cur[0] - prev_c2[0], 2 * cur[1] - prev_c2[1]) if (prev_cmd in ("C", "S") and prev_c2) else cur
            c2 = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            nxt = (cur[0] + args[2], cur[1] + args[3]) if rel else (args[2], args[3])
            cur_segs.append((cur, c1, c2, nxt))
            prev_c2, prev_q1, cur = c2, None, nxt
        elif up == "Q":
            q1 = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            nxt = (cur[0] + args[2], cur[1] + args[3]) if rel else (args[2], args[3])
            c1 = (cur[0] + (2.0 / 3.0) * (q1[0] - cur[0]), cur[1] + (2.0 / 3.0) * (q1[1] - cur[1]))
            c2 = (nxt[0] + (2.0 / 3.0) * (q1[0] - nxt[0]), nxt[1] + (2.0 / 3.0) * (q1[1] - nxt[1]))
            cur_segs.append((cur, c1, c2, nxt))
            prev_q1, prev_c2, cur = q1, None, nxt
        elif up == "T":
            q1 = (2 * cur[0] - prev_q1[0], 2 * cur[1] - prev_q1[1]) if (prev_cmd in ("Q", "T") and prev_q1) else cur
            nxt = (cur[0] + args[0], cur[1] + args[1]) if rel else (args[0], args[1])
            c1 = (cur[0] + (2.0 / 3.0) * (q1[0] - cur[0]), cur[1] + (2.0 / 3.0) * (q1[1] - cur[1]))
            c2 = (nxt[0] + (2.0 / 3.0) * (q1[0] - nxt[0]), nxt[1] + (2.0 / 3.0) * (q1[1] - nxt[1]))
            cur_segs.append((cur, c1, c2, nxt))
            prev_q1, prev_c2, cur = q1, None, nxt
        elif up == "A":
            nxt = (cur[0] + args[5], cur[1] + args[6]) if rel else (args[5], args[6])
            cur_segs.extend(_arc_to_cubic_segs(cur, args[0], args[1], args[2], args[3], args[4], nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "Z":
            if v_dist(cur, sub_start) > 1e-4:
                cur_segs.append(line_cubic(cur, sub_start))
            if cur_segs:
                subpaths.append((cur_segs, True))
                cur_segs = []
            cur = sub_start
            prev_c2 = prev_q1 = None
        prev_cmd = up

    if cur_segs:
        subpaths.append((cur_segs, False))
    return subpaths


def subdivide_cubic(seg: CubicSeg, t: float = 0.5) -> Tuple[CubicSeg, CubicSeg]:
    """Exact De Casteljau split of a Cubic Bezier segment at `t`."""
    p0, c1, c2, p3 = seg
    p01 = v_lerp(p0, c1, t)
    p12 = v_lerp(c1, c2, t)
    p23 = v_lerp(c2, p3, t)
    p012 = v_lerp(p01, p12, t)
    p123 = v_lerp(p12, p23, t)
    mid = v_lerp(p012, p123, t)
    return (p0, p01, p012, mid), (mid, p123, p23, p3)


def _cubic_approx_len(seg: CubicSeg) -> float:
    p0, c1, c2, p3 = seg
    poly = v_dist(p0, c1) + v_dist(c1, c2) + v_dist(c2, p3)
    return 0.5 * (poly + v_dist(p0, p3))


def cubics_to_path_d(subpaths: Sequence[Tuple[Sequence[CubicSeg], bool]]) -> str:
    """Serialize pure Cubic Bezier subpaths back into compact SVG `M...C...Z` notation."""
    out: List[str] = []
    for segs, is_closed in subpaths:
        if not segs:
            continue
        out.append(f"M{pt_str(segs[0][0])}")
        for _, c1, c2, p3 in segs:
            out.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(p3)}")
        if is_closed:
            out.append("Z")
    return "".join(out)


def warp_path_d(d: str, warp_fn: Callable[[Point], Point], max_seg_len: float = 14.0) -> str:
    """Deform ANY SVG `<path d='...'>` through a smooth 2D warp while preserving 0.00-deg G1 tangents!"""
    subpaths = normalize_path_to_cubics(d)
    warped_subs: List[Tuple[List[CubicSeg], bool]] = []
    for raw_segs, is_closed in subpaths:
        # Subdivide long segments via De Casteljau so straight lines and broad arcs bend smoothly
        segs: List[CubicSeg] = []
        queue = list(raw_segs)
        while queue:
            sg = queue.pop(0)
            if _cubic_approx_len(sg) > max_seg_len:
                l_sg, r_sg = subdivide_cubic(sg, 0.5)
                queue.insert(0, r_sg)
                queue.insert(0, l_sg)
            else:
                segs.append(sg)

        n = len(segs)
        # Detect originally G1-smooth joints (< 2.5 deg tangent jump) before warping
        smooth_joint = [False] * n
        for i in range(n):
            if not is_closed and i == n - 1:
                continue
            j = (i + 1) % n
            t_a = _bezier_end_tangent(*segs[i], at_end=True)
            t_b = _bezier_end_tangent(*segs[j], at_end=False)
            dot = max(-1.0, min(1.0, t_a[0] * t_b[0] + t_a[1] * t_b[1]))
            if math.degrees(math.acos(dot)) < 2.5:
                smooth_joint[i] = True

        mapped: List[List[Point]] = [[warp_fn(p) for p in sg] for sg in segs]
        # Re-enforce exact shared anchor & collinear G1 handles across smooth joints
        for i in range(n):
            if not is_closed and i == n - 1:
                continue
            j = (i + 1) % n
            joint = mapped[i][3]
            mapped[j][0] = joint
            if smooth_joint[i]:
                v_in = v_sub(joint, mapped[i][2])
                v_out = v_sub(mapped[j][1], joint)
                l_in, l_out = v_len(v_in), v_len(v_out)
                if l_in > 1e-4 and l_out > 1e-4:
                    bis = v_norm((v_in[0] / l_in + v_out[0] / l_out, v_in[1] / l_in + v_out[1] / l_out))
                    if v_len(bis) > 1e-4:
                        mapped[i][2] = (joint[0] - bis[0] * l_in, joint[1] - bis[1] * l_in)
                        mapped[j][1] = (joint[0] + bis[0] * l_out, joint[1] + bis[1] * l_out)

        warped_subs.append(([(m[0], m[1], m[2], m[3]) for m in mapped], is_closed))
    return cubics_to_path_d(warped_subs)


def spine_bend_path(
    d: str,
    x_range: Tuple[float, float],
    y_center: float,
    spine_pts: Sequence[Point],
    max_seg_len: float = 12.0,
) -> str:
    """2D Rive-Mesh-style Spine Deformer: bends flat artwork `(x in [x0,x1], y around y_center)` along `spine_pts`!

    Uses arc-length-parameterized Cubic Bezier spine lookup so patterns (scarf stripes, wing feathers, fish scales)
    curve organically without stretching distortion or kinks.
    """
    clean_sp = _dedupe_points(spine_pts)
    if len(clean_sp) < 2:
        return d
    segs = catmull_rom_to_beziers(clean_sp, closed=False)
    samples = sample_beziers(clean_sp[0], segs, steps_per_seg=32)
    cum = [0.0]
    for i in range(1, len(samples)):
        cum.append(cum[-1] + v_dist(samples[i - 1], samples[i]))
    total_len = max(1e-6, cum[-1])
    x0, x1 = x_range
    span = max(1e-6, x1 - x0)

    def eval_spine(u: float) -> Tuple[Point, Point]:
        target_s = max(0.0, min(total_len, u * total_len))
        # Binary search arc-length LUT
        lo, hi = 0, len(cum) - 1
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if cum[mid] <= target_s:
                lo = mid
            else:
                hi = mid
        seg_ds = max(1e-6, cum[hi] - cum[lo])
        frac = (target_s - cum[lo]) / seg_ds
        pos = v_lerp(samples[lo], samples[hi], frac)
        i_a = max(0, lo - 1)
        i_b = min(len(samples) - 1, hi + 1)
        tan = v_unit(samples[i_a], samples[i_b])
        if u < 0.0:
            pos = (samples[0][0] + tan[0] * (u * total_len), samples[0][1] + tan[1] * (u * total_len))
        elif u > 1.0:
            pos = (samples[-1][0] + tan[0] * ((u - 1.0) * total_len), samples[-1][1] + tan[1] * ((u - 1.0) * total_len))
        return pos, tan

    def deform(pt: Point) -> Point:
        u = (pt[0] - x0) / span
        v = pt[1] - y_center
        sp_pos, tan = eval_spine(u)
        nrm = v_perp(tan)
        return (sp_pos[0] + nrm[0] * v, sp_pos[1] + nrm[1] * v)

    return warp_path_d(d, deform, max_seg_len=max_seg_len)


def ffd_warp_path(
    d: str,
    bbox: Tuple[float, float, float, float],
    lattice: Sequence[Sequence[Point]],
    max_seg_len: float = 12.0,
) -> str:
    """2D Bernstein Tensor-Product Free-Form Deformation (`R x C` control grid — Rive Mesh Lattice in pure Python!).

    `lattice[row][col]` gives deformed world coordinates for grid rows `v in [0..1]` (top->bottom)
    and cols `u in [0..1]` (left->right) across `bbox = (x, y, w, h)`.
    """
    bx, by, bw, bh = bbox
    rows = len(lattice)
    cols = len(lattice[0]) if rows > 0 else 0
    if rows < 2 or cols < 2:
        return d

    def bernstein(n: int, k: int, t: float) -> float:
        return math.comb(n, k) * (t ** k) * ((1.0 - t) ** (n - k))

    def deform(pt: Point) -> Point:
        u = max(0.0, min(1.0, (pt[0] - bx) / max(1e-6, bw)))
        v = max(0.0, min(1.0, (pt[1] - by) / max(1e-6, bh)))
        ox, oy = 0.0, 0.0
        for r in range(rows):
            bv = bernstein(rows - 1, r, v)
            for c in range(cols):
                w = bv * bernstein(cols - 1, c, u)
                ox += w * lattice[r][c][0]
                oy += w * lattice[r][c][1]
        return (ox, oy)

    return warp_path_d(d, deform, max_seg_len=max_seg_len)


def _reverse_cubic_chain(segs: Sequence[CubicSeg]) -> List[CubicSeg]:
    return [(p3, c2, c1, p0) for (p0, c1, c2, p3) in reversed(segs)]


def _signed_chain_area(segs: Sequence[CubicSeg]) -> float:
    area = 0.0
    for p0, _, _, p3 in segs:
        area += p0[0] * p3[1] - p3[0] * p0[1]
    return 0.5 * area


def match_morph_states(
    states: Dict[str, str],
    target_segments: Optional[int] = None,
) -> Dict[str, str]:
    """Normalize N arbitrary single-contour `<path>` expressions into 100% topology-matched Cubic Bezier paths!

    Uses iterative De Casteljau splitting of longest segments + consistent winding + cyclic start-vertex
    alignment so Rive/JS/CSS state machines can smoothly morph expressions at 60fps without twisting.
    """
    parsed: Dict[str, Tuple[List[CubicSeg], bool]] = {}
    max_n = target_segments or 8
    for name, raw_d in states.items():
        subs = normalize_path_to_cubics(raw_d)
        if not subs:
            raise ValueError(f"Morph state '{name}' has empty path")
        segs, is_closed = subs[0]
        parsed[name] = (list(segs), is_closed)
        max_n = max(max_n, len(segs))

    ref_start: Optional[Point] = None
    matched: Dict[str, str] = {}

    for name, (segs, is_closed) in parsed.items():
        # Split longest segment via De Casteljau until len(segs) == max_n
        while len(segs) < max_n:
            best_idx = max(range(len(segs)), key=lambda idx: _cubic_approx_len(segs[idx]))
            l_sg, r_sg = subdivide_cubic(segs[best_idx], 0.5)
            segs[best_idx:best_idx + 1] = [l_sg, r_sg]

        if is_closed:
            # Enforce consistent screen-clockwise winding (signed shoelace area > 0)
            if _signed_chain_area(segs) < 0:
                segs = _reverse_cubic_chain(segs)
            if ref_start is None:
                # Canonicalize reference start to topmost-then-leftmost anchor
                best_k = min(range(len(segs)), key=lambda k: (round(segs[k][0][1], 1), round(segs[k][0][0], 1)))
                segs = segs[best_k:] + segs[:best_k]
                ref_start = segs[0][0]
            else:
                best_k = min(range(len(segs)), key=lambda k: v_dist(segs[k][0], ref_start))
                segs = segs[best_k:] + segs[:best_k]

        matched[name] = cubics_to_path_d([(segs, is_closed)])
    return matched


def lerp_morph_path(d_a: str, d_b: str, t: float) -> str:
    """Interpolate two topology-matched paths at `t` (supports `t < 0` and `t > 1` for spring overshoot!)."""
    subs_a = normalize_path_to_cubics(d_a)
    subs_b = normalize_path_to_cubics(d_b)
    if not subs_a or not subs_b or len(subs_a[0][0]) != len(subs_b[0][0]):
        matched = match_morph_states({"a": d_a, "b": d_b})
        subs_a = normalize_path_to_cubics(matched["a"])
        subs_b = normalize_path_to_cubics(matched["b"])
    segs_a, closed_a = subs_a[0]
    segs_b, _ = subs_b[0]
    out_segs: List[CubicSeg] = []
    for sa, sb in zip(segs_a, segs_b):
        out_segs.append((
            v_lerp(sa[0], sb[0], t),
            v_lerp(sa[1], sb[1], t),
            v_lerp(sa[2], sb[2], t),
            v_lerp(sa[3], sb[3], t),
        ))
    return cubics_to_path_d([(out_segs, closed_a)])


def scallop_path(
    pts: Sequence[Tuple[float, float] | Tuple[float, float, float] | Tuple[float, float, float, int]],
    sweep: int = 1,
    radius_factor: float = 0.62,
    closed: bool = False,
) -> str:
    """Chain of circular arcs through `pts` — ideal for fluffy cartoon hair, clouds, bushes & knuckles.

    Each item in `pts` can be `(x, y)` or `(x, y, custom_k)` or `(x, y, custom_k, custom_sweep)`.
    """
    if len(pts) < 2:
        return ""
    d = [f"M{fmt(pts[0][0])},{fmt(pts[0][1])}"]
    seq = list(pts) + ([pts[0]] if closed else [])
    for i in range(1, len(seq)):
        x0, y0 = seq[i - 1][0], seq[i - 1][1]
        cur = seq[i]
        x1, y1 = cur[0], cur[1]
        k = float(cur[2]) if len(cur) >= 3 else radius_factor
        sw = int(cur[3]) if len(cur) >= 4 else sweep
        r = max(0.5, math.hypot(x1 - x0, y1 - y0) * k)
        d.append(f"A{fmt(r)},{fmt(r)} 0 0 {sw} {fmt(x1)},{fmt(y1)}")
    if closed:
        d.append("Z")
    return "".join(d)


def _tube_rails(
    pts: Sequence[Point],
    widths: Sequence[float],
    subdiv: int = 3,
) -> Tuple[List[Point], List[Point], Point, Point, float, float]:
    """Compute smooth left/right offset rails using few knots so Cubic Bezier fitting stays compact & smooth."""
    clean = _dedupe_points(pts)
    if len(clean) < 2:
        raise ValueError("Tube requires at least 2 distinct points")
    if len(widths) == 1:
        ws = [widths[0]] * len(clean)
    elif len(widths) != len(clean):
        # Resample widths linearly across control points
        ws = []
        for i in range(len(clean)):
            u = i / max(1, len(clean) - 1) * (len(widths) - 1)
            k = min(len(widths) - 2, int(math.floor(u))) if len(widths) > 1 else 0
            f_u = u - k
            w_val = widths[k] * (1 - f_u) + widths[min(len(widths) - 1, k + 1)] * f_u
            ws.append(w_val)
    else:
        ws = list(widths)

    segs = catmull_rom_to_beziers(clean, closed=False)
    spine = sample_beziers(clean[0], segs, steps_per_seg=subdiv)
    m = len(spine)

    left_rail: List[Point] = []
    right_rail: List[Point] = []
    tangents: List[Point] = []
    radii: List[float] = []

    for i in range(m):
        a = spine[max(0, i - 1)]
        b = spine[min(m - 1, i + 1)]
        t_vec = v_unit(a, b)
        n_vec = v_perp(t_vec)
        # Interpolate full width -> half-width radius
        prog = (i / max(1, m - 1)) * (len(ws) - 1)
        idx = min(len(ws) - 2, int(math.floor(prog))) if len(ws) > 1 else 0
        frac = prog - idx
        half_w = 0.5 * (ws[idx] * (1.0 - frac) + ws[min(len(ws) - 1, idx + 1)] * frac)
        tangents.append(t_vec)
        radii.append(half_w)
        left_rail.append((spine[i][0] + n_vec[0] * half_w, spine[i][1] + n_vec[1] * half_w))
        right_rail.append((spine[i][0] - n_vec[0] * half_w, spine[i][1] - n_vec[1] * half_w))

    return left_rail, right_rail, tangents[0], tangents[-1], radii[0], radii[-1]


def _bezier_end_tangent(p0: Point, c1: Point, c2: Point, p1: Point, at_end: bool = True) -> Point:
    if at_end:
        for cand in (v_sub(p1, c2), v_sub(p1, c1), v_sub(p1, p0)):
            if v_len(cand) > 1e-6:
                return v_norm(cand)
    else:
        for cand in (v_sub(c1, p0), v_sub(c2, p0), v_sub(p1, p0)):
            if v_len(cand) > 1e-6:
                return v_norm(cand)
    return (1.0, 0.0)


def _g1_round_cap_cubics(a: Point, b: Point, tan_a_out: Point, tan_b_out: Point) -> List[str]:
    """Two-piece G1-continuous Cubic Bezier round cap from `a` to `b` (0.00 deg tangent jump!)."""
    chord = v_dist(a, b)
    if chord <= 0.12:
        return [f"L{pt_str(b)}"] if chord > 0.01 else []
    r = 0.5 * chord
    k = 0.55228475 * r
    mid_ab = v_lerp(a, b, 0.5)
    n_ab = v_unit(a, b)
    # Outward axis bisects outgoing `tan_a_out` and incoming `-tan_b_out`
    axis_raw = (tan_a_out[0] - tan_b_out[0], tan_a_out[1] - tan_b_out[1])
    axis = v_norm(axis_raw) if v_len(axis_raw) > 1e-5 else (-n_ab[1], n_ab[0])
    apex = (mid_ab[0] + axis[0] * r, mid_ab[1] + axis[1] * r)

    c1_a = (a[0] + tan_a_out[0] * k, a[1] + tan_a_out[1] * k)
    c2_m = (apex[0] - n_ab[0] * k, apex[1] - n_ab[1] * k)
    c1_m = (apex[0] + n_ab[0] * k, apex[1] + n_ab[1] * k)
    c2_b = (b[0] - tan_b_out[0] * k, b[1] - tan_b_out[1] * k)
    return [
        f"C{pt_str(c1_a)} {pt_str(c2_m)} {pt_str(apex)}",
        f"C{pt_str(c1_m)} {pt_str(c2_b)} {pt_str(b)}",
    ]


def tapered_limb_path(
    pts: Sequence[Point],
    widths: Sequence[float],
    cap_start: str = "round",
    cap_end: str = "round",
    subdiv: int = 3,
) -> str:
    """Build a G1-smooth Cubic-Bezier tapered tube/limb `<path>` (0 near-kinks, 0 dense polylines!).

    `widths`: full diameter at each point in `pts` (e.g. `[24, 21, 16]` for shoulder->elbow->wrist).
    `cap_start`, `cap_end`: `'round'`, `'flat'`, or `'point'`.
    """
    L, R, _, _, r0, r1 = _tube_rails(pts, widths, subdiv=subdiv)
    l_segs = catmull_rom_to_beziers(L, closed=False)
    r_rev = list(reversed(R))
    r_segs = catmull_rom_to_beziers(r_rev, closed=False)

    d = [f"M{pt_str(L[0])}"]
    for c1, c2, end in l_segs:
        d.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")

    # End cap (L[-1] -> r_rev[0])
    l_end_prev = L[-2] if len(L) >= 2 else L[0]
    t_l_end = _bezier_end_tangent(l_end_prev, *l_segs[-1], at_end=True) if l_segs else (1.0, 0.0)
    t_r_start = _bezier_end_tangent(r_rev[0], *r_segs[0], at_end=False) if r_segs else (-1.0, 0.0)

    if r1 <= 0.35 or cap_end == "point":
        if v_dist(L[-1], r_rev[0]) > 0.05:
            d.append(f"L{pt_str(r_rev[0])}")
    elif cap_end == "round":
        d.extend(_g1_round_cap_cubics(L[-1], r_rev[0], t_l_end, t_r_start))
    else:
        d.append(f"L{pt_str(r_rev[0])}")

    for c1, c2, end in r_segs:
        d.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")

    # Start cap (r_rev[-1] -> L[0])
    r_end_prev = r_rev[-2] if len(r_rev) >= 2 else r_rev[0]
    t_r_end = _bezier_end_tangent(r_end_prev, *r_segs[-1], at_end=True) if r_segs else (-1.0, 0.0)
    t_l_start = _bezier_end_tangent(L[0], *l_segs[0], at_end=False) if l_segs else (1.0, 0.0)

    if r0 <= 0.35 or cap_start == "point":
        d.append("Z")
    elif cap_start == "round":
        d.extend(_g1_round_cap_cubics(r_rev[-1], L[0], t_r_end, t_l_start))
        d.append("Z")
    else:
        d.append("Z")

    return "".join(d)


def open_root_tube(
    pts: Sequence[Point],
    widths: Sequence[float],
    fill: str,
    stroke_width: float = W,
    ink: str = "#1e1b1b",
    subdiv: int = 3,
) -> str:
    """Tapered tube (like a thumb, tail, ear, or snout) whose root has NO outline across it!

    Emits a closed fill path + an open G1-smooth stroke path along `L -> round tip -> R`, so the base
    melts seamlessly into the parent palm/head/body without a seam line.
    """
    L, R, _, _, _, r1 = _tube_rails(pts, widths, subdiv=subdiv)
    l_segs = catmull_rom_to_beziers(L, closed=False)
    r_rev = list(reversed(R))
    r_segs = catmull_rom_to_beziers(r_rev, closed=False)

    l_end_prev = L[-2] if len(L) >= 2 else L[0]
    t_l_end = _bezier_end_tangent(l_end_prev, *l_segs[-1], at_end=True) if l_segs else (1.0, 0.0)
    t_r_start = _bezier_end_tangent(r_rev[0], *r_segs[0], at_end=False) if r_segs else (-1.0, 0.0)

    open_d = [f"M{pt_str(L[0])}"]
    for c1, c2, end in l_segs:
        open_d.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")
    if r1 > 0.35:
        open_d.extend(_g1_round_cap_cubics(L[-1], r_rev[0], t_l_end, t_r_start))
    else:
        open_d.append(f"L{pt_str(r_rev[0])}")
    for c1, c2, end in r_segs:
        open_d.append(f"C{pt_str(c1)} {pt_str(c2)} {pt_str(end)}")

    open_str = "".join(open_d)
    closed_str = open_str + "Z"
    return (
        f'<path d="{closed_str}" fill="{fill}"/>'
        f'<path d="{open_str}" fill="none" stroke="{ink}" stroke-width="{fmt(stroke_width)}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def tapered_sliver(
    pts: Sequence[Point],
    max_width: float = 2.0,
    fill: str = "#1e1b1b",
    tip_width: float = 0.28,
    asym: float = 0.5,
) -> str:
    """Signature hand-inked cartoon interior mark: swells to `max_width` and tapers to sharp tips!

    Use for eyebrows (3.6-4.2px), eyelids (2.0px), clothing folds (1.4-1.9px), smiles, hair splits,
    finger splits (1.15px), and glossy white highlight dashes (2.0-2.6px).
    `asym`: peak position along `[0..1]` (0.5 = symmetric swell, 0.35 = teardrop flick).
    """
    clean = _dedupe_points(pts)
    if len(clean) == 2:
        clean = [clean[0], v_lerp(clean[0], clean[1], 0.5), clean[1]]
    elif len(clean) < 2:
        return ""

    # Sample 5 points along smooth spine so width envelope shapes cleanly
    segs = catmull_rom_to_beziers(clean, closed=False)
    sampled = sample_beziers(clean[0], segs, steps_per_seg=max(2, 6 // len(segs)))
    n = len(sampled)
    ws: List[float] = []
    for i in range(n):
        u = i / max(1, n - 1)
        if u <= asym:
            s = math.sin(0.5 * math.pi * (u / max(1e-3, asym)))
        else:
            s = math.cos(0.5 * math.pi * ((u - asym) / max(1e-3, 1.0 - asym)))
        ws.append(tip_width + (max_width - tip_width) * (s ** 0.85))

    d = tapered_limb_path(sampled, ws, cap_start="round", cap_end="round", subdiv=1)
    return f'<path d="{d}" fill="{fill}"/>'


def brush_ribbon(
    key: str,
    pts: Sequence[Point],
    base_width: float = 3.6,
    fill: str = "#1d1a18",
    taper_start: float = 0.22,
    taper_end: float = 0.25,
    pressure_amp: float = 0.34,
    wobble_amp: float = 0.75,
    opacity: float = 1.0,
) -> str:
    """Hand-inked variable-width brush polygon (`stroke` replacement for `ink-brush` cartoon style!).

    Produces organic pressure swell, subtle seeded centerline wander, and tapered nib ends
    using smooth Cubic Beziers — zero uniform clip-art `<path stroke="...">` look!
    """
    rng = seeded_rng(key)
    clean = _dedupe_points(pts)
    if len(clean) == 2:
        clean = [clean[0], v_lerp(clean[0], clean[1], 0.33), v_lerp(clean[0], clean[1], 0.67), clean[1]]
    elif len(clean) < 2:
        return ""

    segs = catmull_rom_to_beziers(clean, closed=False)
    spine = sample_beziers(clean[0], segs, steps_per_seg=2)
    n = len(spine)
    phase = rng.uniform(0.0, math.tau)
    freq = rng.uniform(1.4, 2.8)

    jittered: List[Point] = []
    ws: List[float] = []
    for i, p in enumerate(spine):
        u = i / max(1, n - 1)
        # Smooth organic wander (zero at endpoints if desired, small mid-stroke)
        jx = wobble_amp * math.sin(phase + u * math.tau * 1.3) + rng.uniform(-0.25, 0.25) * wobble_amp
        jy = wobble_amp * math.cos(phase * 0.7 + u * math.tau * 1.1) + rng.uniform(-0.25, 0.25) * wobble_amp
        jittered.append((p[0] + jx, p[1] + jy))

        # Taper envelope + pressure wave
        env = 1.0
        if taper_start > 0 and u < taper_start:
            env *= math.sin(0.5 * math.pi * (u / taper_start))
        if taper_end > 0 and u > (1.0 - taper_end):
            env *= math.sin(0.5 * math.pi * ((1.0 - u) / taper_end))
        wave = 1.0 + pressure_amp * math.sin(phase + u * math.pi * freq)
        w = max(0.38, base_width * (0.2 + 0.8 * env) * wave)
        ws.append(w)

    d = tapered_limb_path(jittered, ws, cap_start="round", cap_end="round", subdiv=1)
    op_attr = f' fill-opacity="{fmt(opacity)}"' if opacity < 0.999 else ""
    return f'<path d="{d}" fill="{fill}"{op_attr}/>'


def brush_outline_broken(
    key: str,
    closed_pts: Sequence[Point],
    base_width: float = 3.8,
    ink: str = "#1d1a18",
    gap_angle_deg: float = -135.0,
    gap_span_deg: float = 22.0,
    overshoot_pts: int = 1,
) -> str:
    """Inks a closed cartoon shape in 2 expressive brush strokes with a lit-side gap & subtle overshoot!

    Prevents the 'traced coloring-book sealed loop' failure mode in hand-drawn cartoon styles.
    """
    clean = _dedupe_points(closed_pts)
    if len(clean) >= 2 and v_dist(clean[0], clean[-1]) <= 0.1:
        clean.pop()
    if len(clean) < 4:
        return brush_ribbon(key, list(clean) + [clean[0]], base_width=base_width, fill=ink)

    cx = sum(p[0] for p in clean) / len(clean)
    cy = sum(p[1] for p in clean) / len(clean)
    segs = catmull_rom_to_beziers(clean, closed=True)
    ring = sample_beziers(clean[0], segs, steps_per_seg=3)
    if v_dist(ring[0], ring[-1]) <= 0.2:
        ring.pop()
    m = len(ring)

    # Find point closest to `gap_angle_deg` (default top-left = -135 deg in SVG y-down)
    target = math.radians(gap_angle_deg)
    best_i = min(
        range(m),
        key=lambda i: abs(((math.atan2(ring[i][1] - cy, ring[i][0] - cx) - target + math.pi) % math.tau) - math.pi),
    )
    # Rotate ring so index 0 sits at center of the lit-side gap
    ordered = ring[best_i:] + ring[:best_i]
    gap_n = max(1, int(round(m * (gap_span_deg / 360.0) * 0.5)))
    split_idx = int(m * 0.56)

    arc1 = ordered[gap_n : split_idx + overshoot_pts]
    arc2 = ordered[max(gap_n, split_idx - overshoot_pts) : m - gap_n]
    out = []
    if len(arc1) >= 3:
        out.append(brush_ribbon(f"{key}-a", arc1, base_width=base_width, fill=ink, wobble_amp=0.55))
    if len(arc2) >= 3:
        out.append(brush_ribbon(f"{key}-b", arc2, base_width=base_width * 0.92, fill=ink, wobble_amp=0.55))
    return "".join(out)


# ---------------------------------------------------------------------------
# SVG Element & Style Builders (Union Outlines, Extrusions, Stickers, Cel-Shade)
# ---------------------------------------------------------------------------

def svg_path(
    d: str,
    fill: str = "none",
    stroke: Optional[str] = None,
    stroke_width: float = W,
    opacity: float = 1.0,
    fill_opacity: float = 1.0,
    dash: Optional[str] = None,
    path_length: Optional[float] = None,
    el_id: Optional[str] = None,
    extra: str = "",
) -> str:
    attrs = []
    if el_id:
        attrs.append(f'id="{escape(el_id)}"')
    attrs.append(f'd="{d}"')
    attrs.append(f'fill="{fill}"')
    if fill_opacity < 0.999:
        attrs.append(f'fill-opacity="{fmt(fill_opacity)}"')
    if stroke and stroke != "none" and stroke_width > 0:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{fmt(stroke_width)}"')
        attrs.append('stroke-linecap="round"')
        attrs.append('stroke-linejoin="round"')
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if path_length is not None:
        attrs.append(f'pathLength="{fmt(path_length)}"')
    if opacity < 0.999:
        attrs.append(f'opacity="{fmt(opacity)}"')
    if extra:
        attrs.append(extra.strip())
    return f"<path {' '.join(attrs)}/>"


def union_outline(
    path_ds: Sequence[str],
    fill: str,
    stroke_width: float = WO,
    ink: str = "#1e1b1b",
    el_id: Optional[str] = None,
) -> str:
    """Wrap multiple touching/overlapping `<path>` shapes in ONE seamless outer ink silhouette!

    Eliminates ugly internal seam lines where sleeves join a torso, legs join hips, or palms join forearms.
    Technique: draw ink silhouettes stroked at `2 * stroke_width` underneath, then clean fills on top.
    """
    gid = f' id="{escape(el_id)}"' if el_id else ""
    under = "".join(
        f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="{fmt(2.0 * stroke_width)}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        for d in path_ds
    )
    over = "".join(f'<path d="{d}" fill="{fill}"/>' for d in path_ds)
    return f"<g{gid}>{under}{over}</g>"


def tube_stroke(
    d: str,
    color: str,
    inner_width: float,
    outline_width: float = W,
    ink: str = "#1e1b1b",
) -> str:
    """Draw a colored cord, cable, glasses bridge, or handle wrapped in an ink outline."""
    return (
        svg_path(d, fill="none", stroke=ink, stroke_width=inner_width + 2.0 * outline_width)
        + svg_path(d, fill="none", stroke=color, stroke_width=inner_width)
    )


def extrude_block(
    d: str,
    fill: str,
    dx: float = 6.0,
    dy: float = 6.0,
    stroke_width: float = 2.8,
    ink: str = "#1f1c4d",
    steps: int = 6,
) -> str:
    """Bold-Pop style solid 3D stepped block extrusion down-right + crisp outlined front face."""
    n = max(2, steps)
    copies = []
    for i in range(1, n + 1):
        tx = dx * i / n
        ty = dy * i / n
        copies.append(f'<path d="{d}" transform="translate({fmt(tx)} {fmt(ty)})"/>')
    back = (
        f'<g fill="{ink}" stroke="{ink}" stroke-width="{fmt(stroke_width)}" '
        f'stroke-linejoin="round" stroke-linecap="round">{"".join(copies)}</g>'
    )
    front = svg_path(d, fill=fill, stroke=ink, stroke_width=stroke_width)
    return back + front


def sticker_wrap(
    silhouette_ds: Sequence[str],
    artwork_svg: str,
    border_width: float = 14.0,
    border_color: str = "#ffffff",
    shadow_offset: Point = (0.0, 5.0),
    shadow_color: str = "#090b14",
    shadow_opacity: float = 0.28,
    el_id: Optional[str] = None,
) -> str:
    """Wrap any multi-path cartoon mascot in a die-cut vinyl sticker border + soft drop plate!"""
    gid = f' id="{escape(el_id)}"' if el_id else ""
    sw = fmt(2.0 * border_width)
    sx, sy = fmt(shadow_offset[0]), fmt(shadow_offset[1])
    shadow = "".join(
        f'<path d="{d}" fill="{shadow_color}" stroke="{shadow_color}" stroke-width="{sw}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        for d in silhouette_ds
    )
    halo = "".join(
        f'<path d="{d}" fill="{border_color}" stroke="{border_color}" stroke-width="{sw}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
        for d in silhouette_ds
    )
    return (
        f"<g{gid}>"
        f'<g transform="translate({sx} {sy})" opacity="{fmt(shadow_opacity)}">{shadow}</g>'
        f"<g>{halo}</g>"
        f"{artwork_svg}"
        f"</g>"
    )


def hatch_fill(
    key: str,
    bbox: Tuple[float, float, float, float],
    angle_deg: float = -52.0,
    spacing: float = 4.2,
    width: float = 1.15,
    ink: str = "#1d1a18",
    opacity: float = 0.85,
    brush: bool = True,
) -> str:
    """Generate diagonal hand-inked hatch lines covering `bbox = (x0, y0, x1, y1)` (clip to target shape!)."""
    rng = seeded_rng(key)
    x0, y0, x1, y1 = bbox
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    diag = 0.55 * math.hypot(x1 - x0, y1 - y0) + 6.0
    rad = math.radians(angle_deg)
    # Direction along hatch stroke and perpendicular stepping vector
    ux, uy = math.cos(rad), math.sin(rad)
    nx, ny = -uy, ux

    lines = []
    t = -diag
    idx = 0
    while t <= diag:
        j_off = rng.uniform(-0.35, 0.35)
        px, py = cx + nx * (t + j_off), cy + ny * (t + j_off)
        a = (px - ux * diag, py - uy * diag)
        b = (px + ux * diag, py + uy * diag)
        if brush:
            lines.append(
                brush_ribbon(
                    f"{key}-h{idx}",
                    [a, v_lerp(a, b, 0.5), b],
                    base_width=width,
                    fill=ink,
                    taper_start=0.12,
                    taper_end=0.12,
                    pressure_amp=0.18,
                    wobble_amp=0.35,
                    opacity=opacity,
                )
            )
        else:
            lines.append(svg_path(f"M{pt_str(a)}L{pt_str(b)}", stroke=ink, stroke_width=width, opacity=opacity))
        t += spacing
        idx += 1
    return f"<g>{''.join(lines)}</g>"


# ---------------------------------------------------------------------------
# Cartoon Scene Builder (Manages Defs, Scoped ID Prefixes, Cel-Shading & Layers)
# ---------------------------------------------------------------------------

@dataclass
class CartoonCanvas:
    """Structured SVG composer enforcing unique ID prefixes, clean `<defs>`, and crisp paint order.

    `profile`:
      - `'standalone'` (default): Full SVG filters (`userSpaceOnUse` Gaussian blurs, tactile clay grain, CSS idle life).
      - `'rive-editor'`: Filter-free & CSS-free hierarchical vector export ready to drag straight into Rive Editor / Figma!
    """

    prefix: str
    width: int = 480
    height: int = 360
    title: str = ""
    profile: str = "standalone"
    defs: List[str] = field(default_factory=list)
    layers: List[str] = field(default_factory=list)
    _clip_counter: int = 0
    _idle_css_enabled: bool = False

    def __post_init__(self) -> None:
        p = self.prefix.strip().rstrip("-")
        if not p:
            raise ValueError("CartoonCanvas requires a short non-empty ID prefix, e.g. 'fox' or 'cat'")
        if self.profile not in ("standalone", "rive-editor"):
            raise ValueError(f"Unknown profile='{self.profile}' (expected 'standalone' or 'rive-editor')")
        self.prefix = p

    def scoped_id(self, name: str) -> str:
        return f"{self.prefix}-{name}"

    def add_def(self, xml: str) -> None:
        self.defs.append(xml)

    def add_clip_path(self, d: str, name: Optional[str] = None) -> str:
        self._clip_counter += 1
        cid = self.scoped_id(name or f"clip-{self._clip_counter}")
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        return cid

    # --- Rive Marketplace 2.5D Gradient, Blur, Subsurface, Rim-Light & Rig Helpers ---

    def add_linear_gradient(
        self,
        name: str,
        stops: Sequence[Tuple[float, str] | Tuple[float, str, float]],
        angle_deg: float = 90.0,
        user_space: Optional[Tuple[float, float, float, float]] = None,
    ) -> str:
        """Register a multi-stop `<linearGradient>` and return its `url(#...)` paint string.

        `angle_deg`: 0 = L->R, 90 = Top->Bottom, 135 = Top-Left -> Bottom-Right.
        `stops`: list of `(offset_0_to_1, hex_color[, opacity])`.
        """
        gid = self.scoped_id(f"grad-{name}")
        stop_xml = []
        for st in stops:
            off, col = st[0], st[1]
            op = st[2] if len(st) >= 3 else 1.0
            op_attr = f' stop-opacity="{fmt(op)}"' if op < 0.999 else ""
            stop_xml.append(f'<stop offset="{fmt(off)}" stop-color="{col}"{op_attr}/>')

        if user_space is not None:
            x1, y1, x2, y2 = user_space
            coords = f'gradientUnits="userSpaceOnUse" x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}"'
        else:
            rad = math.radians(angle_deg)
            x1 = 50.0 - 50.0 * math.cos(rad)
            y1 = 50.0 - 50.0 * math.sin(rad)
            x2 = 50.0 + 50.0 * math.cos(rad)
            y2 = 50.0 + 50.0 * math.sin(rad)
            coords = f'x1="{fmt(x1)}%" y1="{fmt(y1)}%" x2="{fmt(x2)}%" y2="{fmt(y2)}%"'

        self.defs.append(f'<linearGradient id="{gid}" {coords}>{"".join(stop_xml)}</linearGradient>')
        return f"url(#{gid})"

    def add_clay_sphere_gradient(
        self,
        name: str,
        light_hex: str,
        mid_hex: str,
        shadow_hex: str,
        bounce_hex: Optional[str] = None,
        light_xy: Point = (0.34, 0.28),
        radius: float = 0.78,
    ) -> str:
        """Rive *Sobo* / *Owly* 4-stop off-center 3D spherical clay `<radialGradient>`.

        Includes optional 4th `bounce_hex` stop at the grazing shadow rim for plush 3D bounce light!
        """
        gid = self.scoped_id(f"grad-{name}")
        cx, cy = light_xy[0] * 100.0, light_xy[1] * 100.0
        fx, fy = max(8.0, cx - 6.0), max(8.0, cy - 6.0)
        r_pct = radius * 100.0
        stops = [
            f'<stop offset="0" stop-color="{light_hex}"/>',
            f'<stop offset="0.44" stop-color="{mid_hex}"/>',
            f'<stop offset="{0.82 if bounce_hex else 1}" stop-color="{shadow_hex}"/>',
        ]
        if bounce_hex:
            stops.append(f'<stop offset="1" stop-color="{bounce_hex}"/>')
        self.defs.append(
            f'<radialGradient id="{gid}" cx="{fmt(cx)}%" cy="{fmt(cy)}%" r="{fmt(r_pct)}%" '
            f'fx="{fmt(fx)}%" fy="{fmt(fy)}%">{"".join(stops)}</radialGradient>'
        )
        return f"url(#{gid})"

    def add_radial_glow_gradient(
        self,
        name: str,
        core_hex: str,
        mid_hex: str,
        edge_hex: Optional[str] = None,
        core_opacity: float = 1.0,
        mid_opacity: float = 0.42,
    ) -> str:
        """Soft additive-style radial glow gradient (fireflies, spotlights, neon halos — zero filter clipping!)."""
        gid = self.scoped_id(f"grad-{name}")
        e_col = edge_hex or mid_hex
        self.defs.append(
            f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="{core_hex}" stop-opacity="{fmt(core_opacity)}"/>'
            f'<stop offset="0.38" stop-color="{mid_hex}" stop-opacity="{fmt(mid_opacity)}"/>'
            f'<stop offset="1" stop-color="{e_col}" stop-opacity="0"/>'
            f"</radialGradient>"
        )
        return f"url(#{gid})"

    def add_blur_filter(self, name: str, std_dev: float = 6.0) -> Optional[str]:
        """Artboard-wide `userSpaceOnUse` Gaussian blur filter — NEVER clips flat ground shadows or tiny orbs!

        In `profile='rive-editor'`, returns `'__rive_feather__'` sentinel without emitting `<filter>` so downstream
        helpers automatically render pure multi-band vector alpha feathering instead!
        """
        if self.profile == "rive-editor":
            return "__rive_feather__"
        fid = self.scoped_id(f"flt-{name}")
        pad = max(80, int(math.ceil(std_dev * 5)))
        self.defs.append(
            f'<filter id="{fid}" filterUnits="userSpaceOnUse" '
            f'x="{-pad}" y="{-pad}" width="{self.width + 2 * pad}" height="{self.height + 2 * pad}">'
            f'<feGaussianBlur stdDeviation="{fmt(std_dev)}"/>'
            f"</filter>"
        )
        return fid

    def add_clay_grain_filter(
        self,
        name: str = "clay-grain",
        base_freq: float = 0.78,
        octaves: int = 3,
        opacity: float = 0.075,
        seed: int = 7,
    ) -> Optional[str]:
        """Tactile Rive vinyl/clay/plush micro-grain `<feTurbulence>` filter (eliminates sterile airbrush banding!).

        Masked strictly to `SourceGraphic` alpha so transparent or stage backgrounds stay clean.
        Automatically disabled (`None`) when `profile='rive-editor'`.
        """
        if self.profile == "rive-editor":
            return None
        fid = self.scoped_id(f"flt-{name}")
        self.defs.append(
            f'<filter id="{fid}" filterUnits="userSpaceOnUse" x="0" y="0" width="{self.width}" height="{self.height}">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{fmt(base_freq)}" numOctaves="{octaves}" seed="{seed}" result="noise"/>'
            f'<feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 {fmt(opacity)} 0" in="noise" result="mono"/>'
            f'<feComposite operator="in" in="mono" in2="SourceGraphic" result="clipped"/>'
            f'<feBlend mode="overlay" in="SourceGraphic" in2="clipped"/>'
            f"</filter>"
        )
        return fid

    def inner_directional_band(
        self,
        d: str,
        shift: Point,
        color: str,
        opacity: float = 0.5,
        blur_filter_id: Optional[str] = None,
    ) -> str:
        """Compute an automatic inner rim-light OR inner clay shadow on ANY arbitrary `<path d='...'>`!

        Uses an even-odd bounding knockout shifted by `shift = (dx, dy)` inside `d`'s clip-path:
        - `shift = (+2.4, +2.4)` with bright color & `blur=None` -> razor-crisp top-left Rive Rim-Light!
        - `shift = (-7.0, -8.0)` with dark color & `blur_filter_id` -> lush 3D plush inner AO shadow!
        In `profile='rive-editor'`, replaces `<filter>` blur with 4 concentric alpha-feathered vector bands!
        """
        pad = 80.0
        outer_box = f"M{-pad},{-pad}H{self.width + pad}V{self.height + pad}H{-pad}Z"
        if blur_filter_id == "__rive_feather__":
            bands = []
            for mult, w_op in ((0.45, 0.34), (0.80, 0.28), (1.18, 0.22), (1.58, 0.16)):
                bx, by = fmt(shift[0] * mult), fmt(shift[1] * mult)
                b_op = fmt(opacity * w_op * 1.15)
                bands.append(
                    f'<g transform="translate({bx} {by})">'
                    f'<path d="{outer_box}{d}" fill="{color}" fill-rule="evenodd" fill-opacity="{b_op}"/>'
                    f"</g>"
                )
            return "".join(bands)

        flt = f' filter="url(#{blur_filter_id})"' if blur_filter_id else ""
        op = f' fill-opacity="{fmt(opacity)}"' if opacity < 0.999 else ""
        dx, dy = fmt(shift[0]), fmt(shift[1])
        return (
            f'<g transform="translate({dx} {dy})"{flt}>'
            f'<path d="{outer_box}{d}" fill="{color}" fill-rule="evenodd"{op}/>'
            f"</g>"
        )

    def rive_clay_shape(
        self,
        d: str,
        fill_paint: str,
        subsurface_svg: str = "",
        ao_shadow: Optional[Tuple[Point, str, float, Optional[str]]] = None,
        rim_light: Optional[Tuple[Point, str, float, Optional[str]]] = None,
        inner_details_svg: str = "",
        el_id: Optional[str] = None,
    ) -> str:
        """Signature Lineless 2.5D Rive Clay/Plush `<path>` Sculptor (*Sobo*, *Owly*, *Marty*)!

        Layers in strict order:
        1. Base silhouette `d` filled with `fill_paint` (3D radial/linear gradient)
        2. Clipped inside `d`:
           - `subsurface_svg` (blurred coral/peach blush or bounce light blobs)
           - `ao_shadow`: `(shift_xy, color, opacity, blur_filter_id)` soft inner 3D shadow
           - `inner_details_svg` (clipped belly patches, cast limb shadows, stripes)
           - `rim_light`: `(shift_xy, color, opacity, optional_blur_id)` crisp grazing rim highlight!
        """
        gid = f' id="{escape(el_id)}"' if el_id else ""
        parts = [f'<path d="{d}" fill="{fill_paint}"/>']
        clipped = []
        if subsurface_svg:
            clipped.append(subsurface_svg)
        if ao_shadow is not None:
            sh_xy, sh_col, sh_op, sh_blur = ao_shadow
            clipped.append(self.inner_directional_band(d, sh_xy, sh_col, opacity=sh_op, blur_filter_id=sh_blur))
        if inner_details_svg:
            clipped.append(inner_details_svg)
        if rim_light is not None:
            rm_xy, rm_col, rm_op, rm_blur = rim_light
            clipped.append(self.inner_directional_band(d, rm_xy, rm_col, opacity=rm_op, blur_filter_id=rm_blur))

        if clipped:
            cid = self.add_clip_path(d)
            parts.append(f'<g clip-path="url(#{cid})">{"".join(clipped)}</g>')
        return f"<g{gid}>{''.join(parts)}</g>"

    def rive_stage_backdrop(
        self,
        top_color: str,
        bottom_color: str,
        mid_color: Optional[str] = None,
        angle_deg: float = 115.0,
        spotlight_xy: Optional[Point] = (240.0, 175.0),
        spotlight_color: str = "#ffffff",
        spotlight_opacity: float = 0.14,
        spotlight_rx: float = 220.0,
        spotlight_ry: float = 170.0,
    ) -> str:
        """Full-bleed atmospheric Rive Marketplace stage with optional radial spotlight!"""
        stops: List[Tuple[float, str]] = [(0.0, top_color)]
        if mid_color:
            stops.append((0.52, mid_color))
        stops.append((1.0, bottom_color))
        bg_paint = self.add_linear_gradient("stage-bg", stops, angle_deg=angle_deg)
        bg_d = f"M0,0H{self.width}V{self.height}H0Z"
        out = [f'<path id="{self.scoped_id("stage")}" d="{bg_d}" fill="{bg_paint}"/>']
        if spotlight_xy is not None and spotlight_opacity > 0:
            sp_paint = self.add_radial_glow_gradient(
                "stage-spot",
                spotlight_color,
                spotlight_color,
                core_opacity=spotlight_opacity,
                mid_opacity=spotlight_opacity * 0.4,
            )
            sp_d = ellipse_path(spotlight_xy[0], spotlight_xy[1], spotlight_rx, spotlight_ry)
            out.append(f'<path d="{sp_d}" fill="{sp_paint}"/>')
        return "".join(out)

    def rive_contact_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: str = "#090d16",
        opacity: float = 0.42,
        blur_std: float = 7.0,
    ) -> str:
        """Soft feathered elliptical ground contact shadow + tighter core occlusion shadow!

        Automatically switches to pure `<radialGradient>` soft alpha falloff when `profile='rive-editor'`.
        """
        if self.profile == "rive-editor":
            sh_paint = self.add_radial_glow_gradient(
                f"cshadow-{int(cx)}-{int(cy)}",
                color,
                color,
                core_opacity=min(0.88, opacity * 1.35),
                mid_opacity=opacity * 0.62,
            )
            return f'<path d="{ellipse_path(cx, cy, rx * 1.28, ry * 1.42)}" fill="{sh_paint}"/>'
        bf = self.add_blur_filter(f"cshadow-{int(cx)}-{int(cy)}", std_dev=blur_std)
        outer = ellipse_path(cx, cy, rx, ry)
        core = ellipse_path(cx, cy, rx * 0.55, ry * 0.52)
        flt_attr = f' filter="url(#{bf})"' if bf and bf != "__rive_feather__" else ""
        return (
            f"<g{flt_attr}>"
            f'<path d="{outer}" fill="{color}" fill-opacity="{fmt(opacity)}"/>'
            f'<path d="{core}" fill="{color}" fill-opacity="{fmt(min(0.85, opacity * 0.85))}"/>'
            f"</g>"
        )

    def rive_hand_25d(
        self,
        key: str,
        wrist: Point,
        aim_dir: Point,
        hand: str = "right",
        view: str = "back",
        pose: str = "fist",
        size: float = 17.0,
        light_hex: str = "#ffd4c2",
        mid_hex: str = "#eb9e82",
        shadow_hex: str = "#b56254",
        bounce_hex: Optional[str] = None,
        rim_color: Optional[str] = None,
        ao_blur_id: Optional[str] = None,
    ) -> str:
        """Sculpted Lineless 2.5D Hand / Glove / Mitten (`pose='fist'|'open'|'mitten'`) with verified 3D handedness!

        Replaces amateur 'ball hands' with distinct palm/knuckle silhouette, finger-valley AO creases,
        overlapping sculpted 3D thumb casting an AO shadow, and optional Rive grazing rim-light.
        """
        f_u = v_norm(aim_dir)
        ccw_screen = (f_u[1], -f_u[0])
        cw_screen = (-f_u[1], f_u[0])
        need_neg = (hand.lower() == "right" and view.lower() == "back") or (
            hand.lower() == "left" and view.lower() == "palm"
        )
        t_side = ccw_screen if need_neg else cw_screen
        assert verify_handedness(f_u, t_side, hand, view), "Handedness invariant failed"

        def to_w(along: float, across_t: float) -> Point:
            return (
                wrist[0] + f_u[0] * along * size + t_side[0] * across_t * size,
                wrist[1] + f_u[1] * along * size + t_side[1] * across_t * size,
            )

        palm_grad = self.add_clay_sphere_gradient(
            f"hand-{key}", light_hex, mid_hex, shadow_hex, bounce_hex=bounce_hex, light_xy=(0.35, 0.28)
        )
        thumb_grad = self.add_clay_sphere_gradient(
            f"thumb-{key}", light_hex, mid_hex, shadow_hex, bounce_hex=bounce_hex, light_xy=(0.30, 0.25)
        )

        pose_l = pose.lower()
        if pose_l == "open":
            palm_pts = [
                to_w(-0.08, -0.34),
                to_w(0.38, -0.45),
                to_w(0.84, -0.36),
                to_w(0.95, -0.15),
                to_w(1.06, 0.02),
                to_w(0.96, 0.19),
                to_w(0.90, 0.36),
                to_w(0.42, 0.42),
                to_w(-0.08, 0.32),
            ]
            palm_d = smooth_closed_path(palm_pts, tension=0.92)
            thumb_d = tapered_limb_path([to_w(0.26, 0.18), to_w(0.46, 0.48), to_w(0.68, 0.58)], [size * 0.35, size * 0.31, size * 0.26])
            creases = (
                tapered_sliver([to_w(0.92, 0.16), to_w(0.56, 0.13)], max_width=max(1.1, size * 0.075), fill=shadow_hex)
                + tapered_sliver([to_w(0.89, -0.14), to_w(0.55, -0.13)], max_width=max(1.1, size * 0.075), fill=shadow_hex)
            )
        elif pose_l == "mitten":
            palm_pts = [
                to_w(-0.10, -0.36),
                to_w(0.45, -0.46),
                to_w(0.92, -0.26),
                to_w(1.02, 0.04),
                to_w(0.88, 0.34),
                to_w(0.40, 0.42),
                to_w(-0.10, 0.34),
            ]
            palm_d = smooth_closed_path(palm_pts, tension=0.95)
            thumb_d = tapered_limb_path([to_w(0.22, 0.20), to_w(0.46, 0.50), to_w(0.64, 0.54)], [size * 0.38, size * 0.34, size * 0.30])
            creases = ""
        else:
            # Sculpted gripping/relaxed 2.5D fist with knuckle contour
            palm_pts = [
                to_w(-0.12, -0.36),
                to_w(0.36, -0.46),
                to_w(0.74, -0.34),
                to_w(0.82, -0.06),
                to_w(0.80, 0.26),
                to_w(0.44, 0.42),
                to_w(-0.12, 0.34),
            ]
            palm_d = smooth_closed_path(palm_pts, tension=0.92)
            thumb_d = tapered_limb_path([to_w(0.18, 0.24), to_w(0.44, 0.46), to_w(0.62, 0.26)], [size * 0.36, size * 0.33, size * 0.28])
            creases = (
                tapered_sliver([to_w(0.76, 0.12), to_w(0.46, 0.10)], max_width=max(1.0, size * 0.07), fill=shadow_hex)
                + tapered_sliver([to_w(0.76, -0.14), to_w(0.46, -0.14)], max_width=max(1.0, size * 0.07), fill=shadow_hex)
            )

        # Soft cast AO shadow from thumb onto palm
        thumb_cast = f'<g transform="translate({fmt(-t_side[0]*1.8)} {fmt(1.8)})"><path d="{thumb_d}" fill="{shadow_hex}" fill-opacity="0.45"/></g>'
        rim_spec = ((1.8, 1.8), rim_color, 0.85, None) if rim_color else None
        ao_spec = ((-3.2, -3.6), shadow_hex, 0.38, ao_blur_id) if ao_blur_id else None

        palm_svg = self.rive_clay_shape(
            palm_d,
            palm_grad,
            ao_shadow=ao_spec,
            rim_light=rim_spec,
            inner_details_svg=creases + thumb_cast,
        )
        thumb_svg = self.rive_clay_shape(
            thumb_d,
            thumb_grad,
            rim_light=(((1.5, 1.5), rim_color, 0.85, None) if rim_color else None),
        )
        return f'<g id="{self.scoped_id(f"hand-{key}")}">{palm_svg}{thumb_svg}</g>'

    def rive_joystick_group(
        self,
        name: str,
        depth: float,
        children_svg: str,
        foreshorten_x: float = 0.0,
        pivot: Optional[Point] = None,
    ) -> str:
        """Annotate a facial/head/world plane with `data-depth` for 2.5D Faux-3D Joystick head-turn & parallax!

        Recommended head-turn depths:
          - Back hair / ears: `-0.45` (moves opposite to nose!)
          - Head shell: `+0.25`
          - Face mask / cheeks: `+0.65`
          - Eyes / brows: `+1.00` (with `foreshorten_x=0.10` for 3D perspective compression)
          - Nose / beak / muzzle: `+1.35`
        """
        gid = self.scoped_id(name)
        fs_attr = f' data-foreshorten="{fmt(foreshorten_x)}"' if abs(foreshorten_x) > 1e-4 else ""
        pv_attr = ""
        st_attr = ""
        if pivot is not None:
            px, py = fmt(pivot[0]), fmt(pivot[1])
            pv_attr = f' data-pivot="{px},{py}"'
            st_attr = f' style="transform-origin: {px}px {py}px;"'
        return f'<g id="{gid}" data-depth="{fmt(depth)}"{fs_attr}{pv_attr}{st_attr}>{children_svg}</g>'

    def rive_morph_path(
        self,
        name: str,
        states: Dict[str, str],
        initial_state: str,
        fill: str = "none",
        stroke: str = "none",
        stroke_width: float = 0.0,
        stroke_linecap: str = "round",
        stroke_linejoin: str = "round",
        opacity: float = 1.0,
    ) -> str:
        """Emit a topology-matched `<path>` carrying `data-morph-states` JSON for 60fps spring expression morphing!"""
        matched = match_morph_states(states)
        if initial_state not in matched:
            raise ValueError(f"initial_state='{initial_state}' not in states {list(states.keys())}")
        pid = self.scoped_id(name)
        states_json = escape(json.dumps(matched, separators=(",", ":")), {'"': "&quot;"})
        attrs = [f'id="{pid}"', f'd="{matched[initial_state]}"', f'data-morph-states="{states_json}"']
        if fill != "none":
            attrs.append(f'fill="{fill}"')
        if stroke != "none" and stroke_width > 0:
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{fmt(stroke_width)}"')
            attrs.append(f'stroke-linecap="{stroke_linecap}"')
            attrs.append(f'stroke-linejoin="{stroke_linejoin}"')
        if opacity < 0.999:
            attrs.append(f'opacity="{fmt(opacity)}"')
        return f"<path {' '.join(attrs)}/>"

    def enable_idle_life(self) -> None:
        """Enable zero-JS CSS `@keyframes` idle life animations (breathing, blinking, floating, swaying) in `standalone` SVGs."""
        if self.profile == "standalone":
            self._idle_css_enabled = True

    def idle_group(
        self,
        name: str,
        kind: str,
        children_svg: str,
        anchor: Point = (240.0, 300.0),
        duration: float = 3.6,
        delay: float = 0.0,
    ) -> str:
        """Wrap an element in a zero-JS idle life loop (`kind='breathe'|'float'|'sway'|'blink'|'twinkle'`).

        In `profile='rive-editor'`, emits a clean static `<g id='...' data-pivot='...'>` without CSS keyframes.
        """
        gid = self.scoped_id(name)
        ax, ay = fmt(anchor[0]), fmt(anchor[1])
        if self.profile == "rive-editor":
            return f'<g id="{gid}" data-pivot="{ax},{ay}">{children_svg}</g>'
        self.enable_idle_life()
        cls = f"{self.prefix}-idle-{kind}"
        st = (
            f"transform-origin: {ax}px {ay}px; "
            f"animation-duration: {fmt(duration)}s; "
            f"animation-delay: {fmt(delay)}s;"
        )
        return f'<g id="{gid}" class="{cls}" data-pivot="{ax},{ay}" style="{st}">{children_svg}</g>'

    def _build_idle_css(self) -> str:
        p = self.prefix
        return (
            f"@keyframes {p}-kf-breathe {{ 0%, 100% {{ transform: scale(1, 1); }} 50% {{ transform: scale(1.018, 0.982) translateY(0.8px); }} }} "
            f"@keyframes {p}-kf-float {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5.5px); }} }} "
            f"@keyframes {p}-kf-sway {{ 0%, 100% {{ transform: rotate(-2.4deg); }} 50% {{ transform: rotate(2.8deg); }} }} "
            f"@keyframes {p}-kf-blink {{ 0%, 45%, 49%, 100% {{ transform: scaleY(1); }} 47% {{ transform: scaleY(0.08); }} }} "
            f"@keyframes {p}-kf-twinkle {{ 0%, 100% {{ opacity: 0.96; transform: scale(1); }} 50% {{ opacity: 0.45; transform: scale(0.82); }} }} "
            f".{p}-idle-breathe {{ animation: {p}-kf-breathe 3.6s ease-in-out infinite; }} "
            f".{p}-idle-float {{ animation: {p}-kf-float 3.8s ease-in-out infinite; }} "
            f".{p}-idle-sway {{ animation: {p}-kf-sway 3.2s ease-in-out infinite; }} "
            f".{p}-idle-blink {{ animation: {p}-kf-blink 4.2s ease-in-out infinite; }} "
            f".{p}-idle-twinkle {{ animation: {p}-kf-twinkle 2.6s ease-in-out infinite; }} "
            f"@media (prefers-reduced-motion: reduce) {{ [class*='{p}-idle-'] {{ animation: none !important; }} }}"
        )

    def rive_glossy_eye(
        self,
        key: str,
        cx: float,
        cy: float,
        rx: float = 13.0,
        ry: float = 14.5,
        gaze: Point = (1.6, -0.4),
        iris_dark: str = "#161426",
        iris_bounce: str = "#5e4b8b",
        sclera_visible: bool = True,
        socket_shadow: Optional[str] = None,
    ) -> str:
        """Signature Rive *Owly* / *Sobo* 3D Glassy Inset Eye!

        - When `sclera_visible=True` (*Owly* style): soft recessed socket shadow -> 3D spherical white sclera ->
          deep glossy gradient iris/pupil -> lower bounce crescent -> crisp dual specular catchlights!
        - When `sclera_visible=False` (*Sobo* / *StudioRun* style): pure 3D glassy dark bead eye with rich
          lower amber/plum bounce gradient + dual crisp white catchlights + subtle rim socket!
        """
        parts = []
        if socket_shadow:
            parts.append(f'<path d="{ellipse_path(cx, cy + 1.4, rx + 2.2, ry + 2.2)}" fill="{socket_shadow}" fill-opacity="0.45"/>')

        if sclera_visible:
            sc_paint = self.add_clay_sphere_gradient(
                f"sclera-{key}",
                "#ffffff",
                "#f4f6fd",
                "#c7d0ec",
                bounce_hex="#e2e7f8",
                light_xy=(0.38, 0.30),
            )
            parts.append(f'<path d="{ellipse_path(cx, cy, rx, ry)}" fill="{sc_paint}"/>')
            px, py = cx + gaze[0], cy + gaze[1]
            irx, iry = rx * 0.64, ry * 0.64
        else:
            px, py = cx, cy
            irx, iry = rx, ry

        iris_paint = self.add_linear_gradient(
            f"iris-{key}",
            [(0.0, iris_dark), (0.68, iris_dark), (1.0, iris_bounce)],
            angle_deg=85.0,
        )
        parts.append(f'<path d="{ellipse_path(px, py, irx, iry)}" fill="{iris_paint}"/>')
        # Deep velvety pupil center
        parts.append(f'<path d="{ellipse_path(px, py - iry * 0.05, irx * 0.66, iry * 0.66)}" fill="{iris_dark}"/>')
        # Primary upper-left glossy catchlight + tiny lower-right pinpoint catchlight
        parts.append(
            f'<path d="{ellipse_path(px - irx * 0.34, py - iry * 0.34, max(1.8, irx * 0.30), max(1.6, iry * 0.26), rot_deg=-25)}" fill="#ffffff"/>'
        )
        parts.append(
            f'<path d="{ellipse_path(px + irx * 0.34, py + iry * 0.32, max(0.9, irx * 0.13), max(0.9, iry * 0.13))}" fill="#ffffff" fill-opacity="0.92"/>'
        )
        return "".join(parts)

    def cel_shaded_shape(
        self,
        d: str,
        base_fill: str,
        shadow_d: Optional[str] = None,
        shadow_fill: Optional[str] = None,
        shadow_opacity: float = 1.0,
        highlight_svg: str = "",
        stroke_width: float = WO,
        ink: str = "#1e1b1b",
        clip_name: Optional[str] = None,
        el_id: Optional[str] = None,
    ) -> str:
        """Render a base shape + clipped cel-shadow band + interior gloss highlights + crisp outer ink contour!

        Paint order: base fill -> clipped shadow/highlights -> top outline stroke (so shadow edges never cover the ink!).
        """
        gid = f' id="{escape(el_id)}"' if el_id else ""
        parts = [f'<path d="{d}" fill="{base_fill}"/>']
        if shadow_d and shadow_fill:
            cid = self.add_clip_path(d, clip_name)
            op = f' fill-opacity="{fmt(shadow_opacity)}"' if shadow_opacity < 0.999 else ""
            clipped_inner = f'<path d="{shadow_d}" fill="{shadow_fill}"{op}/>{highlight_svg}'
            parts.append(f'<g clip-path="url(#{cid})">{clipped_inner}</g>')
        elif highlight_svg:
            cid = self.add_clip_path(d, clip_name)
            parts.append(f'<g clip-path="url(#{cid})">{highlight_svg}</g>')

        if stroke_width > 0 and ink != "none":
            parts.append(svg_path(d, fill="none", stroke=ink, stroke_width=stroke_width))
        return f"<g{gid}>{''.join(parts)}</g>"

    def slipped_brush_shape(
        self,
        key: str,
        pts: Sequence[Point],
        base_fill: str,
        slip_offset: Point = (-3.0, 2.4),
        shade_fill: Optional[str] = None,
        hatch: bool = False,
        hatch_bbox: Optional[Tuple[float, float, float, float]] = None,
        gloss_pts: Optional[Sequence[Point]] = None,
        brush_width: float = 3.8,
        ink: str = "#1d1a18",
        gap_angle_deg: float = -135.0,
        el_id: Optional[str] = None,
    ) -> str:
        """Complete `ink-brush` cartoon object: slipped marker fill + clipped shade/hatch/gloss + broken brush outline!"""
        gid = f' id="{escape(el_id)}"' if el_id else ""
        slipped_pts = [(p[0] + slip_offset[0], p[1] + slip_offset[1]) for p in pts]
        fill_d = smooth_closed_path(slipped_pts, tension=0.95)
        parts = [f'<path d="{fill_d}" fill="{base_fill}"/>']

        inner_marks = []
        if shade_fill:
            # Soft shadow streak along bottom-right inside the slipped fill
            xs = [p[0] for p in slipped_pts]
            ys = [p[1] for p in slipped_pts]
            cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
            rx, ry = 0.5 * (max(xs) - min(xs)), 0.5 * (max(ys) - min(ys))
            cres = ellipse_path(cx + rx * 0.35, cy + ry * 0.35, rx * 0.95, ry * 0.95)
            # Invert via large box minus lit upper-left circle so bottom-right gets shaded
            lit_cut = ellipse_path(cx - rx * 0.22, cy - ry * 0.24, rx * 0.92, ry * 0.90)
            box = f"M{fmt(min(xs)-20)},{fmt(min(ys)-20)}H{fmt(max(xs)+20)}V{fmt(max(ys)+20)}H{fmt(min(xs)-20)}Z"
            inner_marks.append(f'<path d="{box}{lit_cut}" fill="{shade_fill}" fill-rule="evenodd" fill-opacity="0.35"/>')
        if hatch:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            hb = hatch_bbox or (min(xs) + 0.35 * (max(xs) - min(xs)), min(ys) + 0.25 * (max(ys) - min(ys)), max(xs) + 6, max(ys) + 6)
            inner_marks.append(hatch_fill(f"{key}-hatch", hb, ink=ink, opacity=0.45))
        if gloss_pts:
            inner_marks.append(tapered_sliver(gloss_pts, max_width=3.2, fill="#ffffff"))

        if inner_marks:
            cid = self.add_clip_path(fill_d)
            parts.append(f'<g clip-path="url(#{cid})">{"".join(inner_marks)}</g>')

        parts.append(
            brush_outline_broken(
                key=f"{key}-out",
                closed_pts=pts,
                base_width=brush_width,
                ink=ink,
                gap_angle_deg=gap_angle_deg,
            )
        )
        return f"<g{gid}>{''.join(parts)}</g>"

    def add(self, xml: str) -> None:
        if xml:
            self.layers.append(xml)

    def add_group(
        self,
        name: str,
        children: Iterable[str],
        transform: Optional[str] = None,
        opacity: float = 1.0,
    ) -> None:
        gid = self.scoped_id(name)
        tf = f' transform="{transform}"' if transform else ""
        op = f' opacity="{fmt(opacity)}"' if opacity < 0.999 else ""
        body = "".join(c for c in children if c)
        self.layers.append(f'<g id="{gid}"{tf}{op}>{body}</g>')

    def to_svg(self, style_css: Optional[str] = None) -> str:
        """Serialize final clean SVG document."""
        combined_css = ""
        if self.profile == "standalone":
            parts_css = []
            if self._idle_css_enabled:
                parts_css.append(self._build_idle_css())
            if style_css:
                parts_css.append(style_css)
            combined_css = " ".join(parts_css)

        aria = f' role="img" aria-label="{escape(self.title)}"' if self.title else ' role="img"'
        prof_attr = f' data-profile="{self.profile}"'
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" fill="none"{aria}{prof_attr}>'
        ]
        if self.title:
            out.append(f"  <title>{escape(self.title)}</title>")
        if self.defs or combined_css:
            out.append("  <defs>")
            for d in self.defs:
                out.append(f"    {d}")
            if combined_css:
                out.append(f"    <style>{combined_css}</style>")
            out.append("  </defs>")
        for layer in self.layers:
            out.append(f"  {layer}")
        out.append("</svg>\n")
        return "\n".join(out)


# ---------------------------------------------------------------------------
# High-Appeal Cartoon Anatomy & Decor Components
# ---------------------------------------------------------------------------

def cartoon_eye(
    cx: float,
    cy: float,
    rx: float = 8.0,
    ry: float = 9.5,
    gaze: Point = (1.8, 0.5),
    pupil_scale: float = 0.54,
    ink: str = "#1e1b1b",
    stroke_width: float = WI,
    upper_lid: bool = True,
    eye_shade: Optional[str] = None,
) -> str:
    """Expressive cartoon eye with sclera, optional lower-right shade crescent, gaze-offset pupil,
    dual specular highlights (primary + secondary glint), and tapered upper-lid lash sliver!
    """
    sclera_d = ellipse_path(cx, cy, rx, ry)
    parts = [f'<path d="{sclera_d}" fill="#ffffff"/>']
    if eye_shade:
        # Subtle lower crescent shade inside eye white
        parts.append(
            f'<path d="M{fmt(cx - rx * 0.75)},{fmt(cy + ry * 0.35)}'
            f'Q{fmt(cx)},{fmt(cy + ry * 1.02)} {fmt(cx + rx * 0.82)},{fmt(cy + ry * 0.2)}'
            f'A{fmt(rx)},{fmt(ry)} 0 0 1 {fmt(cx - rx * 0.75)},{fmt(cy + ry * 0.35)}Z" '
            f'fill="{eye_shade}" fill-opacity="0.55"/>'
        )
    if stroke_width > 0:
        parts.append(svg_path(sclera_d, fill="none", stroke=ink, stroke_width=stroke_width))

    px = cx + gaze[0]
    py = cy + gaze[1]
    prx = rx * pupil_scale
    pry = ry * pupil_scale
    parts.append(f'<path d="{ellipse_path(px, py, prx, pry)}" fill="{ink}"/>')
    # Primary upper-left/right specular dot + tiny secondary opposite glint (instant life!)
    parts.append(f'<path d="{ellipse_path(px - prx * 0.32, py - pry * 0.34, max(1.2, prx * 0.32), max(1.2, pry * 0.32))}" fill="#ffffff"/>')
    parts.append(f'<path d="{ellipse_path(px + prx * 0.34, py + pry * 0.32, max(0.65, prx * 0.16), max(0.65, pry * 0.16))}" fill="#ffffff"/>')

    if upper_lid:
        lid_pts = [
            (cx - rx - 0.8, cy - ry * 0.18),
            (cx - rx * 0.1, cy - ry - 0.6),
            (cx + rx + 0.8, cy - ry * 0.28),
        ]
        parts.append(tapered_sliver(lid_pts, max_width=max(1.8, stroke_width * 1.35), fill=ink))
    return "".join(parts)


def cartoon_mouth(
    cx: float,
    cy: float,
    width: float = 16.0,
    height: float = 10.0,
    expression: str = "happy_open",
    mouth_fill: str = "#7d1922",
    tongue_fill: str = "#f07b80",
    ink: str = "#1e1b1b",
    stroke_width: float = 1.8,
) -> str:
    """High-appeal cartoon mouths (`happy_open`, `grin_teeth`, `cat_w`, `smile`, `surprised_o`)."""
    hw = 0.5 * width
    if expression == "smile":
        pts = [(cx - hw, cy - 1.2), (cx, cy + height * 0.48), (cx + hw, cy - 1.6)]
        return tapered_sliver(pts, max_width=stroke_width * 1.25, fill=ink)
    if expression == "cat_w":
        d = (
            f"M{fmt(cx - hw)},{fmt(cy - 0.5)}"
            f"C{fmt(cx - hw * 0.65)},{fmt(cy + height * 0.55)} {fmt(cx - hw * 0.15)},{fmt(cy + height * 0.45)} {fmt(cx)},{fmt(cy - 0.8)}"
            f"C{fmt(cx + hw * 0.15)},{fmt(cy + height * 0.45)} {fmt(cx + hw * 0.65)},{fmt(cy + height * 0.55)} {fmt(cx + hw)},{fmt(cy - 0.5)}"
        )
        return svg_path(d, fill="none", stroke=ink, stroke_width=stroke_width)
    if expression == "surprised_o":
        d = ellipse_path(cx, cy + height * 0.25, width * 0.32, height * 0.48)
        t_d = ellipse_path(cx, cy + height * 0.52, width * 0.20, height * 0.18)
        return f'<path d="{d}" fill="{mouth_fill}"/><path d="{t_d}" fill="{tongue_fill}"/>' + svg_path(d, fill="none", stroke=ink, stroke_width=stroke_width)

    # Default: `happy_open` or `grin_teeth` (D-shaped joyful open mouth with clipped tongue!)
    d = (
        f"M{fmt(cx - hw)},{fmt(cy)}"
        f"C{fmt(cx - hw * 0.35)},{fmt(cy + 1.4)} {fmt(cx + hw * 0.35)},{fmt(cy + 1.2)} {fmt(cx + hw)},{fmt(cy - 0.4)}"
        f"C{fmt(cx + hw * 0.95)},{fmt(cy + height * 0.78)} {fmt(cx + hw * 0.45)},{fmt(cy + height)} {fmt(cx)},{fmt(cy + height)}"
        f"C{fmt(cx - hw * 0.45)},{fmt(cy + height)} {fmt(cx - hw * 0.95)},{fmt(cy + height * 0.78)} {fmt(cx - hw)},{fmt(cy)}Z"
    )
    parts = [f'<path d="{d}" fill="{mouth_fill}"/>']
    if expression == "grin_teeth":
        td = (
            f"M{fmt(cx - hw * 0.88)},{fmt(cy + 0.6)}"
            f"C{fmt(cx - hw * 0.3)},{fmt(cy + 1.7)} {fmt(cx + hw * 0.3)},{fmt(cy + 1.6)} {fmt(cx + hw * 0.88)},{fmt(cy + 0.3)}"
            f"L{fmt(cx + hw * 0.82)},{fmt(cy + height * 0.34)}"
            f"C{fmt(cx + hw * 0.3)},{fmt(cy + height * 0.42)} {fmt(cx - hw * 0.3)},{fmt(cy + height * 0.42)} {fmt(cx - hw * 0.82)},{fmt(cy + height * 0.34)}Z"
        )
        parts.append(f'<path d="{td}" fill="#ffffff"/>')
    tongue_d = (
        f"M{fmt(cx - hw * 0.56)},{fmt(cy + height * 0.76)}"
        f"C{fmt(cx - hw * 0.25)},{fmt(cy + height * 0.46)} {fmt(cx + hw * 0.28)},{fmt(cy + height * 0.46)} {fmt(cx + hw * 0.56)},{fmt(cy + height * 0.76)}"
        f"C{fmt(cx + hw * 0.36)},{fmt(cy + height * 0.96)} {fmt(cx + hw * 0.18)},{fmt(cy + height * 0.98)} {fmt(cx)},{fmt(cy + height * 0.98)}"
        f"C{fmt(cx - hw * 0.18)},{fmt(cy + height * 0.98)} {fmt(cx - hw * 0.36)},{fmt(cy + height * 0.96)} {fmt(cx - hw * 0.56)},{fmt(cy + height * 0.76)}Z"
    )
    parts.append(f'<path d="{tongue_d}" fill="{tongue_fill}"/>')
    parts.append(svg_path(d, fill="none", stroke=ink, stroke_width=stroke_width))
    return "".join(parts)


def verify_handedness(finger_dir: Point, thumb_dir: Point, hand: str, view: str) -> bool:
    """Verify thumb placement against the strict 3D anatomical handedness table!

    In SVG screen coordinates (`x` right, `y` down):
      cross = fx * ty - fy * tx
      cross > 0 means `thumb_dir` is 90-deg CLOCKWISE from `finger_dir` on screen.
      cross < 0 means `thumb_dir` is 90-deg COUNTER-CLOCKWISE from `finger_dir` on screen.

    Let's check Fingers pointing UP (`f = (0, -1)`):
      - Thumb on screen LEFT (`t = (-1, 0)`): `cross = 0*0 - (-1)*(-1) = -1 < 0` (CCW on screen).
        Anatomically: Right hand BACK view OR Left hand PALM view!
      - Thumb on screen RIGHT (`t = (+1, 0)`): `cross = 0*0 - (-1)*(+1) = +1 > 0` (CW on screen).
        Anatomically: Right hand PALM view OR Left hand BACK view!
    """
    f_u = v_norm(finger_dir)
    t_u = v_norm(thumb_dir)
    cross = f_u[0] * t_u[1] - f_u[1] * t_u[0]
    hand_l = hand.lower()
    view_l = view.lower()
    if (hand_l == "right" and view_l == "back") or (hand_l == "left" and view_l == "palm"):
        return cross < 0
    if (hand_l == "right" and view_l == "palm") or (hand_l == "left" and view_l == "back"):
        return cross > 0
    raise ValueError(f"Unknown hand='{hand}' or view='{view}' (use left|right and palm|back)")


def cartoon_paw_or_hand(
    wrist: Point,
    aim_dir: Point,
    hand: str = "right",
    view: str = "back",
    size: float = 18.0,
    fill: str = "#fbd2c0",
    shade: str = "#e39c86",
    ink: str = "#1e1b1b",
    stroke_width: float = W,
    proof: bool = False,
) -> str:
    """Anatomically handed waving/open cartoon hand or mascot paw!

    Automatically places the open-root thumb on the exact anatomically required side of `aim_dir`,
    draws a rounded palm + scalloped 3-finger cartoon band with tapered finger splits,
    and supports `proof=True` (paints thumb `#ff1744` & index side `#2979ff` for 6x zoom audit).
    """
    f_u = v_norm(aim_dir)
    # Determine required screen normal for thumb side
    # cross = fx*ty - fy*tx: (-fy, fx) has cross = -fx^2 - fy^2 = -1 (<0); (fy, -fx) has cross = +1 (>0)
    ccw_screen = (f_u[1], -f_u[0])  # Wait: fx*( -fx ) - fy*( fy ) = -1 < 0 -> screen-left when f=(0,-1)!
    cw_screen = (-f_u[1], f_u[0])   # fx*( fx ) - fy*( -fy ) = +1 > 0 -> screen-right when f=(0,-1)!

    need_neg = (hand.lower() == "right" and view.lower() == "back") or (
        hand.lower() == "left" and view.lower() == "palm"
    )
    t_side = ccw_screen if need_neg else cw_screen
    assert verify_handedness(f_u, t_side, hand, view), "Handedness invariant failed"

    def to_world(along: float, across_thumb: float) -> Point:
        return (
            wrist[0] + f_u[0] * along * size + t_side[0] * across_thumb * size,
            wrist[1] + f_u[1] * along * size + t_side[1] * across_thumb * size,
        )

    # Rounded palm + 3-finger cartoon silhouette (index on +across_thumb side, middle tallest, pinky shortest)
    palm_pts = [
        to_world(0.0, -0.34),
        to_world(0.38, -0.44),
        to_world(0.82, -0.36),   # pinky outer tip
        to_world(0.98, -0.14),   # pinky-middle valley
        to_world(1.08, 0.02),    # middle finger peak
        to_world(0.98, 0.18),    # middle-index valley
        to_world(0.92, 0.36),    # index tip
        to_world(0.45, 0.42),    # index base / thumb web
        to_world(0.0, 0.32),
    ]
    hand_d = smooth_closed_path(palm_pts, tension=0.9)
    parts = [svg_path(hand_d, fill=fill, stroke=ink, stroke_width=stroke_width)]

    if proof:
        idx_dot = ellipse_path(*to_world(0.82, 0.26), size * 0.13, size * 0.13)
        parts.append(f'<path d="{idx_dot}" fill="#2979ff"/>')

    # Two tapered finger-separation slivers running inward from finger valleys
    parts.append(tapered_sliver([to_world(0.94, 0.15), to_world(0.62, 0.13)], max_width=1.25, fill=ink))
    parts.append(tapered_sliver([to_world(0.91, -0.13), to_world(0.60, -0.13)], max_width=1.25, fill=ink))

    if view.lower() == "palm":
        parts.append(tapered_sliver([to_world(0.38, -0.22), to_world(0.44, 0.04), to_world(0.36, 0.22)], max_width=1.15, fill=shade))

    # Open-root thumb growing seamlessly out of the radial (+t_side) palm!
    thumb_pts = [
        to_world(0.32, 0.16),
        to_world(0.48, 0.48),
        to_world(0.68, 0.58),
    ]
    thumb_fill = "#ff1744" if proof else fill
    parts.append(
        open_root_tube(
            thumb_pts,
            [size * 0.34, size * 0.30, size * 0.25],
            fill=thumb_fill,
            stroke_width=stroke_width * 0.9,
            ink=ink,
        )
    )
    return "".join(parts)


def pinless_capsule_path(p_a: Point, p_b: Point, r_a: float, r_b: float) -> str:
    """Exact Rive / JcToon Pinless Bone-Rig Capsule `<path>` between joint `p_a` and joint `p_b`!

    Constructs the exact analytic outer tangents between circle `(p_a, r_a)` and circle `(p_b, r_b)`
    joined by circular arcs centered at `p_a` and `p_b` (0.00 deg G1 tangent continuity!).
    Because both ends are exact circles centered on the joints, rotating a child limb around `p_b`
    NEVER opens an elbow/knee notch or gap!
    """
    d = v_dist(p_a, p_b)
    if d <= abs(r_a - r_b) + 0.05:
        return ellipse_path(p_a[0], p_a[1], r_a, r_a) if r_a >= r_b else ellipse_path(p_b[0], p_b[1], r_b, r_b)

    u = v_unit(p_a, p_b)
    n = v_perp(u)  # (-uy, ux): +90 deg clockwise on SVG screen
    c = max(-0.999, min(0.999, (r_a - r_b) / d))
    s = math.sqrt(max(0.0, 1.0 - c * c))

    nu_l = (c * u[0] + s * n[0], c * u[1] + s * n[1])
    nu_r = (c * u[0] - s * n[0], c * u[1] - s * n[1])

    a_l = (p_a[0] + r_a * nu_l[0], p_a[1] + r_a * nu_l[1])
    a_r = (p_a[0] + r_a * nu_r[0], p_a[1] + r_a * nu_r[1])
    b_l = (p_b[0] + r_b * nu_l[0], p_b[1] + r_b * nu_l[1])
    b_r = (p_b[0] + r_b * nu_r[0], p_b[1] + r_b * nu_r[1])

    large_b = 1 if c < -1e-6 else 0
    large_a = 1 if c > 1e-6 else 0

    return (
        f"M{pt_str(a_l)}"
        f"L{pt_str(b_l)}"
        f"A{fmt(r_b)},{fmt(r_b)} 0 {large_b} 0 {pt_str(b_r)}"
        f"L{pt_str(a_r)}"
        f"A{fmt(r_a)},{fmt(r_a)} 0 {large_a} 0 {pt_str(a_l)}Z"
    )


def rive_rig_bone_group(
    bone_id: str,
    pivot: Point,
    children_svg: str,
    extra_style: str = "",
    bone_states: Optional[Dict[str, Dict[str, float]]] = None,
) -> str:
    """Wrap a Rive-ready rig bone (limb, head, wing, ear) with explicit joint pivot metadata, CSS origin & optional state poses!

    `bone_states`: optional dict like `{"chill": {"rot": 0}, "stoked": {"rot": -24, "ty": -3}}` driven by `compile_rive_stage.py`.
    """
    px, py = fmt(pivot[0]), fmt(pivot[1])
    st = f"transform-origin: {px}px {py}px; {extra_style}".strip()
    bs_attr = ""
    if bone_states:
        bs_json = escape(json.dumps(bone_states, separators=(",", ":")), {'"': "&quot;"})
        bs_attr = f' data-bone-states="{bs_json}"'
    return f'<g id="{escape(bone_id)}" data-pivot="{px},{py}"{bs_attr} style="{st}">{children_svg}</g>'


# ---------------------------------------------------------------------------
# Cartoon Decor & Comic Accents (Sparkles, Motion Ticks, Speech Bubbles, Stars)
# ---------------------------------------------------------------------------

def sparkle_four_point(cx: float, cy: float, r_outer: float = 11.0, r_inner: float = 3.0, fill: str = "#ffd447", ink: Optional[str] = "#1e1b1b", stroke_width: float = 1.6) -> str:
    """Crisp curved 4-point cartoon star / sparkle (`Q` quadratic inward arcs)."""
    d = (
        f"M{fmt(cx)},{fmt(cy - r_outer)}"
        f"Q{fmt(cx + r_inner * 0.4)},{fmt(cy - r_inner * 0.4)} {fmt(cx + r_outer)},{fmt(cy)}"
        f"Q{fmt(cx + r_inner * 0.4)},{fmt(cy + r_inner * 0.4)} {fmt(cx)},{fmt(cy + r_outer)}"
        f"Q{fmt(cx - r_inner * 0.4)},{fmt(cy + r_inner * 0.4)} {fmt(cx - r_outer)},{fmt(cy)}"
        f"Q{fmt(cx - r_inner * 0.4)},{fmt(cy - r_inner * 0.4)} {fmt(cx)},{fmt(cy - r_outer)}Z"
    )
    return svg_path(d, fill=fill, stroke=ink, stroke_width=stroke_width if ink else 0)


def sparkle_plus_cluster(x: float, y: float, ink: str = "#1e1b1b") -> str:
    """Signature outlined-cartoon '+' sparkle trio (1 large + 2 offset mini crosses) in empty corner space."""
    def plus(px: float, py: float, s: float, sw: float) -> str:
        return svg_path(f"M{fmt(px - s)},{fmt(py)}H{fmt(px + s)}M{fmt(px)},{fmt(py - s)}V{fmt(py + s)}", stroke=ink, stroke_width=sw)

    return plus(x, y, 8.0, 2.0) + plus(x + 16.0, y - 12.0, 3.5, 1.6) + plus(x + 14.0, y + 13.0, 2.8, 1.5)


def emphasis_ticks(cx: float, cy: float, angle_deg: float = -45.0, radius: float = 16.0, length: float = 8.0, spread_deg: float = 26.0, fill: str = "#1e1b1b") -> str:
    """3 tapered comic action/excitement ticks fanned out from an action or head focal point."""
    out = []
    for delta in (-spread_deg, 0.0, spread_deg):
        rad = math.radians(angle_deg + delta)
        p0 = (cx + math.cos(rad) * radius, cy + math.sin(rad) * radius)
        p1 = (cx + math.cos(rad) * (radius + length), cy + math.sin(rad) * (radius + length))
        out.append(tapered_sliver([p0, p1], max_width=2.1, fill=fill, asym=0.35))
    return "".join(out)


def speech_bubble_path(
    x: float,
    y: float,
    w: float,
    h: float,
    rx: float = 14.0,
    tail_base_x: Optional[float] = None,
    tail_tip: Optional[Point] = None,
    tail_width: float = 14.0,
) -> str:
    """Single unified `<path>` rounded speech bubble with seamless bottom tail (no overlapping seam!)."""
    r = min(rx, w * 0.45, h * 0.45)
    k = 0.55228475 * r
    bx = tail_base_x if tail_base_x is not None else (x + w * 0.34)
    bx = max(x + r + tail_width * 0.6, min(x + w - r - tail_width * 0.6, bx))
    tip = tail_tip if tail_tip is not None else (bx - 8.0, y + h + 16.0)
    hw = 0.5 * tail_width

    return (
        f"M{fmt(x + r)},{fmt(y)}"
        f"L{fmt(x + w - r)},{fmt(y)}"
        f"C{fmt(x + w - r + k)},{fmt(y)} {fmt(x + w)},{fmt(y + r - k)} {fmt(x + w)},{fmt(y + r)}"
        f"L{fmt(x + w)},{fmt(y + h - r)}"
        f"C{fmt(x + w)},{fmt(y + h - r + k)} {fmt(x + w - r + k)},{fmt(y + h)} {fmt(x + w - r)},{fmt(y + h)}"
        f"L{fmt(bx + hw)},{fmt(y + h)}"
        f"Q{fmt(bx + hw * 0.4)},{fmt(y + h + (tip[1] - (y + h)) * 0.65)} {pt_str(tip)}"
        f"Q{fmt(bx - hw * 0.25)},{fmt(y + h + (tip[1] - (y + h)) * 0.5)} {fmt(bx - hw)},{fmt(y + h)}"
        f"L{fmt(x + r)},{fmt(y + h)}"
        f"C{fmt(x + r - k)},{fmt(y + h)} {fmt(x)},{fmt(y + h - r + k)} {fmt(x)},{fmt(y + h - r)}"
        f"L{fmt(x)},{fmt(y + r)}"
        f"C{fmt(x)},{fmt(y + r - k)} {fmt(x + r - k)},{fmt(y)} {fmt(x + r)},{fmt(y)}Z"
    )


# ---------------------------------------------------------------------------
# CLI Self-Test
# ---------------------------------------------------------------------------

def _run_self_test(out_svg: Path, proof: bool = False) -> None:
    pal = PALETTES["outlined-cartoon"]
    cv = CartoonCanvas(prefix="test", width=480, height=360, title="Cartoon Path Kit Self-Test")

    # Shoulder -> IK elbow -> waving hand
    sh = (195.0, 210.0)
    wr = (135.0, 155.0)
    el = ik_natural_elbow(sh, wr, 42.0, 40.0)
    torso_d = smooth_closed_path([(190, 190), (285, 190), (295, 290), (180, 290)], tension=0.85)
    sleeve_d = tapered_limb_path([sh, el, wr], [26, 22, 16])

    cv.add(union_outline([torso_d, sleeve_d], fill=pal["primary"], stroke_width=WO, ink=pal["ink"], el_id="test-torso"))
    cv.add(
        cartoon_paw_or_hand(
            wrist=wr,
            aim_dir=v_unit(el, wr),
            hand="right",
            view="palm",
            size=22.0,
            ink=pal["ink"],
            proof=proof,
        )
    )
    head_d = ellipse_path(238, 132, 46, 42)
    shadow_d = "M255,88 C295,112 292,165 235,176 L295,180 L295,85 Z"
    cv.add(
        cv.cel_shaded_shape(
            head_d,
            base_fill=SKIN_TONES["peach"]["base"],
            shadow_d=shadow_d,
            shadow_fill=SKIN_TONES["peach"]["shade"],
            shadow_opacity=0.45,
            stroke_width=WO,
            ink=pal["ink"],
        )
    )
    cv.add(cartoon_eye(222, 128, 7.5, 9.0, gaze=(2.0, 0.2), ink=pal["ink"]))
    cv.add(cartoon_eye(254, 128, 7.0, 8.6, gaze=(1.8, 0.2), ink=pal["ink"]))
    cv.add(tapered_sliver([(212, 112), (222, 108), (231, 112)], max_width=3.8, fill=pal["ink"]))
    cv.add(tapered_sliver([(245, 112), (254, 108), (263, 112)], max_width=3.6, fill=pal["ink"]))
    cv.add(cartoon_mouth(238, 148, 18, 10, expression="happy_open", ink=pal["ink"]))
    cv.add(sparkle_plus_cluster(370, 78, ink=pal["ink"]))
    out_svg.write_text(cv.to_svg(), encoding="utf-8")
    print(f"OK: wrote {out_svg} ({out_svg.stat().st_size} bytes)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Cartoon Path Kit self-test utility")
    ap.add_argument("--self-test", type=Path, help="Output path for self-test SVG")
    ap.add_argument("--proof", action="store_true", help="Color thumb red and index blue for handedness audit")
    args = ap.parse_args()
    if args.self_test:
        _run_self_test(args.self_test, proof=args.proof)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
