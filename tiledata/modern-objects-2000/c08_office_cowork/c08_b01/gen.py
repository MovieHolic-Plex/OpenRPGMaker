#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — c08_b01.

Category: c08_office_cowork / Batch: c08_b01 (오피스 워크스테이션·파티션·책상 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Perspective: Strict Form-Class A/B/C physical-depth 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def dither_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c_even: tuple[int, int, int, int],
        c_odd: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c_even if (x + y) % 2 == 0 else c_odd)

    def wood_top(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp_name: str,
        base_idx: int,
        hi_idx: int,
        grain_idx: int,
        border_idx: int = 1,
    ) -> None:
        rmp = R[ramp_name]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Subtle top-left warm light falloff + organic plank grain
                c = rmp[base_idx]
                if y <= y0 + 1 or x <= x0 + 2:
                    c = rmp[hi_idx]
                if ((x * 3 + y * 7) % 11 == 0) or (y % 3 == 1 and (x + y * 2) % 5 == 0):
                    c = rmp[grain_idx]
                self.set(x, y, c)
        self.hline(x0, x1, y0, rmp[border_idx])
        self.vline(x0, y0, y1, rmp[border_idx])
        self.vline(x1, y0, y1, rmp[border_idx])
        # Crisp 1px front bevel highlight
        self.hline(x0 + 1, x1 - 1, y1, rmp[hi_idx])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Reusable office sub-assemblies (slim flatscreens, chairs, props)
# ---------------------------------------------------------------------------
def draw_slim_monitor(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    bg: tuple[int, int, int, int],
    stand_x: int | None = None,
    stand_y1: int | None = None,
) -> None:
    """Class B razor-slim 1px bezel LCD/OLED monitor (NEVER chunky CRT top!)."""
    # 1px charcoal bezel with rounded/crisp top glint
    cv.rect(x0, y0, x1, y1, bg)
    cv.hline(x0, x1, y0, R["kuro"][2])
    cv.hline(x0 + 1, x1 - 1, y0, R["kuro"][3])  # 1px top specular bevel
    cv.hline(x0, x1, y1, R["kuro"][1])
    cv.vline(x0, y0, y1, R["kuro"][1])
    cv.vline(x1, y0, y1, R["kuro"][0])
    # Tiny power LED at bottom-right bezel
    cv.set(x1 - 1, y1, R["glass"][5])
    if stand_x is not None and stand_y1 is not None:
        cv.vline(stand_x, y1 + 1, stand_y1, R["steel"][2])
        cv.vline(stand_x + 1, y1 + 1, stand_y1, R["steel"][1])
        cv.hline(stand_x - 2, stand_x + 3, stand_y1, R["steel"][3])


def draw_back_mesh_chair(cv: Canvas, cx: int, y_top: int, y_bot: int, accent: str = "asphalt") -> None:
    """Tucked rolling ergonomic mesh chair seen in 3/4 rear-above view."""
    # Ground contact shadow
    cv.hline(cx - 5, cx + 6, y_bot, R["pavement"][0])
    cv.hline(cx - 4, cx + 5, y_bot - 1, R["pavement"][0])

    # 5-star chrome caster base (y_bot-3 .. y_bot)
    by = y_bot - 2
    cv.hline(cx - 4, cx + 4, by, R["steel"][3])
    cv.hline(cx - 2, cx + 2, by, R["steel"][5])
    # Casters (rear higher/darker, front lower/brighter)
    for ox in (-5, 5):
        cv.set(cx + ox, by, R["steel"][4])
        cv.set(cx + ox, by + 1, R["kuro"][0])
    for ox in (-3, 0, 3):
        cv.set(cx + ox, by + 1, R["steel"][5])
        cv.set(cx + ox, by + 2, R["kuro"][0])

    # Pneumatic cylinder
    cv.vline(cx, y_bot - 5, by, R["steel"][2])
    cv.vline(cx - 1, y_bot - 5, by - 1, R["steel"][4])

    # Seat cushion peeking out + armrests
    seat_y = y_bot - 6
    cv.rect(cx - 5, seat_y - 1, cx + 5, seat_y, R["kuro"][1])
    cv.hline(cx - 4, cx + 4, seat_y - 1, R["kuro"][2])
    # Armrests
    arm_y0 = y_top + 3
    cv.vline(cx - 6, arm_y0, seat_y - 1, R["kuro"][1])
    cv.set(cx - 6, arm_y0, R["kuro"][4])
    cv.vline(cx + 6, arm_y0, seat_y - 1, R["kuro"][0])
    cv.set(cx + 6, arm_y0, R["kuro"][3])

    # Sculpted backrest frame + breathable mesh dither
    cv.rect(cx - 4, y_top + 1, cx + 4, seat_y - 1, R[accent][2])
    cv.dither_rect(cx - 3, y_top + 2, cx + 3, seat_y - 2, R[accent][1], R[accent][3])
    # Lumbar support band across mid-back
    lum_y = (y_top + seat_y) // 2
    cv.hline(cx - 4, cx + 4, lum_y, R["kuro"][2])
    cv.hline(cx - 2, cx + 2, lum_y, R["kuro"][3])
    # Outer polymer frame + top crest bevel
    cv.hline(cx - 3, cx + 3, y_top, R["kuro"][4])
    cv.hline(cx - 4, cx + 4, y_top + 1, R["kuro"][2])
    cv.vline(cx - 5, y_top + 1, seat_y - 2, R["kuro"][2])
    cv.vline(cx + 5, y_top + 1, seat_y - 2, R["kuro"][0])
    cv.hline(cx - 4, cx + 4, seat_y - 1, R["kuro"][0])


