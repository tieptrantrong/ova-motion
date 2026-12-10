#!/usr/bin/env python3
"""Compile one or more Rive-ready SVG artworks into an interactive 60fps Spring + Joystick + Morph HTML Stage.

Features:
- 2D Faux-3D Joystick Pointer Tracking (`[data-depth]`, `[data-foreshorten]`) with damped harmonic spring smoothing.
- Real-Time Cubic Bezier Path Morphing (`[data-morph-states]`) with spring overshoot & mid-transition retargeting.
- Hierarchical Bone Pose State Transitions (`[data-pivot]` + `[data-bone-states]`).
- Built-in Inspector HUD (`◎ Rig joints`, `◈ 2.5D depth layers`, `∿ Path frames`).
- Dual output modes:
  * Default standalone `.html`: Zero external dependencies, works offline in any browser.
  * `--antigravity-embed`: Uses Antigravity allowlisted Tailwind + semantic CSS tokens for `<agent-embed>`.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List
from xml.sax.saxutils import escape


def _clean_label(svg_path: Path, raw_svg: str) -> str:
    m = re.search(r"<title>(.*?)</title>", raw_svg, flags=re.DOTALL)
    if m:
        t = m.group(1).strip()
        return t.split("—")[0].strip() if "—" in t else t
    stem = re.sub(r"^\d+_(?:rive_)?", "", svg_path.stem)
    return stem.replace("_", " ").title()


def _prepare_svg_markup(raw_svg: str, idx: int) -> str:
    txt = re.sub(r"<\?xml[^>]*\?>", "", raw_svg).strip()
    # Make top-level <svg> responsive inside stage container
    txt = re.sub(
        r"<svg\b([^>]*)>",
        lambda m: (
            "<svg"
            + re.sub(r'\s(?:width|height)="[^"]*"', "", m.group(1))
            + f' data-card-index="{idx}" class="rive-svg-root w-full h-auto block select-none"'
            + ">"
        ),
        txt,
        count=1,
    )
    return txt


RUNTIME_JS = r"""
(() => {
  const NUM_RE = /[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?/g;

  function parsePathStream(d) {
    const nums = [];
    const tpl = d.replace(NUM_RE, (m) => {
      nums.push(parseFloat(m));
      return "\x00";
    }).split("\x00");
    return { tpl, nums };
  }

  function formatPathStream(tpl, nums) {
    let out = tpl[0];
    for (let i = 0; i < nums.length; i++) {
      const v = Math.abs(nums[i]) < 1e-4 ? 0 : Math.round(nums[i] * 100) / 100;
      out += v + tpl[i + 1];
    }
    return out;
  }

  class CardController {
    constructor(panelEl) {
      this.panelEl = panelEl;
      this.svg = panelEl.querySelector("svg.rive-svg-root");
      const vb = (this.svg.getAttribute("viewBox") || "0 0 480 360").trim().split(/[\s,]+/).map(Number);
      this.vbW = vb[2] || 480;
      this.vbH = vb[3] || 360;

      // Joystick spring state (target tx, ty in [-1..1])
      this.targetX = 0;
      this.targetY = 0;
      this.joyX = 0;
      this.joyY = 0;
      this.velX = 0;
      this.velY = 0;

      // Collect [data-depth] parallax / faux-3D head-turn layers
      this.depthLayers = Array.from(this.svg.querySelectorAll("[data-depth]")).map((el) => ({
        el,
        depth: parseFloat(el.getAttribute("data-depth") || "0"),
        foreshorten: parseFloat(el.getAttribute("data-foreshorten") || "0"),
      }));

      // Fallback gaze layers if an older v2 SVG has eye pupils without [data-depth]
      if (this.depthLayers.length === 0) {
        Array.from(this.svg.querySelectorAll("[id*='eye'], [id*='face'], [id*='head']")).slice(0, 6).forEach((el) => {
          const id = (el.id || "").toLowerCase();
          const d = id.includes("eye") ? 0.45 : (id.includes("face") ? 0.30 : 0.18);
          this.depthLayers.push({ el, depth: d, foreshorten: 0 });
        });
      }

      // Collect [data-morph-states] paths & [data-bone-states] rig bones
      const stateSet = new Set();
      this.morphTargets = [];
      this.svg.querySelectorAll("[data-morph-states]").forEach((el) => {
        try {
          const raw = JSON.parse(el.getAttribute("data-morph-states"));
          const parsed = {};
          let baseLen = -1;
          let tpl = null;
          Object.entries(raw).forEach(([st, dStr]) => {
            stateSet.add(st);
            const p = parsePathStream(dStr);
            if (baseLen === -1) {
              baseLen = p.nums.length;
              tpl = p.tpl;
            }
            if (p.nums.length === baseLen) {
              parsed[st] = p.nums;
            }
          });
          const curP = parsePathStream(el.getAttribute("d") || "");
          if (tpl && curP.nums.length === baseLen) {
            this.morphTargets.push({
              el,
              tpl,
              states: parsed,
              cur: Float64Array.from(curP.nums),
              vel: new Float64Array(baseLen),
              goal: Float64Array.from(curP.nums),
            });
          }
        } catch (_) {}
      });

      this.boneTargets = [];
      this.svg.querySelectorAll("[data-bone-states]").forEach((el) => {
        try {
          const raw = JSON.parse(el.getAttribute("data-bone-states"));
          Object.keys(raw).forEach((st) => stateSet.add(st));
          this.boneTargets.push({
            el,
            states: raw,
            cur: { rot: 0, tx: 0, ty: 0, sx: 1, sy: 1 },
            vel: { rot: 0, tx: 0, ty: 0, sx: 0, sy: 0 },
            goal: { rot: 0, tx: 0, ty: 0, sx: 1, sy: 1 },
          });
        } catch (_) {}
      });

      this.states = Array.from(stateSet);
      this.activeState = this.states[0] || null;
      if (this.activeState) {
        this.setState(this.activeState, true);
      }

      this.buildOverlayHUD();
    }

    setState(name, instant = false) {
      if (!this.states.includes(name)) return;
      this.activeState = name;
      this.morphTargets.forEach((m) => {
        const tgt = m.states[name];
        if (!tgt) return;
        for (let i = 0; i < tgt.length; i++) {
          m.goal[i] = tgt[i];
          if (instant) {
            m.cur[i] = tgt[i];
            m.vel[i] = 0;
          }
        }
        if (instant) {
          m.el.setAttribute("d", formatPathStream(m.tpl, m.cur));
        }
      });
      this.boneTargets.forEach((b) => {
        const st = b.states[name] || {};
        const g = {
          rot: st.rot ?? 0,
          tx: st.tx ?? 0,
          ty: st.ty ?? 0,
          sx: st.sx ?? 1,
          sy: st.sy ?? 1,
        };
        b.goal = g;
        if (instant) {
          b.cur = { ...g };
          b.vel = { rot: 0, tx: 0, ty: 0, sx: 0, sy: 0 };
          this.applyBoneTransform(b);
        }
      });

      // Also highlight embedded SVG state pills if present (e.g. Owly / Kibo badge pills)
      this.svg.querySelectorAll("[data-state-pill]").forEach((pill) => {
        const pState = pill.getAttribute("data-state-pill");
        pill.setAttribute("opacity", pState === name ? "1" : "0.52");
      });
    }

    applyBoneTransform(b) {
      const { rot, tx, ty, sx, sy } = b.cur;
      b.el.style.transform = `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`;
    }

    buildOverlayHUD() {
      const ns = "http://www.w3.org/2000/svg";
      const rigG = document.createElementNS(ns, "g");
      rigG.setAttribute("class", "rive-hud-rig");
      rigG.style.display = "none";
      rigG.style.pointerEvents = "none";

      this.svg.querySelectorAll("[data-pivot]").forEach((el) => {
        const parts = (el.getAttribute("data-pivot") || "").split(",");
        if (parts.length !== 2) return;
        const px = parseFloat(parts[0]);
        const py = parseFloat(parts[1]);
        if (Number.isNaN(px) || Number.isNaN(py)) return;

        const ring = document.createElementNS(ns, "circle");
        ring.setAttribute("cx", px);
        ring.setAttribute("cy", py);
        ring.setAttribute("r", "5.5");
        ring.setAttribute("fill", "none");
        ring.setAttribute("stroke", "#22d3ee");
        ring.setAttribute("stroke-width", "1.6");

        const dot = document.createElementNS(ns, "circle");
        dot.setAttribute("cx", px);
        dot.setAttribute("cy", py);
        dot.setAttribute("r", "2.1");
        dot.setAttribute("fill", "#fbbf24");

        rigG.appendChild(ring);
        rigG.appendChild(dot);
      });
      this.svg.appendChild(rigG);
      this.rigOverlay = rigG;

      const depthG = document.createElementNS(ns, "g");
      depthG.setAttribute("class", "rive-hud-depth");
      depthG.style.display = "none";
      depthG.style.pointerEvents = "none";
      this.depthLayers.forEach(({ el, depth }) => {
        try {
          const bb = el.getBBox();
          if (bb.width < 2 || bb.height < 2) return;
          const rect = document.createElementNS(ns, "rect");
          rect.setAttribute("x", bb.x.toFixed(1));
          rect.setAttribute("y", bb.y.toFixed(1));
          rect.setAttribute("width", bb.width.toFixed(1));
          rect.setAttribute("height", bb.height.toFixed(1));
          rect.setAttribute("rx", "4");
          rect.setAttribute("fill", "none");
          rect.setAttribute("stroke", depth >= 0 ? "#a78bfa" : "#f472b6");
          rect.setAttribute("stroke-width", "1.1");
          rect.setAttribute("stroke-dasharray", "4 3");
          const lbl = document.createElementNS(ns, "text");
          lbl.setAttribute("x", (bb.x + 4).toFixed(1));
          lbl.setAttribute("y", Math.max(14, bb.y + 12).toFixed(1));
          lbl.setAttribute("fill", "#f8fafc");
          lbl.setAttribute("font-size", "12");
          lbl.setAttribute("font-family", "monospace");
          lbl.textContent = `z:${depth >= 0 ? "+" : ""}${depth}`;
          depthG.appendChild(rect);
          depthG.appendChild(lbl);
        } catch (_) {}
      });
      this.svg.appendChild(depthG);
      this.depthOverlay = depthG;
    }

    setHudMode(showRig, showDepth, showWire) {
      if (this.rigOverlay) this.rigOverlay.style.display = showRig ? "block" : "none";
      if (this.depthOverlay) this.depthOverlay.style.display = showDepth ? "block" : "none";
      this.svg.classList.toggle("rive-wireframe", showWire);
    }

    step(dt) {
      // 1. Damped harmonic spring for 2D Joystick (stiffness=150, damping=18)
      const kJoy = 150;
      const cJoy = 18;
      const ax = kJoy * (this.targetX - this.joyX) - cJoy * this.velX;
      const ay = kJoy * (this.targetY - this.joyY) - cJoy * this.velY;
      this.velX += ax * dt;
      this.velY += ay * dt;
      this.joyX += this.velX * dt;
      this.joyY += this.velY * dt;

      const maxShiftX = 11.5;
      const maxShiftY = 7.5;
      for (let i = 0; i < this.depthLayers.length; i++) {
        const L = this.depthLayers[i];
        const dx = this.joyX * L.depth * maxShiftX;
        const dy = this.joyY * L.depth * maxShiftY;
        const sx = L.foreshorten ? Math.max(0.84, 1 - Math.abs(this.joyX) * L.foreshorten) : 1;
        const rot = this.joyX * L.depth * 2.2;
        L.el.style.transform = `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scaleX(${sx.toFixed(3)})`;
      }

      // 2. Spring Path Morphing (stiffness=220, damping=20)
      const kMorph = 220;
      const cMorph = 20;
      for (let mIdx = 0; mIdx < this.morphTargets.length; mIdx++) {
        const m = this.morphTargets[mIdx];
        let dirty = false;
        for (let i = 0; i < m.cur.length; i++) {
          const diff = m.goal[i] - m.cur[i];
          if (Math.abs(diff) > 0.004 || Math.abs(m.vel[i]) > 0.004) {
            const acc = kMorph * diff - cMorph * m.vel[i];
            m.vel[i] += acc * dt;
            m.cur[i] += m.vel[i] * dt;
            dirty = true;
          } else if (diff !== 0) {
            m.cur[i] = m.goal[i];
            m.vel[i] = 0;
            dirty = true;
          }
        }
        if (dirty) {
          m.el.setAttribute("d", formatPathStream(m.tpl, m.cur));
        }
      }

      // 3. Spring Bone Poses (stiffness=190, damping=17)
      const kBone = 190;
      const cBone = 17;
      const keys = ["rot", "tx", "ty", "sx", "sy"];
      for (let bIdx = 0; bIdx < this.boneTargets.length; bIdx++) {
        const b = this.boneTargets[bIdx];
        let dirty = false;
        for (let k = 0; k < keys.length; k++) {
          const prop = keys[k];
          const diff = b.goal[prop] - b.cur[prop];
          if (Math.abs(diff) > 0.002 || Math.abs(b.vel[prop]) > 0.002) {
            const acc = kBone * diff - cBone * b.vel[prop];
            b.vel[prop] += acc * dt;
            b.cur[prop] += b.vel[prop] * dt;
            dirty = true;
          }
        }
        if (dirty) this.applyBoneTransform(b);
      }
    }
  }

  const panels = Array.from(document.querySelectorAll(".rive-stage-panel"));
  if (!panels.length) return;
  const controllers = panels.map((p) => new CardController(p));
  let activeIdx = 0;
  let showRig = false;
  let showDepth = false;
  let showWire = false;

  const stateBar = document.getElementById("rive-state-pills");
  const joyDot = document.getElementById("rive-joy-dot");
  const tabBtns = Array.from(document.querySelectorAll("[data-tab-btn]"));

  function renderStateButtons() {
    if (!stateBar) return;
    const ctrl = controllers[activeIdx];
    stateBar.innerHTML = "";
    if (!ctrl.states.length) {
      const span = document.createElement("span");
      span.className = "rive-muted-pill";
      span.textContent = "2.5D Joystick + Idle Loop";
      stateBar.appendChild(span);
      return;
    }
    ctrl.states.forEach((st, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "rive-pill-btn" + (ctrl.activeState === st ? " is-active" : "");
      btn.textContent = `${idx + 1}. ${st.toUpperCase()}`;
      btn.addEventListener("click", () => {
        ctrl.setState(st, false);
        renderStateButtons();
      });
      stateBar.appendChild(btn);
    });
  }

  function activateCard(idx) {
    activeIdx = idx;
    panels.forEach((p, i) => {
      p.style.display = i === idx ? "block" : "none";
    });
    tabBtns.forEach((b, i) => {
      b.classList.toggle("is-active", i === idx);
    });
    controllers[idx].setHudMode(showRig, showDepth, showWire);
    renderStateButtons();
  }

  tabBtns.forEach((btn, idx) => {
    btn.addEventListener("click", () => activateCard(idx));
  });

  // Also wire clicks directly on embedded SVG [data-state-pill] badges!
  controllers.forEach((ctrl) => {
    ctrl.svg.querySelectorAll("[data-state-pill]").forEach((pill) => {
      pill.style.cursor = "pointer";
      pill.addEventListener("click", () => {
        const st = pill.getAttribute("data-state-pill");
        ctrl.setState(st, false);
        renderStateButtons();
      });
    });
  });

  const stageViewport = document.getElementById("rive-stage-viewport");
  if (stageViewport) {
    stageViewport.addEventListener("pointermove", (e) => {
      const rect = stageViewport.getBoundingClientRect();
      const nx = Math.max(-1, Math.min(1, ((e.clientX - rect.left) / Math.max(1, rect.width)) * 2 - 1));
      const ny = Math.max(-1, Math.min(1, ((e.clientY - rect.top) / Math.max(1, rect.height)) * 2 - 1));
      controllers[activeIdx].targetX = nx;
      controllers[activeIdx].targetY = ny;
      if (joyDot) {
        joyDot.style.transform = `translate(${(nx * 9).toFixed(1)}px, ${(ny * 9).toFixed(1)}px)`;
      }
    });
    stageViewport.addEventListener("pointerleave", () => {
      controllers[activeIdx].targetX = 0;
      controllers[activeIdx].targetY = 0;
      if (joyDot) joyDot.style.transform = "translate(0px, 0px)";
    });
  }

  function bindToggle(id, setter) {
    const btn = document.getElementById(id);
    if (!btn) return;
    btn.addEventListener("click", () => {
      const on = setter();
      btn.classList.toggle("is-active", on);
      controllers[activeIdx].setHudMode(showRig, showDepth, showWire);
    });
  }

  bindToggle("btn-toggle-rig", () => (showRig = !showRig));
  bindToggle("btn-toggle-depth", () => (showDepth = !showDepth));
  bindToggle("btn-toggle-wire", () => (showWire = !showWire));

  window.addEventListener("keydown", (e) => {
    const n = parseInt(e.key, 10);
    const ctrl = controllers[activeIdx];
    if (n >= 1 && n <= ctrl.states.length) {
      ctrl.setState(ctrl.states[n - 1], false);
      renderStateButtons();
    }
  });

  activateCard(0);

  let lastTs = performance.now();
  function tick(now) {
    const dt = Math.min(0.033, Math.max(0.001, (now - lastTs) / 1000));
    lastTs = now;
    controllers[activeIdx].step(dt);
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
"""


def compile_stage_html(svg_files: List[Path], title: str, antigravity_embed: bool = False) -> str:
    cards: List[Dict[str, str]] = []
    for idx, f in enumerate(svg_files):
        raw = f.read_text(encoding="utf-8")
        cards.append({
            "label": _clean_label(f, raw),
            "svg": _prepare_svg_markup(raw, idx),
        })

    tabs_html = ""
    if len(cards) > 1:
        btns = []
        for idx, c in enumerate(cards):
            active_cls = " is-active" if idx == 0 else ""
            btns.append(
                f'<button type="button" data-tab-btn="{idx}" class="rive-tab-btn{active_cls}">'
                f'{escape(c["label"])}</button>'
            )
        tabs_html = f'<div class="rive-tabs-row">{"".join(btns)}</div>'

    panels_html = []
    for idx, c in enumerate(cards):
        disp = "block" if idx == 0 else "none"
        panels_html.append(f'<div class="rive-stage-panel" style="display:{disp};">{c["svg"]}</div>')

    if antigravity_embed:
        return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>{escape(title)}</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    .rive-wireframe path {{
      stroke: #22d3ee !important;
      stroke-width: 0.9px !important;
      fill-opacity: 0.22 !important;
    }}
    .rive-tabs-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .rive-tab-btn, .rive-pill-btn, .rive-hud-btn {{
      font-size: 12px;
      line-height: 1.2;
      padding: 6px 10px;
      border-radius: 8px;
      border: 1px solid var(--card-border);
      background: var(--card);
      color: var(--muted-foreground);
      cursor: pointer;
      transition: all 0.15s ease;
      font-weight: 500;
    }}
    .rive-tab-btn.is-active, .rive-pill-btn.is-active, .rive-hud-btn.is-active {{
      background: var(--primary);
      color: var(--primary-foreground);
      border-color: var(--primary);
    }}
    .rive-muted-pill {{
      font-size: 12px;
      color: var(--muted-foreground);
      padding: 4px 8px;
      border-radius: 6px;
      border: 1px dashed var(--card-border);
    }}
  </style>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
  <div class="py-2 space-y-2.5 min-w-0">
    <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--card-border)]">
      {tabs_html}
      <div class="flex flex-wrap items-center gap-1.5">
        <button id="btn-toggle-rig" type="button" class="rive-hud-btn">◎ Rig joints</button>
        <button id="btn-toggle-depth" type="button" class="rive-hud-btn">◈ Depth 2.5D</button>
        <button id="btn-toggle-wire" type="button" class="rive-hud-btn">∿ Path frames</button>
      </div>
    </div>

    <div id="rive-stage-viewport" class="relative w-full max-w-[680px] mx-auto rounded-xl overflow-hidden border border-[var(--card-border)] bg-[var(--card)] shadow-sm">
      {"".join(panels_html)}
      <div class="absolute bottom-2.5 right-2.5 flex items-center gap-2 px-2.5 py-1.5 rounded-lg bg-[var(--card)]/85 backdrop-blur-sm border border-[var(--card-border)] pointer-events-none text-xs text-[var(--muted-foreground)]">
        <span class="relative inline-flex items-center justify-center w-6 h-6 rounded-full border border-[var(--card-border)]">
          <span id="rive-joy-dot" class="w-2 h-2 rounded-full bg-[var(--primary)]"></span>
        </span>
        <span>2D Joystick</span>
      </div>
    </div>

    <div class="flex flex-wrap items-center justify-between gap-2 pt-0.5 text-xs">
      <div class="flex flex-wrap items-center gap-1.5">
        <span class="text-[var(--muted-foreground)] font-medium">State Machine:</span>
        <div id="rive-state-pills" class="flex flex-wrap items-center gap-1.5"></div>
      </div>
      <span class="text-[var(--muted-foreground)]">Move the pointer to turn the 2.5D head · Keys 1–4 change state</span>
    </div>
  </div>
  <script>{RUNTIME_JS}</script>
</body>
</html>
"""

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 20px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0d0f1a;
      color: #f1f5f9;
    }}
    .wrap {{ max-width: 760px; margin: 0 auto; display: grid; gap: 12px; }}
    .bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
    .rive-tabs-row, .pills {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
    .rive-tab-btn, .rive-pill-btn, .rive-hud-btn {{
      font-size: 12px;
      padding: 7px 11px;
      border-radius: 8px;
      border: 1px solid #262b44;
      background: #171a2b;
      color: #94a3b8;
      cursor: pointer;
      font-weight: 600;
    }}
    .rive-tab-btn.is-active, .rive-pill-btn.is-active, .rive-hud-btn.is-active {{
      background: #6366f1;
      border-color: #818cf8;
      color: #ffffff;
    }}
    .rive-muted-pill {{
      font-size: 12px;
      color: #94a3b8;
      padding: 5px 9px;
      border-radius: 6px;
      border: 1px dashed #2d3352;
    }}
    .viewport {{
      position: relative;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid #262b44;
      background: #131626;
    }}
    .rive-svg-root {{ width: 100%; height: auto; display: block; user-select: none; }}
    .rive-wireframe path {{
      stroke: #22d3ee !important;
      stroke-width: 0.9px !important;
      fill-opacity: 0.22 !important;
    }}
    .joy-badge {{
      position: absolute;
      right: 12px;
      bottom: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 10px;
      border-radius: 10px;
      background: rgba(15, 18, 32, 0.82);
      border: 1px solid #2e3559;
      font-size: 12px;
      color: #cbd5e1;
      pointer-events: none;
    }}
    .joy-ring {{
      width: 24px;
      height: 24px;
      border-radius: 999px;
      border: 1px solid #475569;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }}
    .joy-dot {{ width: 8px; height: 8px; border-radius: 999px; background: #38bdf8; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="bar">
      {tabs_html}
      <div class="pills">
        <button id="btn-toggle-rig" type="button" class="rive-hud-btn">◎ Rig joints</button>
        <button id="btn-toggle-depth" type="button" class="rive-hud-btn">◈ Depth 2.5D</button>
        <button id="btn-toggle-wire" type="button" class="rive-hud-btn">∿ Path frames</button>
      </div>
    </div>
    <div id="rive-stage-viewport" class="viewport">
      {"".join(panels_html)}
      <div class="joy-badge">
        <span class="joy-ring"><span id="rive-joy-dot" class="joy-dot"></span></span>
        <span>2D Joystick</span>
      </div>
    </div>
    <div class="bar" style="font-size:12px; color:#94a3b8;">
      <div class="pills">
        <span>State Machine:</span>
        <div id="rive-state-pills" class="pills"></div>
      </div>
      <span>Move the pointer to turn the 2.5D head · Keys 1–4 change state</span>
    </div>
  </div>
  <script>{RUNTIME_JS}</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile Rive-style SVGs into an interactive 60fps HTML Stage")
    ap.add_argument("svgs", nargs="+", type=Path, help="Input SVG file(s)")
    ap.add_argument("-o", "--out", type=Path, required=True, help="Output HTML file")
    ap.add_argument("--title", type=str, default="Rive 2.5D Interactive Vector Stage", help="Document title")
    ap.add_argument("--antigravity-embed", action="store_true", help="Emit Antigravity <agent-embed> themed HTML")
    args = ap.parse_args()

    html = compile_stage_html(args.svgs, title=args.title, antigravity_embed=args.antigravity_embed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html, encoding="utf-8")
    print(f"OK: compiled {len(args.svgs)} SVG card(s) -> {args.out} ({args.out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
