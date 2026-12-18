#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c07_b08
(전자제품·스마트폰·가전매장 10종)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
- palette_violations == 0
- alpha_violations == 0 (binary 0 or 255)
- pure_black (#000000) == 0
- Form-Class A/B 3/4 orthographic perspective rules enforced
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), "Pure black forbidden"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c07-phone-demo-table (64x32, Class A)
# Apple-store style pale-oak tech showroom table lined with tethered glowing
# smartphones, tablets, and smartwatches
# ---------------------------------------------------------------------------
def build_phone_demo_table() -> Image.Image:
    c = Canvas(64, 32)

    # Opaque floor grounding shadow (bottom-right offset)
    c.rect(5, 28, 62, 30, P["pavement"][1])
    c.rect(7, 29, 61, 30, P["pavement"][0])

    # Recessed rear slab legs (darker depth)
    c.rect(9, 19, 12, 27, P["cedar"][1])
    c.vline(10, 19, 26, P["cedar"][2])
    c.rect(51, 19, 54, 27, P["cedar"][1])
    c.vline(52, 19, 26, P["cedar"][2])

    # Under-table power & cable channel beam
    c.rect(12, 20, 51, 22, P["cedar"][2])
    c.hline(13, 50, 20, P["cedar"][1])
    c.rect(26, 21, 37, 22, P["coolwhite"][4])  # white power hub box
    c.set(28, 21, P["green"][4])
    c.set(35, 21, P["glass"][5])

    # Front pale-oak slab legs (strictly vertical outer silhouette x=3..60)
    c.rect(3, 18, 7, 29, P["cedar"][4])
    c.vline(3, 18, 29, P["cedar"][1])
    c.vline(4, 19, 28, P["cedar"][5])
    c.vline(7, 19, 29, P["cedar"][2])
    c.hline(3, 7, 29, P["cedar"][1])

    c.rect(56, 18, 60, 29, P["cedar"][3])
    c.vline(56, 19, 29, P["cedar"][4])
    c.vline(60, 18, 29, P["cedar"][1])
    c.hline(56, 60, 29, P["cedar"][1])

    # Class A Pale-Oak Tabletop: 9px deep parallel rectangular top deck (y=6..14)
    c.rect(2, 6, 61, 14, P["cedar"][5])
    c.rect(3, 6, 60, 8, P["cedar"][6])
    c.hline(2, 61, 5, P["cedar"][2])  # rear colored timber outline
    c.vline(2, 6, 18, P["cedar"][1])  # left vertical edge
    c.vline(61, 6, 18, P["cedar"][1])  # right vertical edge
    for gx, gy, gl in [(6, 8, 9), (22, 7, 11), (39, 9, 8), (14, 13, 11), (47, 7, 9), (30, 13, 8)]:
        c.hline(gx, gx + gl, gy, P["cedar"][4])
    for gx, gy, gl in [(10, 11, 6), (34, 7, 7), (50, 13, 6)]:
        c.hline(gx, gx + gl, gy, P["cream"][5])

    # 1px crisp bright front specular bevel + 3px oak apron + 1px eave shadow
    c.hline(3, 60, 15, P["cream"][5])
    c.hline(3, 38, 15, P["cream"][6])
    c.rect(3, 16, 60, 17, P["cedar"][4])
    c.hline(38, 60, 17, P["cedar"][3])
    c.hline(3, 60, 18, P["cedar"][2])
    c.hline(8, 55, 19, P["cedar"][1])  # under-apron eave shadow

    # Subtle recessed center power slot for phones & tablets (x=6..43)
    c.hline(6, 43, 7, P["cedar"][3])
    c.hline(6, 43, 8, P["coolwhite"][4])

    # --- Left Zone (x=5..23): 4 Tethered Glowing Flagship Smartphones ---
    phone_specs = [
        (5, 8, P["blue"][4], P["glass"][5], P["glass"][6]),
        (10, 9, P["pink"][3], P["pink"][5], P["white"][6]),
        (15, 8, P["teal"][3], P["teal"][5], P["yellow"][5]),
        (20, 9, P["orange"][3], P["orange"][5], P["cream"][6]),
    ]
    for px0, py0, sc_dark, sc_mid, sc_hi in phone_specs:
        # White acrylic MagSafe riser puck & tether cord
        c.set(px0 + 1, 8, P["white"][6])
        c.hline(px0 + 1, px0 + 2, py0 + 5, P["white"][5])
        # Smartphone angled on riser
        c.rect(px0, py0, px0 + 3, py0 + 4, P["kuro"][0])
        c.rect(px0 + 1, py0 + 1, px0 + 2, py0 + 3, sc_mid)
        c.set(px0 + 1, py0 + 1, sc_hi)
        c.set(px0 + 2, py0 + 3, sc_dark)

    # --- Center Zone (x=26..43): 2 Glowing Pro Tablets + Stylus & Spec Cards ---
    # Tablet 1 (x=26..33, angled up from y=4..11)
    c.rect(26, 4, 33, 11, P["kuro"][0])
    c.hline(26, 33, 4, P["steel"][5])  # 1px razor aluminum top rim
    c.rect(27, 5, 32, 10, P["glass"][3])
    c.rect(27, 5, 29, 8, P["glass"][5])
    c.set(27, 5, P["white"][6])
    c.rect(30, 6, 32, 9, P["blue"][4])
    c.hline(28, 31, 10, P["glass"][6])  # dock UI
    c.rect(27, 12, 32, 13, P["steel"][4])  # aluminum stand base
    c.vline(34, 11, 13, P["white"][6])  # white stylus pen beside tablet

    # Tablet 2 (x=36..43, vibrant creative canvas UI)
    c.rect(36, 4, 43, 11, P["kuro"][0])
    c.hline(36, 43, 4, P["steel"][5])
    c.rect(37, 5, 42, 10, P["navy"][2])
    c.rect(37, 5, 39, 7, P["orange"][4])
    c.set(38, 6, P["yellow"][5])
    c.rect(40, 6, 42, 9, P["pink"][4])
    c.hline(37, 42, 10, P["teal"][4])
    c.rect(37, 12, 42, 13, P["kuro"][2])
    # Tiny acrylic spec plaque
    c.rect(34, 8, 35, 9, P["white"][6])

    # --- Right Zone (x=46..58): White Display Mat with 3 Smartwatches ---
    c.rect(46, 9, 58, 13, P["white"][5])
    c.hline(46, 58, 9, P["white"][6])
    c.hline(46, 58, 14, P["cedar"][3])

    watches = [
        (47, P["orange"][4], P["yellow"][5]),
        (51, P["teal"][4], P["glass"][6]),
        (55, P["navy"][3], P["pink"][4]),
    ]
    for wx, band_col, face_col in watches:
        c.vline(wx + 1, 8, 12, band_col)
        c.rect(wx, 9, wx + 2, 11, P["kuro"][0])
        c.set(wx + 1, 10, face_col)  # glowing watch face ring

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c07-laptop-demo-table (48x32, Class B)
# Clean minimalist electronics-store display table showcasing 3 open glowing
# sleek silver & black laptops
# ---------------------------------------------------------------------------
def build_laptop_demo_table() -> Image.Image:
    c = Canvas(48, 32)

    # Floor grounding shadow
    c.rect(4, 28, 45, 30, P["pavement"][1])
    c.rect(6, 29, 44, 30, P["pavement"][0])

    # Recessed rear brushed-steel legs & cable management spine
    c.rect(8, 20, 10, 27, P["steel"][1])
    c.rect(37, 20, 39, 27, P["steel"][1])
    c.rect(22, 20, 25, 27, P["steel"][1])  # central cable conduit column
    c.vline(23, 21, 26, P["steel"][2])
    c.rect(10, 21, 37, 22, P["steel"][2])

    # Front brushed-steel vertical legs (strictly vertical outer sides x=3..44)
    c.rect(3, 19, 6, 29, P["steel"][4])
    c.vline(3, 19, 29, P["steel"][1])
    c.vline(4, 19, 28, P["steel"][5])
    c.vline(6, 19, 29, P["steel"][2])
    c.hline(3, 6, 29, P["steel"][1])

    c.rect(41, 19, 44, 29, P["steel"][3])
    c.vline(41, 19, 29, P["steel"][4])
    c.vline(44, 19, 29, P["steel"][1])
    c.hline(41, 44, 29, P["steel"][1])

    # Class B Lower Base: 7px deep 3/4 matte-white showroom tabletop (y=10..16)
    c.rect(2, 10, 45, 16, P["coolwhite"][4])
    c.rect(3, 10, 44, 12, P["coolwhite"][5])
    c.hline(2, 45, 9, P["coolwhite"][2])  # back outline
    c.vline(2, 10, 19, P["steel"][1])
    c.vline(45, 10, 19, P["steel"][1])

    # 1px crisp front edge + 2px aluminum apron + 1px under-shadow
    c.hline(3, 44, 17, P["white"][6])
    c.hline(3, 44, 18, P["steel"][4])
    c.hline(3, 44, 19, P["steel"][2])
    c.hline(7, 40, 20, P["steel"][1])

    # --- Class B Upper Thin Components: 3 Open Ultra-Slim Laptops ---
    # Strictly 1px razor top lid edge (y=4), NEVER chunky CRT roofs!
    laptops = [
        # 1) Sleek Silver Aluminum Ultrabook (x=5..14)
        {
            "x": 5,
            "lid": P["steel"][5],
            "deck": P["steel"][5],
            "deck_sh": P["steel"][3],
            "kb": P["kuro"][1],
            "bg": P["blue"][3],
            "acc1": P["glass"][5],
            "acc2": P["glass"][6],
            "acc3": P["pink"][4],
        },
        # 2) Space-Black Pro Creator Laptop (x=19..28)
        {
            "x": 19,
            "lid": P["kuro"][3],
            "deck": P["kuro"][2],
            "deck_sh": P["kuro"][0],
            "kb": P["kuro"][0],
            "bg": P["navy"][1],
            "acc1": P["teal"][4],
            "acc2": P["orange"][4],
            "acc3": P["yellow"][5],
        },
        # 3) Starlight Champagne Slim Laptop (x=33..42)
        {
            "x": 33,
            "lid": P["cream"][5],
            "deck": P["cream"][4],
            "deck_sh": P["cream"][2],
            "kb": P["kuro"][1],
            "bg": P["blue"][2],
            "acc1": P["orange"][4],
            "acc2": P["yellow"][5],
            "acc3": P["white"][6],
        },
    ]

    for lp in laptops:
        lx = lp["x"]
        # Screen panel (y=4..11, 10x8 px) with 1px slim lid rim
        c.rect(lx, 4, lx + 9, 11, P["kuro"][0])
        c.hline(lx, lx + 9, 4, lp["lid"])  # 1px razor top rim
        # Glowing UI wallpaper & windows
        c.rect(lx + 1, 5, lx + 8, 10, lp["bg"])
        c.rect(lx + 1, 5, lx + 4, 8, lp["acc1"])
        c.set(lx + 1, 5, P["white"][6])  # diagonal screen specular glint
        c.set(lx + 2, 6, lp["acc2"])
        c.rect(lx + 5, 6, lx + 8, 8, lp["acc3"])
        c.hline(lx + 2, lx + 7, 10, P["white"][5])  # taskbar / dock

        # Flat horizontal keyboard base resting on 3/4 table deck (y=12..15)
        c.rect(lx, 12, lx + 9, 15, lp["deck"])
        c.hline(lx, lx + 9, 15, lp["deck_sh"])  # 1px front lip of laptop base
        c.rect(lx + 1, 12, lx + 8, 13, lp["kb"])  # chiclet keyboard area
        c.rect(lx + 4, 14, lx + 5, 14, lp["deck_sh"])  # trackpad

        # Tiny spec price plaque beside laptop
        if lx < 33:
            c.rect(lx + 11, 13, lx + 12, 15, P["white"][6])
            c.set(lx + 11, 13, P["blue"][4])

    # Subtle screen reflection highlights on tabletop front
    c.hline(7, 12, 16, P["glass"][6])
    c.hline(21, 26, 16, P["coolwhite"][5])
    c.hline(35, 40, 16, P["cream"][6])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c07-tv-demo-wall (64x48, Class B)