# ---------------------------------------------------------------------------
# 1. mo2k-c08-desk-dual-mon (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def gen_desk_dual_mon() -> None:
    cv = Canvas(48, 32)

    # Ground shadow under desk legs & PC tower
    cv.hline(3, 45, 29, R["pavement"][0])
    cv.hline(4, 44, 28, R["pavement"][0])

    # Recessed dark modesty panel & under-desk shadow
    cv.rect(6, 22, 34, 26, R["pavement"][1])
    cv.hline(6, 34, 22, R["pavement"][0])

    # Modern matte-white / brushed-steel frame legs (strictly vertical!)
    cv.rect(4, 22, 6, 29, R["coolwhite"][3])
    cv.vline(4, 22, 29, R["coolwhite"][1])
    cv.vline(5, 22, 28, R["white"][5])
    cv.hline(4, 6, 29, R["steel"][1])

    cv.rect(41, 22, 43, 29, R["coolwhite"][2])
    cv.vline(42, 22, 28, R["coolwhite"][4])
    cv.vline(43, 22, 29, R["coolwhite"][0])
    cv.hline(41, 43, 29, R["steel"][1])

    # Sleek dark workstation mini-tower under right side of desk
    cv.box(34, 22, 40, 29, R["kuro"][1], R["kuro"][0])
    cv.vline(35, 23, 28, R["kuro"][2])
    cv.set(38, 24, R["glass"][5])  # cyan power LED
    cv.hline(36, 38, 26, R["kuro"][3])  # USB front port strip

    # Clean matte-white modern desktop: 10px deep 3/4 top plane (y=10..19)
    cv.rect(3, 10, 44, 19, R["white"][5])
    cv.rect(4, 11, 40, 18, R["white"][6])
    # Subtle soft monitor ambient cast on rear of desktop
    cv.rect(8, 11, 38, 13, R["coolwhite"][4])
    # Strictly vertical & horizontal orthographic outline
    cv.hline(3, 44, 10, R["coolwhite"][1])
    cv.vline(3, 10, 21, R["coolwhite"][1])
    cv.vline(44, 10, 21, R["coolwhite"][0])
    # Crisp 1px front specular edge + 2px front slab + 1px under-eave
    cv.hline(4, 43, 19, R["white"][6])
    cv.hline(4, 43, 20, R["coolwhite"][3])
    cv.hline(3, 44, 21, R["coolwhite"][1])
    cv.hline(4, 43, 22, R["coolwhite"][0])

    # Dual monitor central clamp & V-arm base on rear desk edge
    cv.rect(22, 10, 25, 12, R["steel"][2])
    cv.hline(15, 32, 11, R["steel"][3])
    cv.set(23, 12, R["steel"][4])

    # Left slim monitor (x=8..22, y=2..10): dark-mode IDE code editor
    draw_slim_monitor(cv, 8, 2, 22, 10, R["navy"][0])
    cv.rect(9, 3, 11, 9, R["kuro"][1])  # IDE file explorer sidebar
    cv.hline(9, 10, 4, R["steel"][4])
    cv.hline(9, 11, 6, R["glass"][4])
    cv.hline(9, 10, 8, R["steel"][3])
    # Colorful syntax-highlighted code lines
    cv.hline(13, 17, 4, R["pink"][4])
    cv.hline(18, 20, 4, R["glass"][5])
    cv.hline(14, 19, 5, R["green"][4])
    cv.hline(14, 16, 6, R["yellow"][4])
    cv.hline(17, 21, 6, R["coolwhite"][4])
    cv.hline(13, 18, 8, R["glass"][5])
    cv.hline(14, 20, 9, R["orange"][4])

    # Right slim monitor (x=24..38, y=2..10): bright analytics dashboard & charts
    draw_slim_monitor(cv, 24, 2, 38, 10, R["white"][6])
    cv.hline(25, 37, 3, R["blue"][3])  # top app header
    # Bar chart on left half of screen
    cv.vline(26, 7, 9, R["blue"][4])
    cv.vline(28, 6, 9, R["blue"][3])
    cv.vline(30, 5, 9, R["teal"][3])
    cv.vline(32, 4, 9, R["green"][3])
    # Upward line widget on right half
    cv.set(34, 8, R["orange"][4])
    cv.set(35, 7, R["orange"][4])
    cv.set(36, 5, R["green"][4])
    cv.set(37, 4, R["green"][4])

    # Left desk notepad & pen
    cv.rect(5, 13, 10, 17, R["cream"][5])
    cv.hline(5, 10, 13, R["yellow"][3])
    cv.hline(6, 9, 15, R["coolwhite"][2])
    cv.hline(6, 8, 16, R["coolwhite"][2])
    cv.vline(11, 14, 17, R["blue"][3])

    # Tenkeyless dark keyboard & wireless mouse (1px clear white desk margin before chair)
    cv.rect(15, 13, 27, 16, R["kuro"][1])
    cv.dither_rect(16, 14, 26, 15, R["kuro"][3], R["steel"][4])
    cv.set(16, 14, R["orange"][4])  # accent Esc key
    cv.rect(29, 14, 30, 16, R["kuro"][2])
    cv.set(29, 14, R["steel"][5])

    # Warm terracotta coffee mug on coaster
    cv.rect(36, 15, 39, 18, R["cedar"][3])  # cork coaster
    cv.rect(36, 13, 39, 17, R["orange"][3])
    cv.hline(36, 39, 13, R["white"][6])
    cv.hline(37, 38, 13, R["darkwood"][2])  # hot coffee
    cv.vline(40, 14, 16, R["orange"][4])  # mug handle

    # Rolling ergonomic mesh chair tucked in front-center
    draw_back_mesh_chair(cv, 23, 17, 30, accent="asphalt")

    cv.save("mo2k-c08-desk-dual-mon")


# ---------------------------------------------------------------------------
# 2. mo2k-c08-desk-cubicle-4 (4x3 = 64x48, Class B)
# ---------------------------------------------------------------------------
def gen_desk_cubicle_4() -> None:
    cv = Canvas(64, 48)

    # Rear two ergonomic chairs peeking behind rear workstations (3/4 front-top crest)
    for cx in (17, 46):
        cv.rect(cx - 5, 3, cx + 5, 9, R["kuro"][1])
        cv.hline(cx - 4, cx + 4, 2, R["kuro"][4])
        cv.dither_rect(cx - 4, 4, cx + 4, 8, R["asphalt"][1], R["asphalt"][3])
        cv.vline(cx - 6, 6, 9, R["kuro"][2])
        cv.vline(cx + 6, 6, 9, R["kuro"][0])

    # Floor contact shadows under 4-seat island bench
    cv.hline(4, 60, 44, R["pavement"][0])
    cv.hline(5, 59, 43, R["pavement"][0])

    # Bench oak & black-steel A-frame legs (left, center, right) + under-desk cable trough
    cv.rect(8, 35, 55, 37, R["kuro"][1])
    cv.hline(8, 55, 35, R["kuro"][0])
    for lx in (5, 31, 56):
        cv.rect(lx, 35, lx + 2, 44, R["cedar"][3])
        cv.vline(lx, 35, 44, R["cedar"][1])
        cv.vline(lx + 1, 35, 43, R["cedar"][5])
        cv.vline(lx + 2, 35, 44, R["wood"][1])
        cv.hline(lx, lx + 2, 44, R["kuro"][1])

    # Rear bench desktop (y=9..17, 9px deep parallel 3/4 plane)
    cv.rect(4, 9, 59, 17, R["white"][5])
    cv.rect(5, 10, 58, 16, R["white"][6])
    cv.hline(4, 59, 9, R["coolwhite"][1])
    cv.vline(4, 9, 34, R["coolwhite"][1])
    cv.vline(59, 9, 34, R["coolwhite"][0])

    # Rear-left seat props: slim silver laptop seen from rear lid (facing rear sitter), teal mug, sticky pad
    cv.rect(13, 8, 22, 13, R["steel"][4])
    cv.hline(13, 22, 8, R["steel"][6])   # 1px slim laptop lid top edge
    cv.hline(13, 22, 13, R["steel"][2])  # hinge shadow on desk
    cv.set(17, 10, R["white"][6])        # subtle glowing laptop lid emblem
    cv.set(18, 10, R["white"][5])
    cv.rect(8, 11, 10, 14, R["teal"][3])
    cv.hline(8, 10, 11, R["white"][6])
    cv.rect(25, 11, 28, 14, R["yellow"][4])

    # Rear-right seat props: slim monitor seen from rear + notebook + succulent plant
    cv.rect(40, 6, 51, 13, R["kuro"][2])
    cv.hline(40, 51, 6, R["steel"][4])  # 1px slim top bezel glint
    cv.hline(41, 50, 7, R["kuro"][3])
    cv.rect(44, 9, 47, 14, R["steel"][2])  # rear VESA arm spine
    cv.vline(45, 9, 14, R["steel"][4])
    cv.rect(35, 11, 38, 15, R["cream"][5])
    # Potted desk succulent
    cv.rect(53, 12, 56, 15, R["brick"][4])
    cv.rect(53, 10, 56, 12, R["foliage"][4])
    cv.set(54, 9, R["foliage"][6])
    cv.set(55, 10, R["foliage"][5])

    # Low sage-teal fabric acoustic center screen (x=5..58, y=15..22 — slim 1-2px top profile!)
    cv.rect(5, 15, 58, 22, R["teal"][2])
    cv.dither_rect(6, 16, 57, 21, R["teal"][2], R["teal"][3])
    cv.hline(5, 58, 15, R["teal"][5])  # 1px top felt welt highlight
    cv.hline(5, 58, 16, R["teal"][4])
    cv.hline(5, 58, 22, R["teal"][0])
    cv.vline(5, 15, 22, R["teal"][1])
    cv.vline(58, 15, 22, R["teal"][0])
    # Pinned sticky notes on acoustic screen
    cv.rect(8, 18, 10, 20, R["yellow"][4])
    cv.rect(26, 18, 28, 20, R["pink"][4])
    cv.rect(50, 18, 52, 20, R["yellow"][5])

    # Front bench desktop (y=23..32, 10px deep parallel 3/4 plane + 2px warm oak front edge)
    cv.rect(4, 23, 59, 32, R["white"][5])
    cv.rect(5, 24, 58, 31, R["white"][6])
    cv.rect(5, 23, 58, 24, R["coolwhite"][4])  # subtle screen cast shadow
    cv.hline(5, 58, 32, R["white"][6])  # 1px front specular highlight
    cv.hline(4, 59, 33, R["cedar"][5])  # warm natural oak bullnose trim
    cv.hline(4, 59, 34, R["cedar"][3])
    cv.hline(5, 58, 35, R["wood"][1])  # under-desk eave shadow

    # Perpendicular center cross-divider felt fin (x=31..32, y=9..31 — 2px slim)
    cv.rect(31, 9, 32, 31, R["teal"][3])
    cv.vline(31, 9, 31, R["teal"][5])
    cv.vline(32, 9, 31, R["teal"][1])

    # Front-left station: slim widescreen monitor + keyboard + blue tumbler
    draw_slim_monitor(cv, 11, 17, 24, 25, R["navy"][0], stand_x=17, stand_y1=26)
    # Kanban & code split on front-left monitor
    cv.rect(12, 18, 15, 24, R["kuro"][2])
    cv.hline(12, 14, 19, R["yellow"][4])
    cv.hline(12, 14, 21, R["pink"][4])
    cv.hline(17, 22, 19, R["glass"][5])
    cv.hline(17, 23, 20, R["green"][4])
    cv.hline(18, 21, 22, R["orange"][4])
    cv.hline(17, 22, 23, R["coolwhite"][4])
    # White compact keyboard + mouse + tumbler
    cv.rect(13, 27, 22, 29, R["coolwhite"][2])
    cv.dither_rect(14, 27, 21, 28, R["white"][6], R["coolwhite"][4])
    cv.rect(24, 28, 25, 29, R["coolwhite"][3])
    cv.rect(7, 26, 9, 30, R["blue"][3])
    cv.hline(7, 9, 26, R["steel"][5])

    # Front-right station: slim silver laptop on stand + tablet + red mug
    cv.rect(38, 26, 48, 29, R["steel"][5])  # silver palmrest deck
    cv.hline(38, 48, 29, R["steel"][2])
    draw_slim_monitor(cv, 38, 19, 48, 25, R["white"][6])
    cv.hline(39, 47, 20, R["navy"][2])
    cv.vline(40, 22, 24, R["blue"][4])
    cv.vline(42, 21, 24, R["teal"][4])
    cv.vline(44, 22, 24, R["orange"][4])
    cv.vline(46, 21, 24, R["green"][4])
    cv.dither_rect(39, 26, 47, 27, R["kuro"][2], R["steel"][4])  # chiclet keyboard
    cv.rect(42, 28, 44, 28, R["steel"][3])  # centered trackpad
    # Sketchpad/tablet & red espresso mug
    cv.box(50, 26, 55, 30, R["glass"][1], R["kuro"][1])
    cv.hline(51, 54, 28, R["glass"][5])
    cv.rect(35, 27, 37, 30, R["red"][3])
    cv.hline(35, 37, 27, R["white"][6])

    # Front two tucked ergonomic office chairs
    draw_back_mesh_chair(cv, 17, 30, 45, accent="asphalt")
    draw_back_mesh_chair(cv, 45, 30, 45, accent="tile")

    cv.save("mo2k-c08-desk-cubicle-4")


