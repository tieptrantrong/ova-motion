#!/usr/bin/env python3
"""Geometry & Cartoon Craft Auditor for SVG `<path>` artwork (Zero third-party dependencies).

Detects visual and vector defects that XML validators miss:
- `malformed-path`   : Invalid SVG `d` command syntax or non-finite coordinates
- `near-kink`        : Almost-tangent curve join (3.5..22 deg angle jump -> visible bump/dent)
- `faceted-curve`    : Curve faked with >=7 consecutive short `L` polyline segments instead of `C`/`Q`/`A`
- `pixel-staircase`  : Alternating orthogonal `H`/`V`/`L` steps from raw bitmap tracing
- `overshoot-handle` : Cubic Bezier handle > 1.8x chord length (causes hidden loops/spikes)
- `pure-black-ink`   : Harsh `#000000` / `black` instead of warm cartoon ink (`#1e1b1b`) or navy (`#1f1c4d`)
- `embedded-raster`  : `<image>` bitmap smuggled inside a vector SVG deliverable
- `unprefixed-id`    : `<defs>` / `<clipPath>` / `<filter>` IDs missing scoped prefix (breaks multi-SVG pages)
- `draw-on-contract` : Missing `pathLength` or semantic `id` in `--mode draw-on`

Contrast & composition pass (transform-aware, resolves gradients, inherited styles and `<use>`):
- `illegible-text` / `low-contrast-text` : `<text>` below WCAG 2.x (4.5:1 body, 3:1 large; < 2:1 is an error)
                       measured against its real backdrop shape, or light AND dark UI when transparent
- `subject-bg-blend` : An outer silhouette part (fill or outline) < 1.18:1 against the stage behind it
- `surface-dropout`  : Transparent export whose outer silhouette vanishes on the light or dark UI surface
- `flat-values`      : Subject luminance range (p8..p92) < 1.9:1 — forms will not read in grayscale
- `palette-sprawl`   : > 56 quantized colours (no cohesive ramp)
- `margin-bleed`     : Subject bbox inside the 3% safe margin (stage planes are excluded automatically)
- `offcanvas-clip`   : Subject layers cut off by the viewBox
- `subject-too-small`: Subject spans < 30% of the card along its dominant dimension
- `off-balance`      : Area-weighted visual centroid > 15% off center (x) or outside -18%..+15% (y)
Overlay UI (`*-hud`, `*-ui`, `*-badge`, `*-pill`, `*-label`, `*-state-machine-ui`) and free `<text>` are
checked for text contrast but excluded from silhouette, bbox and balance. Stage planes are detected from full-bleed geometry, horizon bands and ids such as `*-bg`, `*-stage`,
`*-sky`, `*-ground`, `*-god-rays`; scenes whose subject fills the card skip the margin/balance rules.

Also generates `--xray <out.svg>`: Bezier handles & anchors, defect rings, rule-of-thirds guides,
subject bbox (magenta), visual centroid and orange boxes around contrast failures.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

Point = Tuple[float, float]

NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
CMD_PARAMS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
PURE_BLACKS = {"#000", "#000000", "black", "rgb(0,0,0)", "rgb(0, 0, 0)"}


class PathParseError(ValueError):
    pass


def local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def tokenize_path(d: str) -> List[Tuple[str, List[float]]]:
    """RFC-compliant SVG `<path>` tokenizer supporting packed arc flags & implicit repeated commands."""
    tokens: List[Tuple[str, List[float]]] = []
    i, n = 0, len(d)
    cmd: Optional[str] = None

    while True:
        while i < n and (d[i].isspace() or d[i] == ","):
            i += 1
        if i >= n:
            break
        if d[i].isalpha():
            cmd = d[i]
            if cmd.upper() not in CMD_PARAMS:
                raise PathParseError(f"Unknown path command '{cmd}' at offset {i}")
            i += 1
            if cmd.upper() == "Z":
                tokens.append((cmd, []))
                continue
        elif cmd is None:
            raise PathParseError("Path data must begin with a command letter")
        elif cmd.upper() == "Z":
            raise PathParseError(f"Unexpected coordinate after Z at offset {i}")

        count = CMD_PARAMS[cmd.upper()]
        args: List[float] = []
        for k in range(count):
            while i < n and (d[i].isspace() or d[i] == ","):
                i += 1
            if cmd.upper() == "A" and k in (3, 4):
                if i < n and d[i] in "01":
                    args.append(float(d[i]))
                    i += 1
                    continue
                raise PathParseError(f"Arc flag must be 0 or 1 at offset {i}")
            m = NUMBER_RE.match(d, i)
            if not m:
                raise PathParseError(f"Expected {count} numbers for '{cmd}' at offset {i}")
            val = float(m.group(0))
            if not math.isfinite(val):
                raise PathParseError(f"Non-finite number in '{cmd}' at offset {i}")
            args.append(val)
            i = m.end()

        tokens.append((cmd, args))
        if cmd == "M":
            cmd = "L"
        elif cmd == "m":
            cmd = "l"
    return tokens


def arc_to_cubics(p0: Point, rx: float, ry: float, phi_deg: float, large: float, sweep: float, p1: Point) -> List[Tuple[Point, Point, Point, Point]]:
    """Convert endpoint SVG Arc into 1..4 exact Cubic Bezier segments `(start, c1, c2, end)`."""
    if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1e-7:
        return []
    rx, ry = abs(rx), abs(ry)
    if rx < 1e-7 or ry < 1e-7:
        c1 = (p0[0] + (p1[0] - p0[0]) / 3.0, p0[1] + (p1[1] - p0[1]) / 3.0)
        c2 = (p0[0] + 2.0 * (p1[0] - p0[0]) / 3.0, p0[1] + 2.0 * (p1[1] - p0[1]) / 3.0)
        return [(p0, c1, c2, p1)]

    phi = math.radians(phi_deg % 360.0)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = 0.5 * (p0[0] - p1[0]), 0.5 * (p0[1] - p1[1])
    x1 = cp * dx + sp * dy
    y1 = -sp * dx + cp * dy
    lam = (x1 * x1) / (rx * rx) + (y1 * y1) / (ry * ry)
    if lam > 1.0:
        s = math.sqrt(lam)
        rx, ry = rx * s, ry * s

    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    coef = math.sqrt(max(0.0, num / den)) if den > 1e-12 else 0.0
    if bool(int(large)) == bool(int(sweep)):
        coef = -coef
    cxp = coef * rx * y1 / ry
    cyp = -coef * ry * x1 / rx
    cx = cp * cxp - sp * cyp + 0.5 * (p0[0] + p1[0])
    cy = sp * cxp + cp * cyp + 0.5 * (p0[1] + p1[1])

    def vec_ang(ux: float, uy: float, vx: float, vy: float) -> float:
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)

    t1 = vec_ang(1.0, 0.0, (x1 - cxp) / rx, (y1 - cyp) / ry)
    dt = vec_ang((x1 - cxp) / rx, (y1 - cyp) / ry, (-x1 - cxp) / rx, (-y1 - cyp) / ry)
    if not int(sweep) and dt > 0:
        dt -= math.tau
    elif int(sweep) and dt < 0:
        dt += math.tau

    pieces = max(1, int(math.ceil(abs(dt) / (0.5 * math.pi) - 1e-9)))
    step = dt / pieces
    k = (4.0 / 3.0) * math.tan(0.25 * step)

    def pt_at(t: float) -> Point:
        px, py = rx * math.cos(t), ry * math.sin(t)
        return (cp * px - sp * py + cx, sp * px + cp * py + cy)

    def deriv_at(t: float) -> Point:
        px, py = -rx * math.sin(t), ry * math.cos(t)
        return (cp * px - sp * py, sp * px + cp * py)

    out: List[Tuple[Point, Point, Point, Point]] = []
    cur = p0
    for idx in range(pieces):
        a, b = t1 + idx * step, t1 + (idx + 1) * step
        nxt = p1 if idx == pieces - 1 else pt_at(b)
        da, db = deriv_at(a), deriv_at(b)
        c1 = (cur[0] + k * da[0], cur[1] + k * da[1])
        c2 = (nxt[0] - k * db[0], nxt[1] - k * db[1])
        out.append((cur, c1, c2, nxt))
        cur = nxt
    return out


@dataclass
class Segment:
    kind: str  # 'L', 'C', 'Q', 'A'
    p0: Point
    p1: Point
    c1: Optional[Point] = None
    c2: Optional[Point] = None
    closed_join: bool = False

    def chord(self) -> float:
        return math.hypot(self.p1[0] - self.p0[0], self.p1[1] - self.p0[1])

    def start_tangent(self) -> Optional[Point]:
        candidates = []
        if self.c1 is not None:
            candidates.append((self.c1[0] - self.p0[0], self.c1[1] - self.p0[1]))
        if self.c2 is not None:
            candidates.append((self.c2[0] - self.p0[0], self.c2[1] - self.p0[1]))
        candidates.append((self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]))
        for dx, dy in candidates:
            m = math.hypot(dx, dy)
            if m > 1e-6:
                return (dx / m, dy / m)
        return None

    def end_tangent(self) -> Optional[Point]:
        candidates = []
        if self.c2 is not None:
            candidates.append((self.p1[0] - self.c2[0], self.p1[1] - self.c2[1]))
        if self.c1 is not None:
            candidates.append((self.p1[0] - self.c1[0], self.p1[1] - self.c1[1]))
        candidates.append((self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]))
        for dx, dy in candidates:
            m = math.hypot(dx, dy)
            if m > 1e-6:
                return (dx / m, dy / m)
        return None


def parse_subpaths(d: str) -> List[Tuple[List[Segment], bool]]:
    """Expand path string into list of `(segments, is_closed)` subpaths."""
    tokens = tokenize_path(d)
    subpaths: List[Tuple[List[Segment], bool]] = []
    cur_segs: List[Segment] = []
    cur: Point = (0.0, 0.0)
    sub_start: Point = (0.0, 0.0)
    prev_c2: Optional[Point] = None
    prev_q1: Optional[Point] = None

    for cmd, a in tokens:
        up = cmd.upper()
        rel = cmd.islower()

        if up == "M":
            if cur_segs:
                subpaths.append((cur_segs, False))
                cur_segs = []
            nx = (cur[0] + a[0]) if rel else a[0]
            ny = (cur[1] + a[1]) if rel else a[1]
            cur = sub_start = (nx, ny)
            prev_c2 = prev_q1 = None
        elif up == "L":
            nxt = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
            cur_segs.append(Segment("L", cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "H":
            nx = (cur[0] + a[0]) if rel else a[0]
            nxt = (nx, cur[1])
            cur_segs.append(Segment("L", cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "V":
            ny = (cur[1] + a[0]) if rel else a[0]
            nxt = (cur[0], ny)
            cur_segs.append(Segment("L", cur, nxt))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "C":
            c1 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
            c2 = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
            nxt = (cur[0] + a[4], cur[1] + a[5]) if rel else (a[4], a[5])
            cur_segs.append(Segment("C", cur, nxt, c1=c1, c2=c2))
            cur, prev_c2, prev_q1 = nxt, c2, None
        elif up == "S":
            c1 = (2 * cur[0] - prev_c2[0], 2 * cur[1] - prev_c2[1]) if prev_c2 else cur
            c2 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
            nxt = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
            cur_segs.append(Segment("C", cur, nxt, c1=c1, c2=c2))
            cur, prev_c2, prev_q1 = nxt, c2, None
        elif up == "Q":
            q1 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
            nxt = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
            # Elevate quadratic to cubic for uniform handle auditing
            c1 = (cur[0] + (2.0 / 3.0) * (q1[0] - cur[0]), cur[1] + (2.0 / 3.0) * (q1[1] - cur[1]))
            c2 = (nxt[0] + (2.0 / 3.0) * (q1[0] - nxt[0]), nxt[1] + (2.0 / 3.0) * (q1[1] - nxt[1]))
            cur_segs.append(Segment("Q", cur, nxt, c1=c1, c2=c2))
            cur, prev_q1, prev_c2 = nxt, q1, None
        elif up == "T":
            q1 = (2 * cur[0] - prev_q1[0], 2 * cur[1] - prev_q1[1]) if prev_q1 else cur
            nxt = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
            c1 = (cur[0] + (2.0 / 3.0) * (q1[0] - cur[0]), cur[1] + (2.0 / 3.0) * (q1[1] - cur[1]))
            c2 = (nxt[0] + (2.0 / 3.0) * (q1[0] - nxt[0]), nxt[1] + (2.0 / 3.0) * (q1[1] - nxt[1]))
            cur_segs.append(Segment("Q", cur, nxt, c1=c1, c2=c2))
            cur, prev_q1, prev_c2 = nxt, q1, None
        elif up == "A":
            nxt = (cur[0] + a[5], cur[1] + a[6]) if rel else (a[5], a[6])
            for s0, c1, c2, s1 in arc_to_cubics(cur, a[0], a[1], a[2], a[3], a[4], nxt):
                cur_segs.append(Segment("A", s0, s1, c1=c1, c2=c2))
            cur = nxt
            prev_c2 = prev_q1 = None
        elif up == "Z":
            if math.hypot(sub_start[0] - cur[0], sub_start[1] - cur[1]) > 1e-4:
                cur_segs.append(Segment("L", cur, sub_start, closed_join=True))
            if cur_segs:
                subpaths.append((cur_segs, True))
                cur_segs = []
            cur = sub_start
            prev_c2 = prev_q1 = None

    if cur_segs:
        subpaths.append((cur_segs, False))
    return subpaths


def turn_angle_deg(u: Point, v: Point) -> float:
    dot = max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))
    return math.degrees(math.acos(dot))


def signed_turn_deg(u: Point, v: Point) -> float:
    return math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))


# ===========================================================================
# Contrast & composition analysis: transforms, colour model, paint layers
# ===========================================================================

Matrix = Tuple[float, float, float, float, float, float]  # SVG (a b c d e f)
Color = Tuple[float, float, float, float]  # straight-alpha sRGB, 0..1
BBox = Tuple[float, float, float, float]  # x0, y0, x1, y1

IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
QA_LIGHT_SURFACE: Color = (1.0, 1.0, 1.0, 1.0)
QA_DARK_SURFACE: Color = (0x13 / 255.0, 0x17 / 255.0, 0x26 / 255.0, 1.0)  # #131726, same as --qa-strip

XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
TRANSFORM_RE = re.compile(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)")
URL_PAINT_RE = re.compile(r"url\(\s*['\"]?#([^)'\"\s]+)['\"]?\s*\)\s*(.*)$")

NAMED_COLORS = {
    "white": "#ffffff", "black": "#000000", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
    "yellow": "#ffff00", "orange": "#ffa500", "purple": "#800080", "gray": "#808080", "grey": "#808080",
    "silver": "#c0c0c0", "navy": "#000080", "teal": "#008080", "maroon": "#800000", "pink": "#ffc0cb",
    "gold": "#ffd700", "brown": "#a52a2a", "cyan": "#00ffff", "aqua": "#00ffff", "magenta": "#ff00ff",
    "fuchsia": "#ff00ff", "lime": "#00ff00", "olive": "#808000", "indigo": "#4b0082", "violet": "#ee82ee",
    "coral": "#ff7f50", "salmon": "#fa8072", "beige": "#f5f5dc", "ivory": "#fffff0", "khaki": "#f0e68c",
    "tan": "#d2b48c", "crimson": "#dc143c", "tomato": "#ff6347", "skyblue": "#87ceeb",
    "whitesmoke": "#f5f5f5", "gainsboro": "#dcdcdc", "lightgray": "#d3d3d3", "lightgrey": "#d3d3d3",
    "darkgray": "#a9a9a9", "darkgrey": "#a9a9a9", "dimgray": "#696969", "dimgrey": "#696969",
    "slategray": "#708090", "slategrey": "#708090", "snow": "#fffafa", "linen": "#faf0e6",
}

STYLE_PROPS = (
    "fill", "stroke", "stroke-width", "fill-opacity", "stroke-opacity", "opacity", "font-size",
    "font-weight", "text-anchor", "color", "display", "visibility", "filter", "clip-path", "mask",
    "mix-blend-mode", "stop-color", "stop-opacity",
)
INHERITED_PROPS = {
    "fill", "stroke", "stroke-width", "fill-opacity", "stroke-opacity", "font-size", "font-weight",
    "text-anchor", "color", "visibility",
}
SKIP_TAGS = {
    "defs", "clipPath", "mask", "pattern", "symbol", "marker", "title", "desc", "style", "metadata",
    "script", "linearGradient", "radialGradient", "filter", "foreignObject",
}
SHAPE_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "text"}
CONTAINER_TAGS = {"g", "a", "switch", "svg", "symbol"}

# Group/element ids that mark stage planes rather than the subject. `stage-1` style ids are
# animation stages (draw-on actors), so a digit right after `stage` does not count.
BG_ID_RE = re.compile(
    r"(?:^|[-_])(?:bg|backdrop|background|backplate|stage(?![-_]?\d)|sky|ground|floor|seabed|horizon|"
    r"god-?rays?|vignette|parallax|scenery|wallpaper|env)(?=$|[-_\d])",
    re.IGNORECASE,
)


# Overlay UI (HUD, state pills, badges, captions) is judged for text contrast but kept out of the
# subject's silhouette, bbox and balance.
UI_ID_RE = re.compile(
    r"(?:^|[-_])(?:hud|ui|badge|pill|chip|label|caption|tooltip|state-machine|legend|watermark)(?=$|[-_\d])",
    re.IGNORECASE,
)


def mat_mul(m: Matrix, n: Matrix) -> Matrix:
    """Return `m · n` (apply `n` first, then `m`)."""
    a1, b1, c1, d1, e1, f1 = m
    a2, b2, c2, d2, e2, f2 = n
    return (
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    )


def mat_apply(m: Matrix, p: Point) -> Point:
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def mat_scale(m: Matrix) -> float:
    det = abs(m[0] * m[3] - m[1] * m[2])
    return math.sqrt(det) if det > 1e-12 else 1.0


def parse_transform(s: str) -> Matrix:
    m = IDENTITY
    for name, argstr in TRANSFORM_RE.findall(s or ""):
        v = [float(x) for x in NUMBER_RE.findall(argstr)]
        if not v:
            continue
        if name == "matrix" and len(v) == 6:
            t: Matrix = (v[0], v[1], v[2], v[3], v[4], v[5])
        elif name == "translate":
            t = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale":
            t = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif name == "rotate":
            r = math.radians(v[0])
            t = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0.0, 0.0)
            if len(v) >= 3:
                t = mat_mul(mat_mul((1.0, 0.0, 0.0, 1.0, v[1], v[2]), t), (1.0, 0.0, 0.0, 1.0, -v[1], -v[2]))
        elif name == "skewX":
            t = (1.0, 0.0, math.tan(math.radians(v[0])), 1.0, 0.0, 0.0)
        elif name == "skewY":
            t = (1.0, math.tan(math.radians(v[0])), 0.0, 1.0, 0.0, 0.0)
        else:
            continue
        m = mat_mul(m, t)
    return m


def parse_color(raw: Optional[str]) -> Optional[Color]:
    """Parse `#rgb[a]`, `#rrggbb[aa]`, `rgb()/rgba()` and common named colours; `None` for none/unknown."""
    if raw is None:
        return None
    s = raw.strip().lower()
    if not s or s in ("none", "inherit"):
        return None
    if s == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    s = NAMED_COLORS.get(s, s)
    if s.startswith("#"):
        h = s[1:]
        if len(h) in (3, 4):
            h = "".join(ch * 2 for ch in h)
        if len(h) in (6, 8) and all(ch in "0123456789abcdef" for ch in h):
            vals = [int(h[i : i + 2], 16) / 255.0 for i in range(0, len(h), 2)]
            if len(vals) == 3:
                vals.append(1.0)
            return (vals[0], vals[1], vals[2], vals[3])
        return None
    m = re.match(r"rgba?\(([^)]*)\)", s)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
        if len(parts) < 3:
            return None
        try:
            rgb = [float(p[:-1]) / 100.0 if p.endswith("%") else float(p) / 255.0 for p in parts[:3]]
            alpha = 1.0
            if len(parts) > 3:
                alpha = float(parts[3][:-1]) / 100.0 if parts[3].endswith("%") else float(parts[3])
        except ValueError:
            return None
        r, g, b = (max(0.0, min(1.0, x)) for x in rgb)
        return (r, g, b, max(0.0, min(1.0, alpha)))
    return None


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rel_luminance(c: Color) -> float:
    """WCAG 2.x relative luminance of an sRGB colour (alpha ignored)."""
    return 0.2126 * _srgb_to_linear(c[0]) + 0.7152 * _srgb_to_linear(c[1]) + 0.0722 * _srgb_to_linear(c[2])


def luminance_ratio(la: float, lb: float) -> float:
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def contrast_ratio(a: Color, b: Color) -> float:
    return luminance_ratio(rel_luminance(a), rel_luminance(b))


def composite_over(fg: Color, alpha: float, bg: Color) -> Color:
    a = max(0.0, min(1.0, fg[3] * alpha))
    return (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1.0)


def mean_color(samples: Sequence[Color]) -> Color:
    if not samples:
        return (0.0, 0.0, 0.0, 0.0)
    n = float(len(samples))
    return (
        sum(c[0] for c in samples) / n,
        sum(c[1] for c in samples) / n,
        sum(c[2] for c in samples) / n,
        sum(c[3] for c in samples) / n,
    )


def color_hex(c: Color) -> str:
    return "#%02x%02x%02x" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c[:3])


def _num(raw: Optional[str], default: float) -> float:
    if raw is None:
        return default
    raw = raw.strip()
    m = NUMBER_RE.match(raw)
    if not m:
        return default
    val = float(m.group(0))
    return val / 100.0 if raw.endswith("%") else val


def own_style(el: ET.Element) -> Dict[str, str]:
    props = {k: el.attrib[k].strip() for k in STYLE_PROPS if k in el.attrib}
    st = el.attrib.get("style")
    if st:
        for decl in st.split(";"):
            if ":" not in decl:
                continue
            k, v = decl.split(":", 1)
            k = k.strip().lower()
            if k in STYLE_PROPS:
                props[k] = v.replace("!important", "").strip()
    return props


def bbox_of(points: Sequence[Point]) -> Optional[BBox]:
    if not points:
        return None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def bbox_intersect(a: BBox, b: BBox) -> Optional[BBox]:
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def bbox_area(b: Optional[BBox]) -> float:
    return 0.0 if b is None else max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def bbox_union(boxes: Sequence[BBox]) -> Optional[BBox]:
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def _cubic_pt(p0: Point, c1: Point, c2: Point, p1: Point, t: float) -> Point:
    u = 1.0 - t
    return (
        u * u * u * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * p1[0],
        u * u * u * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * p1[1],
    )


def shape_outline_points(el: ET.Element, tag: str) -> List[Point]:
    """Sample a shape's outline in its own user space (curves sampled, not just hull handles)."""
    a = el.attrib
    if tag == "path":
        try:
            subpaths = parse_subpaths(a.get("d", ""))
        except PathParseError:
            return []
        pts: List[Point] = []
        for segs, _closed in subpaths:
            for seg in segs:
                pts.append(seg.p0)
                if seg.c1 is not None and seg.c2 is not None:
                    pts.extend(_cubic_pt(seg.p0, seg.c1, seg.c2, seg.p1, t) for t in (0.2, 0.4, 0.6, 0.8))
                pts.append(seg.p1)
        return pts
    if tag == "rect":
        x, y = _num(a.get("x"), 0.0), _num(a.get("y"), 0.0)
        w, h = _num(a.get("width"), 0.0), _num(a.get("height"), 0.0)
        if w <= 0 or h <= 0:
            return []
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    if tag in ("circle", "ellipse"):
        cx, cy = _num(a.get("cx"), 0.0), _num(a.get("cy"), 0.0)
        if tag == "circle":
            rx = ry = _num(a.get("r"), 0.0)
        else:
            rx, ry = _num(a.get("rx"), 0.0), _num(a.get("ry"), 0.0)
        if rx <= 0 or ry <= 0:
            return []
        return [(cx + rx * math.cos(k * math.pi / 8), cy + ry * math.sin(k * math.pi / 8)) for k in range(16)]
    if tag == "line":
        return [(_num(a.get("x1"), 0.0), _num(a.get("y1"), 0.0)), (_num(a.get("x2"), 0.0), _num(a.get("y2"), 0.0))]
    if tag in ("polyline", "polygon"):
        nums = [float(x) for x in NUMBER_RE.findall(a.get("points", ""))]
        return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
    return []