# Sleek dark showroom display wall mounting a glowing ultra-thin 4K cinema TV
# with vibrant nature demo & soundbar
# ---------------------------------------------------------------------------
def build_tv_demo_wall() -> Image.Image:
    c = Canvas(64, 48)

    # Floor grounding shadow
    c.rect(3, 45, 61, 46, P["pavement"][0])
    c.hline(2, 61, 45, P["pavement"][1])

    # Architectural Showroom Wall Frame (strictly vertical sides x=2..61)
    # Class B Top Cap: 5px deep parallel 3/4 top surface (y=2..6)
    c.rect(3, 2, 60, 6, P["kuro"][3])
    c.hline(3, 60, 2, P["kuro"][1])
    c.rect(4, 3, 59, 4, P["kuro"][4])
    # Warm LED cove accent recessed in top deck
    c.hline(10, 53, 5, P["cream"][4])
    c.hline(3, 60, 7, P["kuro"][5])  # 1px crisp top-front bevel

    # Vertical Wall Body (y=8..33) with dark walnut acoustic slats & ambilight
    c.rect(3, 8, 60, 33, P["kuro"][1])
    c.vline(2, 3, 44, P["kuro"][0])
    c.vline(61, 3, 44, P["kuro"][0])

    # Walnut acoustic wood louver slats on left (x=4..8) and right (x=55..59)
    for sx in [4, 6, 8, 55, 57, 59]:
        c.vline(sx, 8, 32, P["wood"][3])
        if sx < 59:
            c.vline(sx + 1, 8, 32, P["darkwood"][1])

    # Subtle cyan/gold Ambilight wall glow halo around the OLED TV
    c.frame(9, 8, 54, 31, P["teal"][1])
    c.hline(12, 51, 8, P["glass"][2])
    c.hline(12, 51, 31, P["glass"][2])

    # --- Ultra-Thin 4K OLED Cinema TV (x=10..53, y=9..30, 44x22 px) ---
    # 1px razor OLED bezel (NO chunky top block!)
    c.rect(10, 9, 53, 30, P["kuro"][0])
    c.hline(10, 53, 30, P["steel"][3])  # titanium micro bottom trim
    c.rect(30, 30, 33, 30, P["white"][5])  # center brand indicator

    # Vibrant HDR Nature Cinema Demo Screen (x=11..52, y=10..29)
    c.rect(11, 10, 52, 13, P["navy"][2])
    c.rect(11, 12, 52, 15, P["blue"][3])
    c.rect(11, 15, 52, 18, P["blue"][4])
    c.rect(11, 18, 52, 20, P["orange"][4])
    c.hline(15, 43, 18, P["pink"][4])
    c.hline(19, 39, 19, P["yellow"][5])

    # Glowing sunset sun disc
    c.rect(24, 15, 27, 18, P["yellow"][5])
    c.rect(25, 16, 26, 17, P["white"][6])

    # Majestic snow-capped Alpine peak (x=21..51, y=12..21) with soft AA edges
    peak_rows = [
        (36, 37, 12),
        (35, 39, 13),
        (33, 41, 14),
        (31, 43, 15),
        (30, 45, 16),
        (28, 47, 17),
        (26, 49, 18),
        (24, 51, 19),
        (22, 52, 20),
        (20, 52, 21),
    ]
    for x0, x1, py in peak_rows:
        mid = (x0 + x1) // 2
        c.hline(x0, mid, py, P["white"][6] if py <= 16 else P["cream"][5])
        c.hline(mid + 1, x1, py, P["glass"][5] if py <= 16 else P["blue"][2])
        c.set(x0 - 1, py, P["glass"][5] if py <= 15 else P["pink"][4])
        if py >= 17:
            c.set(mid, py, P["orange"][4])

    # Secondary left mountain ridge
    for dy, (x0, x1) in enumerate([(15, 17), (13, 19), (11, 22), (11, 24), (11, 25)]):
        py = 17 + dy
        c.hline(x0, x0 + 4, py, P["pink"][4] if dy < 2 else P["navy"][3])
        c.hline(x0 + 5, x1, py, P["navy"][1])

    # Emerald pine treeline silhouette (y=21..23)
    c.rect(11, 22, 52, 23, P["foliage"][2])
    for tx in range(12, 52, 3):
        c.vline(tx, 20 + (tx % 2), 23, P["foliage"][3])
        c.set(tx, 20 + (tx % 2), P["teal"][4])

    # Glowing Turquoise Glacial Lake Reflection (y=24..29)
    c.rect(11, 24, 52, 29, P["teal"][2])
    c.rect(11, 24, 52, 26, P["glass"][4])
    c.hline(11, 52, 24, P["glass"][5])
    c.hline(23, 28, 25, P["yellow"][5])
    c.hline(24, 27, 27, P["orange"][4])
    c.hline(33, 40, 26, P["glass"][6])
    c.hline(35, 38, 28, P["white"][5])
    c.hline(14, 20, 28, P["teal"][3])

    # Crisp "4K" HDR demo badge in top-right corner of screen
    c.rect(46, 11, 51, 13, P["kuro"][0])
    c.set(47, 12, P["yellow"][5])
    c.set(49, 12, P["white"][6])
    c.set(50, 12, P["glass"][5])

    # Subtle diagonal screen glass sheen
    for i in range(5):
        c.set(13 + i, 11 + i, P["white"][6] if i < 2 else P["glass"][6])

    # --- Class B Deep Media Credenza Base (y=33..44) ---
    c.rect(3, 33, 60, 38, P["kuro"][3])
    c.hline(3, 60, 33, P["kuro"][2])
    c.rect(16, 33, 47, 34, P["glass"][2])
    c.hline(23, 30, 33, P["teal"][3])

    # Sleek Dolby Atmos Soundbar resting on credenza deck (x=17..46, y=34..36)
    c.rect(17, 34, 46, 36, P["kuro"][0])
    c.hline(17, 46, 34, P["steel"][4])  # 1px top highlight
    for dx in [20, 25, 38, 43]:
        c.set(dx, 35, P["kuro"][2])  # driver grilles
    c.set(31, 35, P["glass"][6])  # status LED
    c.set(32, 35, P["teal"][4])

    # Left compact wireless Subwoofer on deck/side (x=6..11, y=31..37)
    c.rect(6, 31, 11, 37, P["kuro"][1])
    c.rect(6, 31, 11, 32, P["kuro"][4])  # top face
    c.rect(8, 34, 9, 35, P["steel"][3])  # driver cone

    # Right "OLED 4K" illuminated spec standee on deck (x=51..56, y=33..37)
    c.rect(51, 33, 56, 37, P["white"][6])
    c.hline(51, 56, 33, P["blue"][4])
    c.hline(52, 55, 35, P["kuro"][2])

    # Credenza front bevel + handleless dark graphite doors (y=39..44)
    c.hline(3, 60, 39, P["kuro"][5])
    c.rect(3, 40, 60, 43, P["kuro"][2])
    for dx in [17, 31, 46]:
        c.vline(dx, 40, 43, P["kuro"][0])
    c.hline(3, 60, 43, P["kuro"][1])
    c.hline(5, 58, 44, P["cream"][4])  # warm LED under-cabinet strip

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c07-headphone-bar-el (48x32, Class B)
# Modern audio-shop counter lined with 4 colorful over-ear headphones on stands
# and Bluetooth speakers
# ---------------------------------------------------------------------------
def build_headphone_bar() -> Image.Image:
    c = Canvas(48, 32)

    # Grounding shadow
    c.rect(3, 29, 46, 30, P["pavement"][0])
    c.hline(2, 46, 29, P["pavement"][1])

    # Class B Counter Base: 7px deep 3/4 counter deck (y=11..17)
    c.rect(2, 11, 45, 17, P["kuro"][3])
    c.hline(2, 45, 10, P["wood"][1])  # back wood border
    c.hline(3, 44, 11, P["cedar"][5])  # warm oak back rail
    c.rect(3, 12, 44, 16, P["kuro"][3])
    c.vline(2, 11, 28, P["wood"][0])
    c.vline(45, 11, 28, P["wood"][0])

    # 1px warm oak front bullnose bevel + front acoustic cabinet (y=18..28)
    c.hline(3, 44, 18, P["cedar"][6])
    c.hline(3, 44, 19, P["cedar"][3])
    c.rect(3, 20, 44, 27, P["kuro"][1])
    c.hline(3, 44, 28, P["kuro"][0])

    # Front acoustic slat/mesh panels + glowing equalizer badge
    for px0, px1 in [(4, 16), (31, 43)]:
        c.rect(px0, 21, px1, 26, P["kuro"][2])
        for mx in range(px0 + 1, px1, 2):
            for my in range(22, 26, 2):
                c.set(mx, my, P["kuro"][0])
    # Center glowing HI-FI EQ spectrum display (x=18..29, y=21..26)
    c.rect(18, 21, 29, 26, P["navy"][0])
    c.frame(18, 21, 29, 26, P["steel"][3])
    eq_heights = [2, 4, 3, 4, 2, 3, 4, 2]
    for i, eh in enumerate(eq_heights):
        ex = 20 + i
        c.vline(ex, 26 - eh, 25, P["teal"][4] if eh < 4 else P["yellow"][5])

    # --- 4 Colorful Over-Ear Headphones on Open-Arch T-Stands (x=4..35) ---
    headphones = [
        (4, P["steel"][5], P["steel"][6], P["steel"][3]),   # Studio Silver
        (12, P["red"][3], P["red"][5], P["red"][2]),        # Crimson Beats
        (20, P["blue"][4], P["blue"][5], P["navy"][2]),     # Cobalt ANC
        (28, P["cream"][4], P["cream"][6], P["cedar"][3]),  # Champagne Cream
    ]
    for hx, cup_mid, cup_hi, cup_sh in headphones:
        # Stand foot disk on 3/4 deck + slim dark-chrome vertical stand rod
        c.hline(hx + 2, hx + 4, 13, P["steel"][4])
        c.vline(hx + 3, 4, 12, P["kuro"][4])

        # Clean open-arch headband (y=3..5) leaving clear air inside arch!
        c.hline(hx + 2, hx + 4, 3, cup_hi)
        c.set(hx + 1, 4, cup_hi)
        c.set(hx + 5, 4, cup_mid)
        c.set(hx + 1, 5, cup_sh)
        c.set(hx + 5, 5, cup_sh)

        # Plump left & right over-ear cups (y=6..9) with open gap at hx+2 / hx+4
        c.rect(hx, 6, hx + 1, 9, cup_mid)
        c.set(hx, 6, cup_hi)
        c.set(hx, 7, cup_hi)
        c.set(hx + 1, 9, P["kuro"][0])  # cushion shadow

        c.rect(hx + 5, 6, hx + 6, 9, cup_mid)
        c.set(hx + 5, 6, cup_hi)
        c.set(hx + 6, 9, cup_sh)
        c.set(hx + 5, 9, P["kuro"][0])

        # Glowing mini Hi-Res DAC player touch-pad & coiled cord on front of deck
        c.rect(hx + 2, 15, hx + 4, 16, P["glass"][5])
        c.set(hx + 2, 15, P["white"][6])
        c.set(hx + 1, 14, P["kuro"][0])

    # --- Right End (x=37..43): Marshall-style & Smart Bluetooth Speakers ---
    c.rect(37, 8, 42, 14, P["kuro"][0])
    c.rect(37, 8, 42, 9, P["kuro"][3])  # 2px 3/4 top face with brass knobs
    c.set(38, 8, P["yellow"][4])
    c.set(40, 8, P["yellow"][4])
    c.rect(38, 10, 41, 13, P["stone"][2])  # woven fret grille
    c.hline(39, 40, 11, P["yellow"][5])  # brass script logo

    # Compact teal cylindrical Bluetooth speaker in front (x=41..43, y=13..16)
    c.rect(41, 13, 43, 16, P["teal"][3])
    c.hline(41, 43, 13, P["teal"][5])
    c.vline(43, 14, 16, P["teal"][1])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c07-camera-showcase-el (48x32, Class A)