# ---------------------------------------------------------------------------
# 3. mo2k-c08-desk-lshape-dev (3x3 = 48x48, Class B)
# ---------------------------------------------------------------------------
def gen_desk_lshape_dev() -> None:
    cv = Canvas(48, 48)

    # Ground contact shadows for L-desk legs & PC tower
    cv.hline(4, 18, 45, R["pavement"][0])
    cv.hline(18, 45, 39, R["pavement"][0])
    cv.hline(34, 44, 38, R["pavement"][0])

    # Matte-black steel frame legs & under-desk crossbar
    cv.rect(18, 24, 35, 26, R["kuro"][0])
    # Right frame leg + tempered-glass RGB/cyan developer PC tower
    cv.rect(42, 24, 44, 39, R["kuro"][1])
    cv.vline(43, 24, 38, R["kuro"][2])
    cv.box(35, 25, 41, 38, R["kuro"][1], R["kuro"][0])
    cv.rect(36, 27, 40, 35, R["glass"][0])  # tempered glass side/front window
    # Glowing AIO CPU cooler ring & GPU light bar inside tower
    cv.set(38, 29, R["glass"][5])
    cv.set(37, 30, R["glass"][4])
    cv.set(39, 30, R["pink"][4])
    cv.set(38, 31, R["glass"][5])
    cv.hline(36, 40, 33, R["teal"][4])

    # Inner corner post & left L-return front matte-black legs
    cv.rect(18, 24, 19, 35, R["kuro"][1])
    for lx in (4, 15):
        cv.rect(lx, 40, lx + 1, 45, R["kuro"][1])
        cv.vline(lx, 40, 44, R["kuro"][2])

    # L-shaped rich walnut desktop (strictly orthographic 90-degree L!)
    # Main top wing: x=3..44, y=11..21 (11px deep); Left return wing: x=3..17, y=11..37
    cv.wood_top(3, 11, 44, 21, "wood", base_idx=4, hi_idx=5, grain_idx=3, border_idx=1)
    cv.wood_top(3, 20, 17, 37, "wood", base_idx=4, hi_idx=5, grain_idx=3, border_idx=1)
    # Seamless L-junction cleanup (remove inner border line between the two wings)
    for y in range(12, 22):
        for x in range(4, 17):
            c = R["wood"][5] if (y <= 12 or x <= 5) else R["wood"][4]
            if (x * 3 + y * 7) % 11 == 0:
                c = R["wood"][3]
            cv.set(x, y, c)
    cv.vline(17, 22, 37, R["wood"][1])
    cv.hline(18, 43, 21, R["cedar"][4])  # crisp 1px front bevel on main wing
    cv.hline(4, 16, 37, R["cedar"][4])   # crisp 1px front bevel on left L-wing

    # Main wing front slab thickness (y=22..23) + black steel apron
    cv.hline(18, 44, 22, R["wood"][2])
    cv.hline(18, 44, 23, R["kuro"][1])
    # Left L-wing front slab thickness (y=38..39) + black steel apron
    cv.hline(3, 17, 38, R["wood"][2])
    cv.hline(3, 17, 39, R["kuro"][1])
    # Under-wing shadow on left return bay
    cv.rect(6, 40, 14, 41, R["pavement"][1])

    # Ambient contact shadows on walnut desktop beneath monitors & plant pot
    cv.hline(9, 15, 15, R["wood"][2])
    cv.hline(19, 35, 14, R["wood"][2])
    cv.hline(39, 43, 15, R["wood"][2])

    # Vertical portrait code monitor on left-center (x=8..15, y=2..14)
    draw_slim_monitor(cv, 8, 2, 15, 14, R["ink"][0], stand_x=11, stand_y1=15)
    for ry, col in [
        (3, R["green"][4]),
        (4, R["glass"][5]),
        (6, R["green"][3]),
        (7, R["green"][5]),
        (8, R["yellow"][4]),
        (10, R["glass"][4]),
        (11, R["green"][4]),
        (12, R["pink"][4]),
    ]:
        cv.hline(9, 13 if ry % 2 == 0 else 14, ry, col)

    # Ultrawide developer monitor on center-right (x=17..36, y=4..13)
    draw_slim_monitor(cv, 17, 4, 36, 13, R["navy"][0], stand_x=26, stand_y1=15)
    # Left file tree pane
    cv.rect(18, 5, 20, 12, R["kuro"][1])
    cv.hline(18, 19, 6, R["steel"][4])
    cv.hline(18, 20, 8, R["glass"][5])
    cv.hline(18, 19, 10, R["steel"][3])
    # Center code pane
    cv.hline(22, 26, 6, R["pink"][4])
    cv.hline(27, 29, 6, R["yellow"][4])
    cv.hline(23, 29, 7, R["glass"][5])
    cv.hline(23, 28, 8, R["green"][4])
    cv.hline(22, 27, 10, R["coolwhite"][4])
    cv.hline(23, 29, 11, R["orange"][4])
    # Right telemetry/flamegraph pane
    cv.rect(31, 5, 35, 12, R["ink"][0])
    cv.hline(32, 34, 7, R["teal"][4])
    cv.hline(31, 35, 9, R["orange"][4])
    cv.hline(32, 35, 10, R["red"][4])
    cv.hline(31, 33, 11, R["yellow"][4])

    # Lush desk plant on right corner (pothos/monstera in terracotta pot)
    cv.rect(39, 12, 42, 15, R["brick"][3])
    cv.hline(39, 42, 12, R["brick"][5])
    for px, py, fi in [
        (38, 10, 2), (39, 9, 4), (40, 8, 5), (41, 9, 4), (42, 10, 3), (43, 11, 2),
        (39, 11, 3), (40, 10, 6), (41, 11, 5), (40, 7, 6), (42, 8, 5), (38, 8, 4),
    ]:
        cv.set(px, py, R["foliage"][fi])

    # Extended charcoal deskmat + custom 75% mechanical keyboard + mouse
    cv.rect(18, 15, 37, 20, R["kuro"][1])
    cv.rect(20, 16, 31, 19, R["kuro"][2])
    cv.dither_rect(21, 16, 30, 18, R["coolwhite"][5], R["coolwhite"][3])
    cv.set(20, 16, R["orange"][4])  # artisan Esc keycap
    cv.set(30, 17, R["teal"][4])    # accent Enter keycap
    cv.hline(23, 27, 18, R["teal"][4])  # accent spacebar
    cv.rect(34, 17, 35, 19, R["kuro"][3])
    cv.set(34, 17, R["steel"][5])

    # Left L-wing accessories: studio headphones, espresso mug, dev tablet
    # Studio headphones
    cv.hline(7, 10, 22, R["kuro"][2])
    cv.rect(6, 23, 7, 25, R["steel"][4])
    cv.rect(10, 23, 11, 25, R["steel"][3])
    cv.set(6, 24, R["kuro"][1])
    cv.set(11, 24, R["kuro"][1])
    # Ceramic mug
    cv.rect(13, 24, 15, 27, R["white"][5])
    cv.set(14, 24, R["darkwood"][2])
    # Tablet displaying UI wireframe
    cv.box(6, 29, 13, 34, R["glass"][1], R["kuro"][1])
    cv.hline(7, 12, 30, R["glass"][5])
    cv.rect(7, 31, 9, 33, R["blue"][3])
    cv.hline(10, 12, 32, R["green"][4])

    # High-back dark developer chair tucked into the L-bay
    draw_back_mesh_chair(cv, 28, 24, 44, accent="navy")
    # Headrest crest on dev chair
    cv.rect(25, 22, 31, 24, R["kuro"][2])
    cv.hline(26, 30, 22, R["kuro"][4])

    cv.save("mo2k-c08-desk-lshape-dev")


