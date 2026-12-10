#!/usr/bin/env python3
"""Fast Multi-Backend SVG Rasterizer, True-Vector Zoom & QA Contact-Sheet Builder.

Zero Python third-party dependencies! Auto-selects the fastest installed renderer:
  1. `resvg`         (preferred — <15ms Rust SVG renderer, exact clip/mask/arc support)
  2. `rsvg-convert`  (librsvg CLI)
  3. `magick`        (ImageMagick 7+)
  4. `qlmanage`      (macOS built-in QuickLook fallback)

Key features for the AI Visual Review Loop:
- Standard 2x PNG render:
    `python3 render_and_inspect.py card.svg card.png --scale 2`
- TRUE Vector Zoom crop (rewrites temporary `viewBox="x y w h"` before rasterizing — infinite crispness!):
    `python3 render_and_inspect.py card.svg hand_zoom.png --zoom 110,130,90,90 --scale 6`
- 3-Surface QA Strip (Checkerboard Transparent + Light Card + Dark Card in one PNG!):
    `python3 render_and_inspect.py card.svg qa_strip.png --qa-strip`
- Multi-Card Contact Sheet (compare multiple cards side-by-side in one PNG!):
    `python3 render_and_inspect.py --sheet gallery.png card1.svg card2.svg card3.svg card4.svg`
- Auto 4-Panel QA board with a measured scorecard (one PNG to read after every pass):
    `python3 render_and_inspect.py card.svg qa_board.png --qa-panel [--zoom x,y,w,h] [--json] [--strict]`
    A. COMPOSITION  — the card with rule-of-thirds, 3% safe margin, measured subject bbox & centroid
    B. VALUES       — grayscale render + subject luminance histogram (do forms read without hue?)
    C. SILHOUETTE   — stage planes hidden, subject flooded to ink + thumbnail inset (pose readability)
    D. AUTO ZOOM    — true-vector zoom on the densest audit-defect cluster, else the focal/face region
  Metrics come from the rendered pixels (pure-Python PNG decoder, no PIL): silhouette edge dropout
  (share of outline pixels < 1.25:1 against what is behind them; light AND dark UI when transparent),
  subject value range (p5..p95), coverage, safe margins, centroid balance, plus the auditor's WCAG
  text contrast and geometry error/warning counts.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import re
import struct
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape as xml_escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_cartoon_svg as AUD  # noqa: E402  (sibling module, zero third-party deps)

NUMBER_RE = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def detect_backend() -> str:
    for cmd in ("resvg", "rsvg-convert", "magick", "qlmanage"):
        if shutil.which(cmd):
            return cmd
    raise RuntimeError(
        "No SVG rasterizer found. Install `resvg` (`brew install resvg`) or `librsvg` (`brew install librsvg`)."
    )


def read_viewbox(svg_file: Path) -> Tuple[float, float, float, float]:
    tree = ET.parse(svg_file)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "")
    nums = [float(x) for x in NUMBER_RE.findall(vb)]
    if len(nums) == 4 and nums[2] > 0 and nums[3] > 0:
        return (nums[0], nums[1], nums[2], nums[3])
    w = float(NUMBER_RE.findall(root.attrib.get("width", "480"))[0])
    h = float(NUMBER_RE.findall(root.attrib.get("height", "360"))[0])
    return (0.0, 0.0, w, h)


def extract_inner_svg(svg_file: Path) -> Tuple[Tuple[float, float, float, float], str]:
    """Return `(viewBox, inner_xml_without_outer_svg_tags)` for clean nested `<svg>` composition."""
    vb = read_viewbox(svg_file)
    raw = svg_file.read_text(encoding="utf-8")
    # Strip XML declaration if present
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw).strip()
    m_open = re.search(r"<svg\b[^>]*>", raw, flags=re.DOTALL)
    idx_close = raw.rfind("</svg>")
    if not m_open or idx_close == -1:
        raise ValueError(f"Could not extract <svg> body from {svg_file}")
    inner = raw[m_open.end() : idx_close]
    return vb, inner


def rasterize_svg(svg_in: Path, png_out: Path, width_px: int, height_px: int, bg: Optional[str] = None) -> str:
    backend = detect_backend()
    png_out.parent.mkdir(parents=True, exist_ok=True)

    if backend == "resvg":
        cmd = ["resvg", "-w", str(width_px), "-h", str(height_px)]
        if bg:
            cmd.extend(["--background", bg])
        cmd.extend([str(svg_in), str(png_out)])
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return backend

    if backend == "rsvg-convert":
        cmd = ["rsvg-convert", "-w", str(width_px), "-h", str(height_px)]
        if bg:
            cmd.extend(["-b", bg])
        cmd.extend(["-o", str(png_out), str(svg_in)])
        subprocess.run(cmd, check=True)
        return backend

    if backend == "magick":
        cmd = ["magick"]
        if bg:
            cmd.extend(["-background", bg])
        else:
            cmd.extend(["-background", "none"])
        cmd.extend([str(svg_in), "-resize", f"{width_px}x{height_px}", str(png_out)])
        subprocess.run(cmd, check=True)
        return backend

    # macOS qlmanage fallback
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["qlmanage", "-t", "-s", str(max(width_px, height_px)), "-o", td, str(svg_in)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        candidates = list(Path(td).glob("*.png"))
        if not candidates:
            raise RuntimeError("qlmanage failed to produce a PNG thumbnail")
        shutil.move(str(candidates[0]), str(png_out))
    return backend


def rewrite_viewbox_svg(svg_in: Path, zoom: Tuple[float, float, float, float], out_w: int, out_h: int) -> str:
    raw = svg_in.read_text(encoding="utf-8")
    zx, zy, zw, zh = zoom
    new_vb = f'viewBox="{zx:g} {zy:g} {zw:g} {zh:g}"'
    if re.search(r'viewBox="[^"]*"', raw):
        raw = re.sub(r'viewBox="[^"]*"', new_vb, raw, count=1)
    else:
        raw = raw.replace("<svg", f"<svg {new_vb}", 1)
    raw = re.sub(r'\bwidth="[^"]*"', f'width="{out_w}"', raw, count=1)
    raw = re.sub(r'\bheight="[^"]*"', f'height="{out_h}"', raw, count=1)
    return raw


def build_qa_strip_svg(svg_in: Path, pad: int = 20) -> Tuple[str, int, int]:
    """Compose a 3-panel QA SVG (Checkerboard Transparent | Pure White | Deep Slate Dark)."""
    (vx, vy, vw, vh), inner = extract_inner_svg(svg_in)
    pw, ph = int(round(vw)), int(round(vh))
    total_w = pw * 3 + pad * 4
    total_h = ph + pad * 2 + 26

    panels = [
        ("TRANSPARENT CHECKER", "url(#__qa_checker)", "#334155"),
        ("LIGHT SURFACE (#FFFFFF)", "#ffffff", "#334155"),
        ("DARK SURFACE (#131726)", "#131726", "#cbd5e1"),
    ]
    blocks = []
    for i, (label, bg_fill, border_col) in enumerate(panels):
        ox = pad + i * (pw + pad)
        oy = pad + 20
        blocks.append(
            f'<text x="{ox + 6}" y="{pad + 13}" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="11" font-weight="700">{label}</text>'
            f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="10" fill="{bg_fill}" stroke="{border_col}" stroke-width="1.2"/>'
            f'<svg x="{ox}" y="{oy}" width="{pw}" height="{ph}" viewBox="{vx:g} {vy:g} {vw:g} {vh:g}" fill="none">{inner}</svg>'
        )

    composite = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}">
  <defs>
    <pattern id="__qa_checker" width="20" height="20" patternUnits="userSpaceOnUse">
      <rect width="20" height="20" fill="#f1f5f9"/>
      <rect width="10" height="10" fill="#cbd5e1"/>
      <rect x="10" y="10" width="10" height="10" fill="#cbd5e1"/>
    </pattern>
  </defs>
  <rect width="{total_w}" height="{total_h}" fill="#0b0f19"/>
  {"".join(blocks)}
</svg>
"""
    return composite, total_w, total_h


