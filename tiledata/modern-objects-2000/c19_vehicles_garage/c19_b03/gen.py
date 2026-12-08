#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c19_b03 generator (1-Pass Carbon Medium).

Generates 10 Korean urban taxis & emergency vehicles (4x2 car-side, 5x2 truck-side,
2x3 truck-nose, 6x2 bus-side) strictly locked to fable-city.json (pv=0, av=0, pure_black=0)
plus a 4x nearest-neighbor labeled QA sheet at preview_4x.png.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Pixel-exact binary-alpha drawing canvas with optional horizontal mirror."""

    def __init__(self, w: int, h: int, flip_x: bool = False) -> None:
        self.w = w
        self.h = h
        self.flip_x = flip_x
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def _tx(self, x: int) -> int:
        return (self.w - 1 - x) if self.flip_x else x

    def put(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[self._tx(x), y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path)


def add_cast_shadow_raw(im: Image.Image, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """Paint opaque bottom-right ground shadow in image coordinates (always top-left sun)."""
    px = im.load()
    w, h = im.size
    sh_core = R["ink"][0]
    sh_edge = R["asphalt"][0]
    for y in range(y_top, y_bot + 1):
        inset = 1 if (y == y_top or y == y_bot) else 0
        shift = 1 if y >= y_bot - 1 else 0
        for x in range(x0 + inset + shift, x1 - inset + shift + 1):
            if 0 <= x < w and 0 <= y < h and px[x, y][3] == 0:
                is_rim = (
                    x == x0 + inset + shift
                    or x == x1 - inset + shift
                    or y == y_bot
                )
                px[x, y] = sh_edge if is_rim else sh_core


def draw_wheel_raw(
    im: Image.Image,
    cx: int,
    cy: int,
    radius: int = 4,
    heavy: bool = False,
    dark_rim: bool = False,
) -> None:
    """Draw a crisp 3D wheel well, dark rubber tire, and top-left-lit alloy/steel rim."""
    px = im.load()
    w, h = im.size
    well_c = R["ink"][0]
    tire_dk = R["kuro"][0]
    tire_mid = R["kuro"][1]
    tire_hi = R["kuro"][2]
    rim_hi = R["steel"][5] if dark_rim else R["steel"][6]
    rim_mid = R["steel"][3] if dark_rim else R["steel"][5]
    rim_sh = R["steel"][2] if dark_rim else R["steel"][3]
    hub_c = R["kuro"][1] if not heavy else R["steel"][1]

    if radius == 4:
        # 9x9 wheel + 11px arch with circular/octagonal 5px alloy rim (d2 <= 5)
        for dy in range(-5, 4):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                x, y = cx + dx, cy + dy
                if not (0 <= x < w and 0 <= y < h):
                    continue
                if dy <= 1 and d2 <= 27:
                    px[x, y] = well_c
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d2 = dx * dx + dy * dy
                if d2 > 18:
                    continue
                x, y = cx + dx, cy + dy
                if not (0 <= x < w and 0 <= y < h):
                    continue
                if d2 > 5:
                    if dx <= -1 and dy <= -1:
                        px[x, y] = tire_hi
                    elif dy >= 2 or dx >= 2:
                        px[x, y] = tire_dk
                    else:
                        px[x, y] = tire_mid
                elif d2 == 0:
                    px[x, y] = hub_c
                else:
                    if (dx + dy) <= -1:
                        px[x, y] = rim_hi
                    elif (dx + dy) >= 2:
                        px[x, y] = rim_sh
                    else:
                        px[x, y] = rim_mid
        if 0 <= cx - 1 < w and 0 <= cy - 1 < h:
            px[cx - 1, cy - 1] = R["white"][6] if not dark_rim else R["steel"][6]
    else:
        # radius == 5 -> 10x10 heavy truck / SUV / fire-engine wheel
        for dy in range(-5, 4):
            for dx in range(-6, 6):
                x, y = cx + dx, cy + dy
                if not (0 <= x < w and 0 <= y < h):
                    continue
                d2 = (dx + 0.5) ** 2 + (dy + 0.5) ** 2
                if dy <= 1 and d2 <= 34:
                    px[x, y] = well_c
        for dy in range(-4, 6):
            for dx in range(-5, 5):
                d2 = (dx + 0.5) ** 2 + (dy - 0.5) ** 2
                if d2 > 23.5:
                    continue
                x, y = cx + dx, cy + dy
                if not (0 <= x < w and 0 <= y < h):
                    continue
                if d2 >= 10.5:
                    if dx <= -2 and dy <= -1:
                        px[x, y] = tire_hi
                    elif dy >= 3 or dx >= 2:
                        px[x, y] = tire_dk
                    else:
                        px[x, y] = tire_mid
                elif d2 <= 1.5:
                    px[x, y] = hub_c
                else:
                    if dx + dy <= -1:
                        px[x, y] = rim_hi
                    elif dx + dy >= 2:
                        px[x, y] = rim_sh
                    else:
                        px[x, y] = rim_mid
        # Heavy lug bolt ring accent
        for bx, by in ((-2, -1), (1, -2), (1, 2), (-2, 2)):
            if 0 <= cx + bx < w and 0 <= cy + by < h:
                px[cx + bx, cy + by] = R["steel"][6] if bx + by < 0 else R["steel"][2]


def paint_window_glints_raw(im: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    """Paint dark 3/4 automotive glass with 45-degree top-left-to-bottom-right sky glints."""
    px = im.load()
    w, h = im.size
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not (0 <= x < w and 0 <= y < h):
                continue
            rel_y = y - y0
            if rel_y == 0:
                c = R["glass"][0]
            elif rel_y <= (y1 - y0) // 2:
                c = R["glass"][1]
            else:
                c = R["glass"][2]
            # Diagonal streaks (x + y == const) for classic pixel-art 45-deg / reflection
            s = (x - x0) + (y - y0)
            span = (x1 - x0)
            g1 = max(2, span // 3)
            if s in (g1, g1 + 1):
                c = R["glass"][6] if s == g1 else R["glass"][4]
            elif span >= 8 and s == g1 + 4:
                c = R["glass"][5]
            px[x, y] = c


def build_sedan_base(
    *,
    flip_x: bool,
    outline: RGBA,
    roof_hi: RGBA,
    roof_top: RGBA,
    roof_edge: RGBA,
    hood_top: RGBA,
    upper_side: RGBA,
    shoulder_hi: RGBA,
    mid_side: RGBA,
    lower_side: RGBA,
    trim_chrome: bool = False,
) -> Canvas:
    """Construct a crisp 4x2 (64x32) 3/4 car-side sedan chassis (body 58px: x=3..60)."""
    cv = Canvas(64, 32, flip_x=flip_x)

    # 1) 3/4 Cabin Roof Deck (y=6..11, 6px deep + 1px ridge at y=12 = 7px top structure!)
    cv.hline(17, 39, 6, outline)
    cv.hline(16, 40, 7, roof_hi)
    cv.rect(15, 8, 41, 10, roof_top)
    cv.hline(16, 39, 8, roof_hi)  # subtle roof crown sheen
    cv.hline(14, 42, 11, roof_edge)
    # Left/right roof contour
    cv.put(15, 7, outline)
    cv.put(14, 8, outline)
    cv.put(14, 9, outline)
    cv.put(13, 10, outline)
    cv.put(13, 11, outline)
    cv.put(41, 7, outline)
    cv.put(42, 8, outline)
    cv.put(42, 9, outline)
    cv.put(43, 10, outline)

    # 2) Greenhouse / Pillars & Angled Front Windshield (y=11..17)
    # Rear C-pillar slope (x=10..15) and Front A-pillar + 3/4 Windshield wrap (x=41..48)
    for dy, (lx, rx) in enumerate(((12, 44), (11, 45), (10, 46), (9, 47), (8, 48), (8, 49))):
        y = 12 + dy
        cv.hline(lx, rx, y, upper_side)
        cv.put(lx, y, outline)
        cv.put(rx, y, outline)
    # Visible angled front windshield across the nose (x=42..48, y=10..16)
    for dy in range(6):
        y = 11 + dy
        wx0 = 41 + (dy // 2)
        wx1 = 44 + dy
        cv.hline(wx0, wx1, y, R["glass"][3 if dy < 3 else 2])
        cv.put(wx1, y, R["kuro"][0])
        if dy in (1, 2, 3):
            cv.put(wx0 + 1, y, R["glass"][6])

    # Chrome or dark window surround + side glass cutout (x=15..41, y=12..17)
    frame_c = R["steel"][5] if trim_chrome else R["kuro"][1]
    cv.rect(14, 12, 41, 17, frame_c)
    # B-pillar & rear quarter divider
    cv.rect(15, 13, 26, 16, R["glass"][1])
    cv.rect(29, 13, 40, 16, R["glass"][1])
    cv.rect(27, 12, 28, 17, R["kuro"][0])

    # 3) 3/4 Trunk Top Deck (left x=4..11, y=15..17) & 3/4 Hood Top Deck (right x=46..59, y=14..18)
    # Trunk deck flows smoothly out of C-pillar without internal outline pixels
    cv.hline(5, 9, 15, outline)
    cv.hline(4, 11, 16, hood_top)
    cv.hline(4, 12, 17, roof_edge)
    cv.put(3, 16, outline)
    cv.put(3, 17, outline)
    # Hood 3/4 top plane flows seamlessly from windshield cowl (x=47)
    cv.hline(48, 56, 14, outline)
    cv.hline(46, 58, 15, roof_hi)
    cv.hline(46, 59, 16, hood_top)
    cv.hline(46, 59, 17, hood_top)
    cv.hline(46, 59, 18, roof_edge)
    cv.put(58, 14, outline)
    cv.put(59, 15, outline)
    cv.put(60, 16, outline)
    cv.put(60, 17, outline)

    # 4) Main Vertical Side Body, Doors, Fenders & Bumpers (x=3..60, y=18..25)
    cv.hline(4, 59, 18, shoulder_hi)
    cv.rect(4, 19, 59, 22, mid_side)
    cv.rect(4, 23, 59, 24, lower_side)
    cv.hline(5, 58, 25, outline)
    cv.vline(3, 18, 24, outline)
    cv.vline(60, 18, 24, outline)

    # Subtle vertical door panel seams & door handles
    door_seam = R["kuro"][1] if mid_side == R["kuro"][2] else lower_side
    cv.vline(16, 18, 23, door_seam)
    cv.vline(28, 18, 24, door_seam)
    cv.vline(42, 18, 24, door_seam)
    handle_c = R["steel"][6] if trim_chrome else R["kuro"][1]
    cv.hline(18, 20, 19, handle_c)
    cv.hline(31, 33, 19, handle_c)

    # Side mirror at front A-pillar base
    cv.rect(40, 15, 42, 17, R["kuro"][0])
    cv.put(41, 16, roof_top)

    # Headlight wrap + amber turn indicator + front grille nose (x=56..60, y=18..23)
    cv.rect(57, 18, 59, 20, R["white"][6])
    cv.put(57, 19, R["glass"][5])
    cv.put(56, 19, R["orange"][4])  # amber corner marker
    cv.rect(58, 21, 59, 23, R["kuro"][1])  # lower air intake
    cv.put(58, 23, R["yellow"][4])  # fog light

    # Rear crimson LED taillight + yellow/white bumper plate hint (x=3..6, y=18..22)
    cv.rect(3, 18, 5, 20, R["red"][3])
    cv.put(4, 18, R["red"][5])
    cv.put(4, 20, R["orange"][4])

    return cv


def finalize_side_windows_and_wheels(
    im: Image.Image,
    windows: Sequence[tuple[int, int, int, int]],
    wheels: Sequence[tuple[int, int, int, bool, bool]],
    shadow_box: tuple[int, int, int, int],
    flip_x: bool = False,
) -> Image.Image:
    """Apply top-left-lit window glints, 3D wheels, and bottom-right cast shadow in final space."""
    w = im.width
    for x0, y0, x1, y1 in windows:
        if flip_x:
            rx0, rx1 = w - 1 - x1, w - 1 - x0
        else:
            rx0, rx1 = x0, x1
        paint_window_glints_raw(im, rx0, y0, rx1, y1)

    sx0, sx1, sy0, sy1 = shadow_box
    if flip_x:
        sx0, sx1 = w - 1 - sx1, w - 1 - sx0
    add_cast_shadow_raw(im, sx0, sx1, sy0, sy1)

    for wx, wy, rad, heavy, dark_rim in wheels:
        rwx = (w - 1 - wx) if flip_x else wx
        draw_wheel_raw(im, rwx, wy, radius=rad, heavy=heavy, dark_rim=dark_rim)

    return im


# ---------------------------------------------------------------------------
# 1. mo2k-c19-taxi-orange-s — 서울 오렌지 중형택시 (측면 4×2, facing right)
# ---------------------------------------------------------------------------
def gen_taxi_orange_s() -> Image.Image:
    cv = build_sedan_base(
        flip_x=False,
        outline=R["orange"][0],
        roof_hi=R["orange"][5],
        roof_top=R["orange"][4],
        roof_edge=R["orange"][5],
        hood_top=R["orange"][4],
        upper_side=R["orange"][3],
        shoulder_hi=R["orange"][5],
        mid_side=R["orange"][3],
        lower_side=R["orange"][2],
    )
    # Crisp white Seoul taxi door accent band + pixel Haechi/checkered badge
    cv.rect(18, 20, 40, 21, R["white"][6])
    cv.hline(18, 40, 22, R["white"][4])
    for cx in (23, 25, 34, 36):
        cv.put(cx, 20, R["orange"][3])
    cv.put(29, 20, R["navy"][2])
    cv.put(30, 21, R["navy"][2])
    # Yellow commercial taxi license plate hint on bumpers
    cv.rect(58, 22, 59, 23, R["yellow"][4])
    cv.rect(3, 22, 4, 23, R["yellow"][4])

    # Glowing white rooftop 'TAXI' cap lantern (x=25..34, y=3..7)
    cv.hline(26, 33, 3, R["coolwhite"][1])
    cv.rect(25, 4, 34, 6, R["white"][6])
    cv.hline(25, 34, 6, R["white"][4])
    cv.put(24, 5, R["coolwhite"][1])
    cv.put(35, 5, R["coolwhite"][1])
    cv.hline(25, 34, 7, R["kuro"][1])  # mounting gasket
    # Crisp pixel 'T A X I' orange/dark ticks inside lantern
    for tx in (27, 29, 31, 33):
        cv.put(tx, 5, R["orange"][2])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((15, 13, 26, 16), (29, 13, 40, 16)),
        wheels=((14, 24, 4, False, False), (48, 24, 4, False, False)),
        shadow_box=(5, 59, 26, 29),
        flip_x=False,
    )


# ---------------------------------------------------------------------------
# 2. mo2k-c19-taxi-silver-s — 실버·블루 일반 개인택시 (측면 4×2, facing left)
# ---------------------------------------------------------------------------
def gen_taxi_silver_s() -> Image.Image:
    cv = build_sedan_base(
        flip_x=True,
        outline=R["steel"][0],
        roof_hi=R["white"][6],
        roof_top=R["coolwhite"][5],
        roof_edge=R["white"][6],
        hood_top=R["coolwhite"][4],
        upper_side=R["steel"][5],
        shoulder_hi=R["white"][5],
        mid_side=R["steel"][5],
        lower_side=R["steel"][3],
    )
    # Classic Korean silver taxi cobalt-blue waist stripe + white badge dot
    cv.hline(6, 55, 19, R["blue"][3])
    cv.hline(17, 41, 20, R["blue"][2])
    cv.hline(29, 32, 19, R["white"][6])
    # Yellow commercial plate accents
    cv.rect(58, 22, 59, 23, R["yellow"][4])
    cv.rect(3, 22, 4, 23, R["yellow"][4])

    # Cobalt-blue '개인' rooftop taxi cap (x=25..34, y=3..7)
    cv.hline(26, 33, 3, R["blue"][1])
    cv.rect(25, 4, 34, 6, R["blue"][4])
    cv.hline(26, 33, 4, R["blue"][5])
    cv.rect(28, 5, 31, 6, R["white"][6])  # illuminated center placard
    cv.put(24, 5, R["blue"][1])
    cv.put(35, 5, R["blue"][1])
    cv.hline(25, 34, 7, R["steel"][1])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((15, 13, 26, 16), (29, 13, 40, 16)),
        wheels=((14, 24, 4, False, False), (48, 24, 4, False, False)),
        shadow_box=(5, 59, 26, 29),
        flip_x=True,
    )


# ---------------------------------------------------------------------------
# 3. mo2k-c19-taxi-black-s — 블랙·골드 모범택시 (측면 4×2, facing right)
# ---------------------------------------------------------------------------
def gen_taxi_black_s() -> Image.Image:
    cv = build_sedan_base(
        flip_x=False,
        outline=R["kuro"][0],
        roof_hi=R["kuro"][5],
        roof_top=R["kuro"][3],
        roof_edge=R["kuro"][5],
        hood_top=R["kuro"][3],
        upper_side=R["kuro"][2],
        shoulder_hi=R["kuro"][4],
        mid_side=R["kuro"][1],
        lower_side=R["kuro"][0],
        trim_chrome=True,
    )
    # Refined gold Mobeom waist stripe + deluxe golden door emblem
    cv.hline(5, 56, 19, R["yellow"][4])
    cv.hline(17, 41, 20, R["yellow"][3])
    cv.rect(32, 20, 35, 21, R["yellow"][5])
    cv.put(33, 21, R["orange"][3])
    # Chrome lower rocker trim line
    cv.hline(20, 42, 24, R["steel"][4])
    # Yellow commercial plate hint
    cv.rect(58, 22, 59, 23, R["yellow"][4])

    # Illuminated gold-amber Mobeom rooftop beacon (x=25..34, y=3..7)
    cv.hline(26, 33, 3, R["yellow"][1])
    cv.rect(25, 4, 34, 6, R["yellow"][4])
    cv.hline(26, 33, 4, R["yellow"][5])
    cv.hline(27, 32, 5, R["white"][6])
    cv.put(24, 5, R["yellow"][1])
    cv.put(35, 5, R["yellow"][1])
    cv.hline(25, 34, 7, R["yellow"][2])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((15, 13, 26, 16), (29, 13, 40, 16)),
        wheels=((14, 24, 4, False, False), (48, 24, 4, False, False)),
        shadow_box=(5, 59, 26, 29),
        flip_x=False,
    )


# ---------------------------------------------------------------------------
# 4. mo2k-c19-police-kr-s — 한국 경찰 순찰차 (측면 4×2, facing right)
# ---------------------------------------------------------------------------
def gen_police_kr_s() -> Image.Image:
    cv = build_sedan_base(
        flip_x=False,
        outline=R["navy"][0],
        roof_hi=R["white"][6],
        roof_top=R["coolwhite"][5],
        roof_edge=R["white"][6],
        hood_top=R["navy"][3],
        upper_side=R["white"][5],
        shoulder_hi=R["white"][6],
        mid_side=R["white"][5],
        lower_side=R["navy"][2],
    )
    # Korean National Police two-tone: deep navy front hood/fender, rear bumper, and lower rocker
    cv.rect(4, 22, 59, 24, R["navy"][2])
    cv.rect(4, 18, 12, 24, R["navy"][2])
    cv.hline(4, 12, 18, R["navy"][4])
    cv.rect(45, 18, 56, 24, R["navy"][2])
    cv.hline(45, 56, 18, R["navy"][4])
    # White center doors (x=15..43, y=18..22) with iconic diagonal yellow + blue flash!
    cv.rect(15, 18, 43, 22, R["white"][6])
    cv.hline(15, 43, 23, R["navy"][2])
    # Swooping Korean Police yellow & cobalt-blue diagonal chevron flash
    for i in range(7):
        cv.hline(18 + i * 2, 22 + i * 2, 22 - (i // 2), R["yellow"][4])
        cv.hline(23 + i * 2, 26 + i * 2, 22 - (i // 2), R["blue"][3])
    # Crisp door crest dot
    cv.rect(33, 19, 35, 20, R["blue"][3])
    cv.put(34, 19, R["yellow"][5])
    # Re-apply front headlight & grille strobe
    cv.rect(57, 18, 59, 20, R["white"][6])
    cv.put(57, 19, R["glass"][5])
    cv.put(56, 21, R["blue"][4])  # bumper police strobe
    cv.rect(3, 18, 5, 20, R["red"][3])
    cv.put(4, 18, R["red"][5])

    # Aerodynamic Blue/Red Police Roof Siren Lightbar (x=23..36, y=3..7)
    cv.hline(25, 34, 6, R["kuro"][1])  # support pylons
    cv.put(26, 7, R["kuro"][2])
    cv.put(33, 7, R["kuro"][2])
    cv.hline(24, 35, 3, R["kuro"][1])
    # Rear red half + white center strobe + front blue half
    cv.rect(23, 4, 27, 5, R["red"][4])
    cv.put(24, 4, R["red"][5])
    cv.rect(28, 4, 30, 5, R["white"][6])
    cv.rect(31, 4, 35, 5, R["blue"][4])
    cv.put(33, 4, R["blue"][5])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((15, 13, 26, 16), (29, 13, 40, 16)),
        wheels=((14, 24, 4, False, False), (48, 24, 4, False, False)),
        shadow_box=(5, 59, 26, 29),
        flip_x=False,
    )


# ---------------------------------------------------------------------------
# 5. mo2k-c19-police-suv-s — 경찰 고속도로 순찰 SUV (측면 4×2, facing left)
# ---------------------------------------------------------------------------
def gen_police_suv_s() -> Image.Image:
    # Drawn facing right on Canvas(flip_x=True) -> outputs facing LEFT!
    cv = Canvas(64, 32, flip_x=True)
    out = R["navy"][0]

    # Boxier, taller SUV greenhouse & long 3/4 roof deck (x=7..43, y=5..11 -> 7px deep!)
    cv.hline(8, 42, 5, out)
    cv.hline(7, 43, 6, R["white"][6])
    cv.rect(7, 7, 43, 10, R["coolwhite"][5])
    cv.hline(8, 41, 7, R["white"][6])
    cv.hline(7, 44, 11, R["white"][6])
    # Black SUV roof rails along top
    cv.hline(10, 40, 5, R["kuro"][1])
    cv.put(12, 6, R["kuro"][2])
    cv.put(26, 6, R["kuro"][2])
    cv.put(39, 6, R["kuro"][2])
    # Rear roof spoiler lip + clean solid white SUV D-pillar
    cv.rect(5, 6, 7, 7, R["navy"][1])

    # SUV Cabin Pillars + 3 Side Windows + Angled Front Windshield (y=11..17)
    cv.rect(6, 12, 46, 17, R["kuro"][1])
    cv.rect(5, 8, 7, 17, R["white"][5])
    cv.vline(4, 8, 17, out)
    # Angled front windshield wrap (x=43..50, y=10..16)
    for dy in range(6):
        y = 11 + dy
        wx0 = 43 + (dy // 2)
        wx1 = 45 + dy
        cv.hline(wx0, wx1, y, R["glass"][3 if dy < 3 else 2])
        cv.put(wx1 + 1, y, out)
        if dy in (1, 2):
            cv.put(wx0 + 1, y, R["glass"][6])
    # Pillars separating 3 SUV windows (rear cargo, rear door, front door)
    cv.rect(17, 12, 18, 17, R["kuro"][0])
    cv.rect(30, 12, 31, 17, R["kuro"][0])

    # Muscular SUV 3/4 Hood Deck (x=47..60, y=14..17)
    cv.hline(48, 58, 14, out)
    cv.hline(47, 59, 15, R["navy"][4])
    cv.rect(47, 16, 60, 17, R["navy"][3])
    cv.put(59, 14, out)
    cv.put(60, 15, out)
    cv.put(61, 16, out)
    cv.put(61, 17, out)

    # SUV Lower Body: crisp white upper doors + deep navy lower cladding & bumpers
    cv.rect(4, 18, 60, 21, R["white"][6])
    cv.hline(4, 60, 18, R["white"][6])
    cv.rect(4, 22, 60, 25, R["navy"][2])
    cv.hline(5, 59, 25, out)
    cv.vline(3, 18, 24, out)
    cv.vline(61, 18, 24, out)

    # Navy front fender & rear D-pillar wrap
    cv.rect(47, 18, 60, 24, R["navy"][2])
    cv.hline(47, 58, 18, R["navy"][4])
    cv.rect(4, 18, 10, 24, R["navy"][2])

    # Highway Interceptor high-vis Yellow + Cobalt-Blue horizontal/chevron flash & yellow bumper stripe!
    cv.hline(12, 46, 20, R["blue"][3])
    cv.hline(14, 45, 21, R["yellow"][4])
    for cx in (16, 20, 24):
        cv.put(cx, 20, R["yellow"][5])
    # High-vis yellow highway bumper stripes (front & rear)
    cv.hline(54, 60, 22, R["yellow"][4])
    cv.put(56, 22, R["red"][4])
    cv.hline(4, 9, 22, R["yellow"][4])

    # Side mirror, SUV headlights, grille bullbar, taillights
    cv.rect(42, 15, 44, 17, R["kuro"][0])
    cv.rect(58, 18, 60, 20, R["white"][6])
    cv.put(58, 19, R["glass"][5])
    cv.put(57, 19, R["orange"][4])
    cv.rect(3, 17, 5, 20, R["red"][3])
    cv.put(4, 18, R["red"][5])

    # Wide Glowing Red/Blue Roof Lightbar (x=24..38, y=2..5)
    cv.hline(25, 37, 2, R["kuro"][1])
    cv.rect(24, 3, 29, 4, R["red"][4])
    cv.put(26, 3, R["red"][5])
    cv.rect(30, 3, 32, 4, R["white"][6])
    cv.rect(33, 3, 38, 4, R["blue"][4])
    cv.put(35, 3, R["blue"][5])
    cv.put(26, 5, R["kuro"][1])
    cv.put(36, 5, R["kuro"][1])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((8, 13, 16, 16), (19, 13, 29, 16), (32, 13, 42, 16)),
        wheels=((14, 24, 5, True, False), (49, 24, 5, True, False)),
        shadow_box=(4, 60, 26, 30),
        flip_x=True,
    )


# ---------------------------------------------------------------------------
# 6. mo2k-c19-ambulance-119-s — 119 구급차 앰뷸런스 (측면 5×2, 80×32, facing right)
# ---------------------------------------------------------------------------
def gen_ambulance_119_s() -> Image.Image:
    cv = Canvas(80, 32, flip_x=False)
    out = R["coolwhite"][0]

    # 1) High-roof patient module + van cab 3/4 Roof Deck (x=4..60, y=3..10 -> 8px deep!)
    cv.hline(6, 58, 3, out)
    cv.hline(5, 59, 4, R["white"][6])
    cv.rect(4, 5, 60, 9, R["coolwhite"][5])
    cv.hline(5, 57, 5, R["white"][6])
    # Roof skylight/vent hatch + roof panel ribs
    cv.rect(20, 6, 28, 8, R["coolwhite"][3])
    cv.rect(21, 6, 27, 7, R["white"][6])
    for rx in (14, 35, 45):
        cv.vline(rx, 5, 9, R["coolwhite"][4])
    cv.hline(4, 61, 10, R["white"][6])  # crisp 3/4 roof brow highlight
    cv.vline(3, 5, 24, out)

    # Front sloped aerodynamic ambulance brow & windshield (x=59..71, y=5..16)
    for dy in range(6):
        y = 5 + dy
        cv.hline(59, 61 + dy, y, R["white"][5])
        cv.put(62 + dy, y, out)
    for dy in range(6):
        y = 11 + dy
        wx0 = 63 + (dy // 2)
        wx1 = 66 + dy
        cv.hline(wx0, wx1, y, R["glass"][3 if dy < 3 else 2])
        cv.put(wx1 + 1, y, R["kuro"][0])
        if dy in (1, 2, 3):
            cv.put(wx0 + 1, y, R["glass"][6])

    # 3/4 Short Van Hood Nose (x=68..76, y=15..18) flowing smoothly from windshield base
    cv.hline(70, 75, 15, out)
    cv.hline(69, 75, 16, R["white"][6])
    cv.rect(68, 17, 76, 17, R["coolwhite"][5])
    cv.put(76, 16, out)
    cv.put(77, 17, out)

    # 2) Vertical Side Body (x=4..76, y=11..25)
    cv.rect(4, 11, 65, 17, R["white"][6])
    cv.rect(4, 18, 76, 21, R["red"][3])      # Vivid Korean 119 crimson band!
    cv.hline(4, 76, 18, R["red"][4])         # Top sunlit edge of crimson stripe
    cv.hline(4, 76, 20, R["yellow"][4])      # High-vis yellow reflective lifeline pin-stripe!
    cv.rect(4, 22, 76, 24, R["coolwhite"][4])
    cv.hline(5, 75, 25, out)
    cv.vline(77, 18, 24, out)

    # Patient compartment tinted window (x=25..46, y=12..17) + Cab door window (x=51..63, y=12..17)
    cv.rect(24, 11, 47, 17, R["kuro"][1])
    cv.rect(50, 11, 64, 17, R["kuro"][1])
    # Panel seams & sliding door track
    cv.vline(49, 11, 24, R["coolwhite"][2])
    cv.vline(65, 17, 24, R["coolwhite"][2])
    cv.hline(52, 54, 19, R["white"][6])  # cab handle

    # Bold Crimson 119 Medical Cross Emblem on rear side panel (x=10..18, y=11..17)
    cv.rect(13, 12, 15, 16, R["red"][3])
    cv.rect(11, 13, 17, 15, R["red"][3])
    cv.put(13, 12, R["red"][4])
    cv.put(11, 13, R["red"][4])

    # Flashing Red Roof Beacons (rear, mid, and wide aerodynamic front siren bar!)
    # Rear beacon
    cv.rect(6, 2, 10, 3, R["red"][4])
    cv.put(7, 2, R["red"][5])
    cv.put(8, 3, R["white"][6])
    # Mid strobe
    cv.rect(32, 2, 35, 3, R["red"][4])
    cv.put(33, 2, R["white"][6])
    # Front cab wide red/white siren lightbar (x=53..62, y=2..5)
    cv.hline(54, 61, 2, R["red"][1])
    cv.rect(53, 3, 62, 4, R["red"][4])
    cv.hline(54, 56, 3, R["red"][5])
    cv.rect(57, 3, 59, 4, R["white"][6])
    cv.hline(54, 61, 5, R["kuro"][1])

    # Side mirror, bright headlights, rear lights & silver step bumper
    cv.rect(63, 15, 65, 17, R["kuro"][0])
    cv.rect(74, 18, 76, 20, R["white"][6])
    cv.put(74, 19, R["glass"][5])
    cv.put(73, 19, R["orange"][4])
    cv.rect(75, 22, 76, 23, R["yellow"][4])
    cv.rect(3, 18, 5, 21, R["red"][4])
    cv.put(4, 18, R["red"][5])
    cv.rect(3, 24, 6, 25, R["steel"][5])  # rear ambulance step

    finalize_side_windows_and_wheels(
        cv.im,
        windows=((25, 12, 46, 16), (51, 12, 63, 16)),
        wheels=((17, 24, 5, True, False), (61, 24, 5, True, False)),
        shadow_box=(5, 76, 26, 30),
        flip_x=False,
    )
    # Frosted white lower privacy band across the patient bay window!
    for x in range(25, 47):
        cv.im.putpixel((x, 15), R["coolwhite"][5])
        cv.im.putpixel((x, 16), R["coolwhite"][4])
    # Small red medical cross on frosted strip
    cv.im.putpixel((35, 15), R["red"][3])
    cv.im.putpixel((36, 15), R["red"][3])
    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c19-ambulance-119-n — 119 구급차 앰뷸런스 (정면 2×3, 32×48, facing down)
# ---------------------------------------------------------------------------
def gen_ambulance_119_n() -> Image.Image:
    cv = Canvas(32, 48, flip_x=False)
    out = R["coolwhite"][0]
    dk = R["kuro"][0]

    # Ground contact shadow first (bottom-right offset, x=4..29, y=42..46)
    add_cast_shadow_raw(cv.im, 4, 29, 42, 46)
    # Right-side 3/4 vertical drop shadow along body (x=28..29, y=8..44)
    cv.rect(28, 9, 29, 43, R["asphalt"][0])

    # 1) Wide White Patient-Box 3/4 Roof Deck (x=2..28, y=2..14 -> 1px wider box step than cab!)
    cv.hline(4, 26, 2, out)
    cv.hline(3, 27, 3, R["white"][6])
    cv.rect(3, 4, 27, 13, R["coolwhite"][5])
    cv.rect(3, 4, 23, 12, R["white"][6])  # top-left sunlit roof slab
    cv.vline(2, 4, 14, out)
    cv.vline(28, 4, 14, out)
    cv.hline(3, 27, 14, R["coolwhite"][2])
    # Cab side walls step in 1px (x=3..27, y=15..39)
    cv.vline(3, 15, 39, out)
    cv.vline(27, 15, 39, out)
    # Corner red roof strobe pods on top rear corners
    cv.rect(4, 2, 7, 4, R["red"][4])
    cv.put(5, 2, R["red"][5])
    cv.rect(23, 2, 26, 4, R["red"][4])
    cv.put(24, 2, R["red"][5])
    # Bold Crimson 119 Medical Cross painted on the white 3/4 roof!
    cv.rect(14, 5, 16, 11, R["red"][3])
    cv.rect(12, 7, 18, 9, R["red"][3])
    cv.hline(14, 15, 5, R["red"][4])
    cv.hline(12, 13, 7, R["red"][4])

    # 2) Full-Width Red/Blue Emergency Siren Lightbar (x=4..26, y=14..17)
    cv.hline(4, 26, 14, dk)
    # Left crimson bank
    cv.rect(4, 15, 11, 16, R["red"][4])
    cv.hline(5, 9, 15, R["red"][5])
    cv.put(7, 16, R["white"][6])
    # Center white LED strobe module
    cv.rect(12, 15, 18, 16, R["white"][6])
    cv.hline(13, 17, 16, R["coolwhite"][4])
    # Right cobalt-blue bank
    cv.rect(19, 15, 26, 16, R["blue"][4])
    cv.hline(20, 24, 15, R["blue"][5])
    cv.put(23, 16, R["white"][6])
    cv.hline(4, 26, 17, R["coolwhite"][2])  # brow shadow under lightbar
    cv.hline(4, 26, 18, R["white"][6])      # cab roof brow highlight

    # 3) Wide Front Windshield (x=4..26, y=19..28) + Protruding Side Mirrors
    cv.rect(4, 19, 26, 28, dk)
    paint_window_glints_raw(cv.im, 5, 20, 25, 27)
    # Rearview mirror & twin black wiper blades at bottom of glass
    cv.rect(14, 20, 16, 21, dk)
    cv.hline(6, 13, 27, dk)
    cv.hline(16, 23, 27, dk)
    cv.put(9, 26, dk)
    cv.put(19, 26, dk)
    # Left & Right protruding side mirrors (x=1..2 and x=28..29, y=23..26)
    cv.rect(1, 23, 2, 26, dk)
    cv.put(1, 23, R["kuro"][3])
    cv.put(3, 24, dk)
    cv.rect(28, 23, 29, 26, dk)
    cv.put(28, 23, R["kuro"][2])

    # 4) Sloped White Hood with Vivid Crimson 119 Stripe (x=4..26, y=29..34)
    cv.hline(4, 26, 29, R["white"][6])
    cv.rect(4, 30, 26, 31, R["coolwhite"][5])
    # Vivid crimson emergency hood stripe + white 119 emblem ticks
    cv.rect(4, 32, 26, 33, R["red"][3])
    cv.hline(5, 21, 32, R["red"][4])
    for hx in (13, 15, 17):
        cv.vline(hx, 32, 33, R["white"][6])
    cv.hline(4, 26, 34, R["white"][6])

    # 5) Headlights, Radiator Grille with Red/Blue Strobes & Front Bumper (y=35..41)
    cv.rect(4, 35, 26, 41, R["coolwhite"][4])
    # Left & Right Headlight + Amber Turn Signal clusters
    cv.hline(4, 8, 35, R["orange"][4])
    cv.rect(4, 36, 8, 38, R["white"][6])
    cv.put(5, 37, R["glass"][5])
    cv.hline(22, 26, 35, R["orange"][4])
    cv.rect(22, 36, 26, 38, R["white"][6])
    cv.put(24, 37, R["glass"][5])

    # Center dark slatted grille with red & blue emergency grille flashers
    cv.rect(9, 35, 21, 38, R["kuro"][1])
    cv.hline(10, 20, 36, R["steel"][3])
    cv.rect(10, 36, 11, 37, R["red"][4])
    cv.rect(19, 36, 20, 37, R["blue"][4])

    # Lower bumper, yellow fog lights & Korean white license plate
    cv.rect(3, 39, 27, 41, R["kuro"][2])
    cv.hline(4, 26, 39, R["steel"][4])
    cv.rect(5, 40, 6, 41, R["yellow"][5])
    cv.rect(24, 40, 25, 41, R["yellow"][5])
    cv.rect(11, 39, 19, 41, R["white"][6])
    for px_x in (13, 15, 17):
        cv.put(px_x, 40, R["kuro"][2])

    # 6) Chunky Front Tires (x=3..7 and x=23..27, y=41..45)
    for tx0, tx1 in ((3, 7), (23, 27)):
        cv.rect(tx0, 41, tx1, 45, dk)
        cv.vline(tx0 + 1, 42, 44, R["kuro"][2])
        cv.vline(tx0 + 3, 42, 44, R["kuro"][1])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c19-firetruck-119-s — 119 대형 펌프 소방차 (측면 6×2, 96×32, facing right)
# ---------------------------------------------------------------------------
def gen_firetruck_119_s() -> Image.Image:
    cv = Canvas(96, 32, flip_x=False)
    out = R["red"][0]

    # 1) Rear Pumper Compartment (x=4..60) + Double Firefighter Cab (x=62..91)
    # 3/4 Roof Deck across pumper body (x=4..60, y=5..10 -> 6px) + Roof Ladder on top (y=2..8)!
    cv.hline(5, 59, 4, out)
    cv.rect(4, 5, 60, 9, R["red"][3])
    cv.hline(5, 59, 5, R["red"][4])
    # Brushed diamond-plate equipment walkway on pump roof
    cv.rect(7, 6, 57, 8, R["steel"][3])
    cv.hline(4, 60, 10, R["red"][5])  # crisp sunlit 3/4 roof edge!

    # Roof-mounted Silver Aluminum Extension Ladder (x=6..58, y=2..7)
    cv.hline(6, 58, 3, R["steel"][6])   # rear upper rail
    cv.hline(6, 58, 4, R["steel"][4])
    cv.hline(6, 58, 7, R["white"][6])   # front sunlit rail
    cv.hline(6, 58, 8, R["steel"][3])   # rail drop shadow
    for rx in range(8, 57, 4):
        cv.vline(rx, 4, 6, R["steel"][5])
        cv.put(rx + 1, 5, R["kuro"][1])
    # Brass/chrome roof deck-gun water cannon & rear red beacon
    cv.rect(4, 2, 7, 4, R["red"][4])
    cv.put(5, 2, R["white"][6])
    cv.rect(54, 4, 56, 5, R["steel"][4])
    cv.hline(55, 58, 3, R["yellow"][4])
    cv.put(59, 2, R["red"][4])

    # Double Crew Cab 3/4 Roof Deck (x=62..89, y=4..10 -> 7px deep!)
    cv.hline(63, 87, 4, out)
    cv.hline(62, 88, 5, R["red"][5])
    cv.rect(62, 6, 89, 9, R["red"][4])
    cv.hline(62, 90, 10, R["red"][5])
    # Gap between pump body and crew cab
    cv.vline(61, 5, 24, R["kuro"][0])

    # Wide Flashing Crimson-Red Cab Siren Lightbar (x=72..85, y=2..4)
    cv.hline(73, 84, 2, R["red"][2])
    cv.rect(72, 3, 85, 4, R["red"][4])
    cv.hline(73, 76, 3, R["red"][5])
    cv.rect(77, 3, 80, 4, R["white"][6])
    cv.hline(81, 84, 3, R["red"][5])

    # 2) Vertical Pumper Body & Double Cab Walls (y=11..25)
    cv.rect(4, 11, 60, 24, R["red"][2])
    cv.hline(4, 60, 11, R["red"][3])
    cv.vline(3, 5, 24, out)

    cv.rect(62, 11, 91, 24, R["red"][3])
    # Flat-nose truck windshield wrap on right front (x=88..91, y=11..17)
    cv.rect(88, 11, 91, 17, R["glass"][3])
    cv.vline(89, 12, 15, R["glass"][6])
    cv.vline(92, 11, 24, out)

    # Crew Cab Double Windows: rear crew window (x=64..73, y=12..17) + driver window (x=76..86, y=12..17)
    cv.rect(63, 11, 87, 17, R["kuro"][1])
    cv.rect(74, 11, 75, 17, R["kuro"][0])
    # Crisp White Korean '119' Reflective Stripe across Cab & Rear Fender
    cv.rect(62, 19, 91, 20, R["white"][6])
    cv.hline(62, 91, 21, R["yellow"][4])
    # Side mirror & grab rail
    cv.rect(86, 13, 88, 17, R["kuro"][0])
    cv.vline(87, 14, 16, R["steel"][5])
    cv.vline(63, 18, 22, R["steel"][6])  # chrome crew grab bar

    # 3) Gleaming Chrome Roll-Up Equipment Shutters & Central Pump Gauge Panel!
    # Three chrome shutters: (7..18), (20..31), (46..58)
    for sx0, sx1 in ((7, 18), (20, 31), (46, 58)):
        cv.rect(sx0 - 1, 12, sx1 + 1, 22, R["steel"][1])
        for sy in range(12, 22):
            tone = R["steel"][6] if (sy % 2 == 0) else R["steel"][4]
            cv.hline(sx0, sx1, sy, tone)
        # Top header & bottom chrome pull handle bar with yellow latch tabs
        cv.hline(sx0, sx1, 12, R["coolwhite"][5])
        cv.hline(sx0, sx1, 21, R["steel"][2])
        cv.hline(sx0 + 2, sx1 - 2, 21, R["yellow"][4])

    # Central Recessed Dark Pump Manifold Panel (x=34..43, y=12..22)
    cv.rect(34, 12, 43, 22, R["kuro"][0])
    cv.rect(35, 13, 42, 21, R["kuro"][1])
    # Pressure gauges (top row)
    cv.rect(36, 14, 37, 15, R["white"][6])
    cv.rect(40, 14, 41, 15, R["white"][6])
    # Color-coded valve wheels & large chrome hose intake coupling
    cv.put(36, 17, R["red"][4])
    cv.put(38, 17, R["yellow"][4])
    cv.put(41, 17, R["blue"][4])
    cv.rect(36, 19, 38, 21, R["steel"][5])
    cv.put(37, 20, R["kuro"][0])
    cv.rect(40, 19, 41, 20, R["steel"][6])

    # Heavy Diamond-Plate Steel Running Boards, Chrome Front Bumper & Lights
    cv.hline(4, 91, 24, R["steel"][4])
    cv.hline(4, 91, 25, R["steel"][2])
    cv.rect(90, 22, 93, 25, R["steel"][5])  # heavy front chrome bumper
    cv.put(92, 23, R["red"][4])
    cv.rect(89, 18, 91, 21, R["white"][6])  # stacked dual headlights
    cv.put(90, 19, R["glass"][5])
    cv.put(89, 21, R["orange"][4])
    # Rear step + tail beacons
    cv.rect(2, 23, 5, 25, R["steel"][5])
    cv.rect(3, 18, 5, 21, R["red"][4])
    cv.put(4, 19, R["yellow"][4])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((64, 12, 73, 16), (76, 12, 86, 16)),
        wheels=((21, 24, 5, True, False), (76, 24, 5, True, False)),
        shadow_box=(4, 92, 26, 30),
        flip_x=False,
    )


# ---------------------------------------------------------------------------
# 9. mo2k-c19-tow-truck-yl-s — 노란 도로 견인차 렉카 (측면 5×2, 80×32, facing right)
# ---------------------------------------------------------------------------
def gen_tow_truck_yl_s() -> Image.Image:
    cv = Canvas(80, 32, flip_x=False)
    out = R["yellow"][0]

    # 1) Rear Hydraulic Steel Crane Boom Arm + Cable & Tow Hook (x=4..39, y=3..25)
    # Draw boom behind/into the utility bed so it integrates cleanly in 3/4 space!
    # Red hydraulic lift cylinder under the boom
    cv.line(24, 17, 17, 10, R["red"][3])
    cv.line(25, 17, 18, 10, R["red"][4])
    cv.line(17, 10, 14, 7, R["steel"][6])  # chrome piston rod
    # Thick Black Steel Hydraulic Boom Arm rising from pivot (x=36, y=17) to tip (x=8, y=4)
    cv.line(36, 15, 8, 3, R["steel"][4])    # sunlit 3/4 top edge of steel girder
    cv.line(36, 16, 8, 4, R["kuro"][2])
    cv.line(36, 17, 8, 5, R["kuro"][1])
    cv.line(35, 18, 9, 6, R["kuro"][0])     # bottom girder shadow
    # Yellow boom tip pulley head (x=6..9, y=3..6)
    cv.rect(6, 3, 9, 6, R["yellow"][4])
    cv.put(7, 4, R["kuro"][0])
    # Steel winch cable + yellow pulley block + heavy J-hook (x=5..8, y=7..23)
    cv.vline(7, 7, 17, R["steel"][4])
    cv.vline(6, 7, 17, R["kuro"][1])
    cv.rect(5, 17, 8, 19, R["yellow"][4])
    cv.rect(6, 18, 7, 18, R["kuro"][1])
    # Steel J-hook
    cv.vline(6, 20, 22, R["steel"][5])
    cv.hline(4, 6, 23, R["steel"][5])
    cv.put(4, 22, R["steel"][6])
    # Lower rear hydraulic wheel-lift stinger bar (x=3..10, y=24..25)
    cv.rect(3, 24, 10, 25, R["kuro"][1])
    cv.hline(3, 10, 24, R["steel"][3])

    # 2) Wrecker Utility Bed (x=10..44, y=14..25) with 3/4 Diamond-Plate Steel Deck!
    cv.hline(11, 43, 14, R["kuro"][1])
    cv.rect(10, 15, 44, 17, R["steel"][4])  # 3/4 top steel deck!
    cv.hline(11, 43, 15, R["steel"][5])
    for dx in range(13, 42, 4):
        cv.put(dx, 16, R["steel"][6])
    # Turntable base mount on deck
    cv.rect(33, 14, 39, 17, R["kuro"][2])
    cv.hline(34, 38, 14, R["steel"][4])

    # Safety-Yellow Utility Side Toolboxes (x=10..44, y=18..24)
    cv.hline(10, 44, 18, R["yellow"][5])
    cv.rect(10, 19, 44, 23, R["yellow"][3])
    cv.hline(10, 44, 24, R["yellow"][1])
    cv.vline(10, 15, 24, out)
    # Recessed chrome equipment locker doors
    for lx0, lx1 in ((12, 18), (28, 35), (37, 42)):
        cv.rect(lx0, 19, lx1, 22, R["yellow"][2])
        cv.rect(lx0 + 1, 19, lx1 - 1, 21, R["yellow"][4])
        cv.put((lx0 + lx1) // 2, 21, R["steel"][6])
    # Black & Yellow Hazard Chevron Stripe along bottom skirt!
    for hx in range(11, 44):
        cv.put(hx, 23, R["kuro"][0] if ((hx // 2) % 2 == 0) else R["yellow"][4])

    # 3) Safety-Yellow Pickup/Truck Cab (x=45..76, y=5..25)
    # 3/4 Yellow Cab Roof Deck (x=46..61, y=5..11 -> 7px deep!)
    cv.hline(47, 60, 5, out)
    cv.hline(46, 61, 6, R["yellow"][5])
    cv.rect(45, 7, 62, 10, R["yellow"][4])
    cv.hline(45, 63, 11, R["yellow"][5])
    cv.vline(45, 7, 24, R["kuro"][1])  # cab/bed seam

    # Glowing Amber Roof Lightbar (x=50..59, y=2..5)
    cv.hline(51, 58, 2, R["orange"][1])
    cv.rect(50, 3, 59, 4, R["orange"][4])
    cv.hline(51, 53, 3, R["yellow"][5])
    cv.rect(54, 3, 55, 4, R["white"][6])
    cv.hline(56, 58, 3, R["orange"][5])
    cv.hline(51, 58, 5, R["kuro"][1])

    # Cab Window + Angled Front Windshield + 3/4 Hood Deck (x=62..76)
    cv.rect(46, 12, 63, 17, R["kuro"][1])
    for dy in range(6):
        y = 11 + dy
        wx0 = 62 + (dy // 2)
        wx1 = 64 + dy
        cv.hline(wx0, wx1, y, R["glass"][3 if dy < 3 else 2])
        cv.put(wx1 + 1, y, out)
        if dy in (1, 2):
            cv.put(wx0 + 1, y, R["glass"][6])

    # 3/4 Yellow Hood Top Plane (x=65..75, y=14..17) flowing cleanly from windshield cowl
    cv.hline(66, 74, 14, out)
    cv.hline(65, 75, 15, R["yellow"][5])
    cv.rect(65, 16, 76, 17, R["yellow"][4])
    cv.put(75, 14, out)
    cv.put(76, 15, out)

    # Cab Door & Front Fender (x=46..76, y=18..24)
    cv.hline(46, 76, 18, R["yellow"][5])
    cv.rect(46, 19, 76, 22, R["yellow"][3])
    cv.rect(46, 23, 76, 24, R["yellow"][2])
    cv.hline(46, 75, 25, out)
    cv.vline(76, 16, 24, out)
    # Hazard chevron stripe continuing on cab door
    for hx in range(47, 56):
        cv.put(hx, 21, R["kuro"][0] if ((hx // 2) % 2 == 0) else R["yellow"][5])
    cv.hline(49, 51, 19, R["kuro"][1])  # door handle
    cv.rect(61, 15, 63, 17, R["kuro"][0])  # side mirror

    # Front bullbar bumper, headlights & amber fog lamps
    cv.rect(73, 18, 75, 20, R["white"][6])
    cv.put(73, 19, R["glass"][5])
    cv.put(72, 19, R["orange"][4])
    cv.rect(74, 21, 76, 24, R["kuro"][1])
    cv.put(75, 22, R["yellow"][5])
    cv.rect(10, 19, 11, 21, R["red"][4])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((48, 13, 61, 16),),
        wheels=((22, 24, 5, True, False), (63, 24, 5, True, False)),
        shadow_box=(6, 76, 26, 30),
        flip_x=False,
    )


# ---------------------------------------------------------------------------
# 10. mo2k-c19-armored-bank-s — 은행 현금수송 장갑 밴 (측면 5×2, 80×32, facing left)
# ---------------------------------------------------------------------------
def gen_armored_bank_s() -> Image.Image:
    # Drawn facing right on Canvas(flip_x=True) -> outputs facing LEFT!
    cv = Canvas(80, 32, flip_x=True)
    out = R["navy"][0]

    # 1) Fortified Brushed-Silver Vault & Cab 3/4 Roof Deck (x=4..65, y=3..10 -> 8px deep with sloped front brow!)
    cv.hline(6, 61, 3, R["steel"][1])
    cv.hline(5, 62, 4, R["white"][6])
    cv.rect(4, 5, 63, 9, R["steel"][5])
    for dy in range(5):
        cv.hline(62, 62 + (dy + 1) // 2, 5 + dy, R["steel"][5])
        cv.put(63 + (dy + 1) // 2, 5 + dy, R["steel"][1])
    cv.hline(5, 61, 5, R["coolwhite"][5])
    # Riveted armor roof cross-seams & circular/square escape hatch
    for rx in (16, 30, 44, 52):
        cv.vline(rx, 5, 9, R["steel"][3])
        cv.vline(rx + 1, 5, 9, R["steel"][6])
    cv.rect(34, 6, 40, 8, R["steel"][3])
    cv.rect(35, 6, 39, 7, R["coolwhite"][5])
    cv.hline(4, 65, 10, R["white"][6])  # crisp armored roof brow + sun-visor overhang!
    cv.vline(3, 5, 25, out)

    # Glowing Amber Roof Security Strobe (above cab x=55..60, y=2..4) & Rear Camera Pod
    cv.rect(55, 2, 59, 3, R["orange"][4])
    cv.put(57, 2, R["yellow"][5])
    cv.hline(55, 59, 4, R["kuro"][1])
    cv.rect(6, 2, 9, 3, R["kuro"][2])
    cv.put(7, 2, R["orange"][4])

    # 2) Sloped Ballistic Windshield & Armored Hood Nose (x=63..76)
    for dy in range(6):
        y = 11 + dy
        wx0 = 63 + (dy // 2)
        wx1 = 65 + dy
        cv.hline(wx0, wx1, y, R["glass"][3 if dy < 3 else 1])
        cv.put(wx1 + 1, y, R["steel"][2])
        if dy in (1, 2):
            cv.put(wx0 + 1, y, R["glass"][6])

    # Heavy 3/4 Navy Armored Hood Deck (x=67..75, y=14..17)
    cv.hline(68, 74, 14, out)
    cv.hline(67, 75, 15, R["navy"][4])
    cv.rect(67, 16, 75, 17, R["navy"][3])

    # 3) Two-Tone Silver & Deep-Navy Fortified Side Hull (x=4..75, y=11..25)
    # Upper brushed silver armor belt (y=11..17)
    cv.rect(4, 11, 65, 17, R["steel"][5])
    cv.hline(4, 65, 11, R["coolwhite"][5])
    # Crisp White & Gold Bank Security Stripe (y=18..19)
    cv.hline(4, 74, 18, R["white"][6])
    cv.hline(4, 74, 19, R["yellow"][4])
    # Deep Navy Heavy Armor Lower Hull (y=20..25)
    cv.rect(4, 20, 75, 24, R["navy"][2])
    cv.hline(4, 74, 20, R["navy"][3])
    cv.hline(5, 74, 25, out)

    # Heavy Vault Door Seam + Vertical Steel Locking Bar + Gold Bank Shield Crest!
    cv.vline(46, 11, 24, R["navy"][0])
    cv.rect(31, 11, 43, 23, R["steel"][4])  # vault transfer door
    cv.rect(32, 12, 42, 17, R["steel"][5])
    cv.rect(32, 20, 42, 22, R["navy"][2])
    cv.vline(41, 12, 22, R["white"][6])     # vertical steel vault locking bar
    # Gold Shield Emblem (x=21..26, y=13..17)
    cv.rect(22, 13, 25, 16, R["navy"][2])
    cv.rect(23, 14, 24, 15, R["yellow"][5])
    cv.put(23, 16, R["yellow"][4])
    cv.put(24, 16, R["yellow"][4])

    # Reinforced Bolted Ballistic Cab Window (x=50..62, y=12..16) & Gun-Port Slits!
    cv.rect(49, 11, 63, 17, R["steel"][2])  # thick armor bezel
    # Narrow armored gun-port vision slits on vault box
    for gx0, gx1 in ((10, 15), (34, 39)):
        cv.rect(gx0 - 1, 13, gx1 + 1, 16, R["steel"][2])
        cv.rect(gx0, 14, gx1, 15, R["glass"][1])
        cv.put(gx0 + 1, 14, R["glass"][6])

    # Heavy Steel Front Ram Bullbar Bumper, Guarded Headlights & Rear Step
    cv.rect(74, 16, 77, 25, R["kuro"][1])
    cv.vline(76, 17, 24, R["steel"][4])  # vertical bullbar guard
    cv.rect(73, 18, 74, 20, R["white"][6])
    cv.put(73, 21, R["orange"][4])
    cv.rect(62, 14, 64, 17, R["kuro"][0])  # armored side mirror
    cv.rect(3, 19, 5, 21, R["red"][4])
    cv.rect(2, 23, 5, 25, R["steel"][3])

    return finalize_side_windows_and_wheels(
        cv.im,
        windows=((50, 12, 62, 16),),
        wheels=((18, 24, 5, True, True), (60, 24, 5, True, True)),
        shadow_box=(5, 76, 26, 30),
        flip_x=True,
    )


GENERATORS = [
    ("mo2k-c19-taxi-orange-s", gen_taxi_orange_s),
    ("mo2k-c19-taxi-silver-s", gen_taxi_silver_s),
    ("mo2k-c19-taxi-black-s", gen_taxi_black_s),
    ("mo2k-c19-police-kr-s", gen_police_kr_s),
    ("mo2k-c19-police-suv-s", gen_police_suv_s),
    ("mo2k-c19-ambulance-119-s", gen_ambulance_119_s),
    ("mo2k-c19-ambulance-119-n", gen_ambulance_119_n),
    ("mo2k-c19-firetruck-119-s", gen_firetruck_119_s),
    ("mo2k-c19-tow-truck-yl-s", gen_tow_truck_yl_s),
    ("mo2k-c19-armored-bank-s", gen_armored_bank_s),
]


def build_preview_4x(items_meta: dict[str, dict], written: Sequence[tuple[str, Path]]) -> Path:
    """Render crisp true-4x (NEAREST) labeled QA contact sheet at preview_4x.png."""
    cols = 2
    rows = (len(written) + cols - 1) // cols
    cell_w, cell_h = 428, 244
    header_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "Modern Objects 2000 - c19_b03 (Taxis & Emergency Vehicles 10x, 4x True Nearest QA)",
        fill=(238, 242, 248, 255),
    )

    for idx, (item_id, png_path) in enumerate(written):
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        meta = items_meta[item_id]

        # Card frame & checkerboard stage
        st_x0, st_y0 = x0 + 10, y0 + 28
        st_x1, st_y1 = x0 + cell_w - 10, y0 + cell_h - 10
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], fill=(42, 47, 60, 255), outline=(74, 82, 102, 255))
        for cy in range(st_y0 + 1, st_y1, 16):
            for cx in range(st_x0 + 1, st_x1, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, st_x1 - 1), min(cy + 15, st_y1 - 1)],
                        fill=(49, 55, 70, 255),
                    )

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        uclass = meta.get("urbanClass", "-")
        label = f"{idx + 1:02d}. {item_id}  [{meta['w']}x{meta['h']}={w}x{h}px | {uclass}]"
        draw.text((x0 + 12, y0 + 8), label, fill=(228, 234, 245, 255))

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = st_x0 + ((st_x1 - st_x0) - im4.width) // 2
        py = st_y0 + ((st_y1 - st_y0) - im4.height) // 2
        # Subtle 16px-tile (64px at 4x) footprint grid behind sprite
        for gx in range(0, im4.width + 1, 64):
            draw.line([(px + gx, py), (px + gx, py + im4.height)], fill=(78, 88, 112, 255))
        for gy in range(0, im4.height + 1, 64):
            draw.line([(px, py + gy), (px + im4.width, py + gy)], fill=(78, 88, 112, 255))
        sheet.alpha_composite(im4, (px, py))

    out_path = BATCH_DIR / "preview_4x.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = {it["id"]: it for it in catalog["batches"]["c19_b03"]["items"]}
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    written: list[tuple[str, Path]] = []
    for item_id, fn in GENERATORS:
        meta = batch_items[item_id]
        expected_w, expected_h = meta["w"] * 16, meta["h"] * 16
        im = fn()
        assert im.size == (expected_w, expected_h), (
            f"{item_id}: expected {expected_w}x{expected_h}, got {im.size}"
        )
        out_png = PIECES_DIR / f"{item_id}.png"
        im.save(out_png)
        written.append((item_id, out_png))
        print(f"Wrote {out_png.name} ({im.width}x{im.height})")

    preview = build_preview_4x(batch_items, written)
    print(f"Wrote 4x QA preview -> {preview}")


if __name__ == "__main__":
    main()