# ---------------------------------------------------------------------------
# 4. mo2k-c08-desk-standing-adj (2x2 = 32x32, Class B)
# ---------------------------------------------------------------------------
def gen_desk_standing_adj() -> None:
    cv = Canvas(32, 32)

    # Ground contact shadow around T-feet and anti-fatigue floor mat
    cv.hline(2, 29, 29, R["pavement"][0])
    cv.hline(8, 24, 30, R["pavement"][0])

    # Under-desk dual-motor control box & cable Channel (elevated at y=16..18)
    cv.rect(9, 16, 22, 17, R["kuro"][1])
    cv.hline(12, 19, 18, R["kuro"][0])

    # Tall 2-stage motorized telescoping T-legs (showing elevated standing height!)
    for lx, foot_x0, foot_x1 in [(4, 2, 8), (25, 23, 29)]:
        # Outer upper motor column (y=16..22)
        cv.rect(lx, 16, lx + 2, 22, R["kuro"][2])
        cv.vline(lx, 16, 22, R["kuro"][3])
        cv.vline(lx + 2, 16, 22, R["kuro"][0])
        # Inner telescoping chrome/steel lower stage (y=23..27)
        cv.rect(lx, 23, lx + 2, 27, R["steel"][3])
        cv.vline(lx + 1, 23, 27, R["steel"][5])
        cv.vline(lx + 2, 23, 27, R["steel"][1])
        # Flat steel T-foot base (y=28..29)
        cv.hline(foot_x0, foot_x1, 28, R["kuro"][3])
        cv.hline(foot_x0, foot_x1, 29, R["kuro"][1])

    # Cushioned charcoal anti-fatigue standing floor mat centered between feet (y=24..30)
    cv.rect(9, 24, 22, 29, R["asphalt"][2])
    cv.rect(8, 25, 23, 28, R["asphalt"][2])
    cv.dither_rect(10, 26, 21, 28, R["asphalt"][2], R["asphalt"][3])
    cv.hline(9, 22, 24, R["asphalt"][4])   # rounded top-rear ergonomic bevel
    cv.hline(10, 21, 25, R["asphalt"][3])  # inner ergonomic massage ridge
    cv.vline(8, 25, 28, R["asphalt"][3])
    cv.vline(23, 25, 28, R["kuro"][0])
    cv.hline(9, 22, 29, R["kuro"][1])      # thick cushioned front bevel
    cv.hline(9, 22, 30, R["kuro"][0])

    # Elevated natural golden-oak desktop: 7px deep 3/4 plane (x=2..29, y=8..14)
    cv.wood_top(2, 8, 29, 14, "cedar", base_idx=5, hi_idx=6, grain_idx=4, border_idx=2)
    cv.hline(2, 29, 15, R["cedar"][3])  # 1px oak slab front face
    cv.hline(3, 28, 16, R["kuro"][1])   # 1px steel frame shadow

    # Digital height-preset paddle controller under front-right edge
    cv.rect(23, 15, 27, 16, R["kuro"][1])
    cv.set(24, 15, R["glass"][5])  # glowing cyan LED height readout ("112cm")
    cv.set(26, 15, R["steel"][4])

    # Left slim external monitor on pole stand (x=4..15, y=1..9)
    draw_slim_monitor(cv, 4, 1, 15, 9, R["white"][6], stand_x=9, stand_y1=10)
    cv.hline(5, 14, 2, R["blue"][3])
    cv.vline(6, 5, 8, R["blue"][4])
    cv.vline(8, 4, 8, R["teal"][3])
    cv.vline(10, 6, 8, R["orange"][4])
    cv.vline(12, 3, 8, R["green"][4])

    # Right slim silver laptop elevated on aluminum riser stand (x=17..26, y=3..11)
    cv.vline(18, 9, 11, R["steel"][2])  # open aluminum riser legs
    cv.vline(25, 9, 11, R["steel"][1])
    cv.hline(18, 25, 11, R["steel"][3])
    draw_slim_monitor(cv, 17, 3, 26, 8, R["navy"][0])
    cv.hline(18, 23, 4, R["glass"][5])
    cv.hline(19, 24, 5, R["green"][4])
    cv.hline(18, 22, 6, R["yellow"][4])
    # Angled silver laptop keyboard deck on riser
    cv.rect(17, 9, 26, 10, R["steel"][5])
    cv.hline(18, 25, 9, R["kuro"][2])

    # Compact white wireless keyboard & mouse on oak desktop
    cv.rect(6, 11, 14, 13, R["white"][6])
    cv.hline(6, 14, 13, R["coolwhite"][2])
    cv.dither_rect(7, 11, 13, 12, R["white"][6], R["coolwhite"][4])
    cv.set(16, 12, R["white"][6])
    cv.set(16, 13, R["coolwhite"][2])

    cv.save("mo2k-c08-desk-standing-adj")