@dataclass
class PaintLayer:
    """One painted leaf shape, in paint order, with resolved colours and canvas-space bounds."""

    order: int
    tag: str
    label: str
    el: ET.Element
    bbox: BBox
    fill: List[Color]
    fill_is_gradient: bool
    stroke: List[Color]
    stroke_w: float
    fill_alpha: float
    stroke_alpha: float
    clipped: bool
    filtered: bool
    blended: bool
    id_hint_bg: bool
    ui: bool = False
    background: bool = False
    bg_reason: str = ""
    text: str = ""
    font_px: float = 0.0
    bold: bool = False

    @property
    def area(self) -> float:
        return bbox_area(self.bbox)

    @property
    def center(self) -> Point:
        return ((self.bbox[0] + self.bbox[2]) / 2.0, (self.bbox[1] + self.bbox[3]) / 2.0)

    def visible_fill(self) -> bool:
        return bool(self.fill) and self.fill_alpha > 0.04 and any(c[3] > 0.04 for c in self.fill)

    def visible_stroke(self) -> bool:
        return bool(self.stroke) and self.stroke_w > 0.05 and self.stroke_alpha > 0.04


def _gradient_stops(gid: str, id_map: Dict[str, ET.Element], depth: int = 0) -> Optional[List[Color]]:
    g = id_map.get(gid)
    if g is None or depth > 8:
        return None
    tag = local_tag(g.tag)
    if tag not in ("linearGradient", "radialGradient"):
        return None if tag != "pattern" else []
    stops = [s for s in g if local_tag(s.tag) == "stop"]
    if not stops:
        href = g.attrib.get("href") or g.attrib.get(XLINK_HREF) or ""
        return _gradient_stops(href.lstrip("#"), id_map, depth + 1) if href.startswith("#") else []
    out: List[Color] = []
    for s in stops:
        props = own_style(s)
        c = parse_color(props.get("stop-color", "#000000"))
        if c is None:
            continue
        out.append((c[0], c[1], c[2], c[3] * max(0.0, min(1.0, _num(props.get("stop-opacity"), 1.0)))))
    return out


