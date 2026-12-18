#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b01
(마츠리 먹거리 야타이 屋台 전반부 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Strict Class A 3/4 top-down orthographic (deep rectangular canopy top + noren header +
             warm bulb-lit shopkeeper-free interior + 7-8px 3/4 food counter plane + front apron + contact shadow).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-yatai-takoyaki", 4, 3, "A"),
    ("jp-j04-yatai-yakisoba", 4, 3, "A"),
    ("jp-j04-yatai-kakigori", 4, 3, "A"),
    ("jp-j04-yatai-ringoame", 4, 3, "A"),
    ("jp-j04-yatai-watagashi", 4, 3, "A"),
    ("jp-j04-yatai-okonomi", 4, 3, "A"),
    ("jp-j04-yatai-ikayaki", 4, 3, "A"),
    ("jp-j04-yatai-taiyaki", 4, 3, "A"),
    ("jp-j04-yatai-ramune-ice", 3, 3, "A"),
    ("jp-j04-yatai-yakitori", 4, 3, "A"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Shared Architectural Helpers for Japanese Matsuri Yatai (Class A 3/4)
# ---------------------------------------------------------------------------

def draw_yatai_ground_shadow(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Opaque top-left-lit cast ground contact shadow at bottom and right."""
    sh_dark = P["kuro"][0]
    sh_mid = P["asphalt"][1]
    # Main bottom shadow slab shifted +2px right
    cv.rect(x0 + 2, y_base + 1, x1 + 2, y_base + 2, sh_dark)
    cv.hline(x0 + 1, x1 + 1, y_base, sh_dark)
    # Right side drop shadow behind counter & post
    cv.rect(x1 + 1, y_base - 15, x1 + 2, y_base + 1, sh_mid)
    cv.vline(x1 + 1, y_base - 12, y_base + 1, sh_dark)


def draw_striped_canopy(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    stripe_a: list[tuple[int, int, int, int]],
    stripe_b: list[tuple[int, int, int, int]],
    stripe_w: int = 5,
    ridge_ramp: list[tuple[int, int, int, int]] | None = None,
    scallop: bool = True,
) -> None:
    """
    Strict rectangular 3/4 top-down canopy plane (zero trapezoid narrowing!).
    stripe_a, stripe_b: [outline_dark, shadow, mid, bright, highlight]
    """
    rr = ridge_ramp or P["wood"]
    # Outer vertical roof trim (strictly vertical left & right edges)
    for y in range(y0, y1 + 1):
        # Vertical shading gradient across the 3/4 sloped roof plane:
        # y0..y0+1 = top ridge, y0+2..y1-2 = main sunlit roof plane, y1-1 = bright front crease, y1 = front lip
        rel = y - y0
        span = max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            idx = ((x - x0) // stripe_w) % 2
            sr = stripe_a if idx == 0 else stripe_b
            in_seam = ((x - x0) % stripe_w == 0) and (x > x0)
            if y == y0:
                col = sr[0]
            elif y == y0 + 1:
                col = sr[2] if not in_seam else sr[1]
            elif y == y1 - 1:
                col = sr[4] if not in_seam else sr[3]
            elif y == y1:
                col = sr[1]
            else:
                if rel < span * 0.45:
                    col = sr[3] if not in_seam else sr[2]
                elif rel < span * 0.8:
                    col = sr[2] if not in_seam else sr[1]
                else:
                    col = sr[3]
                # Subtle top-left highlight speckle along canvas ribs
                if rel == 3 and ((x - x0) % stripe_w in (1, 2)):
                    col = sr[4]
            cv.set(x, y, col)

    # Left and right vertical bounding outlines in material ramp dark
    cv.vline(x0, y0, y1, stripe_a[0])
    cv.vline(x1, y0, y1, stripe_a[0])

    # Ridge pole & corner brackets on top of canopy (y0..y0+2)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, rr[4])
    cv.hline(x0 + 1, x1 - 1, y0, rr[1])
    for bx in (x0 + 2, (x0 + x1) // 2, x1 - 2):
        cv.rect(bx - 1, y0, bx, y0 + 2, P["steel"][3])
        cv.set(bx - 1, y0 + 1, P["steel"][5])

    # Optional front valance scallop/fringe at y1 + 1..y1 + 2
    if scallop:
        vy = y1 + 1
        for x in range(x0 + 1, x1):
            idx = ((x - x0) // stripe_w) % 2
            sr = stripe_a if idx == 0 else stripe_b
            cv.set(x, vy, sr[2])
            if (x - x0) % stripe_w not in (0, stripe_w - 1):
                cv.set(x, vy + 1, sr[1])
        cv.set(x0, vy, stripe_a[0])
        cv.set(x1, vy, stripe_a[0])


def draw_yatai_frame_and_interior(
    cv: Canvas,
    x0: int,
    x1: int,
    y_interior_top: int,
    y_counter_top: int,
    wood_ramp: list[tuple[int, int, int, int]],
    back_tone: str = "warm",
    bulb_xs: list[int] | None = None,
    menu_xs: list[int] | None = None,
) -> None:
    """
    Open shopkeeper-free yatai interior between canopy/noren and counter top.
    Shows dark depth, glowing bare filament bulbs, menu strips, and back shelf!
    """
    ix0 = x0 + 3
    ix1 = x1 - 3

    # Deep interior backdrop (no NPC!)
    bg_dark = P["darkwood"][1] if back_tone == "warm" else P["ink"][0]
    bg_mid = P["darkwood"][2] if back_tone == "warm" else P["navy"][0]
    bg_shelf = P["wood"][2] if back_tone == "warm" else P["steel"][2]

    cv.rect(ix0, y_interior_top, ix1, y_counter_top - 1, bg_dark)
    # Upper eave shadow band
    cv.hline(ix0, ix1, y_interior_top, P["kuro"][0])
    # Warm ambient middle band
    cv.rect(ix0 + 1, y_interior_top + 3, ix1 - 1, y_counter_top - 3, bg_mid)

    # Back prep shelf horizontal rail (empty center gap left clean so an NPC placed behind reads naturally)
    sy = y_counter_top - 4
    cv.hline(ix0 + 1, ix0 + 13, sy, bg_shelf)
    cv.hline(ix0 + 1, ix0 + 13, sy + 1, P["darkwood"][0])
    cv.hline(ix1 - 13, ix1 - 1, sy, bg_shelf)
    cv.hline(ix1 - 13, ix1 - 1, sy + 1, P["darkwood"][0])

    # Vertical paper menu strips (短冊品書き) hung on left/right back posts
    if menu_xs is None:
        menu_xs = [ix0 + 2, ix0 + 6, ix1 - 7, ix1 - 3]
    for mi, mx in enumerate(menu_xs):
        paper_c = P["cream"][5] if mi % 2 == 0 else P["white"][5]
        ink_c = P["red"][2] if mi == 0 else P["ink"][1]
        my0 = y_interior_top + 2
        my1 = min(y_counter_top - 5, my0 + 6)
        cv.rect(mx, my0, mx + 2, my1, paper_c)
        cv.vline(mx + 1, my0 + 1, my1 - 1, ink_c)
        cv.set(mx + 1, my0 + 3, paper_c)

    # Glowing bare filament bulbs hanging under the noren
    if bulb_xs is None:
        span = ix1 - ix0
        bulb_xs = [ix0 + span // 4, ix0 + span // 2, ix0 + (span * 3) // 4]
    for bx in bulb_xs:
        by = y_interior_top + 2
        # Warm halo glow pixels (opaque warm palette ramp, zero alpha blending!)
        for dx, dy in ((-1, 0), (1, 0), (0, 1), (-1, 1), (1, 1)):
            cv.set(bx + dx, by + dy, P["orange"][3] if back_tone == "warm" else P["yellow"][2])
        cv.set(bx, by - 1, P["kuro"][2])  # socket
        cv.set(bx, by, P["yellow"][5])      # bright filament core
        cv.set(bx, by + 1, P["yellow"][4])  # lower bulb tip

    # Sturdy left & right timber posts supporting the canopy
    for px0 in (x0 + 1, x1 - 2):
        cv.vline(px0, y_interior_top - 2, y_counter_top + 15, wood_ramp[1])
        cv.vline(px0 + 1, y_interior_top - 2, y_counter_top + 15, wood_ramp[4])
    cv.vline(x0, y_interior_top - 2, y_counter_top + 15, wood_ramp[0])
    cv.vline(x1, y_interior_top - 2, y_counter_top + 15, wood_ramp[0])


def draw_noren(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    h: int,
    cloth_ramp: list[tuple[int, int, int, int]],
    panels: int = 4,
    border_bottom: tuple[int, int, int, int] | None = None,
) -> list[tuple[int, int]]:
    """
    Draws a split Japanese noren curtain across x0..x1 at y0..y0+h-1.
    Returns list of (panel_x0, panel_x1) for motif stamping.
    """
    total_w = x1 - x0 + 1
    pw = total_w // panels
    bounds: list[tuple[int, int]] = []
    # Rod at top
    cv.hline(x0, x1, y0, P["wood"][4])
    for i in range(panels):
        px0 = x0 + i * pw
        px1 = (x1 if i == panels - 1 else px0 + pw - 2)
        bounds.append((px0, px1))
        for y in range(y0 + 1, y0 + h):
            for x in range(px0, px1 + 1):
                if y == y0 + 1:
                    c = cloth_ramp[1]
                elif y == y0 + h - 1:
                    c = border_bottom if border_bottom else cloth_ramp[2]
                else:
                    c = cloth_ramp[3] if (x - px0) < (px1 - px0) * 0.7 else cloth_ramp[2]
                cv.set(x, y, c)
        # Slit shadow between panels
        if px1 < x1:
            cv.vline(px1 + 1, y0 + 1, y0 + h - 2, P["kuro"][0])
    return bounds


def draw_hanging_chochin(
    cv: Canvas,
    cx: int,
    y_top: int,
    body_c1: tuple[int, int, int, int],
    body_c2: tuple[int, int, int, int],
    stripe_c: tuple[int, int, int, int],
) -> None:
    """5x7 festival paper chochin lantern hanging at corner eave."""
    k = P["kuro"][1]
    cv.hline(cx - 1, cx + 1, y_top, k)  # top cap
    for dy, hw in enumerate((2, 2, 2, 2, 2)):
        yy = y_top + 1 + dy
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                c = stripe_c if dy in (1, 3) else body_c2
            elif dx <= 0:
                c = P["yellow"][5] if dy == 2 and dx == 0 else body_c1
            else:
                c = stripe_c if dy in (1, 3) else body_c2
            cv.set(cx + dx, yy, c)
    cv.hline(cx - 1, cx + 1, y_top + 6, k)  # bottom cap
    cv.set(cx, y_top + 7, P["yellow"][3])   # tassel


def draw_counter_box(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    top_depth: int,
    y_bottom: int,
    top_ramp: list[tuple[int, int, int, int]],
    skirt_style: str,
    skirt_a: list[tuple[int, int, int, int]],
    skirt_b: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """
    Class A counter structure:
    - y_top .. y_top + top_depth - 1: 7-8px flat 3/4 horizontal counter plane
    - y_top + top_depth: 1px crisp front edge highlight
    - y_top + top_depth + 1: 1px under-lip eave shadow
    - y_top + top_depth + 2 .. y_bottom - 2: vertical front apron/skirt
    - y_bottom - 1 .. y_bottom: timber base skids/feet
    """
    y_edge = y_top + top_depth
    # 3/4 horizontal top plane
    cv.rect(x0 + 1, y_top, x1 - 1, y_edge - 1, top_ramp[4])
    cv.hline(x0 + 1, x1 - 1, y_top, top_ramp[2])          # rear counter lip against interior
    cv.hline(x0 + 1, x1 - 1, y_top + 1, top_ramp[3])
    cv.hline(x0 + 1, x1 - 1, y_edge - 1, top_ramp[5])
    # 1px crisp front edge + 1px eave shadow
    cv.hline(x0, x1, y_edge, top_ramp[6] if len(top_ramp) > 6 else top_ramp[5])
    cv.hline(x0 + 1, x1 - 1, y_edge + 1, skirt_a[0])

    # Vertical side borders
    cv.vline(x0, y_top, y_bottom, top_ramp[0])
    cv.vline(x1, y_top, y_bottom, top_ramp[0])

    ys0 = y_edge + 2
    ys1 = y_bottom - 2

    if skirt_style == "pleated_cloth":
        for y in range(ys0, ys1 + 1):
            for x in range(x0 + 1, x1):
                fold = (x - x0) % 4
                if y == ys1:
                    c = skirt_a[1]
                elif fold == 0:
                    c = skirt_a[1]
                elif fold == 1:
                    c = skirt_a[3]
                elif fold == 2:
                    c = skirt_a[4] if y < ys0 + 3 else skirt_a[3]
                else:
                    c = skirt_a[2]
                cv.set(x, y, c)
    elif skirt_style == "kohaku_stripes" and skirt_b is not None:
        for y in range(ys0, ys1 + 1):
            for x in range(x0 + 1, x1):
                band = ((x - x0 - 1) // 4) % 2
                sr = skirt_a if band == 0 else skirt_b
                seam = ((x - x0 - 1) % 4 == 0)
                if y == ys1:
                    c = sr[1]
                elif seam:
                    c = sr[2]
                else:
                    c = sr[4] if y < ys0 + 4 else sr[3]
                cv.set(x, y, c)
    elif skirt_style == "wood_slats":
        for y in range(ys0, ys1 + 1):
            for x in range(x0 + 1, x1):
                slat = (x - x0 - 1) % 3
                if y in (ys0, ys1):
                    c = skirt_a[2]
                elif slat == 0:
                    c = skirt_a[1]
                elif slat == 1:
                    c = skirt_a[4]
                else:
                    c = skirt_a[3]
                cv.set(x, y, c)
        # Horizontal timber batten across middle
        ym = (ys0 + ys1) // 2
        cv.hline(x0 + 2, x1 - 2, ym, skirt_a[2])
        cv.hline(x0 + 2, x1 - 2, ym + 1, skirt_a[1])

    # Bottom wooden skids / sturdy feet
    cv.hline(x0 + 1, x1 - 1, y_bottom - 1, P["darkwood"][1])
    for fx in (x0 + 2, x0 + 16, x1 - 19, x1 - 5):
        if fx + 3 < x1:
            cv.rect(fx, y_bottom - 1, fx + 3, y_bottom, P["wood"][2])
            cv.hline(fx, fx + 2, y_bottom - 1, P["wood"][4])


# ---------------------------------------------------------------------------
# 1. jp-j04-yatai-takoyaki (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_takoyaki() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Red-and-white striped canopy (11px deep 3/4 roof plane y=1..11)
    red_r = [P["red"][0], P["red"][1], P["red"][2], P["red"][3], P["red"][4]]
    wht_r = [P["white"][1], P["white"][2], P["white"][4], P["white"][5], P["white"][6]]
    draw_striped_canopy(cv, x0, x1, 1, 11, red_r, wht_r, stripe_w=5, ridge_ramp=P["wood"])

    # Open warm interior (y=18..26)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["wood"], back_tone="warm", bulb_xs=[16, 31, 46])
    # Back shelf props: white batter pitcher & stacked wooden boat trays
    cv.rect(10, 20, 13, 23, P["white"][5])
    cv.set(14, 21, P["white"][4])  # handle
    cv.rect(49, 21, 54, 23, P["cedar"][5])
    cv.hline(49, 54, 22, P["cedar"][3])

    # Crimson split noren (y=12..18) with white 'たこ' & octopus emblem
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["maple"], panels=4, border_bottom=P["white"][5])
    # Panel 0: octopus icon, Panel 1: 'た', Panel 2: 'こ', Panel 3: octopus icon
    octo_map = {"W": P["white"][6], "R": P["red"][4]}
    cv.bitmap(panels[0][0] + 3, 14, [".WWW.", "WRWRW", "W.W.W"], octo_map)
    cv.bitmap(panels[1][0] + 3, 14, ["WWW..", ".W.WW", ".W.WW"], octo_map)  # た
    cv.bitmap(panels[2][0] + 3, 14, [".WWW.", ".....", ".WWW."], octo_map)  # こ
    cv.bitmap(panels[3][0] + 3, 14, [".WWW.", "WRWRW", "W.W.W"], octo_map)

    # Hanging corner chochin lanterns
    draw_hanging_chochin(cv, x0 + 3, 13, P["red"][3], P["red"][2], P["white"][5])
    draw_hanging_chochin(cv, x1 - 3, 13, P["red"][3], P["red"][2], P["white"][5])

    # Counter structure (y=27..45, 7px top plane y=27..33)
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["cedar"], "pleated_cloth", P["red"])
    # Festive white wave & red octopus medallion on front cloth skirt
    cv.hline(x0 + 3, x1 - 3, 37, P["white"][5])
    for wx in range(x0 + 4, x1 - 4, 4):
        cv.set(wx, 38, P["white"][4])
    cv.rect(27, 38, 35, 42, P["white"][5])
    cv.bitmap(29, 39, [".RRR.", "RWRWR", "R.R.R"], {"R": P["red"][3], "W": P["white"][6]})

    # On Counter: Wide 2-bay black cast-iron dimpled takoyaki griddle (x=14..42, y=27..33)
    cv.rect(14, 27, 42, 33, P["kuro"][1])
    cv.frame(14, 27, 42, 33, P["kuro"][3])
    cv.vline(28, 27, 33, P["kuro"][2])
    # Sizzling golden octopus balls in rows (2x2px plump spheres with sauce & aonori)
    for gy in (28, 31):
        for gx in range(16, 41, 3):
            if gx == 28:
                continue
            cv.set(gx, gy, P["yellow"][4])
            cv.set(gx + 1, gy, P["orange"][4])
            cv.set(gx, gy + 1, P["wood"][3])       # glossy brown takoyaki sauce top/side
            cv.set(gx + 1, gy + 1, P["yellow"][3])
            if (gx + gy) % 2 == 0:
                cv.set(gx, gy, P["foliage"][4])    # green aonori fleck

    # Left counter: stacked wooden fune boat trays with finished takoyaki
    cv.rect(6, 29, 12, 32, P["cedar"][5])
    cv.hline(6, 12, 32, P["cedar"][3])
    for tx in (7, 9, 11):
        cv.set(tx, 30, P["orange"][4])
        cv.set(tx, 29, P["wood"][2])

    # Right counter: red pickled ginger pot, brown sauce bottle, mayo bottle
    cv.rect(45, 29, 48, 32, P["red"][3])
    cv.hline(45, 48, 29, P["red"][4])
    cv.rect(50, 27, 52, 32, P["wood"][2])
    cv.set(51, 26, P["red"][4])
    cv.rect(54, 27, 56, 32, P["cream"][6])
    cv.set(55, 26, P["yellow"][4])

    cv.save("jp-j04-yatai-takoyaki")


# ---------------------------------------------------------------------------
# 2. jp-j04-yatai-yakisoba (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_yakisoba() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Navy-and-white striped awning
    nav_r = [P["navy"][0], P["navy"][1], P["navy"][2], P["navy"][3], P["navy"][4]]
    wht_r = [P["coolwhite"][1], P["coolwhite"][2], P["coolwhite"][3], P["coolwhite"][4], P["coolwhite"][5]]
    draw_striped_canopy(cv, x0, x1, 1, 11, nav_r, wht_r, stripe_w=6, ridge_ramp=P["darkwood"])

    # Warm bulb-lit interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["darkwood"], back_tone="warm", bulb_xs=[17, 31, 45])
    # Back shelves: cabbage heads & noodle crates
    cv.rect(9, 20, 12, 22, P["foliage"][5])
    cv.rect(13, 20, 15, 22, P["foliage"][4])
    cv.rect(48, 20, 53, 22, P["yellow"][3])

    # Navy & gold split noren
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["navy"], panels=4, border_bottom=P["yellow"][4])
    ymap = {"W": P["white"][6], "Y": P["yellow"][4]}
    for i, (px0, _) in enumerate(panels):
        glyphs = [
            ["W.W", "WWW", ".W."],  # や
            ["WWW", ".W.", "WW."],  # き
            ["WW.", ".W.", ".WW"],  # そ
            ["W.W", "WWW", "W.W"],  # ば
        ]
        cv.bitmap(px0 + 4, 14, glyphs[i], ymap)

    draw_hanging_chochin(cv, x0 + 3, 13, P["yellow"][4], P["orange"][3], P["navy"][2])
    draw_hanging_chochin(cv, x1 - 3, 13, P["yellow"][4], P["orange"][3], P["navy"][2])

    # Counter structure (7px top plane y=27..33, navy & yellow festival apron)
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["wood"], "pleated_cloth", P["navy"])
    cv.rect(x0 + 3, 37, x1 - 3, 38, P["yellow"][4])
    cv.rect(24, 39, 38, 43, P["cream"][5])
    cv.bitmap(26, 40, ["R.RR.R.RR", "RR.R.RR.R"], {"R": P["red"][2]})

    # Wide flat dark-iron teppan grill (x=15..44, y=27..33)
    cv.rect(15, 27, 44, 33, P["kuro"][1])
    cv.hline(15, 44, 27, P["steel"][4])   # stainless splash guard rim
    cv.vline(15, 27, 33, P["steel"][3])
    cv.vline(44, 27, 33, P["steel"][3])
    cv.hline(15, 44, 33, P["kuro"][3])

    # Heaped sizzling golden-brown yakisoba noodle mound (x=18..38, y=28..32)
    noodle_cols = [P["cha"][3], P["cha"][4], P["cha"][5], P["orange"][3]]
    for ny in range(28, 33):
        for nx in range(18, 39):
            if (ny == 28 and (nx < 20 or nx > 36)):
                continue
            c = noodle_cols[(nx * 3 + ny * 5) % len(noodle_cols)]
            cv.set(nx, ny, c)
    # Green cabbage bits & red pickled ginger garnish on top of noodles
    for cx, cy in ((21, 29), (26, 30), (31, 29), (35, 31), (24, 31)):
        cv.set(cx, cy, P["foliage"][5])
    for rx, ry in ((27, 29), (28, 29), (33, 30)):
        cv.set(rx, ry, P["red"][3])
    # Metal teppan spatulas resting at right of teppan
    cv.rect(40, 29, 42, 31, P["steel"][5])
    cv.set(41, 32, P["wood"][3])

    # Rising pale steam wisps above sizzling noodles
    for sx, sy in ((23, 24), (24, 22), (30, 25), (31, 23), (35, 24)):
        cv.set(sx, sy, P["coolwhite"][4])

    # Left counter: stacked clear/white plastic takeout packs banded in yellow/brown
    for py_off in (31, 29, 27):
        cv.rect(6, py_off, 12, py_off + 2, P["coolwhite"][4])
        cv.hline(7, 11, py_off + 1, P["cha"][4])
        cv.vline(9, py_off, py_off + 2, P["red"][3])  # rubber band / ginger dot

    # Right counter: bright crimson beni-shoga ginger jar & dark yakisoba sauce bottles
    cv.rect(46, 28, 50, 32, P["red"][3])
    cv.rect(47, 29, 49, 31, P["red"][4])
    cv.hline(46, 50, 28, P["steel"][5])  # jar lid
    cv.rect(52, 27, 54, 32, P["darkwood"][2])
    cv.set(53, 26, P["orange"][4])
    cv.rect(55, 28, 57, 32, P["wood"][3])
    cv.set(56, 27, P["yellow"][4])

    cv.save("jp-j04-yatai-yakisoba")


# ---------------------------------------------------------------------------
# 3. jp-j04-yatai-kakigori (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_kakigori() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Refreshing sky-blue and crisp-white striped canopy
    blu_r = [P["blue"][0], P["blue"][2], P["blue"][3], P["blue"][4], P["blue"][5]]
    wht_r = [P["coolwhite"][1], P["coolwhite"][2], P["coolwhite"][4], P["coolwhite"][5], P["white"][6]]
    draw_striped_canopy(cv, x0, x1, 1, 11, blu_r, wht_r, stripe_w=5, ridge_ramp=P["coolwhite"])

    # Cool bright summer interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["cedar"], back_tone="cool", bulb_xs=[16, 31, 46])
    # Ice blocks gleaming on back shelf
    cv.rect(47, 20, 53, 23, P["glass"][5])
    cv.hline(47, 53, 20, P["white"][6])

    # White & blue wave pennant banners across header + iconic '氷' (ice) hanging flag on left post
    panels = draw_noren(cv, x0 + 5, x1 - 5, 12, 6, P["white"], panels=4, border_bottom=P["blue"][4])
    for px0, px1 in panels:
        # Blue wave motif at bottom of each white noren panel
        for wx in range(px0, px1 + 1):
            cv.set(wx, 16, P["blue"][4] if (wx % 2 == 0) else P["blue"][5])
        cv.bitmap(px0 + 4, 14, [".B.B.", "BBBBB"], {"B": P["glass"][4]})

    # Hanging classic '氷' vertical flag banner on left side (x=4..11, y=14..25)
    cv.rect(4, 14, 11, 25, P["white"][6])
    cv.frame(4, 14, 11, 25, P["blue"][3])
    # Blue waves at bottom of flag
    cv.hline(5, 10, 23, P["blue"][4])
    cv.hline(5, 10, 24, P["blue"][5])
    # Bold crimson '氷' kanji
    koori_map = {"R": P["red"][3]}
    cv.bitmap(5, 16, [
        "..R...",
        "R.R.RR",
        ".RRR..",
        "R.R.R.",
        "..R..R",
    ], koori_map)

    # Right eave blue-white cool lantern
    draw_hanging_chochin(cv, x1 - 3, 13, P["white"][6], P["coolwhite"][4], P["blue"][3])

    # Counter box: crisp white wood top + blue wave pleated cloth skirt
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["coolwhite"], "pleated_cloth", P["blue"])
    # White & cyan wave crest across counter skirt
    for wx in range(x0 + 3, x1 - 2):
        wy = 38 + ((wx // 2) % 2)
        cv.set(wx, wy, P["white"][6])
        cv.set(wx, wy + 1, P["glass"][5])

    # Center-left on Counter: Vintage blue cast-iron hand-cranked ice shaver machine (x=16..26, y=20..32)
    cv.rect(18, 29, 25, 32, P["blue"][2])          # sturdy base
    cv.rect(19, 25, 24, 28, P["glass"][6])         # clear ice block chamber
    cv.frame(18, 24, 25, 29, P["blue"][3])         # blue cast-iron frame arch
    cv.rect(19, 21, 24, 23, P["blue"][4])          # top gear housing
    cv.vline(21, 19, 21, P["steel"][5])            # top pressure screw
    # Silver spoked handwheel on right side of machine
    cv.rect(26, 22, 27, 27, P["steel"][5])
    cv.set(28, 24, P["wood"][4])                   # crank handle
    # Fresh bowl of fluffy snow-white shaved ice with red strawberry crown underneath
    cv.rect(20, 30, 23, 31, P["white"][6])
    cv.hline(20, 23, 29, P["red"][4])

    # Center-right on Counter: Rainbow glass syrup bottles (red, melon green, blue Hawaii, lemon yellow)
    syrups = [
        (31, P["red"][3], P["red"][4]),
        (35, P["green"][3], P["green"][4]),
        (39, P["blue"][3], P["blue"][4]),
        (43, P["yellow"][3], P["yellow"][4]),
    ]
    for sx, c_dark, c_bright in syrups:
        cv.rect(sx, 28, sx + 2, 32, c_dark)
        cv.vline(sx + 1, 28, 31, c_bright)
        cv.hline(sx, sx + 2, 27, P["glass"][6])    # glass shoulder
        cv.set(sx + 1, 26, P["white"][6])          # pour spout

    # Right end: Stacked white cups & tall fluffy rainbow kakigori cone with spoon straw
    cv.rect(48, 28, 50, 32, P["white"][5])
    cv.hline(48, 50, 30, P["blue"][4])
    cv.rect(52, 30, 55, 32, P["white"][5])         # flared cup
    cv.hline(52, 55, 29, P["white"][6])            # snow base
    cv.hline(52, 55, 28, P["glass"][5])            # blue Hawaii layer
    cv.hline(53, 54, 27, P["red"][4])              # strawberry peak
    cv.set(55, 26, P["yellow"][4])                 # spoon straw

    cv.save("jp-j04-yatai-kakigori")


# ---------------------------------------------------------------------------
# 4. jp-j04-yatai-ringoame (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_ringoame() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Sweet pink-and-white striped canopy
    pnk_r = [P["pink"][0], P["pink"][1], P["pink"][2], P["pink"][3], P["pink"][4]]
    wht_r = [P["white"][1], P["white"][2], P["white"][4], P["white"][5], P["white"][6]]
    draw_striped_canopy(cv, x0, x1, 1, 11, pnk_r, wht_r, stripe_w=5, ridge_ramp=P["cedar"])

    # Warm glowing interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["cedar"], back_tone="warm", bulb_xs=[16, 31, 46])
    # Copper candy-glaze pot on back shelf
    cv.rect(48, 20, 53, 23, P["orange"][3])
    cv.hline(48, 53, 20, P["yellow"][4])

    # Sweet pink/crimson noren with apple & banana icons
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["pink"], panels=4, border_bottom=P["cream"][6])
    amap = {"R": P["red"][3], "G": P["green"][4], "Y": P["yellow"][4], "W": P["white"][6]}
    cv.bitmap(panels[0][0] + 4, 13, [".G.", "RRR", "RWR"], amap)
    cv.bitmap(panels[1][0] + 4, 14, ["WW.", "W.W", "WW."], amap)
    cv.bitmap(panels[2][0] + 4, 14, ["WWW", ".W.", ".WW"], amap)
    cv.bitmap(panels[3][0] + 4, 13, ["..Y", ".YY", "YY."], amap)

    draw_hanging_chochin(cv, x0 + 3, 13, P["pink"][4], P["pink"][3], P["white"][6])
    draw_hanging_chochin(cv, x1 - 3, 13, P["pink"][4], P["pink"][3], P["white"][6])

    # Counter structure: cream top + pink & cream kohaku striped apron
    crm_r = [P["cream"][0], P["cream"][2], P["cream"][4], P["cream"][5], P["cream"][6]]
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["cream"], "kohaku_stripes", pnk_r, crm_r)

    # Left & center of Counter: Tiered rack of glossy crimson candied apples (りんご飴) on sticks!
    cv.rect(7, 29, 34, 32, P["cream"][4])
    cv.frame(7, 29, 34, 32, P["cedar"][3])
    back_apples = [(9, 25), (15, 25), (21, 25), (27, 25)]
    front_apples = [(11, 28), (17, 28), (23, 28), (29, 28)]
    for ax, ay in back_apples:
        cv.vline(ax + 1, ay - 2, ay, P["cream"][5])      # bamboo stick
        cv.rect(ax, ay, ax + 3, ay + 2, P["red"][3])     # plump candy apple globe
        cv.set(ax + 3, ay + 2, P["red"][1])
        cv.set(ax, ay, P["white"][6])                    # glossy candy highlight
        cv.set(ax + 1, ay, P["red"][4])
    for ax, ay in front_apples:
        cv.vline(ax + 1, ay - 2, ay, P["cream"][6])
        cv.rect(ax, ay, ax + 3, ay + 2, P["red"][3])
        cv.vline(ax + 3, ay + 1, ay + 2, P["red"][1])
        cv.set(ax + 1, ay, P["red"][4])
        cv.set(ax, ay, P["white"][6])                    # crisp specular gloss dot!

    # Right of Counter: Pastel display stand of chocolate-covered bananas on sticks with colorful sprinkles!
    cv.rect(36, 29, 56, 32, P["pink"][4])
    cv.frame(36, 29, 56, 32, P["pink"][2])
    sprinkles = [P["pink"][4], P["yellow"][4], P["glass"][5], P["green"][4]]
    for bi, bx in enumerate(range(38, 55, 4)):
        cv.vline(bx + 1, 30, 32, P["cedar"][5])          # stick below banana
        cv.rect(bx, 25, bx + 2, 29, P["darkwood"][2])    # rich chocolate coating
        cv.vline(bx, 25, 29, P["wood"][2])
        cv.set(bx + 1, 24, P["darkwood"][3])             # rounded banana tip
        # Colorful pastel sprinkles & icing drizzle
        cv.set(bx, 26, sprinkles[bi % 4])
        cv.set(bx + 1, 27, sprinkles[(bi + 1) % 4])
        cv.set(bx + 1, 25, sprinkles[(bi + 2) % 4])

    cv.save("jp-j04-yatai-ringoame")


# ---------------------------------------------------------------------------
# 5. jp-j04-yatai-watagashi (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_watagashi() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Whimsical pastel sky-blue and cotton-candy pink striped canopy
    sky_r = [P["blue"][1], P["blue"][2], P["blue"][3], P["blue"][4], P["blue"][5]]
    pnk_r = [P["pink"][1], P["pink"][2], P["pink"][3], P["pink"][4], P["pink"][5]]
    draw_striped_canopy(cv, x0, x1, 1, 11, sky_r, pnk_r, stripe_w=5, ridge_ramp=P["coolwhite"])

    # Warm whimsical interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["cedar"], back_tone="warm", bulb_xs=[20, 32, 44])

    # Pastel cream & pink noren header (y=12..16) with cute 'わた' motif on center panel
    w_panels = draw_noren(cv, x0 + 6, x1 - 6, 12, 5, P["cream"], panels=3, border_bottom=P["pink"][4])
    cv.bitmap(
        w_panels[1][0] + 3,
        13,
        ["P.PP..B.BB", "PPP...BBB."],
        {"P": P["pink"][3], "B": P["blue"][3]},
    )

    # Iconic hanging rows of puffy colorful character-printed cotton candy bags!
    # Hung along upper bar & side racks (left cluster x=5..21, right cluster x=41..57)
    bag_specs = [
        (6, 14, P["pink"][5], P["pink"][3], P["red"][3]),
        (12, 14, P["yellow"][5], P["yellow"][4], P["orange"][3]),
        (18, 14, P["blue"][5], P["glass"][5], P["blue"][3]),
        (41, 14, P["pink"][5], P["pink"][3], P["red"][3]),
        (47, 14, P["green"][5], P["green"][4], P["red"][3]),
        (53, 14, P["yellow"][5], P["yellow"][4], P["blue"][3]),
        # Lower side vertical hanging bags
        (6, 22, P["blue"][5], P["glass"][5], P["red"][3]),
        (53, 22, P["pink"][5], P["pink"][4], P["yellow"][4]),
    ]
    for bx, by, puff_hi, puff_mid, accent in bag_specs:
        cv.set(bx + 2, by, P["red"][3])                  # red tie ribbon knot
        cv.hline(bx + 1, bx + 3, by - 1, P["white"][6])  # flared bag top ear
        # Puffy cotton-candy bag body (5x6)
        cv.rect(bx, by + 1, bx + 4, by + 6, puff_hi)
        cv.frame(bx, by + 1, bx + 4, by + 6, puff_mid)
        cv.set(bx, by + 1, P["white"][6])                # plastic bag sheen
        # Cute character face print on bag! (eyes + cheek/mouth accent)
        cv.set(bx + 1, by + 3, P["ink"][1])
        cv.set(bx + 3, by + 3, P["ink"][1])
        cv.set(bx + 2, by + 4, accent)

    # Counter structure: clean light-steel/white top + pastel sky-blue & pink striped front skirt
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["coolwhite"], "kohaku_stripes", sky_r, pnk_r)

    # Center of Counter: Round stainless-steel cotton-candy spinning drum basin (x=23..39, y=26..33)
    # 3/4 elliptical metal pan with fluffy pink & white spun sugar cloud inside!
    cv.rect(24, 27, 38, 32, P["steel"][4])
    cv.hline(25, 37, 26, P["steel"][5])
    cv.hline(25, 37, 33, P["steel"][2])
    cv.vline(23, 28, 31, P["steel"][3])
    cv.vline(39, 28, 31, P["steel"][2])
    # Inner spinning basin & fluffy pink sugar cloud + center spinner head
    cv.rect(26, 27, 36, 30, P["pink"][5])
    cv.hline(27, 35, 28, P["white"][6])
    cv.rect(30, 28, 32, 29, P["steel"][2])  # brass/steel spinner head
    cv.set(31, 28, P["orange"][4])
    # Control switch box under front of basin
    cv.rect(28, 31, 34, 32, P["steel"][3])
    cv.set(29, 31, P["red"][4])
    cv.set(31, 31, P["green"][4])

    # Sugar canisters & wooden sticks jar next to drum
    cv.rect(14, 28, 17, 32, P["pink"][4])
    cv.hline(14, 17, 28, P["white"][6])
    cv.rect(19, 28, 21, 32, P["blue"][4])
    cv.hline(19, 21, 28, P["white"][6])
    cv.rect(42, 28, 45, 32, P["cedar"][4])
    cv.hline(42, 45, 27, P["cream"][6])     # bundle of bamboo sticks

    cv.save("jp-j04-yatai-watagashi")


# ---------------------------------------------------------------------------
# 6. jp-j04-yatai-okonomi (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_okonomi() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Warm vermilion and cream striped festival canopy
    vrm_r = [P["aka"][1], P["aka"][2], P["aka"][4], P["aka"][5], P["orange"][4]]
    crm_r = [P["cream"][1], P["cream"][2], P["cream"][4], P["cream"][5], P["cream"][6]]
    draw_striped_canopy(cv, x0, x1, 1, 11, vrm_r, crm_r, stripe_w=6, ridge_ramp=P["wood"])

    # Extra-warm amber-lit interior with 4 glowing bulbs (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["wood"], back_tone="warm", bulb_xs=[14, 25, 37, 48])
    # Batter bowls on back shelf
    cv.rect(9, 21, 12, 22, P["steel"][5])
    cv.rect(50, 21, 53, 22, P["cream"][5])

    # Vermilion split noren reading 'お好み' motif
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["brick"], panels=4, border_bottom=P["cream"][5])
    omap = {"W": P["cream"][6], "Y": P["yellow"][4]}
    glyphs = [
        ["WWW", ".W.", "WWY"],  # お
        ["W.W", "WWW", "W.W"],  # 好
        ["WW.", ".WW", "W.W"],  # み
        [".Y.", "YYY", ".Y."],  # crest
    ]
    for i, (px0, _) in enumerate(panels):
        cv.bitmap(px0 + 4, 14, glyphs[i], omap)

    draw_hanging_chochin(cv, x0 + 3, 13, P["orange"][4], P["red"][3], P["cream"][6])
    draw_hanging_chochin(cv, x1 - 3, 13, P["orange"][4], P["red"][3], P["cream"][6])

    # Counter structure: warm wood top + traditional wooden lattice/slat counter base with vermilion banner
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["cedar"], "wood_slats", P["wood"])
    cv.rect(18, 37, 44, 42, P["brick"][3])
    cv.frame(18, 37, 44, 42, P["cream"][5])
    cv.bitmap(22, 39, ["WW.W.W.WW.W.W.WW", "W.WW.W.W.WW.W..W"], {"W": P["cream"][6]})

    # Wide sizzling black-iron griddle across counter (x=12..47, y=27..33)
    cv.rect(12, 27, 47, 33, P["kuro"][1])
    cv.frame(12, 27, 47, 33, P["kuro"][3])

    # 4 plump round okonomiyaki savory pancakes with glossy brown sauce & mayonnaise crisscross lattice!
    for px in (15, 23, 31, 39):
        # Golden batter rim (5x4 oval)
        cv.rect(px, 28, px + 5, 31, P["yellow"][4])
        cv.set(px, 28, P["kuro"][1])
        cv.set(px + 5, 28, P["kuro"][1])
        cv.set(px, 31, P["orange"][3])
        cv.set(px + 5, 31, P["orange"][3])
        # Glossy brown okonomi sauce layer
        cv.rect(px + 1, 28, px + 4, 30, P["wood"][2])
        # Crisscross cream-white mayonnaise stripes + green aonori dot!
        cv.set(px + 1, 29, P["cream"][6])
        cv.set(px + 3, 29, P["cream"][6])
        cv.set(px + 2, 30, P["cream"][6])
        cv.set(px + 4, 30, P["cream"][6])
        cv.set(px + 2, 28, P["foliage"][4])

    # Pair of silver kote spatulas on griddle edge & stacked batter bowl on left
    cv.rect(44, 28, 46, 30, P["steel"][5])
    cv.set(45, 31, P["wood"][4])
    cv.rect(6, 28, 10, 32, P["steel"][4])
    cv.hline(7, 9, 29, P["cream"][5])

    # Right counter: mayo & okonomi sauce squeeze bottles + bonito flakes box
    cv.rect(49, 27, 51, 32, P["cream"][6])
    cv.set(50, 26, P["red"][3])
    cv.rect(53, 27, 55, 32, P["wood"][2])
    cv.set(54, 26, P["orange"][4])

    cv.save("jp-j04-yatai-okonomi")


# ---------------------------------------------------------------------------
# 7. jp-j04-yatai-ikayaki (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_ikayaki() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Dark indigo & natural kinari canvas canopy
    ind_r = [P["navy"][0], P["navy"][1], P["navy"][2], P["navy"][3], P["tile"][4]]
    kin_r = [P["kinari"][1], P["kinari"][2], P["kinari"][3], P["kinari"][4], P["kinari"][5]]
    draw_striped_canopy(cv, x0, x1, 1, 11, ind_r, kin_r, stripe_w=6, ridge_ramp=P["darkwood"])

    # Smoky warm interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["darkwood"], back_tone="warm", bulb_xs=[16, 31, 46])

    # Bold dark indigo banner noren with white squid & wave emblem
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["navy"], panels=4, border_bottom=P["tile"][5])
    smap = {"W": P["white"][6], "B": P["tile"][5]}
    cv.bitmap(panels[0][0] + 4, 13, [".W.", "WWW", ".W.", "W.W"], smap)  # squid silhouette
    cv.bitmap(panels[1][0] + 4, 14, ["W.W", "W.W", ".W."], smap)        # い
    cv.bitmap(panels[2][0] + 4, 14, ["WWW", "W.W", "W.."], smap)        # か
    cv.bitmap(panels[3][0] + 4, 13, [".W.", "WWW", ".W.", "W.W"], smap)

    draw_hanging_chochin(cv, x0 + 3, 13, P["cream"][5], P["cream"][4], P["navy"][2])
    draw_hanging_chochin(cv, x1 - 3, 13, P["cream"][5], P["cream"][4], P["navy"][2])

    # Rustic cedar-slat counter with indigo center apron
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["wood"], "wood_slats", P["cedar"])
    cv.rect(19, 36, 43, 43, P["navy"][2])
    cv.hline(19, 43, 42, P["white"][5])
    for wx in range(20, 43, 3):
        cv.set(wx, 41, P["tile"][5])

    # Long smoky charcoal wire-mesh grill across counter (x=12..48, y=27..33)
    cv.rect(12, 27, 48, 33, P["kuro"][1])
    cv.frame(12, 27, 48, 33, P["steel"][3])
    # Glowing orange charcoal embers visible through wire mesh
    for gy in range(28, 33):
        for gx in range(13, 48):
            if (gx + gy) % 3 == 0:
                cv.set(gx, gy, P["orange"][3] if gx % 2 == 0 else P["red"][3])
            elif gx % 2 == 0:
                cv.set(gx, gy, P["steel"][4])

    # Left half of grill: 3 whole soy-glazed roasted squid skewers (イカ焼き) with triangular fins & tentacles!
    for sx in (15, 21, 27):
        cv.set(sx + 1, 27, P["aka"][5])                   # triangular fin tip
        cv.hline(sx, sx + 2, 28, P["orange"][4])          # fin spread
        cv.rect(sx, 29, sx + 2, 31, P["aka"][4])          # plump glazed mantle body
        cv.hline(sx, sx + 2, 30, P["wood"][2])            # savory char grill stripe
        cv.set(sx, 32, P["aka"][5])                       # tentacles
        cv.set(sx + 2, 32, P["aka"][5])
        cv.set(sx + 1, 33, P["cream"][5])                 # skewer stick tip

    # Right half of grill: 3 golden grilled sweet corn-on-the-cob skewers (焼きとうもろこし)!
    for cx in (34, 39, 44):
        cv.set(cx + 1, 27, P["foliage"][4])               # green husk tuft
        cv.rect(cx, 28, cx + 2, 31, P["yellow"][4])       # golden corn cob
        cv.set(cx + 1, 29, P["yellow"][5])                # bright kernels
        cv.set(cx, 30, P["orange"][3])                    # soy-charred kernel
        cv.set(cx + 1, 32, P["foliage"][3])
        cv.set(cx + 1, 33, P["cream"][5])                 # skewer tip

    # Soy-tare dipping pot on right & stacked trays on left + rising pale smoke wisps
    cv.rect(50, 28, 55, 32, P["darkwood"][2])
    cv.rect(51, 29, 54, 31, P["wood"][2])
    cv.rect(6, 29, 10, 32, P["cream"][5])
    for smx, smy in ((19, 25), (20, 23), (29, 24), (30, 22), (41, 25), (42, 23)):
        cv.set(smx, smy, P["coolwhite"][3])

    cv.save("jp-j04-yatai-ikayaki")


# ---------------------------------------------------------------------------
# 8. jp-j04-yatai-taiyaki (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_taiyaki() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Golden-ochre and warm chestnut-brown striped canopy
    gld_r = [P["yellow"][0], P["yellow"][1], P["yellow"][2], P["yellow"][3], P["yellow"][4]]
    brn_r = [P["cedar"][0], P["cedar"][1], P["cedar"][2], P["cedar"][4], P["cedar"][5]]
    draw_striped_canopy(cv, x0, x1, 1, 11, gld_r, brn_r, stripe_w=5, ridge_ramp=P["wood"])

    # Golden-warm bulb-lit interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["wood"], back_tone="warm", bulb_xs=[16, 31, 46])
    # Red bean anko pot & flour sack on back shelf
    cv.rect(9, 20, 13, 23, P["maple"][2])
    cv.rect(49, 20, 53, 23, P["cream"][5])

    # Warm yellow-ochre split noren with sea-bream taiyaki fish motif
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["orange"], panels=4, border_bottom=P["cream"][5])
    fmap = {"W": P["cream"][6], "B": P["wood"][1]}
    fish_icon = ["WW.W", "WBWW", "WW.W"]
    cv.bitmap(panels[0][0] + 3, 14, fish_icon, fmap)
    cv.bitmap(panels[1][0] + 4, 14, ["WWW", ".W.", ".WW"], fmap)  # た
    cv.bitmap(panels[2][0] + 4, 14, ["W.W", "W.W", ".W."], fmap)  # い
    cv.bitmap(panels[3][0] + 3, 14, fish_icon, fmap)

    draw_hanging_chochin(cv, x0 + 3, 13, P["yellow"][4], P["orange"][3], P["wood"][2])
    draw_hanging_chochin(cv, x1 - 3, 13, P["yellow"][4], P["orange"][3], P["wood"][2])

    # Warm cedar counter + ochre cloth apron with crisp forked-tail sea-bream fish plaque
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["cedar"], "pleated_cloth", P["orange"])
    cv.rect(23, 37, 39, 42, P["cream"][5])
    cv.frame(23, 37, 39, 42, P["wood"][2])
    cv.bitmap(
        27,
        38,
        [
            ".OOOO..O",
            "OBOOOOO.",
            ".OOOO..O",
        ],
        {"O": P["orange"][3], "B": P["wood"][1]},
    )

    # Left-center on Counter: Black cast-iron fish-mold taiyaki press tray (x=9..26, y=27..33)
    cv.rect(9, 27, 26, 33, P["kuro"][1])
    cv.frame(9, 27, 26, 33, P["kuro"][3])
    # Embossed golden fish molds sizzling in two rows
    for fy in (28, 31):
        for fx in (11, 16, 21):
            cv.rect(fx, fy, fx + 2, fy + 1, P["orange"][4])
            cv.set(fx + 3, fy, P["yellow"][4])  # fish tail fin

    # Center on Counter: Wooden display tray piled with crisp golden fish-shaped taiyaki (x=28..39, y=27..32)
    cv.rect(28, 28, 39, 32, P["cedar"][5])
    cv.frame(28, 28, 39, 32, P["wood"][3])
    for tx, ty in ((30, 29), (34, 29), (32, 27), (35, 30)):
        cv.rect(tx, ty, tx + 2, ty + 1, P["orange"][4])
        cv.set(tx, ty, P["yellow"][4])
        cv.set(tx + 3, ty, P["cedar"][4])

    # Right on Counter: Copper baby-castella mold & heaped mound of golden sponge balls + paper bags!
    cv.rect(41, 28, 48, 32, P["rooftile"][4])
    for by in (29, 31):
        for bx in (42, 44, 46):
            cv.set(bx, by, P["yellow"][5])
    # Overflowing golden mound of baby-castella sponge cakes & yellow paper bags
    cv.rect(50, 29, 56, 32, P["cream"][5])
    for cx, cy in ((51, 28), (52, 27), (53, 28), (54, 27), (55, 28), (52, 29), (54, 29)):
        cv.set(cx, cy, P["yellow"][4] if (cx + cy) % 2 == 0 else P["orange"][4])

    cv.save("jp-j04-yatai-taiyaki")


# ---------------------------------------------------------------------------
# 9. jp-j04-yatai-ramune-ice (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_ramune_ice() -> None:
    cv = Canvas(48, 48)
    x0, x1 = 2, 44
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Cool aqua-teal and crisp-white striped canopy (48px compact 3x3 stall)
    tea_r = [P["teal"][0], P["teal"][2], P["teal"][3], P["teal"][4], P["teal"][5]]
    wht_r = [P["coolwhite"][1], P["coolwhite"][2], P["coolwhite"][4], P["coolwhite"][5], P["white"][6]]
    draw_striped_canopy(cv, x0, x1, 1, 11, tea_r, wht_r, stripe_w=5, ridge_ramp=P["coolwhite"])

    # Cool interior with stacked drink crates on back shelf (no person!)
    draw_yatai_frame_and_interior(
        cv, x0, x1, 18, 27, P["cedar"], back_tone="cool",
        bulb_xs=[15, 23, 31], menu_xs=[8, 36]
    )
    cv.rect(8, 21, 13, 23, P["yellow"][3])
    cv.rect(33, 21, 38, 23, P["blue"][3])

    # Cool blue-and-white split noren reading 'ラムネ' motif
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 6, P["blue"], panels=3, border_bottom=P["glass"][6])
    rmap = {"W": P["white"][6], "C": P["glass"][6]}
    cv.bitmap(panels[0][0] + 3, 13, ["WWW", "..W", ".W."], rmap)  # ラ
    cv.bitmap(panels[1][0] + 3, 13, [".W.", "W.W", "WWW"], rmap)  # ム
    cv.bitmap(panels[2][0] + 3, 13, [".W.", "WWW", ".W."], rmap)  # ネ

    draw_hanging_chochin(cv, x0 + 3, 13, P["glass"][6], P["teal"][4], P["blue"][3])
    draw_hanging_chochin(cv, x1 - 3, 13, P["glass"][6], P["teal"][4], P["blue"][3])

    # Counter structure: cool white top + blue & white festival skirt
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["coolwhite"], "kohaku_stripes",
                     [P["blue"][0], P["blue"][2], P["blue"][3], P["blue"][4], P["blue"][5]], wht_r)

    # Centerpiece on Counter: Wide blue insulated ice tub brimming with sparkling crushed ice,
    # aqua-glass Ramune Codd-neck bottles & colorful chilled cans! (x=8..38, y=25..33)
    cv.rect(8, 26, 38, 33, P["blue"][3])
    cv.frame(8, 26, 38, 33, P["blue"][1])
    cv.hline(9, 37, 26, P["blue"][5])
    # Sparkling crushed ice bed (3/4 top face inside tub y=27..31)
    for iy in range(27, 32):
        for ix in range(10, 37):
            ic = P["white"][6] if (ix * 3 + iy) % 3 == 0 else (P["glass"][6] if (ix + iy) % 2 == 0 else P["coolwhite"][4])
            cv.set(ix, iy, ic)

    # Sparkling glass Ramune marble-soda bottles sticking up out of the ice (left & center)
    for rx in (11, 15, 19, 23, 27):
        ry = 25 if (rx // 4) % 2 == 0 else 26
        cv.vline(rx, ry, ry + 4, P["glass"][4])
        cv.vline(rx + 1, ry, ry + 4, P["glass"][6])     # glossy aqua Codd-neck reflection
        cv.set(rx, ry - 1, P["blue"][4])                # blue plastic marble-pusher cap!
        cv.set(rx + 1, ry + 2, P["white"][6])           # paper label band

    # Chilled colorful beverage cans nestled in ice on right side of tub
    can_cols = [P["red"][4], P["yellow"][4], P["green"][4], P["orange"][4]]
    for ci, cx in enumerate((30, 33, 35)):
        cy = 27 + (ci % 2)
        cv.rect(cx, cy, cx + 1, cy + 2, can_cols[ci])
        cv.hline(cx, cx + 1, cy, P["steel"][6])         # silver pull-tab top

    cv.save("jp-j04-yatai-ramune-ice")


# ---------------------------------------------------------------------------
# 10. jp-j04-yatai-yakitori (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------
def gen_yatai_yakitori() -> None:
    cv = Canvas(64, 48)
    x0, x1 = 2, 60
    draw_yatai_ground_shadow(cv, x0, x1, 45)

    # Classic vermilion-red and dark-charcoal traditional yakitori canopy
    red_r = [P["maple"][0], P["maple"][1], P["maple"][3], P["red"][3], P["red"][4]]
    drk_r = [P["kuro"][0], P["kuro"][1], P["kuro"][2], P["kuro"][3], P["kuro"][4]]
    draw_striped_canopy(cv, x0, x1, 1, 11, red_r, drk_r, stripe_w=6, ridge_ramp=P["darkwood"])

    # Warm smoky bulb-lit interior (no person!)
    draw_yatai_frame_and_interior(cv, x0, x1, 18, 27, P["darkwood"], back_tone="warm", bulb_xs=[16, 31, 46])
    # Sake bottles & skewer jars on back shelf
    cv.rect(9, 20, 11, 23, P["green"][2])
    cv.rect(12, 20, 14, 23, P["wood"][3])
    cv.rect(50, 20, 53, 23, P["cream"][4])

    # Bold crimson split noren with white '焼鳥' motif
    panels = draw_noren(cv, x0 + 4, x1 - 4, 12, 7, P["red"], panels=4, border_bottom=P["kuro"][1])
    kmap = {"W": P["white"][6], "Y": P["yellow"][4]}
    cv.bitmap(panels[0][0] + 4, 14, [".Y.", "YYY", ".Y."], kmap)
    cv.bitmap(panels[1][0] + 3, 14, ["W.WW", "WWWW", ".W.W"], kmap)  # 焼
    cv.bitmap(panels[2][0] + 3, 14, ["WWW.", "WWWW", "W.W."], kmap)  # 鳥
    cv.bitmap(panels[3][0] + 4, 14, [".Y.", "YYY", ".Y."], kmap)

    # Glowing red traditional akachochin (赤提灯) lanterns at both eaves
    draw_hanging_chochin(cv, x0 + 3, 13, P["red"][4], P["red"][2], P["kuro"][1])
    draw_hanging_chochin(cv, x1 - 3, 13, P["red"][4], P["red"][2], P["kuro"][1])

    # Dark charred-cedar slat counter + vermilion center crest banner
    draw_counter_box(cv, x0 + 1, x1 - 1, 27, 7, 45, P["wood"], "wood_slats", P["darkwood"])
    cv.rect(21, 36, 41, 43, P["red"][2])
    cv.frame(21, 36, 41, 43, P["kuro"][1])
    cv.bitmap(25, 38, ["WW.W.WWW.WW", "WWWW.W.W.W.", ".W.W.WWW.WW"], {"W": P["white"][6]})

    # Long narrow rectangular binchotan charcoal grill trough (x=13..46, y=27..32)
    cv.rect(13, 27, 46, 32, P["kuro"][1])
    cv.hline(13, 46, 27, P["steel"][4])   # rear steel skewer rest bar
    cv.hline(13, 46, 32, P["steel"][5])   # front steel skewer rest bar

    # Blazing orange/gold binchotan charcoal embers glowing inside trough (y=28..31)
    for ey in range(28, 32):
        for ex in range(14, 46):
            h = (ex * 5 + ey * 7) % 5
            ecol = (
                P["yellow"][5] if h == 0 else
                P["orange"][4] if h in (1, 2) else
                P["red"][3] if h == 3 else
                P["kuro"][2]
            )
            cv.set(ex, ey, ecol)

    # Dense rows of savory glazed chicken & green-leek (negima) skewers resting across the bars!
    for sx in range(15, 45, 3):
        # Meat chunks & green scallion alternating along skewer
        cv.set(sx, 28, P["aka"][4])
        cv.set(sx + 1, 28, P["wood"][3])
        cv.set(sx, 29, P["foliage"][5] if (sx % 2 == 0) else P["orange"][3])
        cv.set(sx + 1, 29, P["aka"][5])
        cv.set(sx, 30, P["cedar"][4])
        cv.set(sx + 1, 30, P["wood"][2])
        cv.set(sx, 31, P["aka"][4])
        cv.set(sx + 1, 31, P["foliage"][4] if (sx % 2 == 1) else P["cedar"][5])
        # Bamboo skewer handle protruding neatly over front bar
        cv.set(sx, 33, P["cream"][5])

    # Ceramic tare dipping jar + uchiwa fan on right, stacked plates on left
    cv.rect(49, 28, 52, 32, P["darkwood"][1])
    cv.hline(49, 52, 28, P["wood"][4])
    cv.rect(54, 29, 56, 31, P["white"][6])  # uchiwa fanning charcoal
    cv.set(55, 32, P["cedar"][4])
    cv.rect(6, 29, 11, 32, P["cream"][5])
    cv.hline(6, 11, 31, P["cream"][3])

    # Rising pale smoke plumes curling above the yakitori grill
    for smx, smy in ((18, 25), (19, 23), (26, 24), (27, 22), (26, 20), (35, 25), (36, 23), (42, 24)):
        cv.set(smx, smy, P["coolwhite"][4] if smy < 24 else P["coolwhite"][3])

    cv.save("jp-j04-yatai-yakitori")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 280
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b01 - Matsuri Food Yatai 10x 4x QA Contact Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 16 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_yatai_takoyaki()
    gen_yatai_yakisoba()
    gen_yatai_kakigori()
    gen_yatai_ringoame()
    gen_yatai_watagashi()
    gen_yatai_okonomi()
    gen_yatai_ikayaki()
    gen_yatai_taiyaki()
    gen_yatai_ramune_ice()
    gen_yatai_yakitori()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