# ---------------------------------------------------------------------------
# 5. mo2k-c08-desk-cubicle-part (2x2 = 32x32, Class B)
# ---------------------------------------------------------------------------
def gen_desk_cubicle_part() -> None:
    cv = Canvas(32, 32)

    # Ground shadow
    cv.hline(2, 30, 29, R["pavement"][0])
    cv.hline(3, 29, 28, R["pavement"][0])

    # Rear high grey-fabric corporate partition wall (x=2..29, y=2..13)
    cv.rect(2, 2, 29, 13, R["concrete"][3])
    cv.dither_rect(5, 4, 26, 12, R["concrete"][2], R["concrete"][3])
    # 2px brushed-steel top trim rail + center vertical panel seam
    cv.hline(2, 29, 2, R["steel"][5])
    cv.hline(2, 29, 3, R["steel"][2])
    cv.vline(15, 4, 12, R["concrete"][1])

    # Pinned colorful sticky notes & mini wall calendar on grey fabric wall
    cv.rect(6, 5, 8, 7, R["yellow"][4])
    cv.hline(6, 8, 5, R["yellow"][5])
    cv.rect(10, 6, 12, 8, R["pink"][4])
    cv.rect(7, 9, 9, 11, R["glass"][5])
    # Mini calendar on right panel
    cv.rect(22, 5, 25, 9, R["white"][6])
    cv.hline(22, 25, 5, R["red"][3])
    cv.dither_rect(22, 7, 25, 8, R["white"][5], R["coolwhite"][3])

    # Enclosed compact corporate beige/kinari computer desk (x=5..26, y=13..19, 7px deep)
    cv.rect(5, 13, 26, 19, R["kinari"][4])
    cv.rect(6, 14, 25, 18, R["kinari"][5])
    cv.hline(5, 26, 13, R["kinari"][2])
    cv.hline(5, 26, 19, R["kinari"][5])  # 1px front bevel
    cv.hline(5, 26, 20, R["kinari"][2])  # slab thickness
    cv.rect(5, 21, 19, 27, R["pavement"][1])  # under-desk knee recess
    cv.hline(5, 26, 21, R["stone"][0])

    # Under-desk 2-drawer steel pedestal on right (x=20..26, y=21..28)
    cv.box(20, 21, 26, 28, R["concrete"][4], R["concrete"][1])
    cv.hline(21, 25, 22, R["steel"][2])
    cv.hline(20, 26, 24, R["concrete"][1])
    cv.hline(21, 25, 25, R["steel"][2])

    # Left & right enclosing side partition wings (strictly vertical 3/4 orthographic!)
    # Left wing (x=2..4, y=2..28)
    cv.rect(2, 3, 4, 28, R["steel"][3])
    cv.vline(2, 2, 28, R["steel"][1])
    cv.vline(3, 3, 25, R["steel"][5])  # 1px top rail specular line running down wing
    cv.vline(4, 3, 28, R["concrete"][1])
    cv.rect(2, 25, 4, 28, R["steel"][2])  # front vertical end-post face
    cv.hline(2, 4, 28, R["kuro"][1])

    # Right wing (x=27..29, y=2..26, slightly shorter half-return)
    cv.rect(27, 3, 29, 26, R["steel"][2])
    cv.vline(27, 3, 26, R["concrete"][1])
    cv.vline(28, 3, 23, R["steel"][4])
    cv.vline(29, 2, 26, R["steel"][0])
    cv.rect(27, 23, 29, 26, R["steel"][1])
    cv.hline(27, 29, 26, R["kuro"][1])

    # Slim office LCD monitor (x=9..18, y=6..13) with clean corporate spreadsheet UI
    draw_slim_monitor(cv, 9, 6, 18, 13, R["white"][6], stand_x=13, stand_y1=14)
    cv.hline(10, 17, 7, R["green"][3])      # Excel ribbon header
    cv.hline(10, 17, 9, R["coolwhite"][4])  # row divider
    cv.hline(10, 17, 11, R["coolwhite"][4])
    cv.vline(12, 8, 12, R["coolwhite"][3])  # column divider
    cv.hline(13, 16, 8, R["blue"][4])       # active highlighted cell
    cv.hline(13, 15, 10, R["green"][4])
    cv.hline(13, 17, 12, R["teal"][3])

    # 2-tier stacked document file tray on right (x=20..25, y=11..16)
    cv.rect(20, 12, 25, 16, R["steel"][1])
    cv.hline(21, 24, 12, R["white"][6])  # top tray A4 papers
    cv.set(24, 12, R["blue"][4])         # blue folder tab
    cv.hline(20, 25, 14, R["steel"][2])
    cv.hline(21, 24, 15, R["white"][5])  # lower tray papers

    # Compact dark keyboard & mouse
    cv.rect(9, 16, 16, 18, R["kuro"][1])
    cv.hline(10, 15, 17, R["steel"][4])
    cv.set(18, 17, R["kuro"][2])

    # Classic corporate navy-blue fabric task chair tucked in front-left
    draw_back_mesh_chair(cv, 13, 18, 30, accent="navy")

    cv.save("mo2k-c08-desk-cubicle-part")


# ---------------------------------------------------------------------------
# 6. mo2k-c08-desk-architect (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def gen_desk_architect() -> None:
    cv = Canvas(48, 32)

    # Ground shadow under studio trestle legs & stool
    cv.hline(4, 44, 29, R["pavement"][0])
    cv.hline(19, 29, 30, R["pavement"][0])

    # Matte-black studio trestle legs + lower storage shelf holding rolled blueprint tubes
    for lx in (5, 40):
        cv.rect(lx, 22, lx + 2, 29, R["kuro"][2])
        cv.vline(lx, 22, 28, R["kuro"][3])
        cv.vline(lx + 2, 22, 29, R["kuro"][0])
    cv.hline(7, 40, 26, R["kuro"][1])
    cv.hline(7, 40, 27, R["kuro"][0])
    # Rolled white architectural drawing tubes resting on lower trestle shelf
    cv.hline(9, 18, 24, R["white"][5])
    cv.hline(9, 18, 25, R["coolwhite"][3])
    cv.set(9, 24, R["blue"][3])   # rolled cyanotype end spiral
    cv.hline(11, 20, 25, R["white"][6])
    cv.set(11, 25, R["blue"][4])

    # Wide pale-birch studio drafting tabletop: 13px deep 3/4 plane (x=3..44, y=7..19)
    cv.wood_top(3, 7, 44, 19, "cream", base_idx=5, hi_idx=6, grain_idx=4, border_idx=1)
    cv.hline(3, 44, 20, R["cream"][3])  # 2px pale-wood front apron
    cv.hline(3, 44, 21, R["cream"][1])
    cv.hline(5, 42, 22, R["stone"][0])  # eave shadow

    # Articulated red-enamel swing-arm architect lamp clamped to back-left (x=4..13, y=1..8)
    cv.rect(5, 6, 6, 8, R["kuro"][2])  # desk clamp
    cv.set(5, 5, R["steel"][4])
    cv.set(4, 4, R["steel"][4])
    cv.set(4, 3, R["kuro"][2])         # elbow hinge
    cv.set(5, 2, R["steel"][5])
    cv.hline(6, 9, 1, R["steel"][5])   # upper boom arm
    # Red architect lamp cone + warm glowing bulb
    cv.hline(10, 12, 2, R["red"][4])
    cv.hline(9, 13, 3, R["red"][3])
    cv.hline(10, 12, 4, R["yellow"][5])  # warm bulb glow

    # Large spread architectural cyanotype blueprint (x=7..25, y=9..17)
    cv.rect(7, 9, 25, 17, R["white"][6])   # crisp white paper margin
    cv.rect(8, 10, 24, 16, R["blue"][2])   # deep cyanotype field
    # Crisp 1px floorplan rooms, corridors & title block inside blueprint
    cv.box(9, 11, 16, 15, R["blue"][2], R["glass"][6])
    cv.vline(13, 11, 15, R["glass"][6])
    cv.set(13, 13, R["blue"][2])           # doorway opening
    cv.box(17, 11, 23, 14, R["blue"][3], R["white"][6])
    cv.hline(19, 23, 15, R["glass"][5])    # blueprint title block
    # Slightly angled/overlapping white tracing sheet corner + yellow scale ruler
    cv.rect(21, 9, 25, 12, R["white"][5])
    cv.hline(22, 24, 10, R["coolwhite"][3])
    cv.hline(9, 22, 18, R["yellow"][4])    # architect scale ruler
    cv.set(9, 18, R["steel"][5])

    # Fanned Pantone color swatch book (x=27..32, y=8..13)
    cv.vline(27, 9, 13, R["red"][4])
    cv.vline(28, 8, 13, R["orange"][4])
    cv.vline(29, 8, 13, R["yellow"][4])
    cv.vline(30, 8, 13, R["green"][4])
    cv.vline(31, 9, 13, R["teal"][4])
    cv.vline(32, 10, 13, R["blue"][4])
    cv.rect(28, 12, 30, 13, R["white"][6])  # swatch pivot fastener

    # Ceramic marker cup at back-right (x=39..41, y=5..9)
    cv.rect(39, 7, 41, 10, R["white"][5])
    cv.vline(39, 7, 10, R["coolwhite"][2])
    cv.set(39, 5, R["red"][4])
    cv.set(40, 5, R["yellow"][4])
    cv.set(41, 6, R["teal"][4])
    cv.hline(39, 41, 6, R["kuro"][2])

    # Pen-display stylus tablet (x=33..42, y=11..17) + stylus pen
    cv.box(33, 11, 42, 17, R["glass"][0], R["kuro"][1])
    cv.vline(34, 12, 16, R["kuro"][2])  # shortcut express keys
    # 3D architectural wireframe building on tablet canvas
    cv.box(36, 12, 40, 16, R["glass"][0], R["glass"][5])
    cv.hline(37, 41, 13, R["white"][6])
    cv.set(43, 14, R["kuro"][2])        # resting stylus pen
    cv.set(43, 15, R["kuro"][1])
    cv.set(43, 16, R["steel"][5])

    # Studio wooden drafting stool partially tucked in front (x=20..28, y=19..30)
    # 4px deep 3/4 oval wooden stool seat top
    cv.hline(21, 27, 19, R["cedar"][6])
    cv.rect(20, 20, 28, 21, R["cedar"][5])
    cv.hline(21, 27, 22, R["cedar"][4])
    cv.hline(20, 28, 23, R["cedar"][2])  # 1px seat thickness
    # Slender black steel stool legs + footrest ring
    cv.vline(21, 24, 30, R["kuro"][2])
    cv.vline(27, 24, 30, R["kuro"][1])
    cv.vline(24, 24, 29, R["kuro"][0])  # rear leg higher/darker
    cv.hline(21, 27, 27, R["steel"][3])  # chrome footrest ring

    cv.save("mo2k-c08-desk-architect")