def build_contact_sheet_svg(svg_files: Sequence[Path], cols: int = 2, cell_w: int = 480, pad: int = 24, dark_frame: bool = False) -> Tuple[str, int, int]:
    """Compose N SVG cards into a crisp multi-card contact sheet rendered in one vector pass."""
    n = len(svg_files)
    cols = max(1, min(cols, n))
    rows = int(math.ceil(n / cols))
    cell_h = int(round(cell_w * 0.75))
    label_h = 24
    total_w = cols * cell_w + (cols + 1) * pad
    total_h = rows * (cell_h + label_h) + (rows + 1) * pad

    bg_outer = "#0f172a" if dark_frame else "#f1f5f9"
    card_bg = "#1e293b" if dark_frame else "#ffffff"
    text_col = "#e2e8f0" if dark_frame else "#1e293b"
    border_col = "#334155" if dark_frame else "#cbd5e1"

    cells = []
    for idx, fpath in enumerate(svg_files):
        r, c = divmod(idx, cols)
        ox = pad + c * (cell_w + pad)
        oy = pad + r * (cell_h + label_h + pad)
        (vx, vy, vw, vh), inner = extract_inner_svg(fpath)
        cells.append(
            f'<text x="{ox + 4}" y="{oy + 16}" fill="{text_col}" font-family="ui-sans-serif, system-ui, sans-serif" font-size="13" font-weight="700">{fpath.name}</text>'
            f'<rect x="{ox}" y="{oy + label_h}" width="{cell_w}" height="{cell_h}" rx="12" fill="{card_bg}" stroke="{border_col}" stroke-width="1.2"/>'
            f'<svg x="{ox}" y="{oy + label_h}" width="{cell_w}" height="{cell_h}" viewBox="{vx:g} {vy:g} {vw:g} {vh:g}" fill="none">{inner}</svg>'
        )

    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}">
  <rect width="{total_w}" height="{total_h}" fill="{bg_outer}"/>
  {"".join(cells)}
