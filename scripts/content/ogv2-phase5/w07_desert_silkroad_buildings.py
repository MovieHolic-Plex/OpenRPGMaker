#!/usr/bin/env python3
"""OGv2 Phase 5 Worker P5-07 — Silk Road & Oasis Desert Buildings (`desert_east`, Pure 1-Pass).

Generates 6 authentic 3/4 top-down Silk Road & Oasis architectural sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255, pv=0, av=0, pure_black=0,
zero text/letters — geometric mosaic arabesques only):
  1. de-ogv2-bld-turquoise-madrasa.png  (112x112, 7x7) — Samarkand Turquoise Dome & Pishtaq Portal (dx=3)
  2. de-ogv2-bld-caravanserai-inn.png   (112x96,  7x6) — Two-story Silk Road Caravanserai Inn (dx=3)
  3. de-ogv2-bld-hammam-bath.png        (96x80,   6x5) — Oasis Public Bathhouse Hammam w/ Star-Oculi (dx=2..3)
  4. de-ogv2-bld-astrologer-tower.png   (64x112,  4x7) — Desert Astronomer & Alchemist Tower (dx=1..2)
  5. de-ogv2-bld-bazaar-vault-hall.png  (96x80,   6x5) — Covered Grand Bazaar Vaulted Arcade (dx=2..3)
  6. de-ogv2-bld-qanat-waterhouse.png   (64x80,   4x5) — Oasis Windcatcher Spring Pavilion (dx=1..2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Silk Road & Oasis Architectural Craft Helpers
# ---------------------------------------------------------------------------


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def draw_ground_shadow(cv: Canvas, x0: int, y_base: int, x1: int, right_ext: int = 3, y_top_right: int | None = None) -> None:
    """Grounded bottom-right contact shadow in warm dark soil/ink (strictly opaque 255)."""
    c_deep = R["ink"][0]
    c_mid = R["soil"][0]
    cv.hline(x0 + 1, x1 + right_ext - 1, y_base, c_deep)
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, x1 + right_ext, y_base + 1, c_mid)
    if y_top_right is not None:
        for y in range(y_top_right, y_base + 1):
            w = 1 if y < y_top_right + 6 else (2 if y < (y_top_right + y_base) // 2 else right_ext)
            for dx in range(1, w + 1):
                c = c_deep if dx == 1 else c_mid
                cv.px(x1 + dx, y, c)


def draw_sandstone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 5,
    warmth: int = 0,
    seed: int = 7,
) -> None:
    """Dressed desert sandstone / sun-baked limestone ashlar wall with top-left light & right shade."""
    cr = R["cream"]
    cd = R["cedar"]
    so = R["soil"]
    width = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_idx = ry // course_h
        in_row = ry % course_h
        stagger = (row_idx % 2) * 4
        for x in range(x0, x1 + 1):
            rx = x - x0
            col_idx = (rx + stagger) // 8
            in_col = (rx + stagger) % 8
            h = _hash2(col_idx, row_idx, seed)
            # Horizontal lighting gradient (sunlit left -> warm shaded right)
            grad = (rx * 100) // width
            if x == x0 or y == y0:
                c = cr[0]
            elif x == x1:
                c = so[1]
            elif x == x0 + 1:
                c = cr[5] if in_row < course_h - 1 else cr[3]
            elif x >= x1 - 2:
                c = cd[2] if in_row == course_h - 1 else (cr[1] if x == x1 - 1 else cr[2])
            elif in_row == course_h - 1:
                # Mortar joint shadow
                c = cr[2] if grad < 65 else cr[1]
            elif in_col == 0 and in_row > 0:
                c = cr[2] if grad < 70 else cr[1]
            elif in_row == 0:
                # Upper block bevel highlight
                c = cr[5] if grad < 55 else cr[4]
            else:
                if warmth > 0:
                    tone = 5 if (grad < 35 and h % 5 == 0) else (4 if grad < 68 else 3)
                    c = cd[tone] if (h % 3 == 0) else cr[min(5, tone)]
                else:
                    if grad < 30:
                        c = cr[5] if h % 4 == 0 else cr[4]
                    elif grad < 72:
                        c = cd[5] if h % 5 == 0 else (cr[3] if h % 6 == 1 else cr[4])
                    else:
                        c = cr[3] if h % 3 else cd[4]
            cv.px(x, y, c)


def draw_adobe_plaster_wall(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 19) -> None:
    """Sun-baked smooth desert adobe plaster with subtle earthen texture & soft bevels."""
    cr = R["cream"]
    cd = R["cedar"]
    kn = R["kinari"]
    so = R["soil"]
    width = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            rx = x - x0
            grad = (rx * 100) // width
            h = _hash2(x // 2, y // 2, seed)
            if x == x0:
                c = so[1]
            elif x == x1:
                c = so[0]
            elif x == x0 + 1:
                c = cr[5]
            elif x >= x1 - 2:
                c = cd[2] if x == x1 - 1 else cd[3]
            else:
                if grad < 32:
                    c = cr[5] if h % 5 < 2 else (kn[4] if h % 7 == 0 else cd[6])
                elif grad < 72:
                    c = cd[5] if h % 4 == 0 else (cr[4] if h % 3 else cd[4])
                else:
                    c = cd[4] if h % 3 == 0 else cr[2]
                # Occasional subtle mudbrick patch
                if _hash2(x, y, seed + 3) % 29 == 0 and y0 + 3 < y < y1 - 3:
                    c = cd[3] if grad >= 50 else cr[3]
            cv.px(x, y, c)


def draw_terrace_roof_34(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    parapet_style: str = "crenel",
    warm_adobe: bool = False,
    seed: int = 31,
) -> None:
    """Clear 3/4 flat desert roof deck with raised parapet on N/W/E/S edges and interior parapet drop-shadow."""
    cr = R["cream"]
    cd = R["cedar"]
    so = R["soil"]
    # Roof flat deck interior
    for y in range(y0 + 3, y1 - 2):
        for x in range(x0 + 3, x1 - 2):
            gx = (x - x0) % 8
            gy = (y - y0) % 6
            h = _hash2(x // 4, y // 3, seed)
            if warm_adobe:
                base = cd[5] if (x - x0) < (x1 - x0) * 2 // 3 else cd[4]
                if h % 5 == 0:
                    base = cr[4]
                elif h % 9 == 0:
                    base = cd[6]
            else:
                base = cr[5] if (x - x0) < (x1 - x0) // 2 else cr[4]
                if gx == 0 or gy == 0:
                    base = cr[3]
                elif h % 6 == 0:
                    base = cr[6] if (x - x0) < (x1 - x0) // 2 else cd[5]
            # Interior shadow cast by north & west parapet walls (top-left sun)
            if y <= y0 + 5 or x <= x0 + 5:
                base = cd[3] if warm_adobe else cr[2]
            cv.px(x, y, base)

    # Outer walls of parapet (W, E, N, S)
    # West parapet top-surface (3px wide)
    for y in range(y0 + 1, y1):
        cv.px(x0, y, so[1])
        cv.px(x0 + 1, y, cr[6] if not warm_adobe else cd[6])
        cv.px(x0 + 2, y, cr[4] if not warm_adobe else cd[5])
    # East parapet top-surface (3px wide)
    for y in range(y0 + 1, y1):
        cv.px(x1 - 2, y, cr[4] if not warm_adobe else cd[5])
        cv.px(x1 - 1, y, cr[2] if not warm_adobe else cd[3])
        cv.px(x1, y, so[1])

    # North parapet w/ optional stepped desert merlons
    for x in range(x0, x1 + 1):
        merlon = parapet_style == "crenel" and ((x - x0) % 6 in (1, 2, 3, 4))
        top_y = y0 - 2 if merlon else y0
        cv.px(x, top_y, so[1])
        cv.px(x, top_y + 1, cr[6] if not warm_adobe else cd[6])
        for yy in range(top_y + 2, y0 + 3):
            cv.px(x, yy, cr[4] if not warm_adobe else cd[4])

    # South (front) parapet top lip + cornice face
    cv.hline(x0 + 1, x1 - 1, y1 - 2, cr[6] if not warm_adobe else cd[6])
    cv.hline(x0 + 1, x1 - 1, y1 - 1, cr[4] if not warm_adobe else cd[4])
    cv.hline(x0, x1, y1, so[1])


def draw_pointed_arch_opening(
    cv: Canvas,
    cx: int,
    apex_y: int,
    spring_y: int,
    bot_y: int,
    half_w: int,
    rim_colors: list[Color],
    fill_top: Color,
    fill_bot: Color,
    rim_thick: int = 2,
) -> None:
    """Two-centered pointed Islamic arch with stepped rim voussoirs and shaded interior recess."""
    rise = max(1, spring_y - apex_y)
    for y in range(apex_y - rim_thick, bot_y + 1):
        if y <= spring_y:
            t = max(0.0, (y - apex_y) / rise)
            hw_in = int(round(half_w * (t ** 0.72))) if y >= apex_y else -1
            t_out = max(0.0, (y - (apex_y - rim_thick)) / (rise + rim_thick))
            hw_out = int(round((half_w + rim_thick) * (t_out ** 0.72)))
        else:
            hw_in = half_w
            hw_out = half_w + rim_thick

        for dx in range(-hw_out, hw_out + 1):
            x = cx + dx
            adx = abs(dx)
            if y >= apex_y and adx <= hw_in:
                # Recessed interior
                c = fill_top if y < (apex_y + bot_y) // 2 else fill_bot
                # Soffit inner left shadow from top-left light
                if dx < -hw_in + 2 or y < apex_y + 3:
                    c = R["ink"][0]
                cv.px(x, y, c)
            else:
                # Arch rim voussoir
                ang_step = (abs(dx) + (spring_y - y)) // 3
                c = rim_colors[ang_step % len(rim_colors)]
                if adx == hw_out or y == apex_y - rim_thick:
                    c = R["soil"][1] if dx > 0 else rim_colors[-1]
                cv.px(x, y, c)


def draw_ribbed_dome(
    cv: Canvas,
    cx: int,
    base_y: int,
    rx: int,
    ry: int,
    palette_mode: str = "turquoise",
    n_ribs: int = 7,
    bulbous: bool = True,
) -> None:
    """3D-shaded ribbed Samarkand turquoise melon dome or cream lime-plaster dome."""
    if palette_mode == "turquoise":
        shades = [
            R["teal"][0],
            R["glass"][1],
            R["teal"][1],
            R["teal"][2],
            R["glass"][3],
            R["teal"][3],
            R["teal"][4],
            R["teal"][5],
            R["glass"][6],
        ]
        outline_dark = R["teal"][0]
        outline_light = R["teal"][2]
    else:
        shades = [
            R["cream"][0],
            R["cream"][1],
            R["cream"][2],
            R["cedar"][4],
            R["cream"][3],
            R["cream"][4],
            R["kinari"][4],
            R["cream"][5],
            R["cream"][6],
        ]
        outline_dark = R["soil"][1]
        outline_light = R["cream"][2]

    for dy in range(-ry, 1):
        ny = dy / max(1, ry)  # -1.0 at apex -> 0.0 at base
        if bulbous:
            # Classic Timurid melon profile: gentle swell at ny ~ -0.25, slight tuck at base
            u = min(1.0, max(0.0, (ny + 1.0)))  # 0 at apex -> 1 at base
            prof = math.sin(u * math.pi * 0.86) / math.sin(0.86 * math.pi)
            hw = int(round(rx * min(1.08, prof * 0.96)))
        else:
            hw = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny))))
        y = base_y + dy
        if hw <= 0:
            cv.px(cx, y, outline_light)
            continue
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1, hw)
            if abs(dx) == hw or dy == -ry:
                cv.px(x, y, outline_light if dx < 0 and dy < -2 else outline_dark)
                continue
            rib = math.cos(nx * math.pi * n_ribs) if n_ribs > 0 else 0.0
            # Top-left directional sun (-nx, -ny)
            lum = 0.50 - 0.36 * nx - 0.24 * ny + 0.11 * rib
            # Subtle glazed course shimmer on turquoise domes
            if palette_mode == "turquoise" and (y % 4 == 0):
                lum -= 0.04
            idx = max(1, min(len(shades) - 1, int(lum * len(shades))))
            # Specular hot-spot on upper-left swell
            if palette_mode == "turquoise" and -0.58 < nx < -0.22 and -0.72 < ny < -0.35 and rib > 0.35:
                idx = len(shades) - 1
            cv.px(x, y, shades[idx])


def draw_brass_finial(cv: Canvas, cx: int, apex_y: int, height: int = 8) -> None:
    """Gleaming golden-brass tiered orb spire (zero text/symbols, pure geometric orbs)."""
    yl = R["yellow"]
    wd = R["wood"]
    for i in range(height):
        y = apex_y - height + 1 + i
        if i == 0:
            cv.px(cx, y, yl[4])
        elif i in (2, 5):
            cv.px(cx - 1, y, yl[5])
            cv.px(cx, y, yl[4])
            cv.px(cx + 1, y, yl[1])
        elif i == height - 1:
            cv.hline(cx - 2, cx + 2, y, yl[2])
            cv.px(cx - 1, y, yl[5])
            cv.px(cx, y, yl[4])
        else:
            cv.px(cx, y, yl[3] if i % 2 == 0 else wd[1])


def draw_brass_lantern(cv: Canvas, cx: int, top_y: int) -> None:
    """Hanging hexagonal brass filigree lantern with warm amber flame glow."""
    yl = R["yellow"]
    og = R["orange"]
    wd = R["darkwood"]
    cv.px(cx, top_y, wd[1])
    cv.px(cx, top_y + 1, yl[2])
    cv.hline(cx - 1, cx + 1, top_y + 2, yl[3])
    cv.px(cx - 1, top_y + 3, yl[2])
    cv.px(cx, top_y + 3, yl[5])
    cv.px(cx + 1, top_y + 3, og[3])
    cv.px(cx - 1, top_y + 4, yl[2])
    cv.px(cx, top_y + 4, og[4])
    cv.px(cx + 1, top_y + 4, yl[1])
    cv.hline(cx - 1, cx + 1, top_y + 5, yl[2])
    cv.px(cx, top_y + 6, yl[3])


def draw_girih_band(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Ornamental cobalt, turquoise, and gold geometric diamond/star frieze (zero letters!)."""
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]
    nv = R["navy"]
    cv.hline(x0, x1, y0, cr[5])
    cv.hline(x0, x1, y1, nv[1])
    for y in range(y0 + 1, y1):
        ry = y - (y0 + 1)
        for x in range(x0, x1 + 1):
            rx = x - x0
            m = rx % 6
            my = ry % 4
            if (m == 3 and my in (1, 2)) or (my in (1, 2) and m in (2, 4) and (rx // 6) % 2 == 0):
                c = yl[4] if (m == 3 and my == 1) else tl[4]
            elif (m + my) % 3 == 0:
                c = tl[3]
            elif (m in (0, 5)) and my in (0, 3):
                c = cr[5]
            else:
                c = bl[2] if rx < (x1 - x0) * 2 // 3 else bl[1]
            cv.px(x, y, c)


def draw_mashrabiya_window(cv: Canvas, x0: int, y0: int, x1: int, y1: int, lit: bool = True) -> None:
    """Carved cedar lattice screen window with optional warm amber interior glimmer."""
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    cv.frame(x0, y0, x1, y1, dw[1])
    cv.hline(x0, x1, y1 + 1, wd[5])  # Wooden sill highlight
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if (x + y) % 2 == 0:
                c = wd[4] if (x - x0) < (x1 - x0) // 2 else wd[3]
            else:
                if lit and y > (y0 + y1) // 2 and x0 + 2 <= x <= x1 - 2:
                    c = yl[4] if (x + y) % 4 == 1 else og[3]
                else:
                    c = dw[0]
            cv.px(x, y, c)


# ---------------------------------------------------------------------------
# 1. de-ogv2-bld-turquoise-madrasa.png (112x112, 7x7 tiles, dx=3)
# ---------------------------------------------------------------------------


def build_turquoise_madrasa() -> Canvas:
    cv = Canvas(112, 112)
    cr = R["cream"]
    cd = R["cedar"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    so = R["soil"]

    # Grounded contact shadow (bottom-right)
    draw_ground_shadow(cv, 6, 109, 105, right_ext=3, y_top_right=56)

    # 3/4 Sandstone Terrace Roof (y=30..55, x=6..105)
    draw_terrace_roof_34(cv, 6, 30, 105, 55, parapet_style="crenel", warm_adobe=False, seed=11)

    # Cast shadow of central dome onto eastern/southern terrace deck
    for y in range(36, 51):
        for x in range(62, 86):
            if ((x - 68) ** 2) / 260.0 + ((y - 43) ** 2) / 55.0 <= 1.0:
                cv.px(x, y, cr[2])

    # Cylindrical mosaic dome drum (x=37..74, y=34..45)
    for y in range(34, 46):
        for x in range(37, 75):
            nx = (x - 55.5) / 19.0
            if x in (37, 74):
                c = nv[1]
            elif y in (34, 45):
                c = yl[3] if nx < 0.2 else yl[1]
            elif 37 <= y <= 42:
                # Geometric Kufic-free lozenge band on drum
                pat = ((x - 37) % 4, (y - 37) % 4)
                if pat in ((1, 1), (2, 2), (1, 2), (2, 1)):
                    c = yl[4] if nx < 0.1 else tl[4]
                elif (x + y) % 2 == 0:
                    c = bl[3] if nx < 0 else bl[2]
                else:
                    c = nv[2] if nx < 0.3 else nv[1]
            else:
                c = cr[5] if nx < -0.2 else (cr[4] if nx < 0.35 else cr[2])
            cv.px(x, y, c)

    # Ribbed Samarkand Azure/Turquoise Melon Dome (cx=56, base_y=34, rx=20, ry=23)
    draw_ribbed_dome(cv, 56, 34, rx=21, ry=23, palette_mode="turquoise", n_ribs=8, bulbous=True)
    draw_brass_finial(cv, 56, 10, height=8)

    # Flanking Left & Right Wing Facades (y=56..106)
    draw_sandstone_wall(cv, 7, 56, 34, 106, course_h=5, warmth=0, seed=21)
    draw_sandstone_wall(cv, 77, 56, 104, 106, course_h=5, warmth=0, seed=22)

    # Wing geometric tile cornice band (y=56..60)
    draw_girih_band(cv, 8, 56, 33, 60)
    draw_girih_band(cv, 78, 56, 103, 60)

    # Engaged Corner Guldasta Minaret Turrets (left x=5..14, right x=97..106, y=26..107)
    for tx0, tx1, tcx in ((5, 14, 9), (97, 106, 101)):
        for y in range(28, 107):
            for x in range(tx0, tx1 + 1):
                rx = x - tx0
                if x in (tx0, tx1):
                    c = so[1]
                elif y in (34, 55, 80):
                    c = tl[4] if rx < 5 else tl[2]
                elif y in (35, 56, 81):
                    c = yl[4] if rx < 5 else yl[2]
                elif 36 <= y <= 40 and (x + y) % 2 == 0:
                    c = bl[3] if rx < 5 else bl[1]
                else:
                    c = cr[5] if rx in (1, 2) else (cr[4] if rx < 6 else (cr[3] if rx < 8 else cr[1]))
                cv.px(x, y, c)
        # Turret mini turquoise cupola + brass finial
        draw_ribbed_dome(cv, tcx, 28, rx=5, ry=6, palette_mode="turquoise", n_ribs=4, bulbous=True)
        draw_brass_finial(cv, tcx, 21, height=4)

    # Two-tier pointed study-cell niches on both wings
    for wx_cx in (23, 88):
        # Upper pointed niche w/ turquoise tympanum & mashrabiya lattice
        draw_pointed_arch_opening(
            cv, wx_cx, 64, 70, 80, half_w=5,
            rim_colors=[tl[4], bl[3], yl[4]], fill_top=bl[2], fill_bot=dw[1], rim_thick=1,
        )
        draw_mashrabiya_window(cv, wx_cx - 4, 71, wx_cx + 4, 79, lit=True)
        # Lower pointed niche
        draw_pointed_arch_opening(
            cv, wx_cx, 85, 91, 103, half_w=5,
            rim_colors=[tl[3], bl[2], cr[5]], fill_top=nv[2], fill_bot=dw[0], rim_thick=1,
        )
        draw_mashrabiya_window(cv, wx_cx - 4, 92, wx_cx + 4, 102, lit=True)

    # Monumental Central Pishtaq Portal projecting forward (x=33..78, y=39..108)
    # 3/4 Flat top ledge of Pishtaq (y=39..44)
    cv.rect(33, 39, 78, 43, cr[5])
    cv.hline(33, 78, 39, so[1])
    cv.hline(34, 77, 40, cr[6])
    cv.hline(34, 77, 43, cd[4])
    # Pishtaq side shadow cast onto right wing
    cv.vline(79, 44, 106, cr[1])
    cv.vline(80, 56, 106, cr[2])

    # Pishtaq outer sandstone frame + nested cobalt/turquoise/gold girih mosaic bands
    cv.rect(33, 44, 78, 107, cr[4])
    cv.frame(33, 44, 78, 107, so[1])
    cv.vline(34, 45, 106, cr[6])
    cv.vline(77, 45, 106, cr[2])

    # Outer geometric mosaic border around Pishtaq (x=35..76, y=45..106)
    draw_girih_band(cv, 35, 45, 76, 50)
    for y in range(51, 107):
        for bx0, bx1 in ((35, 39), (72, 76)):
            for x in range(bx0, bx1 + 1):
                pat = ((x - bx0) + (y % 6)) % 5
                if pat == 0:
                    c = yl[4]
                elif pat in (1, 2):
                    c = tl[4] if bx0 == 35 else tl[3]
                else:
                    c = bl[2] if bx0 == 35 else bl[1]
                cv.px(x, y, c)

    # Cobalt & Gold Arabesque Spandrel Field (x=40..71, y=51..106)
    for y in range(51, 74):
        for x in range(40, 72):
            d1 = abs(x - 44) + abs(y - 56)
            d2 = abs(x - 67) + abs(y - 56)
            if d1 == 3 or d2 == 3:
                c = yl[4]
            elif d1 < 3 or d2 < 3:
                c = tl[4]
            elif (x + y) % 4 == 0:
                c = bl[3]
            else:
                c = bl[2] if x < 56 else bl[1]
            cv.px(x, y, c)

    # Grand Recessed Pointed Iwan Arch (cx=56, apex_y=54, spring_y=69, bot_y=107, half_w=13)
    draw_pointed_arch_opening(
        cv, 56, 54, 69, 107, half_w=13,
        rim_colors=[cr[5], tl[4], yl[4], bl[3]],
        fill_top=nv[1], fill_bot=nv[0], rim_thick=2,
    )

    # Sculpted Muqarnas Honeycomb Vaulting inside upper Iwan (y=56..74)
    for tier, ty in enumerate((57, 61, 65, 69)):
        span = 5 + tier * 2
        for dx in range(-span, span + 1, 3):
            mx = 56 + dx
            cv.px(mx, ty, tl[3] if dx < 2 else tl[2])
            cv.px(mx - 1, ty + 1, bl[3] if dx < 0 else bl[2])
            cv.px(mx, ty + 1, cr[4] if dx < 0 else cr[2])
            cv.px(mx + 1, ty + 1, nv[2])
            cv.px(mx, ty + 2, nv[1])

    # Recessed back wall of Iwan & Shaded Central Entrance at dx=3 (x=48..63, y=75..107)
    for y in range(73, 107):
        for x in range(44, 69):
            cv.px(x, y, bl[1] if (x + y) % 3 == 0 else nv[1])

    # Inner doorway arch + carved cedar double doors strictly centered on dx=3 (x=48..63)
    draw_pointed_arch_opening(
        cv, 56, 76, 83, 107, half_w=7,
        rim_colors=[cr[4], yl[3], tl[3]],
        fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
    )
    for y in range(84, 107):
        for x in range(50, 63):
            if x == 56:
                c = dw[0]  # Center seam of double doors
            elif x in (50, 62) or y == 84:
                c = wd[1]
            elif (y - 84) % 6 == 0:
                c = wd[2]
            else:
                c = wd[3] if x < 56 else wd[2]
            cv.px(x, y, c)
    # Brass star door bosses & ring knockers
    for dy in (89, 95, 101):
        cv.px(53, dy, yl[4])
        cv.px(59, dy, yl[3])
    cv.px(54, 96, yl[5])
    cv.px(58, 96, yl[4])

    # Grounded Dressed Stone Plinth & Broad Madrasa Entrance Steps (dx=3, x=44..67)
    cv.rect(6, 106, 105, 108, st[3])
    cv.hline(6, 105, 106, st[5])
    cv.hline(6, 105, 108, st[1])
    for step_i, (sx0, sx1, sy) in enumerate(((46, 65, 106), (44, 67, 108), (42, 69, 109))):
        cv.hline(sx0, sx1, sy, st[6 - step_i])
        if sy + 1 < 112:
            cv.hline(sx0, sx1, sy + 1, st[2])

    return cv


# ---------------------------------------------------------------------------
# 2. de-ogv2-bld-caravanserai-inn.png (112x96, 7x6 tiles, dx=3)
# ---------------------------------------------------------------------------


def build_caravanserai_inn() -> Canvas:
    cv = Canvas(112, 96)
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sw = R["straw"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    br = R["brick"]
    st = R["stone"]
    so = R["soil"]

    # Grounded bottom-right contact shadow
    draw_ground_shadow(cv, 5, 93, 106, right_ext=3, y_top_right=38)

    # 3/4 Sun-Baked Adobe Parapet Roof (y=5..37, x=5..106 -> ~34% of height!)
    draw_terrace_roof_34(cv, 5, 5, 106, 37, parapet_style="crenel", warm_adobe=True, seed=41)

    # Rooftop Woven Reed & Timber Shade Pergola on right-center of 3/4 roof (x=60..98, y=9..30)
    # Cast slatted shadow on roof deck first
    for y in range(15, 33):
        for x in range(62, 101):
            if (x + y) % 3 != 0 and y < 34:
                cv.px(x, y, cd[3])
    # Pergola timber frame + woven reed mat slats
    cv.frame(60, 9, 97, 26, wd[2])
    for x in range(61, 97):
        for y in range(10, 26):
            if y % 3 == 0:
                c = wd[3] if x < 80 else wd[2]
            elif (x + y) % 2 == 0:
                c = sw[4] if x < 80 else sw[3]
            else:
                c = sw[2]
            cv.px(x, y, c)
    # 4 corner wooden posts descending to roof deck
    for px_x in (60, 78, 97):
        cv.vline(px_x, 26, 32, wd[2])
        cv.vline(px_x + 1, 26, 32, dw[1])

    # Rooftop terracotta water jars & bundled goods on left roof terrace (x=14..32, y=14..28)
    for jx, jy, jh in ((16, 18, 7), (23, 20, 6)):
        cv.rect(jx, jy, jx + 4, jy + jh, br[4])
        cv.vline(jx, jy + 1, jy + jh - 1, br[5])
        cv.vline(jx + 4, jy + 1, jy + jh - 1, br[2])
        cv.hline(jx + 1, jx + 3, jy - 1, br[3])
        cv.hline(jx + 1, jx + 5, jy + jh, cd[3])

    # Main 2-story sun-baked adobe facade (x=6..105, y=38..91)
    draw_adobe_plaster_wall(cv, 6, 38, 105, 91, seed=53)

    # Protruding desert timber beam ends (`toron` / roof rafters) along y=39..41
    cv.hline(6, 105, 38, wd[2])
    for x in range(10, 103, 6):
        cv.rect(x, 39, x + 1, 41, wd[4])
        cv.px(x + 2, 40, dw[1])
        cv.px(x + 1, 42, cd[3])

    # 2F Timber Mashrabiya Lattice Gallery & Arched Merchant Alcoves (y=43..64)
    # Continuous carved timber inter-floor beam at y=63..65
    cv.hline(6, 105, 63, wd[5])
    cv.hline(6, 105, 64, wd[2])
    cv.hline(6, 105, 65, dw[1])

    # Left & Right Projecting Oriel Mashrabiya Lattice Bays (x=11..34 and x=77..100, y=44..62)
    for bx0, bx1 in ((11, 34), (77, 100)):
        cv.rect(bx0, 44, bx1, 62, wd[3])
        cv.frame(bx0, 44, bx1, 62, dw[1])
        cv.hline(bx0, bx1, 44, wd[6])
        draw_mashrabiya_window(cv, bx0 + 2, 46, (bx0 + bx1) // 2 - 1, 59, lit=True)
        draw_mashrabiya_window(cv, (bx0 + bx1) // 2 + 1, 46, bx1 - 2, 59, lit=True)
        # Corbel brackets under projecting bay
        for kx in (bx0 + 2, (bx0 + bx1) // 2, bx1 - 3):
            cv.rect(kx, 63, kx + 1, 66, wd[2])
            cv.px(kx, 63, wd[4])

    # Central 2F Arched Gallery Loggia (x=39..72, y=44..62) with draped Silk Road rugs
    for acx in (46, 56, 66):
        draw_pointed_arch_opening(
            cv, acx, 45, 50, 62, half_w=4,
            rim_colors=[cr[5], cd[4]], fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
        )
    # Wooden gallery balustrade (y=58..62)
    cv.hline(40, 71, 58, wd[5])
    for x in range(41, 71, 2):
        cv.vline(x, 59, 62, wd[3])
    # Woven Silk Road carpets airing over central balustrade!
    cv.rect(43, 58, 48, 65, rd[3])
    cv.frame(43, 58, 48, 65, yl[4])
    cv.px(45, 61, tl[4])
    cv.px(46, 61, yl[5])

    cv.rect(63, 58, 68, 64, tl[3])
    cv.frame(63, 58, 68, 64, cr[5])
    cv.px(65, 61, rd[4])

    # 1F Central Caravanserai Portal & Arched Wooden Double Doors at dx=3 (x=48..63)
    # Raised dressed-stone portal frame (x=42..69, y=64..92)
    draw_sandstone_wall(cv, 42, 64, 69, 92, course_h=4, warmth=1, seed=61)
    cv.frame(42, 64, 69, 92, so[1])
    draw_girih_band(cv, 44, 65, 67, 68)

    draw_pointed_arch_opening(
        cv, 56, 69, 76, 92, half_w=8,
        rim_colors=[cr[5], br[4], cr[4]], fill_top=dw[1], fill_bot=dw[0], rim_thick=2,
    )
    # Heavy studded arched wooden double doors centered in dx=3 (x=49..62, y=73..91)
    for y in range(72, 92):
        hw = 7 if y >= 76 else max(2, 7 - (76 - y))
        for dx in range(-hw, hw + 1):
            x = 56 + dx
            if dx == 0:
                c = dw[0]
            elif abs(dx) == hw:
                c = wd[1]
            elif y in (77, 83, 88):
                c = wd[2]  # Iron/timber cross-bands
            else:
                c = wd[4] if dx < 0 else wd[3]
            cv.px(x, y, c)
    # Brass studs & double door ring knockers
    for sx in (51, 54, 58, 61):
        cv.px(sx, 77, yl[4])
        cv.px(sx, 83, yl[3])
    cv.px(54, 81, yl[5])
    cv.px(58, 81, yl[4])

    # Twin Hanging Brass Lanterns flanking portal (x=39 and x=72, y=68..74)
    draw_brass_lantern(cv, 39, 68)
    draw_brass_lantern(cv, 72, 68)

    # 1F Flanking Striped Merchant Awnings & Caravan Stalls (left x=8..37, right x=74..103)
    # Left Awning (Crimson & Cream stripes, y=67..75)
    for y in range(67, 75):
        ry = y - 67
        shift = ry // 2
        for x in range(8, 37):
            stripe = ((x - shift) // 3) % 2
            if y == 74:
                # Scalloped valance
                if x % 3 == 0:
                    continue
                c = rd[2] if stripe == 0 else cr[3]
            elif ry < 2:
                c = rd[4] if stripe == 0 else cr[6]
            else:
                c = rd[3] if stripe == 0 else cr[5]
            cv.px(x, y, c)
    # Shaded stall under left awning w/ spice sacks & tied caravan bales
    cv.rect(10, 75, 35, 91, dw[0])
    cv.vline(10, 75, 91, wd[2])
    cv.vline(35, 75, 91, wd[2])
    # Wooden counter & open spice sacks (saffron, sumac, turquoise dye)
    cv.rect(11, 83, 34, 91, wd[3])
    cv.hline(11, 34, 83, wd[5])
    for sx, sc in ((13, yl[4]), (19, rd[4]), (25, og[4]), (30, tl[4])):
        cv.rect(sx, 80, sx + 3, 83, sw[3])
        cv.hline(sx + 1, sx + 2, 79, sc)
        cv.hline(sx, sx + 3, 80, sc)

    # Right Awning (Turquoise & Golden-Ochre stripes, y=67..75)
    for y in range(67, 75):
        ry = y - 67
        shift = ry // 2
        for x in range(74, 103):
            stripe = ((x + shift) // 3) % 2
            if y == 74:
                if x % 3 == 0:
                    continue
                c = tl[1] if stripe == 0 else yl[2]
            elif ry < 2:
                c = tl[4] if stripe == 0 else yl[5]
            else:
                c = tl[3] if stripe == 0 else yl[4]
            cv.px(x, y, c)
    # Shaded stall under right awning w/ brass ewers, water barrel & hitching post
    cv.rect(76, 75, 101, 91, dw[0])
    cv.vline(76, 75, 91, wd[2])
    cv.vline(101, 75, 91, wd[2])
    cv.rect(77, 83, 93, 91, wd[3])
    cv.hline(77, 93, 83, wd[5])
    # Brass ewers & copper tray
    for bx in (79, 84, 89):
        cv.vline(bx, 79, 82, yl[4])
        cv.px(bx + 1, 81, yl[2])
        cv.px(bx, 78, yl[5])
    # Wooden water trough / hitching rail at far right (x=94..103, y=85..91)
    cv.rect(94, 86, 103, 91, wd[2])
    cv.hline(95, 102, 87, tl[3])
    cv.hline(95, 102, 86, wd[5])

    # Stone foundation plinth & central threshold steps (dx=3, x=45..66)
    cv.rect(6, 91, 105, 92, st[3])
    cv.hline(45, 66, 91, st[5])
    cv.hline(44, 67, 92, st[4])
    cv.hline(43, 68, 93, st[2])

    return cv


# ---------------------------------------------------------------------------
# 3. de-ogv2-bld-hammam-bath.png (96x80, 6x5 tiles, dx=2..3)
# ---------------------------------------------------------------------------


def _pierce_star_oculi(cv: Canvas, cx: int, cy: int, positions: list[tuple[int, int]]) -> None:
    """Glowing amber/gold star-shaped glass oculi (`별창`) set into cream plaster domes."""
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wd = R["wood"]
    for ox, oy in positions:
        x, y = cx + ox, cy + oy
        # Diamond/star plaster bevel + glowing amber glass heart
        cv.px(x, y - 1, cr[1])
        cv.px(x - 1, y, cr[1])
        cv.px(x + 1, y, wd[3])
        cv.px(x, y + 1, cr[5])
        cv.px(x, y, yl[5] if ox <= 0 else og[4])


def build_hammam_bath() -> Canvas:
    cv = Canvas(96, 80)
    cr = R["cream"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    br = R["brick"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    so = R["soil"]

    # Grounded bottom-right contact shadow
    draw_ground_shadow(cv, 6, 77, 89, right_ext=3, y_top_right=41)

    # 3/4 Flat Stone/Plaster Roof Deck (x=6..89, y=22..41)
    draw_terrace_roof_34(cv, 6, 22, 89, 41, parapet_style="flat", warm_adobe=False, seed=71)

    # Terracotta & Stone Steam Vent Chimney on right-rear roof (x=77..84, y=10..27) + rising steam wisps!
    cv.rect(78, 12, 83, 26, br[4])
    cv.vline(78, 12, 26, br[5])
    cv.vline(83, 12, 26, br[2])
    cv.hline(77, 84, 11, cr[5])
    cv.hline(77, 84, 12, br[2])
    cv.px(80, 14, dw[0])
    cv.px(81, 14, dw[0])
    # Binary-alpha curling white steam puffs rising from vent (y=2..10)
    steam_pts = [
        (80, 9, cw[4]), (81, 9, wh[5]), (81, 8, wh[6]), (82, 8, cw[5]),
        (82, 6, wh[5]), (83, 6, wh[6]), (84, 5, cw[4]),
        (81, 4, wh[6]), (82, 4, cw[5]), (84, 2, wh[5]), (85, 2, cw[4]),
    ]
    for sx, sy, sc in steam_pts:
        cv.px(sx, sy, sc)

    # Dome cast shadows onto 3/4 roof deck
    cv.rect(24, 31, 35, 36, cr[2])
    cv.rect(56, 29, 70, 36, cr[2])
    cv.rect(78, 31, 86, 36, cr[2])

    # Cluster of 3 Rounded Cream-Plaster Domes w/ Glowing Amber Glass Star-Oculi (`별창`)
    # Flanking Left Dome (cx=22, base_y=33, rx=12, ry=13)
    cv.rect(10, 32, 34, 35, cr[3])
    draw_ribbed_dome(cv, 22, 32, rx=12, ry=13, palette_mode="plaster", n_ribs=0, bulbous=False)
    _pierce_star_oculi(cv, 22, 26, [(-5, 1), (0, -3), (5, 1), (-2, 3), (3, 3)])
    draw_brass_finial(cv, 22, 18, height=3)

    # Flanking Right Dome (cx=73, base_y=33, rx=12, ry=13)
    cv.rect(61, 32, 85, 35, cr[3])
    draw_ribbed_dome(cv, 73, 32, rx=12, ry=13, palette_mode="plaster", n_ribs=0, bulbous=False)
    _pierce_star_oculi(cv, 73, 26, [(-5, 1), (0, -3), (5, 1), (-2, 3), (3, 3)])
    draw_brass_finial(cv, 73, 18, height=3)

    # Grand Central Caldarium Dome (cx=48, base_y=31, rx=19, ry=20)
    cv.rect(29, 30, 67, 34, cr[4])
    cv.hline(29, 67, 34, tl[3])
    draw_ribbed_dome(cv, 48, 30, rx=19, ry=20, palette_mode="plaster", n_ribs=0, bulbous=False)
    _pierce_star_oculi(
        cv, 48, 21,
        [
            (0, -6),
            (-6, -3), (0, -2), (6, -3),
            (-10, 2), (-4, 2), (4, 2), (10, 2),
            (-6, 6), (0, 6), (6, 6),
        ],
    )
    draw_brass_finial(cv, 48, 9, height=5)

    # Warm Sandstone Walls (x=7..88, y=42..75) with Buttressed Corners
    draw_sandstone_wall(cv, 7, 42, 88, 75, course_h=5, warmth=0, seed=77)
    # Molded turquoise & cream cornice frieze (y=41..44)
    draw_girih_band(cv, 8, 42, 87, 45)

    # High Arched Stained-Glass Clerestory Bath Windows on left (cx=19) & right (cx=76)
    for wcx in (19, 76):
        draw_pointed_arch_opening(
            cv, wcx, 50, 55, 63, half_w=4,
            rim_colors=[cr[5], tl[3]], fill_top=tl[4], fill_bot=yl[4], rim_thick=1,
        )
        # Geometric stained-glass lead lattice
        for yy in range(52, 63):
            for xx in range(wcx - 3, wcx + 4):
                if (xx + yy) % 2 == 0:
                    cv.px(xx, yy, wd[2])
                elif (xx + yy) % 4 == 1:
                    cv.px(xx, yy, tl[4] if yy < 58 else og[4])
                else:
                    cv.px(xx, yy, yl[5])
        cv.hline(wcx - 5, wcx + 5, 64, cr[6])

    # Exterior marble ablution trough + folded cotton bath towels on bench (left wall x=11..28, y=67..75)
    cv.rect(11, 69, 26, 75, st[4])
    cv.hline(11, 26, 69, wh[5])
    cv.hline(13, 20, 70, tl[4])  # Clear water in marble basin
    # Stacked white/striped peshtemal bath towels
    cv.rect(21, 66, 26, 69, wh[6])
    cv.hline(21, 26, 67, rd[4])
    cv.hline(21, 26, 69, tl[4])

    # Central Turquoise Mosaic Doorway Arch strictly spanning dx=2..3 (x=32..63, y=44..76)
    cv.rect(32, 44, 63, 76, bl[2])
    cv.frame(32, 44, 63, 76, so[1])
    # Mosaic geometric frame around doorway
    for y in range(45, 76):
        for x in range(33, 63):
            if 37 <= x <= 58 and y >= 50:
                continue
            pat = ((x - 33) + (y - 45)) % 4
            if pat == 0:
                c = yl[4]
            elif pat in (1, 2):
                c = tl[4] if x < 48 else tl[3]
            else:
                c = bl[3] if x < 48 else bl[2]
            cv.px(x, y, c)

    # Pointed Hammam Entrance Archway (cx=48, x=38..57, y=50..76)
    draw_pointed_arch_opening(
        cv, 48, 50, 58, 76, half_w=8,
        rim_colors=[wh[5], tl[4], bl[3]], fill_top=nv[1], fill_bot=dw[0], rim_thick=2,
    )
    # Parted crimson & indigo hammam entrance curtains + warm amber lamp glow inside!
    for y in range(58, 75):
        drape_w = max(2, 6 - (y - 58) // 4)
        for dx in range(0, drape_w):
            cv.px(41 + dx, y, rd[4] if dx % 2 == 0 else rd[2])
            cv.px(55 - dx, y, rd[3] if dx % 2 == 0 else rd[1])
        # Warm glowing lobby visible between curtains
        for x in range(41 + drape_w, 56 - drape_w):
            cv.px(x, y, og[3] if y < 65 else dw[1])
    cv.px(48, 60, yl[5])
    cv.px(48, 61, og[4])

    # Twin brass lanterns flanking doorway (x=30 and x=65)
    draw_brass_lantern(cv, 30, 54)
    draw_brass_lantern(cv, 65, 54)

    # Marble steps & stone base plinth (y=75..78)
    cv.rect(7, 75, 88, 76, st[4])
    cv.hline(34, 61, 75, wh[6])
    cv.hline(32, 63, 76, wh[5])
    cv.hline(31, 64, 77, st[4])

    return cv


# ---------------------------------------------------------------------------
# 4. de-ogv2-bld-astrologer-tower.png (64x112, 4x7 tiles, dx=1..2)
# ---------------------------------------------------------------------------


def build_astrologer_tower() -> Canvas:
    cv = Canvas(64, 112)
    cr = R["cream"]
    cd = R["cedar"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]
    gl = R["glass"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    wh = R["white"]
    so = R["soil"]

    # Grounded bottom-right contact shadow
    draw_ground_shadow(cv, 6, 108, 57, right_ext=3, y_top_right=52)

    # Tapered Sandstone Masonry Shaft (y=49..107, tapering from x=11..52 at top to x=6..57 at bottom)
    for y in range(49, 108):
        t = (y - 49) / 58.0
        lx = int(round(11 - 5 * t))
        rx = int(round(52 + 5 * t))
        row_idx = (y - 49) // 5
        in_row = (y - 49) % 5
        stagger = (row_idx % 2) * 4
        w = max(1, rx - lx)
        for x in range(lx, rx + 1):
            rel = x - lx
            grad = (rel * 100) // w
            col_idx = (rel + stagger) // 7
            in_col = (rel + stagger) % 7
            h = _hash2(col_idx, row_idx, 91)
            if x == lx:
                c = so[1]
            elif x == rx:
                c = so[0]
            elif x == lx + 1:
                c = cr[6] if in_row < 4 else cr[4]
            elif x >= rx - 2:
                c = cd[2] if x == rx - 1 else cr[2]
            elif in_row == 4 or (in_col == 0 and in_row > 0):
                c = cr[2] if grad < 65 else cr[1]
            elif in_row == 0:
                c = cr[5] if grad < 55 else cr[4]
            else:
                if grad < 35:
                    c = cr[5] if h % 3 == 0 else cr[4]
                elif grad < 70:
                    c = cd[5] if h % 4 == 0 else cr[4]
                else:
                    c = cr[3] if h % 2 == 0 else cd[4]
            cv.px(x, y, c)

    # Stone corbel brackets flaring out to support rooftop observation deck (y=46..50, x=8..55)
    cv.hline(9, 54, 46, cr[5])
    cv.hline(9, 54, 47, cr[3])
    for kx in range(11, 53, 5):
        cv.rect(kx, 48, kx + 2, 50, cr[4])
        cv.px(kx + 2, 49, so[1])
        cv.hline(kx, kx + 2, 51, cr[1])

    # Cobalt & Gold Star-Tile Band around upper tower shaft (y=53..62)
    for y in range(53, 63):
        lx, rx = 11, 52
        for x in range(lx + 1, rx):
            if y in (53, 62):
                c = yl[4] if x < 36 else yl[2]
            elif y in (54, 61):
                c = tl[4] if (x % 2 == 0) else bl[3]
            else:
                # 8-pointed golden stars spaced every 8px on deep lapis cobalt field
                sx = (x - 15) % 8 - 3
                sy = y - 57
                if sx == 0 and sy == 0:
                    c = wh[6]
                elif abs(sx) + abs(sy) <= 2 and (sx == 0 or sy == 0 or abs(sx) == abs(sy)):
                    c = yl[5] if abs(sx) + abs(sy) == 1 else yl[4]
                elif (x + y) % 3 == 0:
                    c = bl[2]
                else:
                    c = nv[2] if x < 36 else nv[1]
            cv.px(x, y, c)

    # Alchemist Lancet Windows (y=67..80): left w/ glowing green/amber alembic flasks, right w/ astrolabe
    draw_pointed_arch_opening(
        cv, 21, 67, 71, 79, half_w=3,
        rim_colors=[cr[5], cd[4]], fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
    )
    # Glowing emerald & amber alchemist flasks on left windowsill!
    cv.rect(19, 76, 20, 78, gr[4])
    cv.px(19, 75, gr[5])
    cv.rect(22, 76, 23, 78, og[4])
    cv.px(22, 75, yl[5])
    cv.hline(17, 25, 80, cr[6])

    draw_pointed_arch_opening(
        cv, 42, 67, 71, 79, half_w=3,
        rim_colors=[cr[4], cd[3]], fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
    )
    # Hanging golden astrolabe ring in right window
    cv.frame(41, 72, 43, 75, yl[4])
    cv.px(42, 71, yl[3])
    cv.hline(38, 46, 80, cr[5])

    # 3/4 Crenellated Rooftop Observation Deck (x=8..55, y=21..46)
    draw_terrace_roof_34(cv, 8, 23, 55, 45, parapet_style="crenel", warm_adobe=False, seed=83)
    # Inlaid cobalt & brass compass rose on observation deck floor (cx=32, cy=35)
    for dy in range(-5, 6):
        for dx in range(-8, 9):
            if abs(dx) // 2 + abs(dy) <= 4:
                c = bl[3] if (dx == 0 or dy == 0) else bl[2]
                if dx == 0 and dy == 0:
                    c = yl[4]
                cv.px(32 + dx, 35 + dy, c)

    # Gleaming Golden-Brass Rotating Armillary Sphere (cx=25, cy=18, rx=12, ry=12, pedestal y=30..39)
    # Stone & brass pedestal base on deck
    cv.rect(21, 34, 29, 39, st[4])
    cv.hline(21, 29, 34, st[6])
    cv.rect(23, 30, 27, 34, yl[2])
    cv.vline(24, 30, 34, yl[4])
    # Cast shadow on deck
    cv.rect(28, 36, 38, 39, cr[2])

    # Outer Meridian Brass Ring (cx=25, cy=18, r=12)
    acx, acy = 25, 18
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        x = int(round(acx + 12.0 * math.cos(rad)))
        y = int(round(acy + 12.0 * math.sin(rad)))
        lum = -math.cos(rad) - math.sin(rad)
        c = yl[5] if lum > 0.6 else (yl[4] if lum > -0.2 else (yl[3] if lum > -0.9 else yl[1]))
        cv.px(x, y, c)
        # Inner bevel thickness
        x2 = int(round(acx + 11.0 * math.cos(rad)))
        y2 = int(round(acy + 11.0 * math.sin(rad)))
        cv.px(x2, y2, yl[2] if lum < 0 else yl[4])

    # Tilted Ecliptic & Equatorial Elliptical Brass Bands
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        # Equatorial ring
        ex = int(round(acx + 11.0 * math.cos(rad)))
        ey = int(round(acy + 4.2 * math.sin(rad)))
        cv.px(ex, ey, yl[5] if math.sin(rad) > 0 else yl[2])
        # Diagonal ecliptic band
        ux = 10.5 * math.cos(rad)
        uy = 4.0 * math.sin(rad)
        rx_rot = int(round(acx + ux * 0.82 - uy * 0.57))
        ry_rot = int(round(acy + ux * 0.57 + uy * 0.82))
        cv.px(rx_rot, ry_rot, og[4] if math.sin(rad) > 0 else yl[3])

    # Diagonal Celestial Axis Rod (pointing upper-left to Polaris!)
    cv.line(acx + 9, acy + 9, acx - 10, acy - 11, yl[4])
    cv.px(acx - 11, acy - 12, wh[6])  # Specular star-tip arrow
    cv.px(acx - 10, acy - 12, yl[5])
    cv.px(acx - 11, acy - 11, yl[5])

    # Central Turquoise/Lapis Celestial Earth Globe (cx=25, cy=18, r=3)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9:
                c = gl[6] if (dx < 0 and dy < 0) else (tl[4] if dx + dy <= 1 else bl[2])
                cv.px(acx + dx, acy + dy, c)

    # Brass Refracting Telescope on Wooden Tripod on right side of deck (x=38..54, y=17..39)
    # Wooden tripod legs
    cv.line(44, 27, 40, 38, wd[3])
    cv.line(44, 27, 45, 39, wd[4])
    cv.line(44, 27, 49, 38, wd[2])
    # Brass telescope tube angled up-right (from (39, 28) to (53, 18))
    for step in range(15):
        tx = 39 + step
        ty = 28 - (step * 10) // 14
        cv.px(tx, ty - 1, yl[5] if step % 4 != 0 else yl[3])
        cv.px(tx, ty, yl[3] if step % 4 != 0 else yl[1])
        cv.px(tx, ty + 1, wd[1])
    # Cyan glass objective lens at skyward end (53..54, 17..18)
    cv.px(54, 17, gl[6])
    cv.px(54, 18, gl[4])
    cv.px(38, 29, yl[4])  # Eyepiece

    # Arched Oak Door strictly centered on dx=1..2 (x=16..47 -> cx=32, door arch x=22..41, y=83..107)
    draw_pointed_arch_opening(
        cv, 32, 83, 91, 107, half_w=7,
        rim_colors=[cr[5], bl[3], cr[4], yl[4]], fill_top=dw[1], fill_bot=dw[0], rim_thick=2,
    )
    for y in range(88, 107):
        hw = 6 if y >= 92 else max(2, 6 - (92 - y))
        for dx in range(-hw, hw + 1):
            x = 32 + dx
            if dx == 0:
                c = dw[0]
            elif abs(dx) == hw:
                c = wd[1]
            elif y in (93, 99, 104):
                c = wd[2]
            else:
                c = wd[4] if dx < 0 else wd[3]
            cv.px(x, y, c)
    # Brass star boss & door ring
    cv.px(30, 96, yl[5])
    cv.px(34, 96, yl[4])
    draw_brass_lantern(cv, 17, 87)

    # Stone foundation & steps at dx=1..2
    cv.rect(6, 106, 57, 108, st[3])
    cv.hline(21, 43, 106, st[6])
    cv.hline(19, 45, 107, st[5])
    cv.hline(18, 46, 108, st[4])
    cv.hline(18, 46, 109, st[2])

    return cv


# ---------------------------------------------------------------------------
# 5. de-ogv2-bld-bazaar-vault-hall.png (96x80, 6x5 tiles, dx=2..3)
# ---------------------------------------------------------------------------


def build_bazaar_vault_hall() -> Canvas:
    cv = Canvas(96, 80)
    cr = R["cream"]
    cd = R["cedar"]
    br = R["brick"]
    rt = R["rooftile"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    sw = R["straw"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    so = R["soil"]

    # Grounded bottom-right contact shadow
    draw_ground_shadow(cv, 5, 77, 90, right_ext=3, y_top_right=40)

    # 3/4 Stepped Kilned-Brick Barrel-Vault Roof (y=5..38, x=5..90)
    # Side stepped barrel-vault bays (left x=5..28, right x=67..90, y=13..37)
    for vx0, vx1, vcx in ((5, 28, 17), (67, 90, 78)):
        for y in range(13, 38):
            ny = (y - 25) / 13.0
            for x in range(vx0, vx1 + 1):
                nx = (x - vcx) / 12.0
                # Curved vault profile at north edge
                arch_cut = int(round(4.0 * (nx * nx)))
                if y < 13 + arch_cut:
                    continue
                if y == 13 + arch_cut or x in (vx0, vx1):
                    c = br[1]
                else:
                    # Brick course texture following barrel vault
                    lum = 0.55 - 0.28 * nx - 0.18 * ny
                    if (y % 3 == 0) or ((x + (y // 3) * 3) % 6 == 0):
                        lum -= 0.12
                    tone = max(2, min(6, int(lum * 7)))
                    c = br[tone] if (x + y) % 5 != 0 else rt[min(6, tone)]
                cv.px(x, y, c)
        # Small brick ventilation dome w/ dark air slits on each side vault
        draw_ribbed_dome(cv, vcx, 16, rx=6, ry=6, palette_mode="plaster", n_ribs=0, bulbous=False)
        for sx in (vcx - 2, vcx, vcx + 2):
            cv.vline(sx, 14, 15, dw[0])
        cv.px(vcx, 9, yl[4])

    # Raised Central Grand Brick Barrel-Vault (x=27..68, y=5..37)
    for y in range(5, 38):
        ny = (y - 21) / 16.0
        for x in range(27, 69):
            nx = (x - 47.5) / 21.0
            arch_cut = int(round(6.0 * (nx * nx)))
            if y < 5 + arch_cut:
                continue
            if y == 5 + arch_cut or x in (27, 68):
                c = br[1]
            else:
                lum = 0.58 - 0.30 * nx - 0.16 * ny
                if (y % 3 == 0) or ((x + (y // 3) * 4) % 7 == 0):
                    lum -= 0.12
                tone = max(2, min(6, int(lum * 7)))
                c = br[tone] if (x + y) % 4 != 0 else cd[min(6, tone)]
            cv.px(x, y, c)

    # Central Turquoise-Capped Ventilation Skylight Dome (cx=48, base_y=15)
    cv.rect(40, 14, 56, 17, cr[4])
    for sx in (42, 45, 48, 51, 54):
        cv.vline(sx, 15, 16, dw[0])
    draw_ribbed_dome(cv, 48, 14, rx=8, ry=8, palette_mode="turquoise", n_ribs=5, bulbous=True)
    draw_brass_finial(cv, 48, 5, height=4)

    # Shadow cast by raised central vault onto right vault bay
    cv.rect(69, 16, 72, 37, br[2])

    # Stepped Ornamental Sawtooth Brick & Sandstone Cornice (y=37..41)
    cv.hline(5, 90, 37, cr[5])
    for x in range(5, 91):
        cv.px(x, 38, br[4] if x % 2 == 0 else cr[5])
        cv.px(x, 39, tl[3] if x % 4 in (1, 2) else bl[2])
    cv.hline(5, 90, 40, cr[4])
    cv.hline(5, 90, 41, so[1])

    # Warm Sandstone & Fired-Brick Bazaar Facade Piers (y=42..76)
    draw_sandstone_wall(cv, 5, 42, 90, 76, course_h=5, warmth=1, seed=103)

    # Wide Pointed Stone Archway spanning dx=2..3 (x=32..63 clear opening, ablaq frame x=28..67, y=43..76)
    # Alternating cream & terracotta `ablaq` voussoirs!
    draw_pointed_arch_opening(
        cv, 48, 43, 55, 76, half_w=16,
        rim_colors=[cr[5], cr[6], br[4], br[3]],
        fill_top=dw[0], fill_bot=so[0], rim_thick=3,
    )

    # Deep Receding Interior Vaulted Bazaar Perspective inside dx=2..3 (x=33..62, y=46..76)
    # Receding stone bazaar pavement (y=68..76)
    for y in range(68, 77):
        t = (y - 68) / 8.0
        lx = int(round(39 - 6 * t))
        rx = int(round(56 + 6 * t))
        for x in range(lx, rx + 1):
            c = st[3] if (x + y) % 4 != 0 else st[2]
            if 44 <= x <= 51 and y < 73:
                c = cd[4]  # Warm lamp pool on stone floor
            cv.px(x, y, c)
    # Receding interior transverse vault ribs (2 deeper arches)
    for rib_r, rib_y, rib_c in ((12, 49, wd[2]), (8, 54, wd[3])):
        for dx in range(-rib_r, rib_r + 1):
            ry = rib_y + (dx * dx) // max(1, rib_r + 2)
            cv.px(48 + dx, ry, rib_c)
        cv.vline(48 - rib_r, rib_y + 5, 71, dw[2])
        cv.vline(48 + rib_r, rib_y + 5, 71, dw[2])
    # Distant interior bazaar cloth stalls (deep inside left & right)
    cv.rect(35, 61, 39, 70, rd[2])
    cv.hline(35, 39, 61, yl[3])
    cv.rect(56, 61, 60, 70, tl[2])
    cv.hline(56, 60, 61, og[3])

    # 3 Hanging Brass Bazaar Lamps inside vaulted arcade + 2 flanking pier lamps
    draw_brass_lantern(cv, 40, 51)
    draw_brass_lantern(cv, 48, 48)
    draw_brass_lantern(cv, 56, 51)
    draw_brass_lantern(cv, 25, 48)
    draw_brass_lantern(cv, 70, 48)

    # Left Pier Display (x=7..26, y=49..76): Arched Niche + Rolled Silk Road Carpets!
    draw_pointed_arch_opening(
        cv, 16, 50, 56, 74, half_w=6,
        rim_colors=[cr[5], tl[3]], fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
    )
    # Hanging geometric tapestry inside left niche
    cv.rect(12, 55, 20, 67, mp[3])
    cv.frame(12, 55, 20, 67, yl[4])
    cv.rect(14, 58, 18, 64, bl[3])
    cv.px(16, 61, yl[5])
    # Woven basket holding 3 standing rolled carpets in front of left pier (x=8..23, y=62..76)
    roles = [
        (9, 61, 3, [rd[4], yl[4], rd[3], bl[3]]),
        (13, 59, 3, [tl[4], cr[5], tl[2], yl[4]]),
        (17, 62, 3, [bl[3], og[4], bl[2], cr[5]]),
    ]
    for rx0, ry0, rw, rcols in roles:
        for y in range(ry0, 73):
            c = rcols[(y - ry0) % len(rcols)]
            cv.hline(rx0, rx0 + rw - 1, y, c)
            cv.px(rx0 + rw - 1, y, dw[2])
        # Spiral carpet roll top end
        cv.hline(rx0, rx0 + rw - 1, ry0 - 1, cr[5])
        cv.px(rx0 + 1, ry0 - 1, rcols[0])
    # Basket base
    cv.rect(8, 70, 21, 76, sw[3])
    for y in range(70, 77):
        for x in range(8, 22):
            if (x + y) % 2 == 0:
                cv.px(x, y, sw[2] if x > 16 else sw[4])
    cv.hline(8, 21, 70, wd[4])

    # Right Pier Display (x=69..88, y=49..76): Arched Niche + Glazed & Terracotta Amphora Jars!
    draw_pointed_arch_opening(
        cv, 79, 50, 56, 74, half_w=6,
        rim_colors=[cr[5], br[4]], fill_top=dw[1], fill_bot=dw[0], rim_thick=1,
    )
    # Brass platter & small spice jars on niche shelf
    cv.hline(74, 84, 62, wd[4])
    for px_d in range(-2, 3):
        cv.px(79 + px_d, 59 + abs(px_d) // 2, yl[4])
    cv.px(79, 58, yl[5])
    # Stepped stone bench w/ 3 detailed Amphora Jars (terracotta, turquoise-glazed, cream olive jar)
    cv.rect(71, 73, 88, 76, st[4])
    cv.hline(71, 88, 73, st[6])
    # Tall turquoise-glazed amphora (x=72..77, y=62..73)
    for dy, hw in enumerate((1, 1, 1, 2, 3, 3, 3, 2, 2, 1, 2)):
        y = 63 + dy
        for dx in range(-hw, hw + 1):
            c = tl[5] if dx < 0 and dy in (4, 5) else (tl[4] if dx <= 0 else (tl[2] if dx == hw else tl[3]))
            cv.px(75 + dx, y, c)
    cv.px(72, 65, yl[3])  # Amphora handles
    cv.px(78, 65, yl[2])
    cv.px(72, 66, yl[3])
    cv.px(78, 66, yl[2])

    # Warm terracotta amphora (x=79..85, y=64..73)
    for dy, hw in enumerate((1, 1, 2, 3, 3, 3, 2, 2, 1)):
        y = 65 + dy
        for dx in range(-hw, hw + 1):
            c = br[6] if dx < 0 and dy == 3 else (br[5] if dx <= 0 else (br[2] if dx == hw else br[4]))
            cv.px(82 + dx, y, c)
    cv.px(79, 66, br[4])
    cv.px(85, 66, br[2])

    # Cream clay jar at far right (x=85..89, y=68..73)
    for dy, hw in enumerate((1, 2, 2, 2, 1)):
        y = 69 + dy
        for dx in range(-hw, hw + 1):
            cv.px(87 + dx, y, cr[5] if dx <= 0 else cr[3])

    # Stone cobblestone threshold across bottom
    cv.hline(5, 90, 76, st[3])
    cv.hline(32, 63, 76, st[5])
    cv.hline(32, 63, 77, st[4])

    return cv


# ---------------------------------------------------------------------------
# 6. de-ogv2-bld-qanat-waterhouse.png (64x80, 4x5 tiles, dx=1..2)
# ---------------------------------------------------------------------------


def _draw_badgir_tower(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """3/4 Rectangular Persian/Oasis `badgir` windcatcher shaft with 3 vertical louvered vents."""
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    tl = R["teal"]
    so = R["soil"]

    # 3/4 Top flat cap of badgir shaft (y0..y0+4), with right-side 3px 3/4 return plane (x1-2..x1)
    cv.rect(x0, y0, x1, y0 + 4, cr[5])
    cv.frame(x0, y0, x1, y0 + 4, so[1])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, cr[6])
    cv.hline(x0 + 1, x1 - 1, y0 + 3, cd[4])

    # Shaft body: front face x0..x1-3, shaded right 3/4 side face x1-2..x1
    front_x1 = x1 - 3
    draw_adobe_plaster_wall(cv, x0, y0 + 5, front_x1, y1, seed=x0 * 7)
    for y in range(y0 + 5, y1 + 1):
        cv.px(x1 - 2, y, cd[3])
        cv.px(x1 - 1, y, cd[2])
        cv.px(x1, y, so[1])

    # Turquoise glazed band under cornice (y0+5..y0+6)
    cv.hline(x0 + 1, front_x1 - 1, y0 + 5, tl[4])
    cv.hline(x1 - 2, x1 - 1, y0 + 5, tl[2])
    cv.hline(x0 + 1, front_x1 - 1, y0 + 6, wd[3])

    # Protruding timber maintenance scaffold poles (`badgir` authentic detail!)
    for py in (y0 + 9, y0 + 19):
        cv.px(x0 - 1, py, wd[3])
        cv.px(x1 + 1, py, wd[1])

    # 3 Deep Vertical Louvered Wind-Intake Slots on Front Face + 1 Slot on Right Return Face
    slot_xs = [x0 + 2, x0 + 6, x0 + 10]
    for sx in slot_xs:
        if sx + 2 <= front_x1 - 1:
            cv.rect(sx, y0 + 8, sx + 2, y1 - 3, dw[0])
            cv.vline(sx, y0 + 8, y1 - 3, so[1])
            cv.vline(sx + 2, y0 + 8, y1 - 3, cd[4])
            cv.hline(sx, sx + 2, y1 - 3, cr[5])
            # Horizontal wooden wind-baffle louvers inside slot
            for ly in range(y0 + 11, y1 - 4, 4):
                cv.hline(sx + 1, sx + 2, ly, wd[3])
    # Side vent slot on right 3/4 return wall
    cv.vline(x1 - 1, y0 + 9, y1 - 4, dw[0])


def build_qanat_waterhouse() -> Canvas:
    cv = Canvas(64, 80)
    cr = R["cream"]
    cd = R["cedar"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    br = R["brick"]
    fl = R["foliage"]
    gr = R["green"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    wh = R["white"]
    so = R["soil"]

    # Grounded bottom-right contact shadow
    draw_ground_shadow(cv, 6, 77, 57, right_ext=3, y_top_right=43)

    # 3/4 Adobe Pavilion Roof (x=6..57, y=24..43)
    draw_terrace_roof_34(cv, 6, 24, 57, 43, parapet_style="crenel", warm_adobe=True, seed=113)

    # Cast shadows of twin badgir shafts onto 3/4 roof deck
    cv.rect(25, 27, 29, 36, cd[3])
    cv.rect(52, 27, 55, 36, cd[3])

    # Twin Rectangular `Badgir` Windcatcher Shafts rising from the 3/4 adobe roof!
    _draw_badgir_tower(cv, 9, 3, 25, 34)
    _draw_badgir_tower(cv, 37, 3, 53, 34)
    # Molded adobe collars sealing shafts into roof terrace
    cv.hline(8, 26, 34, cr[5])
    cv.hline(8, 26, 35, cd[3])
    cv.hline(36, 54, 34, cr[5])
    cv.hline(36, 54, 35, cd[3])

    # Pavilion Facade Walls (x=6..57, y=44..75)
    draw_sandstone_wall(cv, 6, 44, 57, 75, course_h=5, warmth=1, seed=127)
    draw_girih_band(cv, 7, 44, 56, 47)

    # Flanking Turquoise Mosaic Diamond Inlays on Left (x=9..14) & Right (x=49..54) Piers
    for pcx in (11, 51):
        for dy in range(-3, 4):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    c = yl[4] if (dx == 0 and dy == 0) else (tl[4] if abs(dx) + abs(dy) <= 2 else bl[2])
                    cv.px(pcx + dx, 56 + dy, c)

    # Arched Qanat Spring Grotto Opening centered on dx=1..2 (x=16..47, y=48..74)
    draw_pointed_arch_opening(
        cv, 32, 48, 57, 72, half_w=13,
        rim_colors=[cr[5], tl[4], bl[3], cr[4]],
        fill_top=nv[0], fill_bot=tl[0], rim_thick=2,
    )

    # Cool Vaulted Underground Qanat Grotto Interior + Flowing Lion/Arch Stone Water Spout (cx=32)
    for y in range(51, 66):
        for x in range(21, 43):
            if cv.get(x, y) in (nv[0], tl[0]):
                if (x + y) % 5 == 0:
                    cv.px(x, y, nv[1])
    # Carved stone water spout block at back of grotto (x=29..35, y=56..61)
    cv.rect(29, 56, 35, 61, st[4])
    cv.hline(29, 35, 56, st[6])
    cv.rect(31, 58, 33, 60, tl[1])
    # Cascading sparkling turquoise spring stream falling from spout into basin (x=31..33, y=59..66)
    for y in range(59, 67):
        cv.px(31, y, gl[6] if y % 2 == 0 else tl[5])
        cv.px(32, y, wh[6] if y % 3 == 0 else gl[5])
        cv.px(33, y, tl[4] if y % 2 == 0 else gl[4])

    # Stepped Stone Spring Basin filled with Clear Turquoise Oasis Water (dx=1..2, x=14..49, y=64..76)
    cv.rect(14, 64, 49, 76, st[4])
    cv.frame(14, 64, 49, 76, st[1])
    cv.hline(15, 48, 64, st[6])
    cv.hline(15, 48, 65, st[5])
    # Turquoise oasis water pool (x=17..46, y=66..73)
    for y in range(66, 74):
        for x in range(17, 47):
            dist = abs(x - 32) + abs(y - 67) * 2
            if y == 66:
                c = tl[2]  # Inner rim shadow on water
            elif dist in (3, 4, 8, 9) and y % 2 == 1:
                c = wh[6] if dist == 3 else gl[6]  # Concentric water ripples!
            elif (x + y) % 4 == 0:
                c = gl[5]
            elif x < 34:
                c = tl[4]
            else:
                c = tl[3]
            cv.px(x, y, c)
    # Front stone basin lip + central carved qanat water runnel flowing forward at dx=1..2 (x=29..35, y=74..78)
    cv.hline(15, 48, 74, st[6])
    cv.hline(15, 48, 75, st[3])
    cv.rect(28, 74, 36, 78, st[4])
    cv.vline(28, 74, 78, st[6])
    cv.vline(36, 74, 78, st[2])
    for y in range(74, 79):
        cv.px(30, y, tl[4])
        cv.px(31, y, gl[5] if y % 2 == 0 else tl[5])
        cv.px(32, y, wh[6] if y % 2 == 1 else gl[6])
        cv.px(33, y, tl[4])
        cv.px(34, y, tl[3])

    # Oasis details: brass drinking dipper & clay pitcher on right rim + lush green oasis herbs on left!
    cv.rect(45, 61, 47, 64, yl[4])
    cv.px(45, 60, yl[5])
    cv.rect(50, 69, 54, 75, br[4])
    cv.vline(50, 70, 74, br[5])
    cv.hline(51, 53, 68, br[3])

    # Lush green oasis fern/herb cluster thriving by the cool spring basin (x=8..14, y=68..76)
    herb_pixels = [
        (9, 73, fl[2]), (10, 72, fl[4]), (11, 71, fl[5]), (12, 72, gr[4]), (13, 73, fl[3]),
        (8, 74, fl[3]), (9, 74, fl[4]), (10, 73, fl[5]), (11, 73, fl[3]), (12, 74, fl[4]),
        (9, 75, fl[2]), (10, 75, fl[3]), (11, 75, fl[2]), (12, 75, fl[2]), (13, 75, fl[1]),
        (11, 69, fl[5]), (10, 70, gr[4]), (13, 70, fl[4]),
    ]
    for hx, hy, hc in herb_pixels:
        cv.px(hx, hy, hc)

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Palette/Alpha Verification
# ---------------------------------------------------------------------------


BUILDERS = [
    ("de-ogv2-bld-turquoise-madrasa.png", (112, 112), build_turquoise_madrasa),
    ("de-ogv2-bld-caravanserai-inn.png", (112, 96), build_caravanserai_inn),
    ("de-ogv2-bld-hammam-bath.png", (96, 80), build_hammam_bath),
    ("de-ogv2-bld-astrologer-tower.png", (64, 112), build_astrologer_tower),
    ("de-ogv2-bld-bazaar-vault-hall.png", (96, 80), build_bazaar_vault_hall),
    ("de-ogv2-bld-qanat-waterhouse.png", (64, 80), build_qanat_waterhouse),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, fn in BUILDERS:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{status} {filename:36s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