# ---------------------------------------------------------------------------
# 7. mo2k-c08-desk-trading-4m (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def gen_desk_trading_4m() -> None:
    cv = Canvas(48, 32)

    # Ground shadow
    cv.hline(3, 45, 29, R["pavement"][0])
    cv.hline(4, 44, 28, R["pavement"][0])

    # Dark charcoal finance desk legs & recessed modesty back
    cv.rect(7, 22, 40, 26, R["ink"][0])
    for lx in (4, 41):
        cv.rect(lx, 22, lx + 2, 29, R["kuro"][1])
        cv.vline(lx, 22, 28, R["kuro"][2])
        cv.vline(lx + 2, 22, 29, R["kuro"][0])
        cv.hline(lx, lx + 2, 29, R["steel"][2])

    # Sleek dark charcoal/slate finance desktop: 7px deep 3/4 plane (x=3..44, y=14..20)
    cv.rect(3, 14, 44, 20, R["kuro"][2])
    cv.rect(4, 15, 43, 19, R["asphalt"][2])
    # Faint green & red stock-monitor ambient reflection on dark desktop
    cv.hline(10, 21, 15, R["green"][0])
    cv.hline(26, 37, 15, R["red"][0])
    cv.hline(3, 44, 14, R["kuro"][0])
    cv.vline(3, 14, 22, R["kuro"][1])
    cv.vline(44, 14, 22, R["kuro"][0])
    # Brushed steel 1px front trim + 2px dark apron
    cv.hline(4, 43, 20, R["steel"][4])
    cv.hline(3, 44, 21, R["kuro"][1])
    cv.hline(3, 44, 22, R["kuro"][0])

    # Heavy-duty central quad-monitor spine post
    cv.rect(23, 13, 24, 16, R["steel"][2])
    cv.hline(21, 26, 15, R["steel"][3])

    # --- 2x2 Quad Array of Razor-Slim Flatscreen Stock Monitors ---
    # Top-Left (x=9..23, y=1..7): Bullish Green Candlestick Rally + Yellow SMA
    draw_slim_monitor(cv, 9, 1, 23, 7, R["ink"][0])
    candles_tl = [(11, 5, 6, True), (13, 4, 6, True), (15, 5, 6, False), (17, 3, 5, True), (19, 2, 4, True), (21, 2, 3, True)]
    for cx, y0, y1, bull in candles_tl:
        cv.vline(cx, y0, y1, R["green"][4] if bull else R["red"][4])
    for sx, sy in [(10, 6), (12, 5), (14, 5), (16, 4), (18, 4), (20, 3), (22, 2)]:
        cv.set(sx, sy, R["yellow"][4])

    # Top-Right (x=24..38, y=1..7): Market Treemap Heatmap (glowing green & red blocks)
    draw_slim_monitor(cv, 24, 1, 38, 7, R["ink"][0])
    cv.rect(25, 2, 29, 4, R["green"][3])
    cv.set(26, 3, R["green"][5])
    cv.rect(30, 2, 33, 4, R["red"][3])
    cv.set(31, 3, R["red"][4])
    cv.rect(34, 2, 37, 3, R["green"][4])
    cv.rect(25, 5, 27, 6, R["red"][4])
    cv.rect(28, 5, 32, 6, R["green"][2])
    cv.rect(33, 4, 37, 6, R["red"][2])
    cv.set(35, 5, R["red"][4])

    # Bottom-Left (x=9..23, y=8..14): Intraday Red Dip -> Sharp Green Breakout
    draw_slim_monitor(cv, 9, 8, 23, 14, R["navy"][0])
    cv.hline(10, 22, 9, R["kuro"][2])  # ticker header
    cv.set(10, 9, R["glass"][5])
    for px, py, c in [
        (10, 11, R["red"][3]), (11, 12, R["red"][4]), (12, 13, R["red"][4]),
        (13, 13, R["red"][3]), (14, 12, R["green"][3]), (15, 12, R["green"][4]),
        (16, 11, R["green"][4]), (17, 11, R["green"][4]), (18, 10, R["green"][5]),
        (19, 10, R["green"][5]), (20, 11, R["red"][4]), (21, 10, R["green"][5]), (22, 9, R["green"][5]),
    ]:
        cv.set(px, py, c)

    # Bottom-Right (x=24..38, y=8..14): Level-2 Orderbook Bid/Ask Depth & Ticker Tape
    draw_slim_monitor(cv, 24, 8, 38, 14, R["ink"][0])
    for ry, gw, rw in [(9, 4, 2), (10, 5, 3), (11, 3, 4), (12, 6, 2), (13, 4, 5)]:
        cv.hline(31 - gw, 30, ry, R["green"][4])
        cv.hline(32, 31 + rw, ry, R["red"][4])
    cv.vline(31, 9, 13, R["yellow"][4])

    # Trader turret intercom phone on left (x=5..10, y=15..19)
    cv.box(5, 15, 10, 19, R["kuro"][1], R["kuro"][0])
    cv.vline(6, 15, 19, R["kuro"][3])  # handset
    cv.set(8, 16, R["green"][4])
    cv.set(9, 16, R["red"][4])
    cv.hline(8, 9, 18, R["steel"][4])

    # Specialized Bloomberg trading keyboard with red/green/yellow hotkey clusters
    cv.rect(16, 16, 29, 19, R["kuro"][0])
    cv.dither_rect(17, 17, 28, 18, R["kuro"][2], R["steel"][4])
    cv.hline(17, 19, 16, R["red"][4])     # SELL / CANCEL block
    cv.hline(20, 23, 16, R["yellow"][4])  # GOVT / CORP / EQUITY yellow keys
    cv.hline(26, 28, 16, R["green"][4])   # BUY / GO green block
    # Mouse + stainless insulated coffee tumbler
    cv.rect(31, 17, 32, 19, R["kuro"][3])
    cv.rect(39, 15, 41, 19, R["steel"][3])
    cv.vline(39, 15, 19, R["steel"][5])
    cv.hline(39, 41, 15, R["kuro"][2])

    # High-back charcoal trading swivel chair tucked in front
    draw_back_mesh_chair(cv, 23, 19, 30, accent="asphalt")

    cv.save("mo2k-c08-desk-trading-4m")