</svg>
"""
    return doc, total_w, total_h


# ===========================================================================
# Auto 4-Panel QA board
# ===========================================================================

def decode_png(path: Path) -> Tuple[int, int, bytearray]:
    """Minimal pure-Python PNG decoder (8-bit, non-interlaced) -> `(w, h, RGBA bytes)`."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")
    pos, idat, plte, trns = 8, [], b"", b""
    w = h = bit_depth = color_type = interlace = 0
    while pos < len(data):
        (ln,) = struct.unpack(">I", data[pos : pos + 4])
        typ = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat.append(body)
        elif typ == b"PLTE":
            plte = body
        elif typ == b"tRNS":
            trns = body
        elif typ == b"IEND":
            break
    if bit_depth != 8 or interlace:
        raise ValueError(f"Unsupported PNG (bit depth {bit_depth}, interlace {interlace})")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    raw = zlib.decompress(b"".join(idat))
    stride = w * ch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        f = raw[i]
        i += 1
        line = bytearray(raw[i : i + stride])
        i += stride
        if f == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 255
        elif f == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif f == 3:
            for x in range(stride):
                left = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        out[y * stride : (y + 1) * stride] = line
        prev = line
    if color_type == 6:
        return w, h, out
    rgba = bytearray(w * h * 4)
    if color_type == 2:
        rgba[0::4], rgba[1::4], rgba[2::4] = out[0::3], out[1::3], out[2::3]
        rgba[3::4] = b"\xff" * (w * h)
    elif color_type == 0:
        rgba[0::4] = rgba[1::4] = rgba[2::4] = out
        rgba[3::4] = b"\xff" * (w * h)
    elif color_type == 4:
        rgba[0::4] = rgba[1::4] = rgba[2::4] = out[0::2]
        rgba[3::4] = out[1::2]
    else:  # palette
        for k, idx in enumerate(out):
            rgba[k * 4 : k * 4 + 3] = plte[idx * 3 : idx * 3 + 3]
            rgba[k * 4 + 3] = trns[idx] if idx < len(trns) else 255
    return w, h, rgba


_LIN = [AUD._srgb_to_linear(i / 255.0) for i in range(256)]


def _luminance_map(rgba: bytearray, surface: Tuple[int, int, int]) -> List[float]:
    """Per-pixel WCAG relative luminance of the render composited over a solid surface."""
    sr, sg, sb = surface
    lum: List[float] = []
    app = lum.append
    lin = _LIN
    for k in range(0, len(rgba), 4):
        a = rgba[k + 3]
        if a == 255:
            r, g, b = rgba[k], rgba[k + 1], rgba[k + 2]
        else:
            # resvg writes premultiplied-free (straight) RGBA; composite in sRGB like a browser
            t = a / 255.0
            r = int(rgba[k] * t + sr * (1 - t) + 0.5)
            g = int(rgba[k + 1] * t + sg * (1 - t) + 0.5)
            b = int(rgba[k + 2] * t + sb * (1 - t) + 0.5)
        app(0.2126 * lin[r] + 0.7152 * lin[g] + 0.0722 * lin[b])
    return lum


def _percentile(values: List[float], q: float) -> float:
    if not values:
        return 0.0
    v = sorted(values)
    return v[min(len(v) - 1, max(0, int(q * (len(v) - 1))))]


def _svg_variant(svg_in: Path, mutate: Callable[[ET.Element, Tuple[float, float, float, float]], None]) -> str:
    tree = ET.parse(svg_in)
    root = tree.getroot()
    mutate(root, read_viewbox(svg_in))
    return ET.tostring(root, encoding="unicode")


def _hide_stage(root: ET.Element, vb: Tuple[float, float, float, float]) -> None:
    """Hide stage planes and overlay UI so only the character/subject remains."""
    for L in AUD.analyze_scene(root, vb)["layers"]:
        if L.background or L.ui or L.text:
            L.el.set("display", "none")


def _wrap_in_filter(root: ET.Element, vb: Tuple[float, float, float, float], fid: str, primitives: str,
                    backdrop: Optional[str] = None) -> None:
    vx, vy, vw, vh = vb
    flt = ET.fromstring(
        f'<filter xmlns="{SVG_NS}" id="{fid}" filterUnits="userSpaceOnUse" x="{vx - vw}" y="{vy - vh}" '
        f'width="{vw * 3}" height="{vh * 3}" color-interpolation-filters="sRGB">{primitives}</filter>'
    )
    defs = ET.Element(f"{{{SVG_NS}}}defs")
    defs.append(flt)
    g = ET.Element(f"{{{SVG_NS}}}g", {"filter": f"url(#{fid})"})
    for ch in list(root):
        if AUD.local_tag(ch.tag) in ("defs", "title", "desc", "style", "metadata"):
            continue
        root.remove(ch)
        g.append(ch)
    root.insert(0, defs)
    if backdrop:
        root.append(ET.Element(f"{{{SVG_NS}}}rect", {"x": f"{vx}", "y": f"{vy}", "width": f"{vw}", "height": f"{vh}", "fill": backdrop}))
    root.append(g)


GRAY_FILTER = (
    '<feColorMatrix type="matrix" values="0.2126 0.7152 0.0722 0 0 0.2126 0.7152 0.0722 0 0 '
    '0.2126 0.7152 0.0722 0 0 0 0 0 1 0"/>'
)
SILHOUETTE_FILTER = '<feFlood flood-color="#1e1b1b"/><feComposite in2="SourceAlpha" operator="in"/>'


def _render_text(svg_text: str, png_out: Path, w: int, h: int, bg: Optional[str] = None) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tf:
        tf.write(svg_text)
        tmp = Path(tf.name)
    try:
        return rasterize_svg(tmp, png_out, w, h, bg=bg)
    finally:
        tmp.unlink(missing_ok=True)


def _grade(value: Optional[float], good: float, ok: float, higher_is_better: bool = True) -> str:
    if value is None:
        return "N/A"
    if higher_is_better:
        return "PASS" if value >= good else ("WARN" if value >= ok else "FAIL")
    return "PASS" if value <= good else ("WARN" if value <= ok else "FAIL")