# Illuminated glass electronics counter displaying mirrorless cameras,
# telephoto lenses, and action cams
# ---------------------------------------------------------------------------
def build_camera_showcase() -> Image.Image:
    c = Canvas(48, 32)

    # Grounding shadow
    c.rect(3, 29, 46, 30, P["pavement"][0])
    c.hline(2, 46, 29, P["pavement"][1])

    # Strictly vertical outer anodized frame (x=2..45, y=3..28)
    c.rect(2, 3, 45, 28, P["kuro"][1])

    # Class A Tempered Glass Top Deck: 7px deep parallel rectangle (y=3..9)
    c.rect(3, 4, 44, 9, P["glass"][4])
    c.hline(2, 45, 3, P["kuro"][2])  # rear frame bar
    c.hline(3, 44, 4, P["glass"][5])
    # Top-down hints of cameras seen softly through top glass + diagonal sheen
    c.rect(6, 6, 15, 8, P["glass"][3])
    c.rect(20, 6, 30, 8, P["glass"][5])
    for sx in [10, 11, 26, 27]:
        c.hline(sx, sx + 3, 5, P["glass"][6])
        c.hline(sx - 2, sx + 1, 7, P["glass"][6])

    # 1px crisp front glass edge bevel (y=10)
    c.hline(2, 45, 10, P["white"][6])
    c.set(2, 10, P["steel"][5])
    c.set(45, 10, P["steel"][5])

    # Illuminated Glass Vitrine Interior (y=11..21)
    c.rect(3, 11, 44, 21, P["coolwhite"][5])
    c.hline(3, 44, 11, P["white"][6])  # warm-white LED ceiling strip
    c.vline(44, 12, 20, P["coolwhite"][3])  # interior right depth shade
    c.rect(3, 18, 44, 21, P["coolwhite"][3])  # stepped display shelf floor
    c.hline(3, 44, 18, P["white"][5])

    # Warm walnut display riser pads inside vitrine
    c.hline(5, 17, 19, P["cedar"][3])
    c.hline(20, 31, 19, P["cedar"][3])
    c.hline(35, 42, 19, P["cedar"][3])

    # Vertical glass bay dividers
    c.vline(18, 12, 21, P["glass"][5])
    c.vline(33, 12, 21, P["glass"][5])

    # --- Bay 1 (x=4..17): 2 Mirrorless / DSLR Cameras ---
    c.rect(5, 14, 10, 18, P["kuro"][1])
    c.hline(5, 10, 14, P["steel"][5])  # vintage silver top plate
    c.set(6, 13, P["steel"][4])  # EVF hump
    c.set(9, 13, P["red"][4])  # red shutter button
    c.rect(7, 15, 9, 17, P["kuro"][0])  # lens barrel
    c.set(8, 16, P["glass"][5])

    c.rect(12, 14, 17, 18, P["kuro"][0])
    c.rect(13, 13, 15, 14, P["kuro"][2])  # DSLR prism
    c.set(12, 14, P["red"][4])  # red grip stripe
    c.rect(13, 15, 16, 18, P["kuro"][2])
    c.rect(14, 16, 15, 17, P["teal"][4])
    c.set(14, 16, P["white"][6])

    # --- Bay 2 (x=19..32): White Super-Telephoto L-Lens & Prime Lenses ---
    c.rect(20, 14, 27, 17, P["white"][5])
    c.hline(20, 27, 14, P["white"][6])
    c.vline(22, 14, 17, P["red"][4])  # iconic red L-ring
    c.rect(25, 14, 26, 17, P["kuro"][1])  # rubber focus ring
    c.vline(20, 14, 17, P["glass"][3])  # front element

    c.rect(29, 13, 31, 18, P["kuro"][1])
    c.hline(29, 31, 13, P["glass"][5])
    c.hline(29, 31, 15, P["yellow"][4])

    # --- Bay 3 (x=34..43): Rugged Action Cams & Gimbal ---
    c.rect(35, 15, 38, 18, P["yellow"][4])
    c.rect(36, 16, 37, 17, P["kuro"][0])
    c.set(36, 16, P["glass"][5])
    c.rect(40, 13, 42, 15, P["kuro"][1])
    c.set(41, 14, P["glass"][6])
    c.vline(41, 16, 18, P["kuro"][2])

    # Tiny yellow/white price tags along y=20
    for tx in [6, 13, 21, 29, 36]:
        c.rect(tx, 20, tx + 2, 20, P["white"][6])
        c.set(tx, 20, P["yellow"][4])

    # Subtle front glass diagonal reflections
    c.set(5, 12, P["white"][6])
    c.set(6, 13, P["glass"][6])
    c.set(38, 12, P["white"][6])
    c.set(39, 13, P["glass"][6])

    # Lower Cabinet Plinth (y=22..28)
    c.hline(2, 45, 22, P["steel"][5])
    c.rect(3, 23, 44, 27, P["coolwhite"][4])
    c.rect(17, 24, 30, 26, P["blue"][4])
    c.hline(19, 28, 25, P["white"][6])
    c.hline(2, 45, 28, P["kuro"][0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c07-console-demo-kiosk (32x48, Class B)
# Glowing blue-accented video-game store demo kiosk with slim screen and dual
# tethered controllers
# ---------------------------------------------------------------------------
def build_console_demo_kiosk() -> Image.Image:
    c = Canvas(32, 48)

    # Floor grounding shadow
    c.rect(4, 45, 29, 46, P["pavement"][0])
    c.hline(3, 29, 45, P["pavement"][1])

    # Top Marquee Canopy (y=2..8): distinct shaded 4px 3/4 top cap + glowing cobalt header
    c.rect(5, 2, 26, 5, P["coolwhite"][4])
    c.hline(5, 26, 2, P["coolwhite"][2])
    c.hline(5, 26, 5, P["white"][6])  # crisp front bevel of canopy
    c.vline(4, 3, 23, P["kuro"][1])
    c.vline(27, 3, 23, P["kuro"][1])

    # Glowing Cobalt-Blue Gaming Header Fascia (y=6..8)
    c.rect(5, 6, 26, 8, P["blue"][3])
    c.hline(5, 26, 6, P["blue"][4])
    for lx in [10, 12, 15, 16, 19, 21]:
        c.set(lx, 7, P["white"][6])

    # --- Class B Slim High-Refresh Gaming Monitor (x=4..27, y=9..23) ---
    c.rect(4, 9, 27, 23, P["kuro"][0])
    # Vibrant 3D Arcade Sci-Fi Racer Screen (x=5..26, y=10..22)
    c.rect(5, 10, 26, 15, P["navy"][2])
    # Neon cyber city skyline silhouette on horizon (y=13..15)
    for bx, bh in [(6, 2), (9, 3), (12, 2), (19, 3), (22, 2), (24, 3)]:
        c.rect(bx, 16 - bh, bx + 1, 15, P["blue"][4])
    # Perspective race track & green/teal turf curbs (y=16..22)
    c.rect(5, 16, 26, 22, P["teal"][2])
    for ry, rx0, rx1 in [(16, 13, 18), (17, 12, 19), (18, 11, 20), (19, 10, 21), (20, 9, 22), (21, 8, 23), (22, 7, 24)]:
        c.hline(rx0, rx1, ry, P["kuro"][2])
        c.set(rx0, ry, P["red"][4] if ry % 2 == 0 else P["white"][6])
        c.set(rx1, ry, P["red"][4] if ry % 2 == 0 else P["white"][6])
    # Glowing hero racer & turbo flame in center (x=13..18, y=18..21)
    c.rect(13, 18, 18, 20, P["glass"][5])
    c.hline(14, 17, 18, P["white"][6])
    c.hline(14, 17, 21, P["orange"][4])
    c.rect(15, 20, 16, 21, P["yellow"][5])
    # Top HUD health & boost bars
    c.hline(6, 11, 11, P["green"][4])
    c.hline(20, 25, 11, P["yellow"][5])

    # --- Protruding 3/4 Controller Deck (x=2..29, y=24..31, 6px deep!) ---
    c.rect(2, 24, 29, 29, P["coolwhite"][4])
    c.hline(3, 28, 24, P["coolwhite"][5])
    c.vline(2, 24, 30, P["coolwhite"][1])
    c.vline(29, 24, 30, P["coolwhite"][1])
    c.rect(4, 25, 27, 28, P["kuro"][2])  # dark textured controller mat
    # Glowing neon-blue LED front edge strip on tray!
    c.hline(3, 28, 30, P["glass"][5])
    c.hline(8, 23, 30, P["glass"][6])
    c.hline(3, 28, 31, P["navy"][1])

    # Dual Tethered Controllers with sculpted grip horns:
    # Left controller (White/Black DualSense, x=5..11)
    c.rect(5, 26, 11, 27, P["white"][6])
    c.set(5, 28, P["white"][5])
    c.set(11, 28, P["white"][5])
    c.set(6, 26, P["kuro"][0])
    c.set(10, 26, P["blue"][4])
    c.rect(7, 27, 9, 27, P["kuro"][0])
    c.set(8, 24, P["kuro"][0])

    # Right controller (Cobalt/Red edition, x=20..26)
    c.rect(20, 26, 26, 27, P["blue"][4])
    c.set(20, 28, P["blue"][3])
    c.set(26, 28, P["blue"][3])
    c.set(21, 26, P["white"][6])
    c.set(25, 26, P["red"][4])
    c.rect(22, 27, 24, 27, P["kuro"][0])
    c.set(23, 24, P["kuro"][0])

    # --- Lower Sculpted Pedestal & Illuminated Console Showcase (y=32..44) ---
    c.rect(5, 32, 9, 42, P["coolwhite"][4])
    c.vline(5, 32, 42, P["coolwhite"][1])
    c.vline(9, 32, 42, P["blue"][4])

    c.rect(22, 32, 26, 42, P["coolwhite"][3])
    c.vline(22, 32, 42, P["blue"][4])
    c.vline(26, 32, 42, P["coolwhite"][1])

    # Central showcase niche holding vertical next-gen console
    c.rect(10, 32, 21, 41, P["navy"][1])
    c.rect(13, 33, 18, 40, P["white"][6])
    c.rect(15, 33, 16, 40, P["kuro"][0])
    c.vline(15, 34, 38, P["glass"][5])

    # Stepped Floor Base Plate (x=3..28, y=42..44)
    c.rect(3, 42, 28, 43, P["coolwhite"][4])
    c.hline(4, 27, 42, P["white"][6])
    c.hline(3, 28, 44, P["kuro"][1])
    c.vline(3, 42, 44, P["coolwhite"][1])
    c.vline(28, 42, 44, P["coolwhite"][1])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c07-accessory-pegwall (48x48, Class A)
# Clean white electronics retail slatwall hung neatly with colorful phone
# cases, braided cables, and power banks
# ---------------------------------------------------------------------------
def build_accessory_pegwall() -> Image.Image:
    c = Canvas(48, 48)

    # Floor grounding shadow
    c.rect(3, 45, 46, 46, P["pavement"][0])
    c.hline(2, 46, 45, P["pavement"][1])

    # Strictly vertical outer aluminum uprights (x=2..45, y=2..44)
    c.rect(2, 2, 45, 44, P["steel"][2])

    # Class A Top Canopy Header: distinct 6px deep parallel 3/4 top deck (y=2..7)
    # Shaded cool-gray/white top plane + crisp 1px bright white front edge at y=8!
    c.rect(3, 3, 44, 7, P["coolwhite"][3])
    c.hline(2, 45, 2, P["steel"][1])
    c.rect(3, 3, 44, 4, P["coolwhite"][4])
    c.hline(3, 44, 8, P["white"][6])  # 1px crisp top-front specular bevel

    # Illuminated dark retail brand fascia (y=9..11) + under-canopy LED glow
    c.rect(3, 9, 44, 11, P["kuro"][1])
    c.rect(5, 10, 9, 10, P["teal"][4])
    for tx in [12, 14, 16, 19, 21, 23, 26, 28, 31, 33, 36, 38, 40]:
        c.set(tx, 10, P["white"][6])
    c.hline(4, 43, 12, P["glass"][6])  # LED downlight strip

    # Clean White Slatwall Backboard (x=4..43, y=13..36)
    c.rect(4, 13, 43, 36, P["white"][5])
    for sy in range(15, 37, 3):
        c.hline(4, 43, sy, P["coolwhite"][3])  # horizontal slat grooves

    # Brushed steel side frame rails
    c.vline(3, 9, 42, P["steel"][4])
    c.vline(44, 9, 42, P["steel"][3])

    # --- Row 1 (y=14..21): 6 Colorful Hanging Phone Cases ---
    case_cols = [
        (5, P["pink"][4], P["pink"][5], P["pink"][2]),
        (11, P["teal"][4], P["teal"][5], P["teal"][2]),
        (17, P["yellow"][4], P["yellow"][5], P["yellow"][2]),
        (24, P["blue"][4], P["blue"][5], P["blue"][2]),
        (30, P["orange"][4], P["orange"][5], P["orange"][2]),
        (36, P["kawara"][5], P["kawara"][6], P["kawara"][3]),
    ]
    for cx0, c_mid, c_hi, c_sh in case_cols:
        c.set(cx0 + 2, 13, P["steel"][3])  # peg hook
        c.hline(cx0 + 1, cx0 + 3, 14, P["white"][6])
        c.rect(cx0, 15, cx0 + 4, 21, c_mid)
        c.vline(cx0, 15, 20, c_hi)
        c.vline(cx0 + 4, 15, 21, c_sh)
        c.hline(cx0, cx0 + 4, 21, c_sh)
        c.rect(cx0 + 1, 16, cx0 + 2, 17, P["kuro"][1])  # camera bump cutout

    # --- Row 2 (y=23..30): Braided Cable Window Boxes & MagSafe Chargers ---
    cable_acc = [P["red"][4], P["blue"][4], P["kuro"][2]]
    for idx, cx0 in enumerate([5, 11, 17]):
        c.set(cx0 + 2, 23, P["steel"][3])
        c.rect(cx0, 24, cx0 + 4, 30, P["white"][6])
        c.hline(cx0, cx0 + 4, 24, P["blue"][4])
        c.vline(cx0 + 4, 25, 30, P["coolwhite"][2])
        c.frame(cx0 + 1, 26, cx0 + 3, 28, cable_acc[idx])
        c.set(cx0 + 2, 27, P["white"][6])

    magsafe_acc = [P["teal"][4], P["green"][4], P["orange"][4]]
    for idx, cx0 in enumerate([24, 30, 36]):
        c.set(cx0 + 2, 23, P["steel"][3])
        c.rect(cx0, 24, cx0 + 4, 30, P["white"][6])
        c.hline(cx0, cx0 + 4, 24, magsafe_acc[idx])
        c.vline(cx0 + 4, 25, 30, P["coolwhite"][2])
        c.rect(cx0 + 1, 26, cx0 + 3, 28, P["steel"][4])
        c.set(cx0 + 2, 27, P["white"][6])

    # --- Row 3 (y=32..36): Power Banks & Wireless Earbud Cases ---
    pb_cols = [
        (5, P["kuro"][2], P["glass"][5]),
        (11, P["navy"][3], P["glass"][6]),
        (17, P["teal"][3], P["white"][6]),
        (24, P["blue"][3], P["green"][4]),
        (30, P["pink"][4], P["white"][6]),
        (36, P["kuro"][1], P["yellow"][4]),
    ]
    for cx0, b_col, led_col in pb_cols:
        c.rect(cx0, 32, cx0 + 4, 36, b_col)
        c.hline(cx0, cx0 + 4, 32, P["white"][6])
        c.set(cx0 + 2, 34, led_col)

    # --- Class A Base Gondola Deck: 5px deep 3/4 shelf (y=37..41) ---
    c.rect(3, 37, 44, 41, P["coolwhite"][3])
    c.hline(4, 43, 37, P["coolwhite"][2])
    # Crisp separated retail multi-pack boxes on base shelf
    box_headers = [P["blue"][4], P["green"][4], P["orange"][4], P["teal"][4], P["red"][4], P["yellow"][4]]
    for idx, bx in enumerate([5, 11, 17, 24, 30, 36]):
        c.rect(bx, 38, bx + 4, 41, P["white"][6])
        c.hline(bx, bx + 4, 38, box_headers[idx])
        c.vline(bx + 4, 38, 41, P["coolwhite"][2])

    # 1px crisp front price-rail lip + 2px dark steel kickplate
    c.hline(3, 44, 42, P["white"][6])
    c.rect(2, 43, 45, 44, P["kuro"][1])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c07-drone-display-ped (32x32, Class A)
# Modern matte-white tech pedestal showcasing a sleek quadcopter camera drone
# and controller
# ---------------------------------------------------------------------------
def build_drone_display_ped() -> Image.Image:
    c = Canvas(32, 32)

    # Grounding shadow
    c.rect(5, 29, 28, 30, P["pavement"][0])
    c.hline(4, 28, 29, P["pavement"][1])

    # Strictly vertical matte-white cube pedestal (x=4..27, y=8..29)
    # Class A Top Deck: 8px deep parallel 3/4 top deck (y=8..15)
    c.rect(4, 8, 27, 15, P["coolwhite"][4])
    c.hline(4, 27, 7, P["coolwhite"][1])  # rear top outline
    c.vline(4, 8, 28, P["coolwhite"][1])  # left outer edge
    c.vline(27, 8, 28, P["coolwhite"][1])  # right outer edge
    c.rect(5, 8, 26, 9, P["white"][5])

    # Sleek inlaid dark-slate landing pad mat on top deck so the drone pops!
    c.rect(6, 9, 19, 14, P["kuro"][2])
    c.frame(6, 9, 19, 14, P["glass"][4])
    c.set(12, 12, P["yellow"][4])  # 'H' helipad center dot
    c.set(13, 12, P["yellow"][4])

    # 1px crisp front top edge bevel (y=16) + 1px recessed cyan LED strip (y=17)
    c.hline(5, 26, 16, P["white"][6])
    c.hline(5, 26, 17, P["glass"][5])
    c.hline(9, 22, 17, P["glass"][6])

    # Pedestal Front Face (y=18..28) with warm top-left lighting
    c.rect(5, 18, 26, 27, P["coolwhite"][4])
    c.rect(5, 18, 16, 27, P["white"][5])
    c.vline(26, 18, 27, P["coolwhite"][2])

    # Sleek dark "AIR 4K" brand plaque on pedestal front
    c.rect(10, 21, 21, 24, P["kuro"][1])
    for px_x in [12, 14, 16, 18, 19]:
        c.set(px_x, 22, P["white"][6])
    c.hline(12, 19, 23, P["glass"][5])

    # Recessed dark steel plinth toe-kick (y=28..29)
    c.hline(4, 27, 28, P["kuro"][2])
    c.hline(5, 26, 29, P["kuro"][0])

    # --- High-Contrast Quadcopter Camera Drone Perched Above Landing Mat ---
    # Clear acrylic flight stand riser pin
    c.vline(12, 9, 11, P["glass"][6])

    # 4 Diagonal Carbon-Fiber Rotor Arms
    for ax, ay in [(8, 4), (9, 5), (17, 4), (16, 5), (8, 9), (9, 8), (17, 9), (16, 8)]:
        c.set(ax, ay, P["kuro"][0])

    # 4 Horizontal 3/4 Propeller Discs with Sport Orange Wingtips & Silver Hubs
    rotors = [(7, 3), (18, 3), (7, 10), (18, 10)]
    for rx, ry in rotors:
        c.hline(rx - 2, rx + 2, ry, P["steel"][5])
        c.set(rx - 2, ry, P["orange"][4])  # DJI sport orange prop tip
        c.set(rx + 2, ry, P["orange"][4])
        c.set(rx, ry, P["kuro"][0])        # motor hub
        c.set(rx - 1, ry, P["white"][6])   # blade specular

    # Aerodynamic Central Drone Fuselage (x=10..15, y=4..9)
    c.rect(10, 4, 15, 8, P["steel"][3])
    c.rect(11, 4, 14, 6, P["steel"][6])  # bright sculpted top shell
    c.vline(10, 5, 8, P["kuro"][1])
    c.vline(15, 5, 8, P["kuro"][1])
    c.set(12, 5, P["green"][4])          # GPS ready status LED
    # 3-axis Gimbal 4K Camera at nose (y=8..9)
    c.rect(11, 8, 14, 9, P["kuro"][0])
    c.set(12, 9, P["glass"][5])
    c.set(13, 8, P["white"][6])

    # --- Smart RC Screen Controller at Front-Right of Deck (x=21..25, y=10..14) ---
    c.rect(21, 10, 25, 14, P["kuro"][2])
    c.hline(21, 25, 10, P["steel"][5])
    c.rect(22, 11, 24, 13, P["glass"][5])  # bright telemetry display
    c.set(22, 11, P["white"][6])
    c.set(21, 11, P["orange"][4])  # joysticks
    c.set(25, 11, P["orange"][4])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c07-appliance-show-row (48x48, Class A)
# Showroom plinth displaying a pastel Bespoke fridge beside a drum washer
# with energy-efficiency stickers
# ---------------------------------------------------------------------------
def build_appliance_show_row() -> Image.Image:
    c = Canvas(48, 48)

    # Floor grounding shadow
    c.rect(3, 45, 46, 46, P["pavement"][0])
    c.hline(2, 46, 45, P["pavement"][1])

    # Shared Showroom Display Plinth (x=2..45, y=40..44)
    c.rect(2, 40, 45, 44, P["kuro"][2])
    c.hline(2, 45, 40, P["kuro"][4])
    c.hline(3, 44, 43, P["cream"][4])  # warm showroom LED plinth accent
    c.hline(2, 45, 44, P["kuro"][0])

    # =======================================================================
    # LEFT APPLIANCE: Pastel Bespoke 4-Door Refrigerator (x=4..23, y=3..41)
    # =======================================================================
    c.rect(4, 3, 23, 41, P["steel"][1])

    # Class A Top Roof: 6px deep parallel 3/4 top deck (y=3..8)
    # Distinct steel-gray top roof + 1px bright specular edge (y=9) + 1px door gap (y=10)!
    c.rect(5, 4, 22, 8, P["coolwhite"][3])
    c.hline(4, 23, 3, P["steel"][2])
    c.rect(5, 4, 22, 5, P["coolwhite"][4])
    c.hline(5, 22, 9, P["white"][6])   # 1px crisp top-front bevel
    c.hline(5, 22, 10, P["steel"][2])  # 1px top door reveal shadow

    # Upper-Left Door (x=5..13, y=11..24): Warm Cream Vanilla Glass
    c.rect(5, 11, 13, 24, P["cream"][5])
    c.vline(5, 11, 24, P["cream"][6])
    c.hline(5, 13, 11, P["cream"][6])
    c.vline(13, 11, 24, P["cream"][3])
    for i in range(4):
        c.set(7 + i, 13 + i, P["white"][6])

    # Upper-Right Door (x=15..22, y=11..24): Soft Pastel Rose-Pink Glass
    c.rect(15, 11, 22, 24, P["pink"][5])
    c.hline(15, 22, 11, P["pink"][5])
    c.vline(15, 11, 24, P["white"][5])
    c.vline(22, 11, 24, P["pink"][3])

    # Iconic Korean Grade-1 Circular Blue/Green Energy Efficiency Sticker!
    c.rect(18, 13, 20, 15, P["blue"][4])
    c.set(19, 14, P["white"][6])
    c.set(19, 15, P["green"][4])

    # Recessed Horizontal Handle Pocket Groove (y=25..26)
    c.rect(5, 25, 22, 26, P["kuro"][1])
    c.hline(5, 22, 26, P["steel"][3])

    # Lower-Left Door (x=5..13, y=27..40): Serene Mint/Sage Teal Glass
    c.rect(5, 27, 13, 40, P["teal"][5])
    c.vline(5, 27, 40, P["white"][5])
    c.vline(13, 27, 40, P["teal"][3])

    # Lower-Right Door (x=15..22, y=27..40): Soft Sky-Blue Glass
    c.rect(15, 27, 22, 40, P["glass"][5])
    c.hline(15, 22, 27, P["glass"][6])
    c.vline(22, 27, 40, P["glass"][3])

    c.vline(14, 11, 40, P["kuro"][1])
    c.hline(4, 23, 41, P["kuro"][0])

    # =======================================================================
    # RIGHT APPLIANCE: Modern Front-Load Drum Washer (x=25..43, y=14..41)
    # =======================================================================
    c.rect(25, 14, 43, 41, P["coolwhite"][1])

    # Class A Top Deck: 6px deep parallel 3/4 top surface (y=14..19)
    c.rect(26, 15, 42, 19, P["coolwhite"][3])
    c.hline(25, 43, 14, P["steel"][2])
    c.hline(26, 42, 15, P["coolwhite"][4])
    # Neat folded pastel showroom towels resting on right corner of washer top
    c.rect(37, 15, 41, 17, P["teal"][4])
    c.hline(37, 41, 15, P["teal"][5])
    c.hline(37, 41, 17, P["white"][6])

    # 1px crisp front top bevel (y=20)
    c.hline(26, 42, 20, P["white"][6])

    # Sleek Dark Glass Control Fascia (y=21..24)
    c.rect(26, 21, 42, 24, P["kuro"][1])
    c.rect(26, 21, 30, 24, P["coolwhite"][4])  # detergent drawer left
    c.hline(27, 29, 22, P["coolwhite"][2])
    c.rect(33, 22, 35, 23, P["steel"][6])  # chrome AI cycle dial
    c.set(34, 22, P["kuro"][1])
    c.hline(37, 40, 22, P["glass"][5])  # glowing cyan digital timer

    # Washer Front Enamel Body (y=25..40)
    c.rect(26, 25, 42, 40, P["white"][5])
    c.vline(42, 25, 40, P["coolwhite"][3])

    # Energy efficiency sticker top-right of washer body
    c.rect(39, 25, 41, 26, P["yellow"][4])
    c.set(40, 25, P["green"][4])

    # Circular Tinted-Glass Drum Porthole Door (center (34, 32.5))
    c.ellipse_fill(34.0, 32.5, 5.6, 5.6, P["kuro"][1])
    c.ellipse_fill(33.8, 32.3, 4.8, 4.8, P["steel"][4])
    c.ellipse_fill(34.0, 32.5, 3.9, 3.9, P["glass"][1])
    c.ellipse_fill(34.5, 33.0, 2.6, 2.6, P["glass"][2])
    c.set(32, 30, P["white"][6])
    c.set(33, 31, P["glass"][6])
    c.set(31, 31, P["glass"][5])
    c.rect(38, 32, 39, 33, P["kuro"][2])

    c.rect(38, 38, 41, 39, P["coolwhite"][3])
    c.hline(25, 43, 41, P["kuro"][0])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c07-tech-repair-bar (48x32, Class B)
# Clean oak tech-support bar with two stools, diagnostic tablet, precision
# tool kit, and service queue display
# ---------------------------------------------------------------------------
def build_tech_repair_bar() -> Image.Image:
    c = Canvas(48, 32)

    # Grounding shadow under bar
    c.rect(3, 26, 46, 28, P["pavement"][1])
    c.rect(4, 27, 45, 28, P["pavement"][0])

    # Strictly vertical warm-oak Genius/Support Bar (x=2..45, y=8..26)
    # Class B Base: 7px deep parallel 3/4 oak countertop (y=8..14)
    c.rect(2, 8, 45, 14, P["cedar"][5])
    c.hline(2, 45, 7, P["cedar"][2])  # rear timber edge
    c.rect(3, 8, 44, 9, P["cedar"][6])
    c.vline(2, 8, 26, P["cedar"][1])
    c.vline(45, 8, 26, P["cedar"][1])
    for gx, gy, gl in [(6, 10, 8), (20, 9, 9), (34, 11, 7), (12, 13, 8)]:
        c.hline(gx, gx + gl, gy, P["cedar"][4])

    # 1px crisp front bevel (y=15) + 1px under-lip eave shadow (y=16)
    c.hline(3, 44, 15, P["cream"][5])
    c.hline(3, 44, 16, P["cedar"][1])

    # Oak Front Paneling (y=17..25) + brushed steel kickplate (y=26)
    c.rect(3, 17, 44, 25, P["cedar"][4])
    c.hline(3, 44, 17, P["cedar"][3])
    c.rect(28, 18, 44, 25, P["cedar"][3])
    for sx in [16, 31]:
        c.vline(sx, 17, 25, P["cedar"][2])
    c.hline(3, 44, 26, P["steel"][2])

    # --- Upper Class B Props on Countertop ---
    # 1) Left (x=5..16, y=2..11): Slim Service Queue Display Monitor
    c.rect(9, 10, 12, 11, P["steel"][4])
    c.vline(10, 9, 10, P["steel"][5])
    c.vline(11, 9, 10, P["steel"][3])
    c.rect(5, 2, 16, 8, P["kuro"][0])
    c.hline(5, 16, 2, P["steel"][5])  # 1px slim silver top edge
    c.rect(6, 3, 15, 7, P["navy"][2])
    c.hline(6, 15, 3, P["blue"][4])   # header bar
    c.hline(7, 11, 5, P["green"][4])  # "READY A-12" green queue row
    c.set(13, 5, P["white"][6])
    c.hline(7, 10, 6, P["yellow"][4]) # waiting ticket row
    c.set(13, 6, P["white"][5])

    # 2) Center (x=18..31, y=9..13): Blue ESD Repair Mat, Open Phone & Tool Kit
    c.rect(18, 9, 31, 13, P["tile"][3])
    c.hline(18, 31, 9, P["tile"][4])
    c.rect(19, 10, 23, 12, P["kuro"][0])
    c.rect(20, 11, 21, 11, P["green"][4])
    c.set(22, 11, P["yellow"][4])
    c.rect(25, 10, 27, 12, P["white"][6])
    c.set(26, 11, P["steel"][3])
    c.vline(29, 10, 12, P["steel"][5])
    c.set(29, 10, P["orange"][4])
    c.vline(30, 10, 12, P["steel"][5])
    c.set(30, 10, P["yellow"][4])

    # 3) Right (x=34..43, y=7..13): Angled Diagnostic Tablet + White Parts Box
    c.rect(34, 7, 40, 12, P["kuro"][0])
    c.hline(34, 40, 7, P["steel"][5])
    c.rect(35, 8, 39, 11, P["glass"][2])
    c.hline(35, 37, 9, P["green"][4])
    c.hline(35, 38, 10, P["glass"][5])
    c.set(35, 8, P["white"][6])
    c.rect(41, 10, 43, 13, P["white"][6])
    c.hline(41, 43, 13, P["coolwhite"][3])

    # --- Two Round Customer Barstools in Front (3/4 Depth Overlap! y=18..30) ---
    for sx in [10, 30]:
        # Cast shadow of stool onto oak bar front for unmistakable 3D separation
        c.rect(sx + 2, 19, sx + 7, 25, P["cedar"][2])
        c.vline(sx + 5, 22, 25, P["cedar"][1])

        # Stool floor shadow
        c.rect(sx + 1, 29, sx + 7, 30, P["pavement"][0])
        c.hline(sx, sx + 7, 29, P["pavement"][1])

        # Brushed steel central pedestal leg & footrest ring + round base
        c.hline(sx + 1, sx + 5, 29, P["steel"][4])
        c.hline(sx + 2, sx + 4, 28, P["steel"][5])
        c.vline(sx + 3, 22, 28, P["steel"][5])
        c.vline(sx + 4, 22, 28, P["steel"][2])
        c.hline(sx + 1, sx + 5, 25, P["steel"][4])  # chrome footrest ring

        # 5px tall 3/4 Elliptical Seat Cap (y=18..22, obeying view34-guide!)
        c.rect(sx + 1, 18, sx + 5, 22, P["kuro"][2])
        c.rect(sx, 19, sx + 6, 21, P["kuro"][2])
        c.rect(sx + 1, 18, sx + 5, 20, P["kuro"][4])
        c.hline(sx + 2, sx + 4, 18, P["kuro"][5])
        c.hline(sx + 1, sx + 5, 22, P["kuro"][0])

    return c.img


# ---------------------------------------------------------------------------
# Batch Registry & 4x Contact Sheet Renderer
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c07-phone-demo-table", "Class A | 4x2", build_phone_demo_table),
    ("mo2k-c07-laptop-demo-table", "Class B | 3x2", build_laptop_demo_table),
    ("mo2k-c07-tv-demo-wall", "Class B | 4x3", build_tv_demo_wall),
    ("mo2k-c07-headphone-bar-el", "Class B | 3x2", build_headphone_bar),
    ("mo2k-c07-camera-showcase-el", "Class A | 3x2", build_camera_showcase),
    ("mo2k-c07-console-demo-kiosk", "Class B | 2x3", build_console_demo_kiosk),
    ("mo2k-c07-accessory-pegwall", "Class A | 3x3", build_accessory_pegwall),
    ("mo2k-c07-drone-display-ped", "Class A | 2x2", build_drone_display_ped),
    ("mo2k-c07-appliance-show-row", "Class A | 3x3", build_appliance_peg := build_appliance_show_row),
    ("mo2k-c07-tech-repair-bar", "Class B | 3x2", build_tech_repair_bar),
]


def assert_strict_palette(name: str, img: Image.Image) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            assert a == 255, f"{name}: non-binary alpha {a} at ({x},{y})"
            assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
            assert (r, g, b) in ALLOWED_RGB, f"{name}: unlocked color {(r,g,b)} at ({x},{y})"


def render_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 356
    cell_h = 276
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c07_b08 (Electronics & Appliance Showroom 10) | 4x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + row * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 8, cy + cell_h - 8], fill=(44, 41, 58, 255), outline=(84, 76, 104, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 56 + (cell_h - 72 - up.height) // 2

        tile_px = 16 * scale
        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (58, 54, 74, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 46, 66, 255)
                draw.rectangle([ox + tx, oy + ty, ox + min(up.width, tx + 16) - 1, oy + min(up.height, ty + 16) - 1], fill=chk)
        for gx in range(0, up.width + 1, tile_px):
            draw.line([ox + gx, oy, ox + gx, oy + up.height], fill=(72, 68, 92, 255))
        for gy in range(0, up.height + 1, tile_px):
            draw.line([ox, oy + gy, ox + up.width, oy + gy], fill=(72, 68, 92, 255))

        sheet.alpha_composite(up, (ox, oy))

        # 1x native thumbnail cleanly placed in top-right header area of card
        nx = cx + cell_w - img.width - 16
        ny = cy + 10
        draw.rectangle([nx - 2, ny - 2, nx + img.width + 1, ny + img.height + 1], fill=(54, 50, 70, 255))
        sheet.alpha_composite(img, (nx, ny))

        draw.text((cx + 14, cy + 12), f"{idx + 1}. {item_id}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 14, cy + 26), f"{meta} ({img.width}x{img.height}px)", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, meta, fn in ITEMS:
        img = fn()
        assert_strict_palette(item_id, img)
        out = PIECES_DIR / f"{item_id}.png"
        img.save(out)
        rendered.append((item_id, meta, img))
        print(f"WROTE {out.name} ({img.width}x{img.height})")

    render_preview_4x(rendered)
    print(f"WROTE {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