# ---------------------------------------------------------------------------
# 8. mo2k-c08-chair-ergo-mesh (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_chair_ergo_mesh() -> None:
    """Class C ergonomic mesh swivel chair in crisp 3/4 front-above view."""
    cv = Canvas(16, 32)

    # Ground contact shadow beneath 5-star caster footprint
    cv.hline(3, 13, 29, R["pavement"][0])
    cv.hline(4, 12, 28, R["pavement"][0])
    cv.hline(6, 10, 30, R["pavement"][0])

    # 5-star polished chrome caster base with front/back Class C depth offset
    # Rear 2 chrome legs (higher y=25..26, slightly darker steel[2..3])
    cv.hline(3, 6, 25, R["steel"][2])
    cv.hline(9, 12, 25, R["steel"][2])
    cv.set(3, 26, R["kuro"][1])  # rear-left caster
    cv.set(12, 26, R["kuro"][0])  # rear-right caster

    # Central chrome hub + pneumatic gas cylinder (x=7..8, y=21..26)
    cv.rect(7, 21, 8, 26, R["kuro"][1])
    cv.vline(7, 23, 26, R["steel"][5])
    cv.vline(8, 23, 26, R["steel"][3])

    # Front 3 gleaming chrome legs (radiating down-outward y=26..29)
    # Front-left leg
    cv.set(6, 26, R["steel"][5])
    cv.set(5, 26, R["steel"][6])
    cv.set(4, 27, R["steel"][5])
    cv.set(3, 27, R["steel"][4])
    cv.rect(2, 28, 3, 29, R["kuro"][0])
    cv.set(2, 28, R["kuro"][2])
    # Front-right leg
    cv.set(9, 26, R["steel"][4])
    cv.set(10, 26, R["steel"][5])
    cv.set(11, 27, R["steel"][4])
    cv.set(12, 27, R["steel"][3])
    cv.rect(12, 28, 13, 29, R["kuro"][0])
    cv.set(12, 28, R["kuro"][2])
    # Front-center leg
    cv.vline(7, 27, 28, R["steel"][6])
    cv.vline(8, 27, 28, R["steel"][4])
    cv.rect(7, 29, 8, 30, R["kuro"][0])
    cv.set(7, 29, R["kuro"][2])

    # Sculpted high-back charcoal mesh backrest (x=3..12, y=7..16, rounded top shoulders)
    cv.rect(3, 8, 12, 16, R["kuro"][1])
    cv.hline(4, 11, 7, R["kuro"][4])  # sculpted top arch highlight
    # Breathable woven charcoal mesh interior + rear lumbar support band visible through mesh
    cv.dither_rect(4, 8, 11, 15, R["asphalt"][1], R["asphalt"][3])
    cv.hline(4, 11, 12, R["kuro"][2])
    cv.hline(5, 10, 12, R["steel"][2])  # ergonomic lumbar support bar
    cv.vline(3, 8, 15, R["kuro"][3])
    cv.vline(12, 8, 15, R["kuro"][0])

    # Curved ergonomic mesh headrest (x=4..11, y=2..6)
    cv.rect(7, 6, 8, 6, R["kuro"][2])  # twin neck spine posts
    cv.rect(4, 3, 11, 5, R["kuro"][1])
    cv.dither_rect(5, 3, 10, 4, R["asphalt"][2], R["asphalt"][3])
    cv.hline(5, 10, 2, R["kuro"][4])  # rounded 1px top highlight
    cv.vline(4, 3, 4, R["kuro"][3])

    # Contoured 3/4 horizontal mesh seat cushion plane (x=3..12, y=16..20 — 5px deep!)
    cv.rect(3, 16, 12, 19, R["asphalt"][3])
    cv.dither_rect(4, 16, 11, 18, R["asphalt"][2], R["asphalt"][4])
    cv.hline(4, 11, 19, R["kuro"][4])  # padded waterfall front edge highlight
    cv.hline(3, 12, 20, R["kuro"][1])  # 1px front seat pan thickness
    cv.hline(5, 10, 21, R["kuro"][0])  # under-seat tilt mechanism housing

    # Adjustable 3D T-armrests on left (x=1..3) and right (x=12..14)
    # Left armrest: 2px 3/4 top pad + vertical support stem
    cv.rect(1, 13, 3, 14, R["kuro"][4])
    cv.hline(1, 3, 14, R["kuro"][2])
    cv.vline(2, 15, 18, R["kuro"][1])
    cv.set(3, 18, R["kuro"][1])
    # Right armrest
    cv.rect(12, 13, 14, 14, R["kuro"][3])
    cv.hline(12, 14, 14, R["kuro"][1])
    cv.vline(13, 15, 18, R["kuro"][0])
    cv.set(12, 18, R["kuro"][0])

    cv.save("mo2k-c08-chair-ergo-mesh")


# ---------------------------------------------------------------------------
# 9. mo2k-c08-pedestal-drawer (1x2 = 16x32, Class A)
# ---------------------------------------------------------------------------
def gen_pedestal_drawer() -> None:
    """Class A matte-white steel 3-drawer rolling pedestal (6px parallel top + vertical walls)."""
    cv = Canvas(16, 32)

    # Bottom-right ground contact shadow
    cv.hline(3, 14, 30, R["pavement"][0])
    cv.vline(14, 27, 30, R["pavement"][0])

    # Low-profile twin rolling casters beneath cabinet (y=29..30)
    cv.rect(3, 29, 4, 30, R["kuro"][1])
    cv.set(3, 29, R["steel"][3])
    cv.rect(11, 29, 12, 30, R["kuro"][0])
    cv.set(11, 29, R["steel"][2])

    # Strictly vertical outer Class A box silhouette: x=2..13, y=6..28 (ZERO side wall!)
    # 1) 6px deep parallel 3/4 top plane (y=6..11)
    cv.rect(2, 6, 13, 11, R["white"][5])
    cv.hline(2, 13, 6, R["coolwhite"][1])
    cv.vline(2, 6, 28, R["coolwhite"][1])
    cv.vline(13, 6, 28, R["coolwhite"][0])
    # Molded recessed stationery organizer top tray (x=4..11, y=7..10)
    cv.rect(4, 7, 11, 10, R["coolwhite"][2])
    cv.hline(4, 11, 7, R["coolwhite"][1])
    cv.hline(5, 8, 8, R["blue"][4])      # blue pen in tray
    cv.hline(5, 7, 9, R["yellow"][4])    # yellow highlighter
    cv.rect(9, 8, 10, 9, R["orange"][4])  # tiny sticky pad

    # 2) Crisp 1px front edge highlight (y=12) + 1px upper eave shadow (y=13)
    cv.hline(3, 12, 12, R["white"][6])
    cv.hline(3, 12, 13, R["coolwhite"][2])

    # 3) Front vertical matte-white steel face (y=14..28) with subtle left-to-right light falloff
    for y in range(14, 28):
        for x in range(3, 13):
            cv.set(x, y, R["white"][5] if x <= 9 else R["coolwhite"][5])
    cv.hline(2, 13, 28, R["coolwhite"][0])

    # Drawer 1 (shallow pencil drawer y=14..17) + circular silver key lock
    cv.hline(5, 9, 15, R["coolwhite"][2])   # recessed finger pull slot
    cv.set(11, 15, R["steel"][2])           # key lock cylinder
    cv.set(11, 16, R["steel"][4])
    cv.hline(3, 12, 17, R["coolwhite"][1])  # crisp full-width drawer 1/2 seam

    # Drawer 2 (utility box drawer y=18..21)
    cv.hline(3, 12, 18, R["white"][6])      # top drawer-lip highlight
    cv.hline(5, 10, 19, R["coolwhite"][2])  # recessed finger pull
    cv.hline(3, 12, 21, R["coolwhite"][1])  # crisp full-width drawer 2/3 seam

    # Drawer 3 (deep A4 suspension filing drawer y=22..28)
    cv.hline(3, 12, 22, R["white"][6])      # top drawer-lip highlight
    cv.hline(5, 10, 23, R["coolwhite"][2])  # recessed finger pull
    cv.rect(4, 25, 5, 26, R["coolwhite"][3])  # subtle aluminum label holder

    cv.save("mo2k-c08-pedestal-drawer")