def measure_pixels(full: bytearray, subj: bytearray, w: int, h: int, transparent: bool) -> Dict[str, Any]:
    """Silhouette, value and layout metrics from two RGBA renders of the same size."""
    n = w * h
    alpha = subj[3::4]
    cnt = 0
    sx = sy = sa = 0.0
    x0, y0, x1, y1 = w, h, -1, -1
    for idx in range(n):
        a = alpha[idx]
        if a >= 128:
            cnt += 1
            y, x = divmod(idx, w)
            if x < x0:
                x0 = x
            if x > x1:
                x1 = x
            if y < y0:
                y0 = y
            if y > y1:
                y1 = y
        if a:
            y, x = divmod(idx, w)
            sx += a * x
            sy += a * y
            sa += a
    res: Dict[str, Any] = {"subject_pixels": cnt}
    if cnt == 0:
        return res
    res["bbox_px"] = [x0, y0, x1 + 1, y1 + 1]
    res["coverage"] = (x1 + 1 - x0) * (y1 + 1 - y0) / float(n)
    res["fill"] = cnt / float(n)
    res["margins"] = {"left": x0 / w, "top": y0 / h, "right": (w - 1 - x1) / w, "bottom": (h - 1 - y1) / h}
    cx, cy = sx / sa, sy / sa
    res["centroid_px"] = [cx, cy]
    res["center_offset"] = [(cx + 0.5) / w - 0.5, (cy + 0.5) / h - 0.5]

    surfaces = [("light UI", (255, 255, 255)), ("dark UI", (0x13, 0x17, 0x26))] if transparent else [("card", (255, 255, 255))]
    res["surfaces"] = {}
    for name, surf in surfaces:
        lum = _luminance_map(full, surf)
        inner = [lum[k] for k in range(n) if alpha[k] >= 128]
        lo, hi = _percentile(inner, 0.05), _percentile(inner, 0.95)
        pairs = low = 0
        d = 2
        for k in range(n):
            if alpha[k] < 230:
                continue
            y, x = divmod(k, w)
            for nx, ny in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
                if 0 <= nx < w and 0 <= ny < h:
                    j = ny * w + nx
                    if alpha[j] <= 25:
                        pairs += 1
                        if AUD.luminance_ratio(lum[k], lum[j]) < 1.25:
                            low += 1
        hist = [0] * 24
        for v in inner:
            hist[min(23, int(v ** (1 / 2.2) * 24))] += 1  # perceptual (gamma) bins
        res["surfaces"][name] = {
            "value_range": AUD.luminance_ratio(hi, lo),
            "edge_pairs": pairs,
            "edge_dropout": (low / pairs) if pairs else None,
            "histogram": hist,
            "p5": lo,
            "p95": hi,
        }
    return res


def _auto_zoom_region(vb: Tuple[float, float, float, float], defect_pts: List[Tuple[float, float, float]],
                      subject_box: Optional[Tuple[float, float, float, float]]) -> Tuple[Tuple[float, float, float, float], str]:
    vx, vy, vw, vh = vb
    zw, zh = 0.32 * vw, 0.32 * vh
    label = "focal / face region"
    if defect_pts:
        r = 0.12 * min(vw, vh)
        def score(p: Tuple[float, float, float]) -> Tuple[int, float]:
            near_q = [q for q in defect_pts if math.hypot(p[0] - q[0], p[1] - q[1]) <= r]
            return (len(near_q), sum(q[2] for q in near_q))  # more defects first, then bigger defect area

        best = max(defect_pts, key=score)
        near = [q for q in defect_pts if math.hypot(best[0] - q[0], best[1] - q[1]) <= r]
        cx = sum(q[0] for q in near) / len(near)
        cy = sum(q[1] for q in near) / len(near)
        label = f"{len(near)} audit defect(s) near ({cx:.0f},{cy:.0f})"
    elif subject_box is not None:
        bx0, by0, bx1, by1 = subject_box
        bw, bh = bx1 - bx0, by1 - by0
        zw = max(0.2 * vw, min(0.5 * vw, 0.55 * max(bw, bh * vw / vh)))
        zh = zw * vh / vw
        cx, cy = (bx0 + bx1) / 2.0, by0 + 0.3 * bh
    else:
        cx, cy = vx + vw / 2.0, vy + vh / 2.0
    x = min(max(cx - zw / 2.0, vx), vx + vw - zw)
    y = min(max(cy - zh / 2.0, vy), vy + vh - zh)
    return (x, y, zw, zh), label


STATUS_COLORS = {"PASS": "#22c55e", "WARN": "#f59e0b", "FAIL": "#ef4444", "N/A": "#64748b"}