def resolve_paint(raw: Optional[str], style: Dict[str, str], id_map: Dict[str, ET.Element]) -> Tuple[List[Color], bool]:
    """Return `(colour samples, is_gradient)` for a fill/stroke value."""
    if raw is None:
        return [], False
    raw = raw.strip()
    if raw.lower() == "currentcolor":
        raw = style.get("color", "#000000")
    m = URL_PAINT_RE.match(raw)
    if m:
        stops = _gradient_stops(m.group(1), id_map)
        if stops:
            return stops, True
        fb = parse_color(m.group(2)) if m.group(2) else None
        return ([fb] if fb else []), False
    c = parse_color(raw)
    return ([c] if c is not None and c[3] > 0 else []), False


def collect_paint_layers(root: ET.Element, viewbox: Tuple[float, float, float, float]) -> List[PaintLayer]:
    """Walk the visible SVG tree in paint order and flatten it into `PaintLayer`s."""
    id_map = {e.attrib["id"]: e for e in root.iter() if "id" in e.attrib}
    layers: List[PaintLayer] = []
    counter = [0]

    def clip_bounds(ref: str, m: Matrix) -> Optional[BBox]:
        mm = URL_PAINT_RE.match(ref)
        cp = id_map.get(mm.group(1)) if mm else None
        if cp is None:
            return None
        pts: List[Point] = []
        base = m
        if "transform" in cp.attrib:
            base = mat_mul(base, parse_transform(cp.attrib["transform"]))
        for ch in cp.iter():
            t = local_tag(ch.tag)
            if t in SHAPE_TAGS and t != "text":
                cm = mat_mul(base, parse_transform(ch.attrib.get("transform", ""))) if ch is not cp else base
                pts.extend(mat_apply(cm, p) for p in shape_outline_points(ch, t))
        return bbox_of(pts)

    def walk(el: ET.Element, ctm: Matrix, inh: Dict[str, str], opacity: float, clip_box: Optional[BBox],
             clipped: bool, filtered: bool, blended: bool, bg_hint: bool, owner: str, depth: int,
             via_use: bool = False, ui_hint: bool = False) -> None:
        tag = local_tag(el.tag)
        if depth > 48 or (tag in SKIP_TAGS and not (via_use and tag == "symbol")):
            return
        props = own_style(el)
        if props.get("display") == "none":
            return
        style = dict(inh)
        style.update({k: v for k, v in props.items() if k in INHERITED_PROPS})
        if style.get("visibility") in ("hidden", "collapse") and tag in SHAPE_TAGS:
            return
        m = ctm
        if "transform" in el.attrib:
            m = mat_mul(m, parse_transform(el.attrib["transform"]))
        op = opacity * max(0.0, min(1.0, _num(props.get("opacity"), 1.0)))
        if op <= 0.0:
            return
        if "clip-path" in props and props["clip-path"] != "none":
            clipped = True
            cb = clip_bounds(props["clip-path"], m)
            if cb is not None:
                clip_box = cb if clip_box is None else (bbox_intersect(clip_box, cb) or (0.0, 0.0, 0.0, 0.0))
        if "mask" in props and props["mask"] != "none":
            clipped = True
        if props.get("filter", "none") != "none":
            filtered = True
        if props.get("mix-blend-mode", "normal") != "normal":
            blended = True
        el_id = el.attrib.get("id", "")
        if el_id:
            owner = el_id
            if BG_ID_RE.search(el_id) and "shadow" not in el_id.lower():
                bg_hint = True  # `*-ground-shadow` is a contact shadow, i.e. part of the subject
            if UI_ID_RE.search(el_id):
                ui_hint = True

        if tag == "use":
            href = el.attrib.get("href") or el.attrib.get(XLINK_HREF) or ""
            ref = id_map.get(href.lstrip("#")) if href.startswith("#") else None
            if ref is not None and ref is not el:
                tm = mat_mul(m, (1.0, 0.0, 0.0, 1.0, _num(el.attrib.get("x"), 0.0), _num(el.attrib.get("y"), 0.0)))
                walk(ref, tm, style, op, clip_box, clipped, filtered, blended, bg_hint, owner, depth + 1, True, ui_hint)
            return
        if tag in CONTAINER_TAGS:
            if tag == "svg" and depth > 0:
                m = mat_mul(m, (1.0, 0.0, 0.0, 1.0, _num(el.attrib.get("x"), 0.0), _num(el.attrib.get("y"), 0.0)))
            for ch in el:
                walk(ch, m, style, op, clip_box, clipped, filtered, blended, bg_hint, owner, depth + 1, False, ui_hint)
            return
        if tag not in SHAPE_TAGS:
            return

        text = ""
        font_px = 0.0
        bold = False
        if tag == "text":
            text = " ".join("".join(el.itertext()).split())
            if not text:
                return
            font_px = _num(style.get("font-size"), 16.0)
            fw = style.get("font-weight", "400").strip().lower()
            bold = fw in ("bold", "bolder") or (fw.isdigit() and int(fw) >= 600)
            x = _num(el.attrib.get("x"), 0.0)
            y = _num(el.attrib.get("y"), 0.0)
            width = len(text) * font_px * (0.6 if bold else 0.55)
            anchor = style.get("text-anchor", "start")
            x0 = x - width / 2.0 if anchor == "middle" else (x - width if anchor == "end" else x)
            local_pts = [(x0, y - 0.78 * font_px), (x0 + width, y - 0.78 * font_px), (x0 + width, y + 0.22 * font_px), (x0, y + 0.22 * font_px)]
        else:
            local_pts = shape_outline_points(el, tag)
        if not local_pts:
            return
        sc = mat_scale(m)
        box = bbox_of([mat_apply(m, p) for p in local_pts])
        if box is None:
            return

        default_fill = "none" if tag == "line" else "#000000"
        fill, fill_grad = resolve_paint(style.get("fill", default_fill), style, id_map)
        stroke, _ = resolve_paint(style.get("stroke"), style, id_map)
        stroke_w = _num(style.get("stroke-width"), 1.0) * sc if stroke else 0.0
        if stroke_w > 0:
            hw = stroke_w / 2.0
            box = (box[0] - hw, box[1] - hw, box[2] + hw, box[3] + hw)
        if clip_box is not None:
            box = bbox_intersect(box, clip_box)
            if box is None:
                return
        font_px *= sc
        counter[0] += 1
        layers.append(PaintLayer(
            order=counter[0],
            tag=tag,
            label=el_id or f"{owner or 'root'}>{tag}#{counter[0]}",
            el=el,
            bbox=box,
            fill=fill,
            fill_is_gradient=fill_grad,
            stroke=stroke,
            stroke_w=stroke_w,
            fill_alpha=op * max(0.0, min(1.0, _num(style.get("fill-opacity"), 1.0))),
            stroke_alpha=op * max(0.0, min(1.0, _num(style.get("stroke-opacity"), 1.0))),
            clipped=clipped,
            filtered=filtered,
            blended=blended,
            id_hint_bg=bg_hint,
            ui=ui_hint,
            text=text,
            font_px=font_px,
            bold=bold,
        ))

    root_style = {k: v for k, v in own_style(root).items() if k in INHERITED_PROPS}
    for ch in root:
        walk(ch, IDENTITY, root_style, 1.0, None, False, False, False, False, "", 1)

    # Stage-plane classification (full-bleed planes, horizon bands, id-tagged backdrop groups)
    vx, vy, vw, vh = viewbox
    canvas: BBox = (vx, vy, vx + vw, vy + vh)
    for L in layers:
        if L.text or L.ui:
            continue
        vis = bbox_intersect(L.bbox, canvas)
        if vis is None:
            continue
        cw, ch = (vis[2] - vis[0]) / vw, (vis[3] - vis[1]) / vh
        touches_tb = vis[1] <= vy + 0.02 * vh or vis[3] >= vy + vh - 0.02 * vh
        if L.id_hint_bg:
            L.background, L.bg_reason = True, "id"
        elif L.clipped:
            continue  # a big shading rect clipped to a body is subject, not stage
        elif cw >= 0.70 and ch >= 0.70:
            L.background, L.bg_reason = True, "full-bleed plane"
        elif cw >= 0.90 and touches_tb:
            L.background, L.bg_reason = True, "horizon band"
    return layers