# ---------------------------------------------------------------------------
# 10. mo2k-c08-partition-screen (3x2 = 48x32, Class C)
# ---------------------------------------------------------------------------
def gen_partition_screen() -> None:
    """Class C freestanding sage-and-slate fluted acoustic felt divider on slim steel T-feet."""
    cv = Canvas(48, 32)

    # Ground contact shadow under floating screen & steel T-feet
    cv.hline(7, 42, 28, R["pavement"][0])
    cv.hline(9, 15, 30, R["pavement"][0])
    cv.hline(33, 39, 30, R["pavement"][0])

    # Rear tip of slim steel T-feet peeking behind screen (Class C front/back depth offset!)
    for fx in (11, 35):
        cv.hline(fx - 1, fx + 1, 26, R["steel"][1])
        cv.hline(fx - 1, fx + 1, 27, R["steel"][2])

    # Freestanding acoustic felt screen panel (x=4..43, y=3..25)
    # Soft 1px chamfered top corners + slim charcoal-slate perimeter frame (ibushi)
    cv.rect(4, 4, 43, 25, R["ibushi"][1])
    cv.hline(5, 42, 3, R["ibushi"][4])   # 1px slim top bezel highlight (2px total top profile!)
    cv.hline(5, 42, 4, R["ibushi"][2])
    cv.vline(4, 4, 24, R["ibushi"][2])
    cv.vline(43, 4, 24, R["ibushi"][0])
    cv.hline(5, 42, 25, R["ibushi"][0])

    # Interior Zone A: Sage-green CNC-fluted acoustic PET felt (x=5..29, y=5..18)
    for y in range(5, 19):
        for x in range(5, 30):
            if (x - 5) % 4 == 0:
                c = R["midori"][3]  # recessed vertical acoustic V-groove
            elif (x - 5) % 4 == 1:
                c = R["midori"][6] if y <= 7 else R["midori"][5]  # lit rib crest
            else:
                c = R["midori"][5] if (x + y) % 5 == 0 else R["midori"][4]
            cv.set(x, y, c)
    # Top sage felt welt highlight
    cv.hline(5, 29, 5, R["midori"][6])

    # Vertical architectural seam at x=30
    cv.vline(30, 5, 18, R["ibushi"][1])

    # Interior Zone B: Cool slate-blue fluted acoustic felt (x=31..42, y=5..18)
    for y in range(5, 19):
        for x in range(31, 43):
            if (x - 31) % 4 == 0:
                c = R["kawara"][2]
            elif (x - 31) % 4 == 1:
                c = R["kawara"][5] if y <= 7 else R["kawara"][4]
            else:
                c = R["kawara"][4] if (x + y) % 4 == 0 else R["kawara"][3]
            cv.set(x, y, c)
    cv.hline(31, 42, 5, R["kawara"][6])

    # Horizontal tailored felt stitch groove at y=19 + deep slate lower acoustic band (y=20..24)
    cv.hline(5, 42, 19, R["ibushi"][1])
    for y in range(20, 25):
        for x in range(5, 43):
            c = R["kawara"][1] if (x - 5) % 4 == 0 else R["kawara"][2]
            if (x - 5) % 4 == 1 and y == 20:
                c = R["kawara"][3]
            cv.set(x, y, c)

    # Tasteful pinned sprint cards on sage felt zone (adds instant open-office readability)
    cv.rect(9, 8, 11, 10, R["cream"][6])
    cv.hline(9, 11, 8, R["orange"][4])
    cv.rect(13, 8, 15, 10, R["yellow"][5])
    cv.set(14, 8, R["red"][4])
    cv.rect(9, 12, 11, 14, R["white"][6])
    cv.hline(9, 11, 12, R["teal"][4])

    # Slim brushed-steel T-feet clamping bottom of panel & extending forward (y=23..30)
    for fx in (11, 35):
        # Vertical clamp bracket
        cv.rect(fx, 23, fx + 1, 28, R["steel"][3])
        cv.vline(fx, 23, 28, R["steel"][5])
        # Forward flat steel T-bar foot (y=29..30)
        cv.hline(fx - 2, fx + 3, 29, R["steel"][5])
        cv.set(fx - 2, 29, R["steel"][6])
        cv.hline(fx - 2, fx + 3, 30, R["steel"][2])
        # Rubber floor glides at ends
        cv.set(fx - 2, 30, R["kuro"][1])
        cv.set(fx + 3, 30, R["kuro"][1])

    cv.save("mo2k-c08-partition-screen")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Builder (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c08-desk-dual-mon", 3, 2, "B", "Dual-Monitor Desk"),
    ("mo2k-c08-desk-cubicle-4", 4, 3, "B", "4-Seat Bench Desk"),
    ("mo2k-c08-desk-lshape-dev", 3, 3, "B", "L-Shape Dev Desk"),
    ("mo2k-c08-desk-standing-adj", 2, 2, "B", "Standing Motion Desk"),
    ("mo2k-c08-desk-cubicle-part", 2, 2, "B", "High-Part Cubicle"),
    ("mo2k-c08-desk-architect", 3, 2, "B", "Architect Table"),
    ("mo2k-c08-desk-trading-4m", 3, 2, "B", "4-Mon Trading Desk"),
    ("mo2k-c08-chair-ergo-mesh", 1, 2, "C", "Ergo Mesh Chair"),
    ("mo2k-c08-pedestal-drawer", 1, 2, "A", "3-Drawer Pedestal"),
    ("mo2k-c08-partition-screen", 3, 2, "C", "Acoustic Partition"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 288
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 30, 42, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 | c08_b01 - Office Workstations, Partitions & Desks (4x Nearest QA | fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, label) in enumerate(ITEMS):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = header_h + pad + r * cell_h

        dr.rounded_rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            radius=6,
            fill=(42, 42, 56, 255),
            outline=(72, 74, 88, 255),
        )

        png_path = PIECES_DIR / f"{item_id}.png"
        sp = Image.open(png_path).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        # Draw subtle checkerboard + 16px*4 tile grid behind sprite
        bx = cx0 + (cell_w - up.width) // 2
        by = cy0 + 18 + (192 - up.height) // 2
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                chk = (56, 56, 72, 255) if ((gx // 16) + (gy // 16)) % 2 == 0 else (50, 50, 65, 255)
                dr.rectangle([bx + gx, by + gy, bx + gx + 15, by + gy + 15], fill=chk)
        for tx in range(0, up.width + 1, 16 * scale):
            dr.line([(bx + tx, by), (bx + tx, by + up.height)], fill=(84, 88, 106, 255))
        for ty in range(0, up.height + 1, 16 * scale):
            dr.line([(bx, by + ty), (bx + up.width, by + ty)], fill=(84, 88, 106, 255))

        sheet.alpha_composite(up, (bx, by))

        dr.text((cx0 + 12, cy0 + cell_h - 42), f"{item_id}", fill=(242, 238, 234, 255), font=font)
        dr.text(
            (cx0 + 12, cy0 + cell_h - 26),
            f"{tw}x{th} ({sp.width}x{sp.height}px) | Class {fcls} | {label}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_desk_dual_mon()
    gen_desk_cubicle_4()
    gen_desk_lshape_dev()
    gen_desk_standing_adj()
    gen_desk_cubicle_part()
    gen_desk_architect()
    gen_desk_trading_4m()
    gen_chair_ergo_mesh()
    gen_pedestal_drawer()
    gen_partition_screen()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA preview at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