def build_qa_panel(svg_in: Path, png_out: Path, zoom: Optional[Tuple[float, float, float, float]] = None,
                   cell_w: int = 520, scale: float = 2.0, mode: str = "cartoon") -> Dict[str, Any]:
    vb = read_viewbox(svg_in)
    vx, vy, vw, vh = vb
    cell_h = int(round(cell_w * vh / vw))

    report = AUD.audit_svg(svg_in, mode=mode)
    root = ET.parse(svg_in).getroot()
    scene = AUD.analyze_scene(root, vb, mode=mode)
    transparent = scene["contrast"]["background"] == "transparent"
    layout_kind = scene["layout"].get("kind", "character")

    # Metrics renders at ~480px on the long side
    ak = 480.0 / max(vw, vh)
    aw, ah = max(32, int(round(vw * ak))), max(32, int(round(vh * ak)))
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        backend = rasterize_svg(svg_in, tdp / "full_a.png", aw, ah)
        _render_text(_svg_variant(svg_in, _hide_stage), tdp / "subj_a.png", aw, ah)
        fw, fh, full = decode_png(tdp / "full_a.png")
        sw_, sh_, subj = decode_png(tdp / "subj_a.png")
        if (fw, fh) != (sw_, sh_):
            raise RuntimeError("metric renders differ in size")
        px = measure_pixels(full, subj, fw, fh, transparent)

        # Display renders
        dw, dh = int(round(cell_w * scale)), int(round(cell_h * scale))
        rasterize_svg(svg_in, tdp / "A.png", dw, dh)
        _render_text(
            _svg_variant(svg_in, lambda r, v: _wrap_in_filter(r, v, "__qa_gray", GRAY_FILTER, "#ffffff" if transparent else None)),
            tdp / "B.png", dw, dh,
        )

        def silhouette(r: ET.Element, v: Tuple[float, float, float, float]) -> None:
            _hide_stage(r, v)
            _wrap_in_filter(r, v, "__qa_sil", SILHOUETTE_FILTER, "#f8fafc")

        _render_text(_svg_variant(svg_in, silhouette), tdp / "C.png", dw, dh)

        defect_pts: List[Tuple[float, float, float]] = [(w["at"][0], w["at"][1], 0.0) for w in report["warnings"] if "at" in w]
        defect_pts += [((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0, AUD.bbox_area(b)) for _k, b in scene["markers"]]
        subject_box = None
        if "bbox_px" in px:
            bx = px["bbox_px"]
            subject_box = (vx + bx[0] / ak, vy + bx[1] / ak, vx + bx[2] / ak, vy + bx[3] / ak)
        if zoom is not None:
            zregion, zlabel = zoom, "manual --zoom region"
        else:
            zregion, zlabel = _auto_zoom_region(vb, defect_pts, subject_box)
        _render_text(rewrite_viewbox_svg(svg_in, zregion, dw, dh), tdp / "D.png", dw, dh)
        imgs = {k: base64.b64encode((tdp / f"{k}.png").read_bytes()).decode("ascii") for k in "ABCD"}

    # ---- Scorecard --------------------------------------------------------
    checks: List[Tuple[str, str, str]] = []  # (name, value, status)
    edge = [(name, sm["edge_dropout"], _grade(sm["edge_dropout"], 0.20, 0.40, higher_is_better=False))
            for name, sm in px.get("surfaces", {}).items()]
    for name, drop, status in edge:
        value = "n/a" if drop is None else f"{drop * 100:.0f}% of outline < 1.25:1"
        others_pass = [o for o, _d, st in edge if o != name and st == "PASS"]
        if status == "FAIL" and others_pass:
            # A transparent asset designed for one UI theme: flag, do not fail the card
            status, value = "WARN", value + f" (only {others_pass[0]} safe)"
        checks.append((f"Silhouette edge vs {name}", value, status))
    main_s = next(iter(px.get("surfaces", {}).values()), None)
    if main_s:
        checks.append(("Subject value range", f"{main_s['value_range']:.1f}:1 (p5..p95)", _grade(main_s["value_range"], 4.0, 2.5)))
    tmin = scene["contrast"]["text_min_ratio"]
    checks.append(("Text contrast (WCAG)", "no <text>" if tmin is None else f"min {tmin:.2f}:1", _grade(tmin, 4.5, 3.0)))
    if "coverage" in px and layout_kind != "scene":
        bx = px["bbox_px"]
        span = max((bx[2] - bx[0]) / fw, (bx[3] - bx[1]) / fh)  # dominant dimension: fair to tall rigs
        cov_status = "PASS" if 0.45 <= span <= 0.94 else ("WARN" if 0.30 <= span <= 0.97 else "FAIL")
        checks.append(("Subject size", f"spans {span * 100:.0f}% of card ({px['coverage'] * 100:.0f}% bbox area)", cov_status))
        mg = px["margins"]
        mmin = min(mg.values())
        side = min(mg, key=mg.get)
        checks.append(("Safe margin", f"min {mmin * 100:.1f}% ({side})", _grade(mmin, 0.03, 0.005)))
        ox, oy = px["center_offset"]
        bal = "PASS" if abs(ox) <= 0.10 and -0.12 <= oy <= 0.12 else ("WARN" if abs(ox) <= 0.15 and -0.18 <= oy <= 0.15 else "FAIL")
        checks.append(("Visual balance", f"centroid {ox * 100:+.0f}% / {oy * 100:+.0f}%", bal))
    elif layout_kind == "scene":
        checks.append(("Layout", "world scene: margins/balance skipped", "N/A"))
    n_err, n_warn = len(report["errors"]), len(report["warnings"])
    checks.append(("Geometry & contrast audit", f"{n_err} error(s), {n_warn} warning(s)", "FAIL" if n_err else ("WARN" if n_warn else "PASS")))
    statuses = [c[2] for c in checks]
    verdict = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")

    # ---- Compose board ----------------------------------------------------
    pad, head, title_h = 16, 26, 44
    rows = int(math.ceil(len(checks) / 2.0))
    score_h = 18 + rows * 24 + 10
    W = 2 * cell_w + 3 * pad
    H = title_h + 2 * (head + cell_h) + 3 * pad + score_h
    k = cell_w / vw  # canvas units -> cell px

    def cell_origin(i: int) -> Tuple[float, float]:
        r, c = divmod(i, 2)
        return pad + c * (cell_w + pad), title_h + pad + r * (head + cell_h + pad)

    def to_cell(ox: float, oy: float, x: float, y: float) -> Tuple[float, float]:
        return ox + (x - vx) * k, oy + head + (y - vy) * k

    meta_line = f"{vw:g}x{vh:g} · bg {scene['contrast']['background']} · {layout_kind} · audit --mode {mode} · {backend}"
    parts: List[str] = []
    font = 'font-family="ui-sans-serif, system-ui, -apple-system, sans-serif"'
    mono = 'font-family="ui-monospace, SFMono-Regular, Menlo, monospace"'
    parts.append(f'<rect width="{W}" height="{H}" fill="#0b0f19"/>')
    parts.append(
        f'<text x="{pad}" y="28" fill="#e2e8f0" {font} font-size="17" font-weight="700">{xml_escape(svg_in.name)}</text>'
        f'<text x="{pad + 8 + len(svg_in.name) * 9.4:.0f}" y="28" fill="#64748b" {mono} font-size="11">'
        f'{xml_escape(meta_line)}</text>'
        f'<rect x="{W - pad - 92}" y="12" width="92" height="24" rx="12" fill="{STATUS_COLORS[verdict]}"/>'
        f'<text x="{W - pad - 46}" y="28.5" text-anchor="middle" fill="#0b0f19" {font} font-size="13" font-weight="800">{verdict}</text>'
    )
    titles = [
        ("A · COMPOSITION", "thirds · 3% safe margin · subject bbox · centroid"),
        ("B · VALUES", "grayscale + subject luminance histogram"),
        ("C · SILHOUETTE", "stage & UI hidden, subject as ink · thumbnail"),
        ("D · AUTO ZOOM", f"{vw / zregion[2]:.1f}x · {zlabel}"),
    ]
    for i, key in enumerate("ABCD"):
        ox, oy = cell_origin(i)
        t1, t2 = titles[i]
        parts.append(
            f'<text x="{ox + 2}" y="{oy + 17}" fill="#cbd5e1" {font} font-size="12.5" font-weight="800" letter-spacing="0.6">{t1}</text>'
            f'<text x="{ox + 2 + len(t1) * 8.6:.0f}" y="{oy + 17}" fill="#64748b" {font} font-size="11">{xml_escape(t2)}</text>'
        )
        if key == "A" and transparent:
            parts.append(f'<rect x="{ox}" y="{oy + head}" width="{cell_w}" height="{cell_h}" fill="url(#__qa_checker)"/>')
        parts.append(
            f'<image x="{ox}" y="{oy + head}" width="{cell_w}" height="{cell_h}" preserveAspectRatio="none" '
            f'href="data:image/png;base64,{imgs[key]}"/>'
            f'<rect x="{ox}" y="{oy + head}" width="{cell_w}" height="{cell_h}" fill="none" stroke="#334155" stroke-width="1"/>'
        )

    # A overlays
    ax, ay = cell_origin(0)
    for t in (1, 2):
        gx = ax + cell_w * t / 3.0
        gy = ay + head + cell_h * t / 3.0
        parts.append(
            f'<line x1="{gx:.1f}" y1="{ay + head}" x2="{gx:.1f}" y2="{ay + head + cell_h}" stroke="#22d3ee" stroke-width="0.8" stroke-dasharray="3 5" opacity="0.75"/>'
            f'<line x1="{ax}" y1="{gy:.1f}" x2="{ax + cell_w}" y2="{gy:.1f}" stroke="#22d3ee" stroke-width="0.8" stroke-dasharray="3 5" opacity="0.75"/>'
        )
    parts.append(
        f'<rect x="{ax + 0.03 * cell_w:.1f}" y="{ay + head + 0.03 * cell_h:.1f}" width="{0.94 * cell_w:.1f}" height="{0.94 * cell_h:.1f}" '
        f'fill="none" stroke="#f43f5e" stroke-width="0.9" stroke-dasharray="6 4" opacity="0.8"/>'
    )
    if subject_box is not None:
        p0 = to_cell(ax, ay, subject_box[0], subject_box[1])
        p1 = to_cell(ax, ay, subject_box[2], subject_box[3])
        parts.append(f'<rect x="{p0[0]:.1f}" y="{p0[1]:.1f}" width="{p1[0] - p0[0]:.1f}" height="{p1[1] - p0[1]:.1f}" fill="none" stroke="#e879f9" stroke-width="1.6"/>')
        cxp, cyp = px["centroid_px"]
        c = to_cell(ax, ay, vx + (cxp + 0.5) / ak, vy + (cyp + 0.5) / ak)
        mid = (ax + cell_w / 2.0, ay + head + cell_h / 2.0)
        parts.append(
            f'<circle cx="{mid[0]:.1f}" cy="{mid[1]:.1f}" r="3" fill="#22d3ee"/>'
            f'<line x1="{mid[0]:.1f}" y1="{mid[1]:.1f}" x2="{c[0]:.1f}" y2="{c[1]:.1f}" stroke="#e879f9" stroke-width="1.2" stroke-dasharray="2 2"/>'
            f'<path d="M{c[0] - 9:.1f},{c[1]:.1f}H{c[0] + 9:.1f}M{c[0]:.1f},{c[1] - 9:.1f}V{c[1] + 9:.1f}" stroke="#0b0f19" stroke-width="4"/>'
            f'<path d="M{c[0] - 9:.1f},{c[1]:.1f}H{c[0] + 9:.1f}M{c[0]:.1f},{c[1] - 9:.1f}V{c[1] + 9:.1f}" stroke="#e879f9" stroke-width="2"/>'
        )
    for _kind, b in scene["markers"]:
        p0 = to_cell(ax, ay, b[0], b[1])
        p1 = to_cell(ax, ay, b[2], b[3])
        parts.append(f'<rect x="{p0[0]:.1f}" y="{p0[1]:.1f}" width="{p1[0] - p0[0]:.1f}" height="{p1[1] - p0[1]:.1f}" fill="none" stroke="#f97316" stroke-width="1.6" stroke-dasharray="3 2"/>')
    z0 = to_cell(ax, ay, zregion[0], zregion[1])
    z1 = to_cell(ax, ay, zregion[0] + zregion[2], zregion[1] + zregion[3])
    parts.append(
        f'<rect x="{z0[0]:.1f}" y="{z0[1]:.1f}" width="{z1[0] - z0[0]:.1f}" height="{z1[1] - z0[1]:.1f}" fill="none" stroke="#facc15" stroke-width="1.4"/>'
        f'<text x="{z0[0] + 3:.1f}" y="{z0[1] - 3:.1f}" fill="#facc15" {font} font-size="10" font-weight="800">D</text>'
    )

    # B histogram
    if main_s:
        bx, by = cell_origin(1)
        hw, hh = 150, 54
        hx, hy = bx + cell_w - hw - 8, by + head + cell_h - hh - 8
        hist = main_s["histogram"]
        mx = max(hist) or 1
        bars = "".join(
            f'<rect x="{hx + 6 + j * (hw - 12) / 24.0:.1f}" y="{hy + hh - 14 - (hh - 22) * v / mx:.1f}" '
            f'width="{(hw - 12) / 24.0 - 1:.1f}" height="{(hh - 22) * v / mx:.1f}" fill="#{int(j / 23 * 255):02x}{int(j / 23 * 255):02x}{int(j / 23 * 255):02x}" stroke="#475569" stroke-width="0.3"/>'
            for j, v in enumerate(hist)
        )
        parts.append(
            f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="6" fill="#0f172a" fill-opacity="0.88" stroke="#334155"/>{bars}'
            f'<text x="{hx + 6}" y="{hy + hh - 4}" fill="#94a3b8" {mono} font-size="8.5">subject L · range {main_s["value_range"]:.1f}:1</text>'
        )

    # C thumbnail inset (icon-size readability)
    cx0, cy0 = cell_origin(2)
    tw = 72
    th = tw * vh / vw
    tx, ty = cx0 + cell_w - tw - 8, cy0 + head + cell_h - th - 8
    parts.append(
        f'<rect x="{tx - 3}" y="{ty - 3}" width="{tw + 6}" height="{th + 6}" rx="4" fill="#0f172a" stroke="#475569"/>'
        + (f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th:.1f}" fill="#ffffff"/>' if transparent else "")
        + f'<image x="{tx}" y="{ty}" width="{tw}" height="{th:.1f}" preserveAspectRatio="none" href="data:image/png;base64,{imgs["A"]}"/>'
        f'<text x="{tx}" y="{ty - 6}" fill="#94a3b8" {mono} font-size="8.5">{tw}px thumb</text>'
    )

    # Scorecard
    sy0 = H - score_h - pad / 2
    parts.append(f'<text x="{pad}" y="{sy0 + 12}" fill="#94a3b8" {font} font-size="11" font-weight="800" letter-spacing="0.6">SCORECARD</text>')
    col_w = (W - 2 * pad) / 2.0
    for i, (name, value, status) in enumerate(checks):
        r, c = i % rows, i // rows
        x = pad + c * col_w
        y = sy0 + 20 + r * 24
        parts.append(
            f'<rect x="{x}" y="{y}" width="46" height="17" rx="8.5" fill="{STATUS_COLORS[status]}"/>'
            f'<text x="{x + 23}" y="{y + 12.3}" text-anchor="middle" fill="#0b0f19" {font} font-size="9.5" font-weight="800">{status}</text>'
            f'<text x="{x + 54}" y="{y + 12.5}" fill="#e2e8f0" {font} font-size="12" font-weight="600">{xml_escape(name)}</text>'
            f'<text x="{x + 240}" y="{y + 12.5}" fill="#94a3b8" {mono} font-size="11">{xml_escape(value)}</text>'
        )

    board = (
        f'<svg xmlns="{SVG_NS}" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        f'<defs><pattern id="__qa_checker" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<rect width="16" height="16" fill="#f1f5f9"/><rect width="8" height="8" fill="#cbd5e1"/>'
        f'<rect x="8" y="8" width="8" height="8" fill="#cbd5e1"/></pattern></defs>'
        f'{"".join(parts)}</svg>'
    )
    _render_text(board, png_out, int(round(W * scale)), int(round(H * scale)))

    def r3(v: Any) -> Any:
        if isinstance(v, float):
            return round(v, 3)
        if isinstance(v, list):
            return [r3(x) for x in v]
        if isinstance(v, dict):
            return {kk: r3(vv) for kk, vv in v.items() if kk != "histogram"}
        return v

    return {
        "file": str(svg_in),
        "board": str(png_out),
        "verdict": verdict,
        "checks": [{"name": n, "value": v, "status": s} for n, v, s in checks],
        "zoom_region": [round(v, 1) for v in zregion],
        "zoom_reason": zlabel,
        "pixels": r3(px),
        "audit": {"errors": report["errors"], "warnings": report["warnings"]},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Render SVG cartoon paths to PNG, vector-zoom crops, QA strips & sheets")
    ap.add_argument("inputs", nargs="*", type=Path, help="Input SVG (and output PNG, unless --sheet is used)")
    ap.add_argument("--scale", type=float, default=2.0, help="Rasterization scale factor (default: 2.0)")
    ap.add_argument("--zoom", type=str, default=None, help="True vector zoom region 'x,y,w,h' in SVG viewBox units")
    ap.add_argument("--bg", type=str, default=None, help="Optional solid background hex (e.g. '#ffffff')")
    ap.add_argument("--qa-strip", action="store_true", help="Render 3-panel Transparent/Light/Dark QA strip")
    ap.add_argument("--sheet", type=Path, default=None, help="Render contact sheet PNG from all input SVGs")
    ap.add_argument("--cols", type=int, default=2, help="Columns for --sheet (default: 2)")
    ap.add_argument("--qa-panel", "--qa4", dest="qa_panel", action="store_true",
                    help="Render the Auto 4-Panel QA board (composition, values, silhouette, auto zoom + scorecard)")
    ap.add_argument("--mode", choices=["cartoon", "draw-on", "studio"], default="cartoon", help="Audit profile for --qa-panel")
    ap.add_argument("--json", action="store_true", help="With --qa-panel: print the full metric report as JSON")
    ap.add_argument("--strict", action="store_true", help="With --qa-panel: exit 1 when the verdict is FAIL")
    args = ap.parse_args()

    if args.sheet:
        if not args.inputs:
            ap.error("--sheet requires at least one input .svg file")
        doc, tw, th = build_contact_sheet_svg(args.inputs, cols=args.cols)
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tf:
            tf.write(doc)
            tmp_svg = Path(tf.name)
        try:
            backend = rasterize_svg(tmp_svg, args.sheet, int(round(tw * args.scale * 0.75)), int(round(th * args.scale * 0.75)))
        finally:
            tmp_svg.unlink(missing_ok=True)
        print(f"OK [{backend}]: contact sheet -> {args.sheet} ({len(args.inputs)} cards)")
        return

    if len(args.inputs) != 2:
        ap.error("Provide `<input.svg> <output.png>` (or `--sheet <out.png> <card1.svg> ...`)")

    svg_in, png_out = args.inputs[0], args.inputs[1]

    zoom_box: Optional[Tuple[float, float, float, float]] = None
    if args.zoom:
        parts = [float(x.strip()) for x in args.zoom.split(",")]
        if len(parts) != 4 or parts[2] <= 0 or parts[3] <= 0:
            ap.error("--zoom expects 'x,y,w,h' with positive w and h")
        zoom_box = (parts[0], parts[1], parts[2], parts[3])

    if args.qa_panel:
        rep = build_qa_panel(svg_in, png_out, zoom=zoom_box, scale=max(1.0, args.scale), mode=args.mode)
        if args.json:
            print(json.dumps(rep, indent=2, ensure_ascii=False))
        else:
            print(f"[{rep['verdict']}] 4-panel QA board -> {png_out}")
            for c in rep["checks"]:
                print(f"  {c['status']:<4}  {c['name']:<32} {c['value']}")
            print(f"  zoom D: {rep['zoom_region']} ({rep['zoom_reason']})")
        if args.strict and rep["verdict"] == "FAIL":
            sys.exit(1)
        return

    if args.qa_strip:
        doc, tw, th = build_qa_strip_svg(svg_in)
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tf:
            tf.write(doc)
            tmp_svg = Path(tf.name)
        try:
            backend = rasterize_svg(tmp_svg, png_out, int(round(tw * 1.5)), int(round(th * 1.5)))
        finally:
            tmp_svg.unlink(missing_ok=True)
        print(f"OK [{backend}]: 3-surface QA strip -> {png_out}")
        return

    if zoom_box is not None:
        zx, zy, zw, zh = zoom_box
        out_w = max(64, int(round(zw * args.scale)))
        out_h = max(64, int(round(zh * args.scale)))
        zoomed_xml = rewrite_viewbox_svg(svg_in, (zx, zy, zw, zh), out_w, out_h)
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as tf:
            tf.write(zoomed_xml)
            tmp_svg = Path(tf.name)
        try:
            backend = rasterize_svg(tmp_svg, png_out, out_w, out_h, bg=args.bg)
        finally:
            tmp_svg.unlink(missing_ok=True)
        print(f"OK [{backend}]: vector zoom ({zx:g},{zy:g},{zw:g},{zh:g}) @{args.scale:g}x -> {png_out} ({out_w}x{out_h}px)")
        return

    _, _, vw, vh = read_viewbox(svg_in)
    out_w = max(32, int(round(vw * args.scale)))
    out_h = max(32, int(round(vh * args.scale)))
    backend = rasterize_svg(svg_in, png_out, out_w, out_h, bg=args.bg)
    print(f"OK [{backend}]: {svg_in.name} -> {png_out} ({out_w}x{out_h}px)")


if __name__ == "__main__":
    main()