def _layer_colors_over(L: PaintLayer, base: Color) -> List[Color]:
    return [composite_over(c, L.fill_alpha, base) for c in L.fill] if L.fill else []


def analyze_scene(root: ET.Element, viewbox: Tuple[float, float, float, float], mode: str = "cartoon") -> Dict[str, Any]:
    """Contrast (WCAG text, figure/ground separation, value range, palette) and layout analysis.

    Returns `{"layers", "findings", "contrast", "layout", "subject_bbox", "markers"}`; findings use
    the same `{code, message, ...}` shape as the geometry audit and carry a `severity`.
    """
    vx, vy, vw, vh = viewbox
    canvas: BBox = (vx, vy, vx + vw, vy + vh)
    canvas_area = vw * vh
    layers = collect_paint_layers(root, viewbox)
    findings: List[Dict[str, Any]] = []
    markers: List[Tuple[str, BBox]] = []

    # ---- Canvas background -------------------------------------------------
    canvas_bg: Optional[PaintLayer] = None
    for L in layers:
        vis = bbox_intersect(L.bbox, canvas)
        if (L.background and vis and bbox_area(vis) >= 0.92 * canvas_area and L.visible_fill()
                and L.fill_alpha >= 0.9 and min(c[3] for c in L.fill) >= 0.9 and not L.clipped):
            canvas_bg = L
    if canvas_bg is not None:
        surfaces = [("card", mean_color([composite_over(c, 1.0, QA_LIGHT_SURFACE) for c in canvas_bg.fill]))]
    else:
        surfaces = [("light UI", QA_LIGHT_SURFACE), ("dark UI", QA_DARK_SURFACE)]

    def backdrop(idx: int) -> Optional[PaintLayer]:
        L = layers[idx]
        a = L.area
        if a <= 0:
            return None
        for j in range(idx - 1, -1, -1):
            Q = layers[j]
            if Q.text or Q.blended or not Q.visible_fill() or Q.fill_alpha < 0.55:
                continue
            if Q.fill_is_gradient and max(c[3] for c in Q.fill) < 0.55:
                continue  # glow / light-ray gradients are not a surface
            inter = bbox_intersect(L.bbox, Q.bbox)
            cx, cy = L.center
            if inter and bbox_area(inter) >= 0.85 * a and Q.bbox[0] <= cx <= Q.bbox[2] and Q.bbox[1] <= cy <= Q.bbox[3]:
                return Q
        return None

    def backdrop_colors(Q: Optional[PaintLayer], surface: Color) -> Color:
        if Q is None:
            return surface
        return mean_color(_layer_colors_over(Q, surface))

    # ---- Text legibility (WCAG 2.x) -----------------------------------------
    text_checked = 0
    text_min: Optional[float] = None
    for i, L in enumerate(layers):
        if not L.text or not L.visible_fill():
            continue
        text_checked += 1
        Q = backdrop(i)
        large = L.font_px >= 24.0 or (L.bold and L.font_px >= 18.66)
        need = 3.0 if large else 4.5
        fg = mean_color(L.fill)
        opaque_q = Q is not None and min(c[3] for c in Q.fill) >= 0.98 and Q.fill_alpha >= 0.98
        for sname, surf in ([("backdrop", QA_LIGHT_SURFACE)] if opaque_q else surfaces):
            bd = backdrop_colors(Q, surf)
            ratio = contrast_ratio(composite_over(fg, L.fill_alpha, bd), bd)
            text_min = ratio if text_min is None else min(text_min, ratio)
            if ratio < need:
                sev = "error" if ratio < 2.0 else "warning"
                on = f"backdrop {Q.label} ({color_hex(bd)})" if Q is not None else f"{sname} ({color_hex(bd)})"
                findings.append({
                    "severity": sev,
                    "code": "illegible-text" if sev == "error" else "low-contrast-text",
                    "element": L.label,
                    "ratio": round(ratio, 2),
                    "message": (
                        f"Text '{L.text[:28]}' {color_hex(fg)} on {on} is {ratio:.2f}:1 "
                        f"(WCAG needs {need:g}:1 for {'large' if large else 'body'} text {L.font_px:.0f}px)"
                    ),
                })
                markers.append(("text", L.bbox))

    # ---- Figure/ground separation of the subject's outer layers -------------
    def edge_accent(i: int, L: PaintLayer, bd: Color) -> float:
        """Best contrast of a later outline / rim-light / AO layer that rides this layer's silhouette."""
        best = 1.0
        lw, lh = L.bbox[2] - L.bbox[0], L.bbox[3] - L.bbox[1]
        pad = 2.0 + L.stroke_w
        grown = (L.bbox[0] - pad, L.bbox[1] - pad, L.bbox[2] + pad, L.bbox[3] + pad)
        for M in layers[i + 1 : i + 400]:
            if M.background or M.ui or M.text or M.area <= 0:
                continue
            inter = bbox_intersect(M.bbox, grown)
            if inter is None or bbox_area(inter) < 0.8 * M.area:
                continue
            mw, mh = M.bbox[2] - M.bbox[0], M.bbox[3] - M.bbox[1]
            if mw < 0.35 * lw and mh < 0.35 * lh:
                continue
            if M.visible_stroke() and M.stroke_w >= 0.8:
                best = max(best, contrast_ratio(composite_over(mean_color(M.stroke), M.stroke_alpha, bd), bd))
            elif M.visible_fill() and not M.fill_is_gradient:
                best = max(best, contrast_ratio(composite_over(mean_color(M.fill), M.fill_alpha, bd), bd))
        return best

    sep_values: List[float] = []
    low_sep: Dict[str, List[Tuple[float, PaintLayer, str]]] = {name: [] for name, _ in surfaces}
    surface_dropout: Dict[str, float] = {name: 0.0 for name, _ in surfaces}
    outer_area = 0.0
    for i, L in enumerate(layers):
        if L.background or L.ui or L.text or L.clipped or L.blended or L.filtered:
            continue
        if L.area < 0.012 * canvas_area or L.fill_alpha < 0.85 or not L.visible_fill():
            continue
        Q = backdrop(i)
        if Q is not None and not Q.background:
            continue  # sits on another subject part: interior detail, not silhouette
        outer_area += L.area
        fg = mean_color(L.fill)
        for sname, surf in surfaces:
            bd = backdrop_colors(Q, surf)
            sep = contrast_ratio(composite_over(fg, L.fill_alpha, bd), bd)
            if L.visible_stroke() and L.stroke_w >= 0.9 and L.stroke_alpha >= 0.6:
                sep = max(sep, contrast_ratio(composite_over(mean_color(L.stroke), L.stroke_alpha, bd), bd))
            if sep < 1.25:
                sep = max(sep, min(edge_accent(i, L, bd), 1.8))
            sep_values.append(sep)
            if sep < 1.25:
                surface_dropout[sname] += L.area
                low_sep[sname].append((sep, L, color_hex(bd)))
    if canvas_bg is not None:
        worst = sorted((t for v in low_sep.values() for t in v if t[0] < 1.18), key=lambda t: t[0])
        for sep, L, bd_hex in worst[:6]:
            findings.append({
                "severity": "warning",
                "code": "subject-bg-blend",
                "element": L.label,
                "ratio": round(sep, 2),
                "message": (
                    f"Silhouette part {L.label} {color_hex(mean_color(L.fill))} dissolves into the stage {bd_hex} "
                    f"({sep:.2f}:1) with no outline or rim light; push a tonal step, rim light or AO edge (aim >= 1.5:1)"
                ),
            })
            markers.append(("blend", L.bbox))
    elif outer_area > 0:
        for sname, area in surface_dropout.items():
            frac = area / outer_area
            if frac < 0.3:
                continue
            offenders = sorted(low_sep[sname], key=lambda t: t[0])
            for _sep, L, _bd in offenders[:4]:
                markers.append(("dropout", L.bbox))
            findings.append({
                "severity": "warning",
                "code": "surface-dropout",
                "surface": sname,
                "fraction": round(frac, 2),
                "elements": [t[1].label for t in offenders[:4]],
                "message": (
                    f"Transparent export: {int(frac * 100)}% of the outer silhouette area is < 1.25:1 on the {sname} "
                    f"surface (worst: {', '.join(t[1].label for t in offenders[:3])}); add sticker_wrap(), "
                    "a backdrop glow/card or a contrasting outline"
                ),
            })

    # ---- Value structure & palette -----------------------------------------
    lum_w: List[Tuple[float, float]] = []
    palette = set()
    base = surfaces[0][1]
    for L in layers:
        if L.background:
            for c in L.fill:
                palette.add(tuple(int(v * 15 + 0.5) for v in c[:3]))
            continue
        w = max(L.area, 1.0)
        for c in L.fill if L.visible_fill() else []:
            palette.add(tuple(int(v * 15 + 0.5) for v in c[:3]))
            lum_w.append((rel_luminance(composite_over(c, L.fill_alpha, base)), w * c[3] * L.fill_alpha / len(L.fill)))
        if L.visible_stroke():
            for c in L.stroke:
                palette.add(tuple(int(v * 15 + 0.5) for v in c[:3]))

    def weighted_pct(pairs: List[Tuple[float, float]], q: float) -> float:
        pairs = sorted(pairs)
        total = sum(w for _, w in pairs) or 1.0
        acc = 0.0
        for v, w in pairs:
            acc += w
            if acc >= q * total:
                return v
        return pairs[-1][0]

    value_range = None
    if lum_w:
        lo, hi = weighted_pct(lum_w, 0.08), weighted_pct(lum_w, 0.92)
        value_range = luminance_ratio(hi, lo)
        if value_range < 1.9 and mode in ("studio", "cartoon"):
            findings.append({
                "severity": "warning",
                "code": "flat-values",
                "ratio": round(value_range, 2),
                "message": (
                    f"Subject value range is only {value_range:.2f}:1 (8th..92nd percentile luminance); "
                    "add a darker shadow ramp / brighter key light so forms read in grayscale (aim >= 3:1)"
                ),
            })
    if len(palette) > 56:
        findings.append({
            "severity": "warning",
            "code": "palette-sprawl",
            "count": len(palette),
            "message": f"{len(palette)} distinct quantized colours; tighten to a palette ramp (<= 40) for a cohesive look",
        })

    # ---- Layout & composition ------------------------------------------------
    subj = [L for L in layers if not L.background and not L.ui and not L.text and (L.visible_fill() or L.visible_stroke())]
    subj_boxes = [L.bbox for L in subj]
    union = bbox_union(subj_boxes)
    layout: Dict[str, Any] = {"kind": "empty"}
    subject_bbox: Optional[BBox] = None
    if union is not None:
        vis = bbox_intersect(union, canvas) or union
        subject_bbox = vis
        margins = {
            "left": (union[0] - vx) / vw,
            "top": (union[1] - vy) / vh,
            "right": (vx + vw - union[2]) / vw,
            "bottom": (vy + vh - union[3]) / vh,
        }
        coverage = bbox_area(vis) / canvas_area
        wsum = sx = sy = 0.0
        for L in subj:
            v2 = bbox_intersect(L.bbox, canvas)
            if v2 is None:
                continue
            wgt = bbox_area(v2) * max(L.fill_alpha if L.visible_fill() else 0.0, 0.25 if L.visible_stroke() else 0.0)
            if L.clipped:
                wgt *= 0.25  # shading inside a body should not double-count the body
            wsum += wgt
            sx += wgt * (v2[0] + v2[2]) / 2.0
            sy += wgt * (v2[1] + v2[3]) / 2.0
        cen = (sx / wsum, sy / wsum) if wsum > 0 else ((vis[0] + vis[2]) / 2.0, (vis[1] + vis[3]) / 2.0)
        off = ((cen[0] - (vx + vw / 2.0)) / vw, (cen[1] - (vy + vh / 2.0)) / vh)
        has_stage = any(L.background for L in layers)
        has_band = any(
            L.background and bbox_area(L.bbox) < 0.92 * canvas_area and (L.bbox[2] - L.bbox[0]) >= 0.9 * vw
            for L in layers
        )
        kind = "scene" if (has_band or (coverage >= 0.9 and has_stage)) else "character"
        offcanvas = [
            L.label for L in subj
            if not L.filtered and (L.bbox[0] < vx - 0.015 * vw or L.bbox[1] < vy - 0.015 * vh
                                   or L.bbox[2] > vx + vw + 0.015 * vw or L.bbox[3] > vy + vh + 0.015 * vh)
        ]
        layout = {
            "kind": kind,
            "subject_bbox": [round(v, 1) for v in vis],
            "coverage": round(coverage, 3),
            "span": round(max((vis[2] - vis[0]) / vw, (vis[3] - vis[1]) / vh), 3),
            "margins_pct": {k: round(v * 100, 1) for k, v in margins.items()},
            "centroid": [round(cen[0], 1), round(cen[1], 1)],
            "center_offset_pct": [round(off[0] * 100, 1), round(off[1] * 100, 1)],
            "offcanvas_layers": len(offcanvas),
        }
        if kind == "character":
            tight = [f"{k} {v * 100:.1f}%" for k, v in margins.items() if -0.015 <= v < 0.03]
            if tight:
                findings.append({
                    "severity": "warning",
                    "code": "margin-bleed",
                    "sides": tight,
                    "message": f"Subject crowds the card edge ({', '.join(tight)} < 3% safe margin); scale down or re-center",
                })
            if offcanvas:
                findings.append({
                    "severity": "warning",
                    "code": "offcanvas-clip",
                    "count": len(offcanvas),
                    "elements": offcanvas[:5],
                    "message": f"{len(offcanvas)} subject layer(s) extend past the viewBox and get cut: {', '.join(offcanvas[:5])}",
                })
            span = max((vis[2] - vis[0]) / vw, (vis[3] - vis[1]) / vh)
            if span < 0.30:
                findings.append({
                    "severity": "warning",
                    "code": "subject-too-small",
                    "span": round(span, 3),
                    "message": f"Subject spans only {span * 100:.0f}% of the card's dominant dimension; enlarge so it reads at thumbnail size (aim 45-94%)",
                })
            if abs(off[0]) > 0.15 or off[1] > 0.15 or off[1] < -0.18:
                findings.append({
                    "severity": "warning",
                    "code": "off-balance",
                    "offset_pct": [round(off[0] * 100, 1), round(off[1] * 100, 1)],
                    "message": (
                        f"Visual mass sits {off[0] * 100:+.0f}% / {off[1] * 100:+.0f}% (x/y) from card center; "
                        "re-center or counterweight with a prop/UI element"
                    ),
                })

    contrast = {
        "background": color_hex(surfaces[0][1]) if canvas_bg is not None else "transparent",
        "surfaces": [n for n, _ in surfaces],
        "text_checked": text_checked,
        "text_min_ratio": round(text_min, 2) if text_min is not None else None,
        "separation_min": round(min(sep_values), 2) if sep_values else None,
        "low_separation_layers": len(low_sep),
        "value_range": round(value_range, 2) if value_range is not None else None,
        "palette_colors": len(palette),
        "stage_layers": sum(1 for L in layers if L.background),
        "ui_layers": sum(1 for L in layers if L.ui),
    }
    return {
        "layers": layers,
        "findings": findings,
        "contrast": contrast,
        "layout": layout,
        "subject_bbox": subject_bbox,
        "markers": markers,
    }


