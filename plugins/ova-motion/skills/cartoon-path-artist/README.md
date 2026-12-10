# Cartoon Path Artist v2 (`cartoon-path-artist`) — Rive Marketplace & Studio Vector Engine 🎨✨

Bộ **Agent Skill chuyên sâu giúp AI vẽ ảnh Vector `<path>` (SVG) đẳng cấp Rive Marketplace & Studio** — tương thích hoàn toàn với **Google Antigravity**, **Claude Code**, **Codex**, **Cursor**, và **OpenCode**.

100% Python stdlib (0 thư viện `pip` hay `npm` ngoài), tích hợp engine điêu khắc khối **Lineless 2.5D Clay/Plush**, **Subsurface Bounce Glow**, **Grazing Rim-Light**, **Pinless Capsule Bone Rig (`data-pivot`)** học trực tiếp từ các tác phẩm Featured trên **`https://rive.app/marketplace/`** (*Sobo*, *Owly*, *JcToon Marty/Zombie*, *Interactive Aquarium*), kết hợp cùng tinh hoa từ **6 open-source GitHub repositories** (`MengTo/Skills`, `arlinamid/draw-better-svg`, `Griffin2/claudedraw`, `nolangz/pixel2motion`, `JDhruv14/line-art-animation`, `code-katz/claude-illustrate-skill`).

---

## Hệ thống 7 Chế độ Thẩm mỹ (Rive 2.5D & Classic 2D Vector)

| Nhóm | Mode | Cảm hứng & Đặc trưng Kỹ thuật `<path>` |
|---|---|---|
| **Rive 2.5D** | **`R1: rive-clay-plush`** | **Lineless 2.5D Plush/Clay** (*Sobo*, *Owly*): 0 viền đen, gradient cầu 4 điểm có ánh sáng dội ngược (*bounce light*), tán xạ dưới da màu đào ấm (`subsurface_svg`), bóng AO lông vũ nổi 3D, mắt thủy tinh 5 lớp (`rive_glossy_eye`) & đom đóm phát sáng cộng hưởng. |
| **Rive 2.5D** | **`R2: rive-neon-rig`** | **JcToon Pinless Character Rig** (*Marty*, *Zombie*, *Jazz Manouche*): Khớp xương capsule tiếp tuyến chung không lộ khe hở khi xoay (`pinless_capsule_path` + `data-pivot`), tách lớp chi xa/gần bằng sắc độ + bóng đổ AO, và **Rim-Light Cyan/Amber sắc lẹm** trên sân khấu tối. |
| **Rive 2.5D** | **`R3: rive-world-scene`** | **Multi-Depth Atmospheric World** (*Interactive Aquarium*, *StudioRun*): 5 lớp chiều sâu khí quyển, luồng nắng xuyên nước (*volumetric god-rays*), dàn nhân vật 2.5D & cụm nút State Machine tương tác. |
| **Studio 2D** | **`C1: outlined-cartoon`** | Mực ấm `#1e1b1b`, viền 3 cấp (`2.8 / 2.0 / 1.4 px`), hàn bóng `union_outline`, nét vuốt nhọn `tapered_sliver`. |
| **Studio 2D** | **`C2: cel-sticker`** | Đổ bóng Cel-Shading 3 sắc độ + viền bế decal trắng `sticker_wrap` kèm kiss-cut nổi bật trên cả Light & Dark UI. |
| **Studio 2D** | **`C3: ink-brush`** | 0 thuộc tính `stroke=` cứng nhắc! Đa giác cọ lực nhấn `brush_outline_broken`, tô lệch mảng `slipped_brush_shape` & gạch bóng `-52°`. |
| **Motion** | **`C4: draw-on`** | Tách lớp nhân vật ngữ nghĩa + nét `pathLength="1"` tự vẽ mượt mà cho CSS / GSAP / Rive / VideoScribe / ActivePresenter. |

---

## Cấu trúc thư mục

```text
cartoon-path-artist/
├── SKILL.md                                    # Bộ định tuyến 7 chế độ (R1–R3 & C1–C4) + Quy trình 6 bước
├── references/
│   ├── rive-marketplace-25d-craft.md           # 5 Định luật Rive Marketplace: Clay Gradient, Subsurface, Rim-Light, Pinless Rig
│   ├── cartoon-styles-and-palettes.md          # Bảng màu & thông số nét cho Outlined, Cel-Sticker, Ink-Brush, Bold-Pop, Draw-On
│   ├── path-anatomy-and-construction.md        # Tỷ lệ đầu/thân, đầu Loomis 3/4, IK 2 xương & Luật bàn tay (Handedness)
│   └── bezier-craft-and-antipatterns.md        # 16 lỗi SVG kinh điển của AI + cách trị & Rubric chấm điểm 10/10
├── scripts/
│   ├── cartoon_path_kit.py                     # Engine Python v2: Cubic Bézier G1, Rive 2.5D Clay, Rim-Light, Pinless Rig, Eyes
│   ├── audit_cartoon_svg.py                    # Linter kiểm định hình học path, dangling url(#), filter clipping & X-Ray SVG
│   └── render_and_inspect.py                   # Xuất PNG siêu tốc (resvg), True-Vector 6x Zoom, QA Strip & Contact Sheet
└── examples/
    ├── 05_rive_sobo_forest_spirit.py & .svg    # [R1] Tinh linh mầm cây Sobo 2.5D Plush + đom đóm phát sáng
    ├── 06_rive_owly_plush_mascot.py & .svg     # [R1] Cú bông Owly 3D lông nổi + nút State Machine (HAPPY/CURIOUS/SLEEPY)
    ├── 07_rive_marty_neon_rig.py & .svg        # [R2] Nhân vật Marty Rig khớp xương kèm Rim-Light Cyan/Amber
    ├── 08_rive_aquarium_world.py & .svg        # [R3] Thế giới Thủy cung 5 lớp chiều sâu & tia nắng xuyên nước
    ├── 01_outlined_coder_fox.py & .svg         # [C1] Cáo lập trình viên Outlined Cartoon
    ├── 02_cel_sticker_astro_cat.py & .svg      # [C2] Sticker decal Mèo phi hành gia Cel-Shaded
    ├── 03_ink_brush_coffee_owl.py & .svg       # [C3] Cú đêm cà phê cọ mực Ink-Brush
    └── 04_draw_on_idea_bulb_bot.py & .svg      # [C4] Robot bóng đèn tự vẽ nét Bézier (Draw-On)
```