def audit_svg(
    svg_path: Path,
    expected_prefix: Optional[str] = None,
    mode: str = "cartoon",
    xray_out: Optional[Path] = None,
    contrast_layout: bool = True,
) -> Dict[str, Any]:
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    xray_markers: List[str] = []
    xray_handles: List[str] = []

    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
    except Exception as exc:
        return {
            "ok": False,
            "file": str(svg_path),
            "errors": [{"code": "invalid-xml", "message": str(exc)}],
            "warnings": [],
            "stats": {},
        }

    if local_tag(root.tag) != "svg":
        errors.append({"code": "not-svg-root", "message": f"Root tag is <{local_tag(root.tag)}>, expected <svg>"})

    vb_raw = root.attrib.get("viewBox", "")
    vb_nums = [float(x) for x in NUMBER_RE.findall(vb_raw)]
    if len(vb_nums) != 4 or vb_nums[2] <= 0 or vb_nums[3] <= 0:
        errors.append({"code": "missing-viewbox", "message": f"Invalid or missing viewBox='{vb_raw}'"})
        vb_x, vb_y, vb_w, vb_h = 0.0, 0.0, 480.0, 360.0
    else:
        vb_x, vb_y, vb_w, vb_h = vb_nums
    diag = math.hypot(vb_w, vb_h)

    parent_map = {child: parent for parent in root.iter() for child in parent}

    def in_defs_or_clip(el: ET.Element) -> bool:
        cur: Optional[ET.Element] = el
        while cur is not None:
            if local_tag(cur.tag) in {"defs", "clipPath", "mask", "pattern", "symbol"}:
                return True
            cur = parent_map.get(cur)
        return False

    def has_uncompensated_scale(el: ET.Element) -> bool:
        cur: Optional[ET.Element] = parent_map.get(el)
        while cur is not None:
            tf = cur.attrib.get("transform", "")
            if "scale(" in tf:
                return True
            cur = parent_map.get(cur)
        return False

    path_count = 0
    curve_seg_count = 0
    line_seg_count = 0
    near_kinks = 0
    faceted_runs = 0
    staircase_runs = 0
    overshoot_handles = 0
    seen_ids: Dict[str, int] = {}
    draw_on_paths = 0
    gradient_count = 0
    rig_bone_count = 0
    url_refs: List[Tuple[str, str]] = []
    URL_REF_RE = re.compile(r"url\(#([^)\s]+)\)")

    for idx, el in enumerate(root.iter()):
        tag = local_tag(el.tag)
        el_id = el.attrib.get("id")
        if tag in ("linearGradient", "radialGradient"):
            gradient_count += 1
        if "data-pivot" in el.attrib:
            rig_bone_count += 1
        if tag == "filter":
            f_units = el.attrib.get("filterUnits", "objectBoundingBox")
            if f_units != "userSpaceOnUse" and ("width" not in el.attrib or "x" not in el.attrib):
                warnings.append({
                    "code": "filter-clipping-risk",
                    "element": el_id or f"filter#{idx}",
                    "message": "<filter> uses default objectBoundingBox bounds (-10%..120%) which clips feGaussianBlur on flat shadows/orbs; use filterUnits='userSpaceOnUse' or wide x/y/width/height",
                })
        for attr_val in el.attrib.values():
            for ref_id in URL_REF_RE.findall(attr_val):
                url_refs.append((el_id or f"{tag}#{idx}", ref_id))
        if el_id:
            seen_ids[el_id] = seen_ids.get(el_id, 0) + 1
            if seen_ids[el_id] == 2:
                errors.append({"code": "duplicate-id", "id": el_id, "message": f"Duplicate id='{el_id}'"})
            if expected_prefix and not el_id.startswith(expected_prefix):
                warnings.append({
                    "code": "unprefixed-id",
                    "id": el_id,
                    "message": f"id='{el_id}' does not start with prefix '{expected_prefix}'",
                })

        if tag == "image":
            errors.append({"code": "embedded-raster", "message": "Found <image> raster tag inside vector cartoon SVG"})

        # Check pure black ink on visible artwork (outside clipPath/mask)
        if not in_defs_or_clip(el):
            for attr in ("fill", "stroke"):
                val = el.attrib.get(attr, "").strip().lower()
                if val in PURE_BLACKS:
                    warnings.append({
                        "code": "pure-black-ink",
                        "element": el_id or f"{tag}#{idx}",
                        "message": f"{attr}='{val}' uses harsh pure black; prefer warm cartoon ink (#1e1b1b) or navy (#1f1c4d)",
                    })

        if tag == "g" and "scale(" in el.attrib.get("transform", ""):
            # Warn only if scaled group is non-1/-1 mirror scale and contains stroked descendants
            m_sc = re.search(r"scale\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)", el.attrib["transform"])
            if m_sc:
                sx = abs(float(m_sc.group(1)))
                sy = abs(float(m_sc.group(2))) if m_sc.group(2) else sx
                if abs(sx - 1.0) > 0.02 or abs(sy - 1.0) > 0.02:
                    has_stroked_child = any(
                        c.attrib.get("stroke", "none") != "none" and c.attrib.get("vector-effect") != "non-scaling-stroke"
                        for c in el.iter()
                    )
                    if has_stroked_child:
                        warnings.append({
                            "code": "scale-stroke-drift",
                            "element": el_id or f"g#{idx}",
                            "message": f"Scaled group ({el.attrib['transform']}) modifies child stroke weights; verify pre-compensation or non-scaling-stroke",
                        })

        if tag != "path":
            continue

        path_count += 1
        d = el.attrib.get("d", "").strip()
        if not d:
            warnings.append({"code": "empty-path", "element": el_id or f"path#{idx}", "message": "Empty <path d=''>"})
            continue

        if mode == "draw-on" and not in_defs_or_clip(el):
            st = el.attrib.get("stroke", "none")
            if st != "none" and "pathLength" in el.attrib:
                draw_on_paths += 1

        try:
            subpaths = parse_subpaths(d)
        except PathParseError as exc:
            errors.append({"code": "malformed-path", "element": el_id or f"path#{idx}", "message": str(exc)})
            continue

        is_hidden = in_defs_or_clip(el)

        for segs, is_closed in subpaths:
            if not segs:
                continue

            # Track bounds & X-Ray handles for visible foreground paths
            has_transforms = has_uncompensated_scale(el) or any(
                "translate(" in (p.attrib.get("transform", "")) or "rotate(" in (p.attrib.get("transform", "")) or "matrix(" in (p.attrib.get("transform", ""))
                for p in [el, *([parent_map.get(el)] if parent_map.get(el) is not None else [])]
            )
            for seg in segs:
                if seg.kind == "L":
                    line_seg_count += 1
                else:
                    curve_seg_count += 1

                if not is_hidden:
                    if xray_out is not None and not has_transforms:
                        xray_handles.append(f'<circle cx="{seg.p0[0]:.2f}" cy="{seg.p0[1]:.2f}" r="1.7" fill="#2563eb"/>')
                        if seg.c1 is not None and seg.c2 is not None and seg.kind in ("C", "Q"):
                            xray_handles.append(
                                f'<line x1="{seg.p0[0]:.2f}" y1="{seg.p0[1]:.2f}" x2="{seg.c1[0]:.2f}" y2="{seg.c1[1]:.2f}" stroke="#6366f1" stroke-width="0.7" opacity="0.7"/>'
                                f'<circle cx="{seg.c1[0]:.2f}" cy="{seg.c1[1]:.2f}" r="1.2" fill="#ffffff" stroke="#6366f1" stroke-width="0.7"/>'
                                f'<line x1="{seg.p1[0]:.2f}" y1="{seg.p1[1]:.2f}" x2="{seg.c2[0]:.2f}" y2="{seg.c2[1]:.2f}" stroke="#6366f1" stroke-width="0.7" opacity="0.7"/>'
                                f'<circle cx="{seg.c2[0]:.2f}" cy="{seg.c2[1]:.2f}" r="1.2" fill="#ffffff" stroke="#6366f1" stroke-width="0.7"/>'
                            )

                # Overshoot cubic handle check
                if seg.kind == "C" and seg.c1 is not None and seg.c2 is not None:
                    ch = seg.chord()
                    if ch > 2.0:
                        h1 = math.hypot(seg.c1[0] - seg.p0[0], seg.c1[1] - seg.p0[1])
                        h2 = math.hypot(seg.p1[0] - seg.c2[0], seg.p1[1] - seg.c2[1])
                        if max(h1, h2) > 1.85 * ch:
                            overshoot_handles += 1
                            if overshoot_handles <= 6:
                                warnings.append({
                                    "code": "overshoot-handle",
                                    "element": el_id or f"path#{idx}",
                                    "at": [round(seg.p0[0], 1), round(seg.p0[1], 1)],
                                    "message": f"Cubic handle ({max(h1, h2):.1f}px) > 1.85x chord ({ch:.1f}px); check for unintended loop",
                                })
                            if xray_out is not None and not is_hidden:
                                xray_markers.append(f'<circle cx="{seg.p0[0]:.2f}" cy="{seg.p0[1]:.2f}" r="6" fill="none" stroke="#ff1744" stroke-width="1.6"/>')

            # Near-kink check across adjacent curve segments
            pairs = list(zip(segs, segs[1:]))
            if is_closed and len(segs) >= 2:
                pairs.append((segs[-1], segs[0]))
            for s_a, s_b in pairs:
                if s_a.kind == "L" or s_b.kind == "L":
                    continue
                if s_a.chord() < 2.5 or s_b.chord() < 2.5:
                    continue
                ta, tb = s_a.end_tangent(), s_b.start_tangent()
                if ta and tb:
                    ang = turn_angle_deg(ta, tb)
                    if 4.0 <= ang <= 20.0:
                        near_kinks += 1
                        if near_kinks <= 8:
                            warnings.append({
                                "code": "near-kink",
                                "element": el_id or f"path#{idx}",
                                "at": [round(s_a.p1[0], 1), round(s_a.p1[1], 1)],
                                "angle_deg": round(ang, 1),
                                "message": f"Curve join has {ang:.1f} deg tangent jump (visible bump; make G1 smooth or >25 deg crisp corner)",
                            })
                        if xray_out is not None and not is_hidden:
                            xray_markers.append(f'<circle cx="{s_a.p1[0]:.2f}" cy="{s_a.p1[1]:.2f}" r="5.5" fill="none" stroke="#ff1744" stroke-width="1.8"/>')

            # Faceted polyline & pixel-staircase check on consecutive `L` runs
            run: List[Segment] = []
            for seg in segs + [Segment("END", (0, 0), (0, 0))]:
                if seg.kind == "L" and not seg.closed_join:
                    run.append(seg)
                    continue
                if len(run) >= 7:
                    # Check pixel staircase (orthogonal short H/V steps)
                    ortho = sum(
                        1 for r in run
                        if r.chord() <= 0.04 * diag and (abs(r.p1[0] - r.p0[0]) < 1e-3 or abs(r.p1[1] - r.p0[1]) < 1e-3)
                    )
                    if ortho >= 6:
                        staircase_runs += 1
                        warnings.append({
                            "code": "pixel-staircase",
                            "element": el_id or f"path#{idx}",
                            "count": len(run),
                            "message": f"Run of {len(run)} short orthogonal steps looks like jagged bitmap trace; refit with Cubic Beziers",
                        })
                    else:
                        # Check gentle monotone polyline curve approximation
                        turns = []
                        for r1, r2 in zip(run, run[1:]):
                            t1, t2 = r1.end_tangent(), r2.start_tangent()
                            if t1 and t2:
                                turns.append(signed_turn_deg(t1, t2))
                        gentle = [t for t in turns if 1.5 <= abs(t) <= 28.0]
                        if len(gentle) >= 6:
                            faceted_runs += 1
                            warnings.append({
                                "code": "faceted-curve",
                                "element": el_id or f"path#{idx}",
                                "segments": len(run),
                                "message": f"Curve approximated by {len(run)} straight 'L' segments; use smooth Cubic Bezier ('C') instead",
                            })
                            if xray_out is not None and not is_hidden:
                                mid = run[len(run) // 2].p0
                                xray_markers.append(f'<circle cx="{mid[0]:.2f}" cy="{mid[1]:.2f}" r="8" fill="none" stroke="#f59e0b" stroke-width="2"/>')
                run = []

    for owner, ref_id in url_refs:
        if ref_id not in seen_ids:
            errors.append({
                "code": "dangling-url-ref",
                "element": owner,
                "message": f"url(#{ref_id}) references non-existent id='{ref_id}'",
            })

    if mode == "draw-on" and draw_on_paths == 0:
        warnings.append({
            "code": "draw-on-contract",
            "message": "Mode 'draw-on' expects stroked <path pathLength='1' ...> elements for self-drawing animation",
        })
    if mode == "studio" and gradient_count == 0:
        warnings.append({
            "code": "ova-flat-warning",
            "message": "Mode 'studio' expects 2.5D <linearGradient>/<radialGradient> sculptural fills rather than flat hex fills alone",
        })

    # Contrast & composition pass
    scene: Optional[Dict[str, Any]] = None
    if contrast_layout:
        scene = analyze_scene(root, (vb_x, vb_y, vb_w, vb_h), mode=mode)
        for f in scene["findings"]:
            item = {k: v for k, v in f.items() if k != "severity"}
            (errors if f["severity"] == "error" else warnings).append(item)

    # Write X-Ray diagnostic overlay SVG if requested
    if xray_out is not None:
        if scene is not None:
            # Rule-of-thirds guides, subject bbox, visual centroid, contrast failures
            for k in (1, 2):
                gx, gy = vb_x + vb_w * k / 3.0, vb_y + vb_h * k / 3.0
                xray_handles.append(
                    f'<line x1="{gx:.1f}" y1="{vb_y:.1f}" x2="{gx:.1f}" y2="{vb_y + vb_h:.1f}" stroke="#22d3ee" stroke-width="0.6" stroke-dasharray="2 4" opacity="0.6"/>'
                    f'<line x1="{vb_x:.1f}" y1="{gy:.1f}" x2="{vb_x + vb_w:.1f}" y2="{gy:.1f}" stroke="#22d3ee" stroke-width="0.6" stroke-dasharray="2 4" opacity="0.6"/>'
                )
            sb = scene["subject_bbox"]
            if sb is not None:
                xray_handles.append(
                    f'<rect x="{sb[0]:.1f}" y="{sb[1]:.1f}" width="{sb[2] - sb[0]:.1f}" height="{sb[3] - sb[1]:.1f}" '
                    f'fill="none" stroke="#e879f9" stroke-width="1.2" stroke-dasharray="6 3"/>'
                )
            cen = scene["layout"].get("centroid")
            if cen:
                cx, cy = cen
                xray_handles.append(
                    f'<path d="M{cx - 7:.1f},{cy:.1f}H{cx + 7:.1f}M{cx:.1f},{cy - 7:.1f}V{cy + 7:.1f}" stroke="#e879f9" stroke-width="1.6"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="none" stroke="#e879f9" stroke-width="1.2"/>'
                )
            for _kind, mb in scene["markers"]:
                xray_markers.append(
                    f'<rect x="{mb[0]:.1f}" y="{mb[1]:.1f}" width="{mb[2] - mb[0]:.1f}" height="{mb[3] - mb[1]:.1f}" '
                    f'fill="none" stroke="#f97316" stroke-width="1.8" stroke-dasharray="3 2"/>'
                )
        raw_text = svg_path.read_text(encoding="utf-8")
        mx, my = vb_w * 0.05, vb_h * 0.05
        overlay = (
            f'\n  <g id="__xray_overlay" pointer-events="none">'
            f'<rect x="{vb_x + mx:.1f}" y="{vb_y + my:.1f}" width="{vb_w - 2*mx:.1f}" height="{vb_h - 2*my:.1f}" '
            f'fill="none" stroke="#06b6d4" stroke-width="1" stroke-dasharray="5 4" opacity="0.85"/>'
            f'{"".join(xray_handles)}'
            f'{"".join(xray_markers)}'
            f"</g>\n</svg>"
        )
        idx_close = raw_text.rfind("</svg>")
        if idx_close != -1:
            # Dim original artwork slightly so handles pop clearly
            xray_svg = raw_text[:idx_close] + overlay
            xray_out.parent.mkdir(parents=True, exist_ok=True)
            xray_out.write_text(xray_svg, encoding="utf-8")

    curve_ratio = round(curve_seg_count / max(1, curve_seg_count + line_seg_count), 3)
    ok = len(errors) == 0
    return {
        "ok": ok,
        "file": str(svg_path),
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "viewBox": [vb_x, vb_y, vb_w, vb_h],
            "paths": path_count,
            "curve_segments": curve_seg_count,
            "line_segments": line_seg_count,
            "curve_ratio": curve_ratio,
            "near_kinks": near_kinks,
            "faceted_runs": faceted_runs,
            "staircase_runs": staircase_runs,
            "overshoot_handles": overshoot_handles,
            "draw_on_paths": draw_on_paths,
            "gradients": gradient_count,
            "rig_bones": rig_bone_count,
            **({"contrast": scene["contrast"], "layout": scene["layout"]} if scene is not None else {}),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Audit SVG <path> geometry smoothness and cartoon craft rules")
    ap.add_argument("svg", type=Path, help="Input .svg file to audit")
    ap.add_argument("--prefix", type=str, default=None, help="Expected scoped ID prefix (e.g. 'fox-')")
    ap.add_argument("--mode", choices=["cartoon", "draw-on", "studio"], default="cartoon", help="Validation profile")
    ap.add_argument("--xray", type=Path, default=None, help="Write Bezier handle & defect X-Ray overlay SVG")
    ap.add_argument("--json", action="store_true", help="Print full report as JSON")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors")
    ap.add_argument("--no-contrast-layout", action="store_true", help="Skip the contrast & composition pass")
    args = ap.parse_args()

    rep = audit_svg(
        args.svg,
        expected_prefix=args.prefix,
        mode=args.mode,
        xray_out=args.xray,
        contrast_layout=not args.no_contrast_layout,
    )
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        st = rep["stats"]
        status = "PASS" if rep["ok"] and (not args.strict or not rep["warnings"]) else "FAIL"
        print(
            f"[{status}] {rep['file']} — paths={st.get('paths', 0)}, "
            f"curves={st.get('curve_segments', 0)} ({int(st.get('curve_ratio', 0)*100)}%), "
            f"kinks={st.get('near_kinks', 0)}, faceted={st.get('faceted_runs', 0)}, "
            f"errors={len(rep['errors'])}, warnings={len(rep['warnings'])}"
        )
        co, lo = st.get("contrast"), st.get("layout")
        if co:
            print(
                f"  contrast: bg={co['background']}, text_min={co['text_min_ratio']}, "
                f"separation_min={co['separation_min']}, value_range={co['value_range']}, palette={co['palette_colors']}"
            )
        if lo and lo.get("kind") != "empty":
            m = lo["margins_pct"]
            print(
                f"  layout  : {lo['kind']}, coverage={int(lo['coverage'] * 100)}%, "
                f"margins L{m['left']} T{m['top']} R{m['right']} B{m['bottom']}%, "
                f"center_offset={lo['center_offset_pct']}%"
            )
        for e in rep["errors"]:
            print(f"  ERROR [{e['code']}]: {e['message']}")
        for w in rep["warnings"]:
            print(f"  WARN  [{w['code']}]: {w['message']}")
        if args.xray:
            print(f"  X-RAY : {args.xray}")

    if not rep["ok"] or (args.strict and rep["warnings"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
