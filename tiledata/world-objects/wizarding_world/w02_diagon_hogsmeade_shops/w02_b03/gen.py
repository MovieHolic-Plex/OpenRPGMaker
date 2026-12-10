#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W02 batch w02_b03.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b03
Title: 마법 의상·로브·뾰족모자·재봉실 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-cl-robe-rack (3x2 = 48x32, Class A)
# Sturdy oak garment rail hung with black school robes trimmed in house colors.
# ---------------------------------------------------------------------------
def make_robe_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    kur = R["kuro"]
    asp = R["asphalt"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    cwh = R["coolwhite"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 29, 45, 30, asp[0])
    c.hline(7, 44, 31, asp[1])

    # --- Lower 3/4 Slatted Oak Base Platform (x=3..44, y=24..29) ---
    c.rect(3, 24, 44, 28, dkw[0])
    c.rect(4, 25, 43, 26, ced[3])   # visible 3/4 slatted lower deck
    for sy_x in range(7, 42, 4):
        c.vline(sy_x, 25, 26, wod[1])
    c.hline(4, 43, 27, ced[5])      # crisp sunlit front lip
    c.hline(4, 43, 28, wod[2])      # front fascia apron
    # Splayed oak trestle feet at left & right ends
    c.rect(2, 27, 6, 29, dkw[1])
    c.hline(3, 5, 28, ced[4])
    c.rect(41, 27, 45, 29, dkw[1])
    c.hline(42, 44, 28, wod[3])

    # --- Side Oak Upright Posts (x=3..5 and x=42..44, y=2..28) ---
    c.rect(3, 2, 5, 27, dkw[0])
    c.vline(4, 3, 26, ced[4])
    c.vline(5, 3, 26, wod[2])
    c.rect(42, 2, 44, 27, dkw[0])
    c.vline(42, 3, 26, wod[3])
    c.vline(43, 3, 26, wod[1])
    # Turned acorn finials atop side posts (y=1..2)
    c.px(4, 1, yel[4])
    c.px(43, 1, yel[3])

    # --- Upper 3/4 Oak Canopy Header Beam (x=5..42, y=2..7 -> 6px deep top plane!) ---
    c.rect(5, 2, 42, 7, dkw[0])
    c.rect(5, 3, 42, 5, ced[4])     # sunlit flat oak top plane
    c.hline(5, 42, 3, ced[3])       # rear top bevel
    c.hline(10, 22, 4, ced[5])      # wood grain highlight
    c.hline(28, 38, 4, wod[4])
    c.hline(5, 42, 6, ced[6])       # crisp front cornice edge
    c.hline(5, 42, 7, wod[2])       # front molding fascia

    # Brass hanging rail under header (x=6..41, y=8..9)
    c.hline(6, 41, 8, yel[4])
    c.hline(6, 41, 9, yel[2])
    for hx in (10, 19, 28, 37):
        c.px(hx, 8, yel[5])
        c.px(hx, 9, ced[4])         # wooden hanger neck

    # --- 4 Draped Black Wizard School Robes with House-Color Trims (y=10..26) ---
    robes = [
        # (x0, x1, trim_main, trim_sec, hem_dip)
        (6, 14, red[4], yel[4], 26),     # Crimson & Gold
        (15, 23, grn[4], cwh[4], 25),    # Emerald & Silver
        (24, 32, blu[4], org[4], 26),    # Sapphire & Bronze
        (33, 41, yel[4], yel[5], 25),    # Canary Gold & Charcoal
    ]
    for rx0, rx1, t1, t2, h_bot in robes:
        rcx = (rx0 + rx1) // 2
        # 3/4 Rounded Draped Shoulder Yoke (y=10..13 -> 4px top shoulder plane)
        c.hline(rx0 + 1, rx1 - 1, 10, kur[3])
        c.rect(rx0, 11, rx1, 13, kur[2])
        c.hline(rx0 + 1, rcx, 11, kur[4])  # top-left daylight on shoulder cap
        c.px(rx0 + 1, 12, kur[4])

        # Flowing pleated wool robe body (y=14..h_bot)
        c.rect(rx0, 14, rx1, h_bot - 1, kur[1])
        # Soft charcoal outline on sides & wavy hem (never pure black!)
        c.vline(rx0, 11, h_bot - 1, kur[0])
        c.vline(rx1, 11, h_bot - 1, kur[0])

        # Draped outer sleeve fold on left of each robe
        c.vline(rx0 + 1, 13, 21, kur[3])
        c.vline(rx0 + 2, 14, 21, kur[2])
        c.hline(rx0 + 1, rx0 + 2, 20, t1)  # house-color sleeve cuff stripe
        c.px(rx0 + 1, 21, kur[0])

        # V-neck collar & satin house-color lapel lining + front placket trim
        c.px(rcx - 1, 11, t1)
        c.px(rcx + 1, 11, t1)
        c.px(rcx, 12, t2)
        c.vline(rcx, 13, h_bot - 1, t1)    # house-color front trim ribbon
        c.px(rcx, 15, t2)                  # tiny house crest clasp glint

        # Sculptural vertical wool pleats & scalloped wavy bottom hem
        c.vline(rcx - 2, 15, h_bot - 1, kur[2])
        c.vline(rcx + 2, 14, h_bot - 2, kur[3])
        c.vline(rcx + 3, 15, h_bot - 2, kur[0])
        # Wavy draped hem line breaking rectangularity
        c.hline(rx0 + 1, rx1 - 1, h_bot - 1, t1)
        c.px(rx0 + 2, h_bot, kur[2])
        c.px(rx0 + 3, h_bot, t1)
        c.px(rcx, h_bot, kur[1])
        c.px(rx1 - 2, h_bot, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-cl-mannequin (2x3 = 32x48, Class A)
# Tailor wooden mannequin dressed in midnight-blue velvet star-embroidered cloak.
# ---------------------------------------------------------------------------
def make_mannequin() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    cre = R["cream"]
    red = R["red"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.8, 44.5, 9.8, 2.4, asp[0])

    # --- Turned Walnut Tripod Pedestal Stand (y=36..45) ---
    c.rect(14, 36, 17, 43, dkw[0])
    c.vline(15, 36, 42, ced[4])
    c.vline(16, 36, 42, wod[2])
    c.hline(14, 17, 39, yel[4])  # brass ferrule ring
    # Splayed 3/4 carved tripod feet (rear + left-front + right-front)
    c.hline(10, 21, 41, dkw[1])
    # Front-left sunlit leg
    for i in range(5):
        c.rect(13 - i, 41 + (i // 2), 14 - i, 42 + (i // 2), ced[4])
        c.px(13 - i, 43 + (i // 2), dkw[0])
    # Front-right shaded leg
    for i in range(5):
        c.rect(17 + i, 41 + (i // 2), 18 + i, 42 + (i // 2), wod[3])
        c.px(18 + i, 43 + (i // 2), dkw[0])
    # Center front carved toe
    c.rect(14, 43, 17, 45, wod[2])
    c.px(15, 44, ced[5])

    # --- Turned Wooden Tailor Neck Finial (x=12..19, y=2..8) ---
    c.rect(14, 2, 17, 4, dkw[1])
    c.hline(15, 16, 2, yel[5])      # brass top knob
    c.hline(15, 16, 3, ced[4])
    # 3/4 Elliptical wooden neck cap (4px deep)
    c.ellipse(15.5, 6.5, 3.8, 2.0, dkw[1])
    c.ellipse(15.5, 6.2, 3.0, 1.4, ced[5])

    # --- High Flared Wizard Collar & 3/4 Velvet Shoulder Mantle (y=6..16) ---
    # Standing flared collar behind neck
    c.rect(10, 6, 21, 10, nav[0])
    c.hline(11, 20, 6, yel[4])      # gold collar rim
    c.hline(11, 13, 7, nav[4])
    c.hline(18, 20, 7, nav[3])
    c.hline(13, 18, 8, yel[3])      # warm gold satin inner collar lining

    # Broad 3/4 Rounded Shoulder Capelet (y=9..16 -> 7px deep 3/4 shoulder plane!)
    c.ellipse(15.5, 12.8, 9.2, 4.2, nav[0])
    c.ellipse(15.5, 12.5, 8.2, 3.4, nav[3])
    c.ellipse(13.5, 11.8, 5.5, 2.3, nav[4])   # top-left daylight across velvet shoulder
    c.hline(10, 14, 11, blu[4])               # velvet sheen highlight
    # Scalloped gold-embroidered capelet edge at y=15..16
    for sx in range(8, 24):
        sy = 15 if (sx % 3 != 0) else 16
        c.px(sx, sy, yel[4] if sx < 17 else yel[3])
        c.px(sx, sy + 1, nav[0])

    # Golden Ruby Clasp & Chain across chest (y=10..13)
    c.rect(12, 10, 19, 12, yel[4])
    c.px(13, 11, red[4])
    c.px(18, 11, red[4])
    c.hline(14, 17, 12, yel[5])

    # --- Flowing A-Line Star-Embroidered Velvet Cloak Skirt (y=16..38) ---
    for y in range(16, 38):
        t = (y - 16) / 21.0
        half_w = int(7.5 + t * 3.2)  # graceful flare from 16px to 22px wide
        lx = 15 - half_w
        rx = 16 + half_w
        c.px(lx, y, nav[0])
        c.px(rx, y, nav[0])
        for x in range(lx + 1, rx):
            # Center opening shows cream/gold brocade waistcoat down to y=24
            if 14 <= x <= 17 and y <= 24:
                c.px(x, y, cre[5] if x <= 15 else cre[3])
            else:
                # Tubular velvet folds graded from top-left light to right shade
                rel = x - lx
                if rel in (1, 2):
                    col = nav[4] if y < 28 else nav[3]
                elif rel in (3, 4):
                    col = blu[2] if y < 24 else nav[2]
                elif x in (12, 13):
                    col = nav[3]
                elif x in (18, 19):
                    col = nav[2]
                elif rx - x in (2, 3):
                    col = nav[2]
                else:
                    col = nav[1]
                c.px(x, y, col)
        # Gold front placket trim borders flanking center opening
        if y <= 36:
            c.px(13, y, yel[4])
            c.px(18, y, yel[3])

    # Waistcoat buttons & brass belt buckle at center torso
    for by in (15, 18, 21):
        c.px(15, by, yel[4])
    c.rect(14, 22, 17, 23, yel[4])
    c.px(15, 22, yel[5])

    # Curved 3/4 Scalloped Cloak Hem (y=36..39, dipping lower in front center)
    for x in range(5, 27):
        dx = abs(x - 15.5)
        hy = 38 if dx < 5.5 else (37 if dx < 8.5 else 36)
        c.px(x, hy, yel[4] if x < 17 else yel[3])
        c.px(x, hy + 1, nav[0])

    # Sparkling Golden Celestial Star & Crescent Moon Embroidery!
    # Crescent moon on left velvet fold (x=9..11, y=25..28)
    for mx, my, mc in [
        (10, 25, yel[5]), (9, 26, yel[5]), (9, 27, yel[5]), (10, 28, yel[4]), (11, 28, cre[6]),
    ]:
        c.px(mx, my, mc)
    # 4-point radiant star on right skirt (x=20..22, y=22..24)
    c.px(21, 23, cre[6])
    for sx, sy in [(21, 22), (21, 24), (20, 23), (22, 23)]:
        c.px(sx, sy, yel[5])
    # Scattered constellation stars across mantle & lower hem
    for sx, sy, sc in [
        (11, 13, yel[5]), (20, 13, yel[4]), (8, 32, cre[6]), (8, 31, yel[4]),
        (11, 34, yel[5]), (20, 31, yel[5]), (21, 31, cre[6]), (23, 33, yel[4]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-cl-hat-tree (2x3 = 32x48, Class A)
# Multi-arm brass and wood hat tree displaying pointed wizard hats with
# buckles and feathers.
# ---------------------------------------------------------------------------
def make_hat_tree() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    ink = R["ink"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    fol = R["foliage"]
    grn = R["green"]
    mpl = R["maple"]
    red = R["red"]
    cre = R["cream"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.8, 44.5, 9.8, 2.5, asp[0])

    # --- Weighted 3/4 Octagonal Oak & Brass Plinth Base (x=7..24, y=39..45) ---
    c.ellipse(15.5, 42.2, 8.6, 3.0, dkw[0])
    c.ellipse(15.5, 41.8, 7.8, 2.4, wod[2])     # front riser thickness
    c.ellipse(15.5, 40.8, 7.5, 2.2, ced[4])     # 4px 3/4 sunlit top disk
    c.hline(11, 19, 42, ced[5])                 # crisp front bevel highlight
    c.rect(13, 39, 18, 40, yel[4])              # brass base collar

    # --- Turned Walnut Central Pole & S-Curved Brass Arms (y=12..39) ---
    c.rect(14, 12, 17, 39, dkw[0])
    c.vline(15, 12, 39, ced[4])
    c.vline(16, 12, 39, wod[2])
    for ry in (18, 25, 32):
        c.hline(14, 17, ry, yel[4])
        c.px(15, ry, yel[5])

    # Curved brass hook arms branching left & right (including an open lower-right hook)
    for ax, ay in [(11, 21), (12, 22), (13, 22), (18, 25), (19, 25), (20, 24)]:
        c.px(ax, ay, yel[4])
    for ax, ay in [(11, 33), (12, 34), (13, 34), (18, 33), (19, 34), (20, 34), (21, 33), (21, 32)]:
        c.px(ax, ay, yel[4] if ay < 34 else yel[3])
    c.px(21, 31, yel[5])  # brass ball tip on empty lower-right hook

    def draw_wizard_hat(
        cx: float,
        by: float,
        rx: float,
        ry: float,
        tip_dx: int,
        cone_h: int,
        ramp: list[tuple[int, int, int, int]],
        band_col: tuple[int, int, int, int],
        buckle_col: tuple[int, int, int, int],
        plume_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        # 3/4 Elliptical Wide Brim (top plane + front highlight + dark rim)
        c.ellipse(cx, by + 0.5, rx + 0.8, ry + 0.6, ramp[0])
        c.ellipse(cx, by, rx, ry, ramp[3])
        c.ellipse(cx - 1.0, by - 0.3, rx * 0.65, ry * 0.65, ramp[4])
        # Front sunlit brim edge
        bx0, bx1 = int(cx - rx + 1), int(cx + rx - 1)
        c.hline(bx0 + 1, bx1 - 1, int(by + ry), ramp[4])

        # Conical Pointed Crown with Whimsical Bent Tip
        base_y = int(by)
        base_hw = max(3, int(rx * 0.58))
        for step in range(cone_h + 1):
            t = step / max(cone_h, 1)
            y = base_y - step
            bend = int((t * t) * tip_dx)
            hw = max(0, int(round(base_hw * (1.0 - t * 0.92))))
            mid_x = int(round(cx)) + bend
            lx, rx_c = mid_x - hw, mid_x + hw
            for x in range(lx, rx_c + 1):
                if x == lx or x == rx_c or step == cone_h:
                    col = ramp[0] if x == rx_c else ramp[2]
                elif x <= mid_x:
                    col = ramp[4] if step < cone_h - 1 else ramp[3]
                else:
                    col = ramp[2] if x < rx_c - 1 else ramp[1]
                c.px(x, y, col)

        # Hatband & Buckle at crown base
        c.hline(int(cx) - base_hw + 1, int(cx) + base_hw - 1, base_y, band_col)
        c.hline(int(cx) - base_hw + 1, int(cx) + base_hw - 1, base_y - 1, band_col)
        bk_x = int(cx) - 1
        c.rect(bk_x, base_y - 1, bk_x + 2, base_y, buckle_col)
        c.px(bk_x + 1, base_y, ramp[1])

        # Optional Feather Plume tucked into hatband
        if plume_col is not None:
            px0 = int(cx) + base_hw - 1
            c.px(px0, base_y - 1, plume_col)
            c.px(px0 + 1, base_y - 2, plume_col)
            c.px(px0 + 2, base_y - 3, cre[6])
            c.px(px0 + 1, base_y - 3, plume_col)

    # 1) Upper-Left Arm: Starry Midnight-Blue Pointed Hat (x=2..14, y=13..23)
    draw_wizard_hat(8.5, 20.5, 5.6, 2.0, -3, 7, nav, blu[4], yel[5], None)
    c.px(8, 17, cre[6])  # embroidered silver star

    # 2) Mid-Right Arm: Forest-Emerald Herbologist Hat (x=17..29, y=15..26)
    draw_wizard_hat(23.0, 23.5, 5.6, 2.0, 3, 7, fol, ced[3], yel[4], tel[4])

    # 3) Lower-Left Arm: Burgundy Velvet Scholar Hat (x=3..15, y=24..35)
    draw_wizard_hat(9.0, 32.5, 5.5, 2.0, -2, 7, mpl, yel[4], yel[5], org[4])

    # 4) Top Crown Hat: Grand Archmage Charcoal-Violet Hat with Scarlet Phoenix Plume (y=2..13)
    draw_wizard_hat(15.5, 11.0, 7.0, 2.4, 4, 9, kur, red[4], yel[5], red[5])
    c.px(20, 7, org[4])
    c.px(21, 6, yel[5])
    c.px(12, 10, ink[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-cl-fabric-sh (3x3 = 48x48, Class A)
# Tall tailor shelving stacked with rolled bolts of crimson, emerald, indigo,
# and gold cloth.
# ---------------------------------------------------------------------------
def make_fabric_sh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    red = R["red"]
    mpl = R["maple"]
    grn = R["green"]
    fol = R["foliage"]
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    tel = R["teal"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 46, 46, asp[0])

    # --- Tall Mahogany/Oak Shelving Cabinet (x=3..44, y=5..45) ---
    # Strictly parallel vertical outer sides (zero trapezoid!)
    c.rect(3, 5, 44, 44, dkw[0])

    # 1) 3/4 Top Cornice Slab (y=5..11 -> 7px deep flat wooden top plane!)
    c.rect(4, 6, 43, 10, ced[4])
    c.hline(4, 43, 6, wod[4])       # rear bevel
    c.hline(8, 24, 8, ced[5])       # warm wood grain streak
    c.hline(29, 40, 7, wod[4])
    c.hline(3, 44, 10, ced[6])      # crisp 1px front cornice highlight
    c.hline(3, 44, 11, wod[2])      # carved front frieze molding
    c.hline(4, 43, 12, dkw[0])      # 1px cornice overhang shadow

    # Extra 3/4 Angled Rolled Fabric Bolts Resting on Top of Cabinet (x=8..35, y=1..8)
    # Teal silk bolt on left top
    c.rect(8, 3, 22, 7, tel[0])
    c.rect(9, 4, 20, 5, tel[4])     # sunlit top cylinder
    c.hline(9, 20, 6, tel[2])
    c.rect(20, 4, 22, 6, tel[3])    # 3/4 spiral roll end face
    c.px(21, 5, cre[6])             # cardboard bolt core
    c.vline(14, 4, 6, cre[5])       # paper belly-band label
    # Cream brocade bolt stacked slightly behind/right on top
    c.rect(23, 2, 36, 6, wod[1])
    c.rect(24, 3, 34, 4, cre[6])
    c.hline(24, 34, 5, cre[4])
    c.rect(34, 3, 35, 5, cre[5])
    c.px(35, 4, wod[2])
    c.vline(29, 3, 5, red[4])       # red ribbon tie

    # 2) Cabinet Uprights, Center Divider & Shelves (y=12..41)
    # Side stiles & center divider
    c.rect(4, 12, 5, 41, ced[3])
    c.vline(4, 12, 41, ced[4])
    c.rect(23, 12, 24, 41, wod[3])
    c.vline(23, 12, 41, ced[4])
    c.rect(42, 12, 43, 41, wod[2])

    # Deep dark recessed bay interiors
    for bx0, bx1 in ((6, 22), (25, 41)):
        c.rect(bx0, 13, bx1, 40, dkw[0])

    # Horizontal oak shelves at y=21..22 and y=31..32
    for sy in (21, 31):
        c.hline(5, 42, sy, ced[5])
        c.hline(5, 42, sy + 1, wod[2])

    def draw_bolt(x0: int, y0: int, w_b: int, ramp: list[tuple[int, int, int, int]], core_col: tuple[int, int, int, int]) -> None:
        """Draw a protruding 3/4 cylindrical rolled cloth bolt (receding top + spiral end)."""
        # Receding 2px top barrel surface catching top-left light
        c.rect(x0, y0, x0 + w_b - 1, y0 + 1, ramp[0])
        c.hline(x0 + 1, x0 + w_b - 2, y0, ramp[4])
        c.hline(x0 + 1, x0 + w_b - 2, y0 + 1, ramp[5])
        # Front rounded spiral cloth roll face (4px tall)
        c.rect(x0, y0 + 2, x0 + w_b - 1, y0 + 5, ramp[0])
        c.rect(x0 + 1, y0 + 2, x0 + w_b - 2, y0 + 4, ramp[3])
        c.hline(x0 + 1, x0 + w_b - 2, y0 + 2, ramp[4])
        # Inner cardboard/wood core & spiral cloth crease
        cx_b = x0 + w_b // 2
        c.hline(cx_b - 1, cx_b, y0 + 3, core_col)
        c.px(cx_b + 1, y0 + 3, ramp[1])
        c.px(x0 + 1, y0 + 4, ramp[2])

    # --- Bay 1 (Upper, y=13..20): Crimson Velvet (Left) & Imperial Gold Brocade (Right) ---
    # Left bottom row (3 crimson/ruby bolts) + top stacked bolt
    draw_bolt(6, 15, 6, red, cre[6])
    draw_bolt(12, 15, 5, mpl, whi[5])
    draw_bolt(17, 15, 5, red, cre[5])
    draw_bolt(9, 13, 6, mpl, cre[6])
    draw_bolt(15, 13, 5, red, whi[6])
    # Right: Gold & Amber Silk Brocade bolts
    draw_bolt(25, 15, 6, yel, whi[6])
    draw_bolt(31, 15, 5, org, cre[6])
    draw_bolt(36, 15, 5, yel, whi[6])
    draw_bolt(28, 13, 6, org, cre[6])
    draw_bolt(34, 13, 5, yel, cre[5])

    # --- Bay 2 (Middle, y=23..30): Emerald Silk (Left) & Midnight Indigo Velvet (Right) ---
    draw_bolt(6, 25, 6, grn, cre[6])
    draw_bolt(12, 25, 5, fol, whi[5])
    draw_bolt(17, 25, 5, grn, cre[6])
    draw_bolt(9, 23, 7, grn, whi[6])
    # Unrolled emerald silk swatch draping gracefully over middle shelf edge (x=10..15, y=28..35)!
    c.rect(10, 28, 15, 34, grn[0])
    c.rect(11, 28, 14, 33, grn[3])
    c.vline(11, 28, 33, grn[4])
    c.vline(13, 29, 33, grn[2])
    c.hline(11, 14, 34, yel[4])     # gold brocade hem border on draped swatch
    c.px(12, 35, yel[4])

    # Right: Midnight Indigo & Royal Blue Velvet bolts
    draw_bolt(25, 25, 6, nav, cre[6])
    draw_bolt(31, 25, 5, blu, whi[6])
    draw_bolt(36, 25, 5, nav, cre[5])
    draw_bolt(28, 23, 6, blu, whi[6])
    draw_bolt(34, 23, 6, nav, cre[6])

    # --- Bay 3 (Lower, y=33..40): Plum Damask (Left) & Wizard Charcoal/Silver Wool (Right) ---
    draw_bolt(6, 35, 6, pnk, whi[6])
    draw_bolt(16, 35, 6, mpl, cre[5])
    draw_bolt(14, 33, 6, pnk, cre[6])

    draw_bolt(25, 35, 6, kur, cre[6])
    draw_bolt(31, 35, 5, cwh, wod[2])
    draw_bolt(36, 35, 5, kur, whi[5])
    draw_bolt(28, 33, 7, kur, cre[6])

    # 3) Moulded Base Plinth & Bracket Feet (x=2..45, y=41..45)
    c.rect(2, 41, 45, 43, dkw[0])
    c.hline(3, 44, 41, ced[5])      # proud base molding lip
    c.hline(3, 44, 42, wod[3])
    # Bracket feet at left, center, right
    for fx0, fx1 in ((2, 7), (21, 26), (40, 45)):
        c.rect(fx0, 43, fx1, 45, dkw[0])
        c.hline(fx0 + 1, fx1 - 1, 43, wod[3])
        c.hline(fx0 + 1, fx1 - 1, 44, wod[2])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-cl-sewing-tb (3x2 = 48x32, Class A)
# Tailor cutting table with vintage iron sewing machine, pincushion, shears,
# and draped fabric.
# ---------------------------------------------------------------------------
def make_sewing_tb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    grn = R["green"]
    blu = R["blue"]
    whi = R["white"]
    cre = R["cream"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])

    # --- Table Under-Frame, Rear Legs & Cast-Iron Treadle Mechanism (y=19..29) ---
    # Rear legs offset higher & darker for 3/4 depth
    c.rect(7, 21, 9, 27, dkw[0])
    c.vline(8, 22, 26, wod[2])
    c.rect(38, 21, 40, 27, dkw[0])
    c.vline(39, 22, 26, dkw[2])

    # Vintage cast-iron sewing treadle wheel & foot pedal under left bay (x=9..21, y=22..28)
    c.hline(9, 21, 27, stl[1])
    c.rect(11, 26, 16, 27, stl[3])   # slatted iron treadle footplate
    c.hline(12, 15, 26, stl[4])
    # Spoked iron flywheel (x=17..21, y=22..26)
    c.frame(17, 22, 21, 26, kur[1])
    c.px(19, 24, yel[4])             # brass hub
    c.px(18, 23, stl[3])
    c.px(20, 25, stl[2])

    # Front oak apron with two tailor notion drawers (x=4..43, y=19..22)
    c.rect(4, 19, 43, 22, dkw[0])
    c.rect(5, 20, 42, 21, wod[3])
    # Left & Right drawer faces + brass pulls
    c.frame(8, 19, 19, 22, dkw[1])
    c.rect(9, 20, 18, 21, wod[4])
    c.px(13, 20, yel[5])
    c.frame(28, 19, 39, 22, dkw[1])
    c.rect(29, 20, 38, 21, wod[3])
    c.px(33, 20, yel[5])

    # Front sturdy turned oak legs (x=4..6 and x=41..43, y=19..29)
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 29, dkw[0])
        c.vline(lx + 1, 19, 28, ced[4] if lx == 4 else wod[3])
        c.px(lx + 1, 29, yel[4])     # brass caster foot

    # --- 3/4 Golden-Oak Tailor Cutting Tabletop (x=2..45, y=8..19 -> 11px deep top plane!) ---
    c.rect(2, 8, 45, 19, dkw[0])
    c.rect(3, 9, 44, 17, ced[4])
    c.hline(3, 44, 9, ced[3])        # rear tabletop bevel
    # Subtle butcher-block oak plank seams
    c.hline(3, 44, 12, ced[3])
    c.hline(6, 30, 13, ced[5])
    c.hline(3, 44, 15, ced[3])
    # Inlaid brass tailor's yardstick markings along front-left edge (x=5..19, y=16)
    c.hline(5, 19, 16, yel[3])
    for rx in range(5, 20, 2):
        c.px(rx, 16, yel[5])
    c.hline(3, 44, 17, ced[6])       # crisp sunlit front lip
    c.hline(3, 44, 18, wod[3])       # front slab thickness

    # --- Rich Crimson & Gold Wizard Robe Cloth Feeding & Cascading Over Front Edge ---
    # Flat cloth panel feeding from under needle toward front-right (x=10..30, y=11..17)
    c.rect(10, 12, 28, 16, mpl[0])
    c.rect(11, 12, 27, 16, mpl[4])
    c.hline(12, 26, 13, red[4])
    c.rect(18, 11, 27, 15, nav[2])   # midnight-blue lining panel being stitched onto crimson!
    c.hline(18, 27, 15, yel[4])      # gold embroidery seam line
    # Draped cloth tail hanging smoothly over the front edge of the table (x=19..29, y=17..26)!
    c.vline(19, 18, 24, dkw[0])      # cast shadow on apron
    for dy in range(17, 26):
        c.px(20, dy, mpl[0])
        c.px(29, dy if dy < 25 else 24, mpl[0])
        c.px(21, dy, red[4])
        c.px(22, dy, mpl[4])
        c.px(23, dy, mpl[2])         # deep fold valley
        c.px(24, dy, nav[3])
        c.px(25, dy, nav[4])
        c.px(26, dy, nav[1])
        c.px(27, dy, mpl[3])
        c.px(28, dy, mpl[2])
    # Gold astrological border along cascading hem (y=25..26)
    c.hline(21, 28, 25, yel[4])
    c.hline(22, 26, 26, yel[5])
    c.hline(21, 27, 27, mpl[0])

    # --- Vintage Black & Gold Cast-Iron Sewing Machine (x=5..19, y=2..14) ---
    # Recessed wooden machine bed (x=5..19, y=12..14)
    c.rect(5, 12, 19, 14, dkw[1])
    c.hline(6, 18, 13, wod[4])
    c.rect(7, 12, 11, 13, stl[5])    # polished steel throat plate

    # Arched cast-iron sewing machine body (kuro + gold filigree)
    c.rect(15, 4, 17, 12, kur[1])    # right vertical column
    c.vline(15, 5, 11, kur[3])
    c.px(16, 8, yel[4])              # gold decal flourish
    c.rect(8, 3, 17, 6, kur[1])      # horizontal 3/4 top arm
    c.hline(9, 16, 4, kur[4])        # sunlit rounded top of iron arm
    c.px(12, 5, yel[5])              # gold scrollwork emblem
    c.px(14, 5, yel[4])
    c.rect(8, 5, 10, 10, kur[2])     # left needle head
    c.vline(8, 5, 9, kur[4])
    c.vline(9, 10, 12, whi[6])       # glinting silver needle & presser foot!
    # Right handwheel (x=18..19, y=5..9) & top crimson thread spool (x=15, y=1..2)
    c.rect(18, 5, 19, 9, stl[3])
    c.px(18, 5, stl[6])
    c.px(15, 1, ced[5])
    c.px(15, 2, red[4])
    # Enchanted self-sewing golden magic sparks near needle!
    c.px(6, 8, yel[5])
    c.px(7, 9, cre[6])
    c.px(11, 9, yel[5])

    # --- Tailor's Pincushion, Silver Shears, Spools & Tape on Right (x=31..43, y=9..16) ---
    # Plump tomato-red pincushion with pearl pins (x=32..36, y=9..12)
    c.ellipse(34.0, 10.8, 2.4, 1.8, red[1])
    c.ellipse(33.8, 10.5, 1.8, 1.3, red[4])
    c.px(33, 8, whi[6])
    c.px(35, 8, gls[6])
    c.px(36, 9, yel[5])
    # Open silver tailor shears (x=34..42, y=13..15)
    c.hline(34, 39, 14, stl[6])
    c.hline(35, 39, 15, stl[4])
    c.px(40, 13, yel[4])
    c.px(41, 13, yel[5])
    c.px(40, 15, yel[4])
    c.px(41, 15, yel[3])
    # Upright emerald & blue thread spools + coiled yellow tape measure
    c.rect(30, 9, 31, 11, grn[4])
    c.px(30, 9, ced[5])
    c.rect(38, 10, 39, 11, blu[4])
    c.rect(41, 10, 43, 11, yel[4])
    c.px(42, 10, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-cl-fit-stool (3x3 = 48x48, Class A)
# Round carpeted fitting podium backed by a hinged tri-fold gilded wooden
# dressing mirror.
# ---------------------------------------------------------------------------
def make_fit_stool() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadow behind mirror wings & under round podium
    c.hline(5, 43, 34, asp[0])
    c.ellipse(24.5, 44.5, 14.8, 2.8, asp[0])

    # =======================================================================
    # 1) Rear Hinged Tri-Fold Gilded Oak Dressing Mirror (x=4..43, y=1..35)
    # =======================================================================
    # --- Center Wide Mirror Panel (x=15..32, y=2..32) ---
    c.rect(15, 3, 32, 32, dkw[0])
    # 3/4 Top Carved Gilded Crown & Flat Frame Top (y=2..6 -> 5px visible 3/4 top!)
    c.rect(16, 3, 31, 5, ced[4])
    c.hline(16, 31, 5, yel[4])       # gilded front cornice molding
    # Ornate golden crest medallion at top center (x=21..26, y=1..4)
    c.rect(21, 1, 26, 4, dkw[1])
    c.rect(22, 2, 25, 3, yel[5])
    c.px(23, 2, whi[6])
    # Gilded walnut side stiles & inner gold-leaf bezel
    c.rect(16, 6, 31, 31, wod[3])
    c.frame(17, 6, 30, 30, yel[4])
    c.vline(17, 6, 30, yel[5])

    # Center Mirror Reflective Glass (x=18..29, y=7..29)
    c.rect(18, 7, 29, 29, gls[3])
    c.rect(18, 7, 24, 22, gls[4])
    # Crisp diagonal glass reflection streaks
    for d in range(9):
        c.px(19 + d, 8 + d, gls[6])
        c.px(20 + d, 8 + d, cwh[5])
    for d in range(6):
        c.px(19 + d, 16 + d, gls[5])
    # Subtle warm crimson reflection of the podium at bottom of center glass
    c.rect(19, 25, 28, 28, pnk[2])
    c.hline(20, 27, 26, yel[3])

    # --- Left Angled Wing Mirror (x=4..14, y=4..35) ---
    c.rect(4, 4, 14, 34, dkw[0])
    # 4px 3/4 visible top edge of angled left wing (y=4..7)
    c.rect(5, 5, 13, 6, ced[4])
    c.hline(5, 13, 7, yel[5])
    # Frame & sunlit reflective glass pane (x=6..12, y=8..32)
    c.rect(5, 8, 13, 33, wod[4])
    c.frame(5, 8, 13, 33, yel[4])
    c.rect(6, 9, 12, 31, gls[4])
    for d in range(6):
        c.px(7 + d, 11 + d, cwh[5])
        c.px(7 + d, 12 + d, gls[6])
    c.hline(6, 12, 29, pnk[3])
    # Stepped forward bottom foot on outer-left corner (x=4..7, y=34..35) showing inward fold!
    c.rect(4, 34, 7, 35, dkw[0])
    c.hline(5, 6, 34, yel[4])

    # --- Right Angled Wing Mirror (x=33..43, y=4..35) ---
    c.rect(33, 4, 43, 34, dkw[0])
    # 4px 3/4 visible top edge of angled right wing (y=4..7)
    c.rect(34, 5, 42, 6, wod[3])
    c.hline(34, 42, 7, yel[4])
    # Frame & shaded reflective glass pane (x=35..41, y=8..32)
    c.rect(34, 8, 42, 33, wod[2])
    c.frame(34, 8, 42, 33, yel[3])
    c.rect(35, 9, 41, 31, gls[2])
    c.rect(35, 9, 38, 24, gls[3])
    for d in range(6):
        c.px(35 + d, 12 + d, gls[5])
        c.px(35 + d, 13 + d, gls[6])
    c.hline(35, 41, 29, mpl[2])
    # Stepped forward outer-right corner foot (x=40..43, y=34..35)
    c.rect(40, 34, 43, 35, dkw[0])
    c.hline(41, 42, 34, yel[3])

    # Brass hinges connecting center mirror to left & right wings
    for hx in (14, 32):
        for hy in (11, 24):
            c.rect(hx, hy, hx + 1, hy + 1, yel[5])

    # =======================================================================
    # 2) Front Round Crimson-Velvet Fitting Podium (x=9..38, y=28..45)
    # =======================================================================
    cx, top_cy, bot_cy = 23.5, 33.5, 39.5
    rx, ry = 13.8, 5.2

    # Cylindrical wooden drum riser connecting top ellipse to bottom ellipse
    c.ellipse(cx, bot_cy, rx, ry, dkw[0])
    c.rect(10, int(top_cy), 37, int(bot_cy), dkw[0])
    for y in range(int(top_cy), int(bot_cy) + 6):
        for x in range(10, 38):
            dx = (x - cx) / (rx - 0.8)
            dy_bot = (y - bot_cy) / (ry - 0.6)
            if y >= top_cy and (y <= bot_cy or dx * dx + dy_bot * dy_bot <= 1.0) and abs(dx) <= 1.0:
                # Cylindrical shading across curved walnut riser + gold trim band
                if abs(dy_bot - 0.65) < 0.22 and y > bot_cy:
                    col = yel[4] if x < 24 else yel[2]
                elif x < 16:
                    col = ced[4]
                elif x < 23:
                    col = ced[3]
                elif x < 30:
                    col = wod[3]
                else:
                    col = wod[1]
                c.px(x, y, col)

    # Large 11px-deep 3/4 Elliptical Crimson-Velvet Top Plane (y=28..39)
    c.ellipse(cx, top_cy, rx, ry, dkw[0])
    c.ellipse(cx, top_cy, rx - 0.8, ry - 0.5, yel[4])   # golden braided piping border
    c.ellipse(cx, top_cy - 0.2, rx - 2.0, ry - 1.1, red[1])
    c.ellipse(cx, top_cy - 0.3, rx - 2.4, ry - 1.3, red[2])
    # Top-left velvet pile highlight
    c.ellipse(cx - 2.2, top_cy - 0.9, rx - 5.2, ry - 2.3, red[3])
    c.ellipse(cx - 3.5, top_cy - 1.2, 4.5, 1.6, red[4])
    # Crisp bright golden front rim along lower ellipse arc
    for x in range(13, 35):
        dx = (x - cx) / (rx - 0.9)
        if abs(dx) < 0.95:
            rim_y = int(round(top_cy + (ry - 0.6) * ((1.0 - dx * dx) ** 0.5)))
            c.px(x, rim_y, yel[5] if x < 26 else yel[3])

    # Subtle gold embroidered standing-cross mark at podium center + small brass pin dish
    c.hline(22, 25, 33, yel[4])
    c.vline(23, 32, 34, yel[4])
    c.rect(31, 33, 33, 34, yel[5])
    c.px(32, 33, whi[6])  # tailor's white hem chalk

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-cl-scarf-bin (2x2 = 32x32, Class A)
# Woven wicker retail stand overflowing with knitted red-gold and green-silver
# house scarves.
# ---------------------------------------------------------------------------
def make_scarf_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    strw = R["straw"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    nav = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.8, 28.8, 12.2, 2.2, asp[0])

    # Short sturdy wooden feet under wicker tub (y=27..29)
    for fx in (6, 23):
        c.rect(fx, 27, fx + 2, 29, dkw[0])
        c.px(fx + 1, 28, wod[3])

    # --- Cylindrical Woven Wicker Retail Basket Body (x=4..27, y=12..28) ---
    c.ellipse(15.5, 25.8, 11.5, 2.8, wod[0])
    c.rect(4, 13, 27, 26, wod[0])

    # Cross-woven rattan texture across curved cylinder front (y=15..26)
    for y in range(15, 27):
        for x in range(5, 27):
            # Curved bottom mask
            dx = (x - 15.5) / 10.8
            if y >= 25 and dx * dx + ((y - 25.0) / 2.5) ** 2 > 1.0:
                continue
            brick = ((x + (y % 2) * 2) // 2) % 2
            if x < 12:
                col = strw[4] if brick == 0 else ced[4]
            elif x < 20:
                col = ced[4] if brick == 0 else ced[2]
            else:
                col = wod[3] if brick == 0 else wod[1]
            if y % 2 == 1 and (x + y) % 4 == 0:
                col = wod[1] if x >= 18 else wod[2]
            c.px(x, y, col)

    # Thick braided bottom wicker hoop (y=26..27) & upper rim hoop (y=13..15)
    for x in range(6, 26):
        c.px(x, 26, strw[4] if x < 16 else ced[3])
    c.ellipse(15.5, 12.2, 12.2, 4.4, wod[0])
    c.ellipse(15.5, 12.0, 11.4, 3.8, strw[4])
    c.ellipse(15.5, 11.6, 10.2, 3.1, dkw[1])  # basket interior opening

    # --- Overflowing 3/4 Mound of Knitted House Scarves (y=4..15) ---
    # 1) Rear-Left Rolled Blue & Bronze Scarf (x=5..13, y=6..10)
    c.ellipse(9.2, 8.2, 4.2, 2.4, nav[0])
    for sx in range(6, 13):
        sc = blu[4] if (sx % 3 != 0) else org[4]
        c.vline(sx, 7, 9, sc)
    c.hline(7, 11, 6, blu[5])

    # 2) Rear-Right Rolled Gold & Charcoal Scarf (x=15..24, y=5..10)
    c.ellipse(19.5, 7.8, 4.5, 2.5, dkw[0])
    for sx in range(16, 24):
        sc = yel[4] if (sx % 3 != 0) else dkw[2]
        c.vline(sx, 6, 9, sc)
    c.hline(17, 22, 6, yel[5])

    # 3) Front-Right Thick Folded Emerald & Silver Scarf Mound (x=15..27, y=8..17)
    c.ellipse(21.0, 11.5, 5.8, 3.2, grn[0])
    for sx in range(16, 26):
        is_silv = (sx % 4 == 1)
        top_c = whi[5] if is_silv else grn[4]
        mid_c = cwh[3] if is_silv else grn[3]
        c.px(sx, 9, top_c)
        c.vline(sx, 10, 13, mid_c)
    # Short emerald-silver fringed end peeking over front-right wicker rim (x=20..24, y=14..18)
    c.rect(20, 14, 24, 17, grn[0])
    c.hline(21, 23, 14, grn[3])
    c.hline(21, 23, 15, cwh[4])
    c.hline(21, 23, 16, grn[2])
    c.px(21, 18, cwh[4])
    c.px(23, 18, cwh[3])

    # 4) Prominent Left & Cascading Gryffindor Crimson-Gold Scarf (x=4..16, y=8..23)!
    c.ellipse(10.2, 11.4, 5.8, 3.1, red[0])
    for sx in range(5, 16):
        is_gold = (sx % 3 == 0)
        c.px(sx, 9, yel[5] if is_gold else red[4])
        c.vline(sx, 10, 13, yel[4] if is_gold else red[3])
    # Draped red-and-gold striped scarf tail spilling over the front wicker rim (x=7..13, y=14..23)!
    c.vline(14, 15, 22, wod[0])     # cast shadow on wicker basket
    c.rect(7, 14, 13, 21, red[0])
    stripe_rows = [
        (14, red[4], red[3]),
        (15, red[3], red[2]),
        (16, yel[5], yel[4]),
        (17, red[4], red[3]),
        (18, red[3], red[2]),
        (19, yel[5], yel[4]),
        (20, red[3], red[2]),
    ]
    for sy, c_l, c_r in stripe_rows:
        c.hline(8, 10, sy, c_l)
        c.hline(11, 12, sy, c_r)
    # Dangling golden yarn fringe tassels at y=22..23
    for tx in (8, 10, 12):
        c.px(tx, 22, yel[5])
        c.px(tx, 23, yel[3])

    # Tiny cream parchment retail price placard on wooden stick at top center (x=12..17, y=1..6)
    c.vline(14, 4, 7, dkw[1])
    c.rect(11, 1, 17, 4, dkw[1])
    c.rect(12, 2, 16, 3, cre[6])
    c.px(13, 2, red[4])
    c.px(15, 3, dkw[2])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-cl-boot-rack (2x2 = 32x32, Class A)
# Oak shoe-shop rack lined with buckled dragon-hide boots and protective
# herbology gloves.
# ---------------------------------------------------------------------------
def make_boot_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    mos = R["moss"]
    fol = R["foliage"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])

    # --- 2-Tier Oak Outfitter Display Rack (x=2..29, y=7..29) ---
    # Oak side uprights
    c.rect(2, 7, 4, 29, dkw[0])
    c.vline(3, 8, 28, ced[4])
    c.rect(27, 7, 29, 29, dkw[0])
    c.vline(28, 8, 28, wod[3])

    # Lower Stepped-Forward 3/4 Oak Shelf (x=2..29, y=21..27 -> 6px deep top surface!)
    c.rect(3, 21, 28, 27, dkw[0])
    c.rect(4, 22, 27, 25, ced[3])
    c.hline(4, 27, 22, wod[2])      # shaded rear under upper tier
    c.hline(4, 27, 25, ced[5])      # sunlit front plank edge
    c.hline(3, 28, 26, wod[3])      # front fascia apron

    # Upper 3/4 Oak Shelf (x=3..28, y=9..15 -> 6px deep top surface!)
    c.rect(3, 9, 28, 15, dkw[0])
    c.rect(4, 10, 27, 13, ced[4])
    c.hline(4, 27, 10, ced[3])
    c.hline(4, 27, 13, ced[6])      # crisp front shelf lip
    c.hline(4, 27, 14, wod[2])      # front apron

    # --- Upper Shelf: Scaly Green Dragon-Hide Boots (Left) & Herbology Gauntlets (Right) ---
    def draw_boot(bx: int, by: int, ramp: list[tuple[int, int, int, int]], cuff_col: tuple[int, int, int, int]) -> None:
        # Boot shaft + 3/4 open top oval cuff + forward-left rounded toe box
        c.rect(bx + 1, by, bx + 5, by + 8, ramp[0])
        c.hline(bx + 2, bx + 4, by, cuff_col)       # 3/4 rolled leather cuff rim
        c.px(bx + 3, by + 1, dkw[0])                # dark boot opening interior
        # Scaly shaft texture & sunlit left highlight
        c.rect(bx + 2, by + 2, bx + 4, by + 7, ramp[2])
        c.vline(bx + 2, by + 2, by + 7, ramp[3])
        c.px(bx + 3, by + 4, ramp[4])               # dragon scale highlight
        # Brass ankle & shin buckles
        c.px(bx + 2, by + 3, yel[5])
        c.px(bx + 2, by + 6, yel[4])
        # Protruding 3/4 rounded toe box & thick welted sole (by+6..by+9)
        c.rect(bx, by + 6, bx + 5, by + 9, ramp[0])
        c.rect(bx + 1, by + 6, bx + 4, by + 8, ramp[3])
        c.px(bx + 1, by + 6, ramp[4])               # sunlit toe cap sheen
        c.hline(bx, bx + 5, by + 9, kur[1])         # heavy lugged sole

    # Pair of Welsh Green scaly dragon-hide boots on upper-left (x=5..16, y=3..13)
    draw_boot(5, 3, mos, ced[4])
    draw_boot(11, 4, mos, ced[5])   # right boot stepped 1px forward!

    # Pair of thick cuffed tan dragon-skin Herbology Gloves on upper-right (x=18..26, y=6..14)
    # Left glove angled forward
    c.rect(18, 6, 22, 12, cha[1])
    c.rect(19, 7, 21, 8, cha[5])    # flared gauntlet cuff 3/4 top
    c.rect(19, 9, 21, 12, cha[4])   # leather hand & fingers
    c.px(18, 10, cha[4])            # thumb
    c.px(19, 13, cha[3])            # fingers overhanging shelf edge!
    c.px(20, 10, yel[4])            # brass wrist rivet
    # Right overlapping glove
    c.rect(22, 7, 26, 13, cha[0])
    c.rect(23, 8, 25, 9, cha[4])
    c.rect(23, 10, 25, 12, cha[3])
    c.px(23, 13, cha[4])

    # --- Lower Shelf: Oxblood Dragon-Leather Boots (Left) & Brass Wax Tin (Right) ---
    draw_boot(5, 16, mpl, cha[5])
    draw_boot(12, 16, mpl, cha[4])
    c.px(7, 22, red[3])
    c.px(14, 22, red[3])

    # Round brass tin of dragon-hide dubbin wax + folded cream chamois cloth (x=20..26, y=20..25)
    c.rect(20, 22, 26, 25, wod[2])
    c.hline(21, 25, 23, cre[5])     # folded polishing cloth
    c.hline(21, 25, 24, cre[4])
    c.rect(21, 20, 25, 23, org[1])
    c.hline(22, 24, 20, yel[5])     # 3/4 round brass lid top
    c.hline(22, 24, 21, yel[4])
    c.hline(22, 24, 22, org[3])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-cl-iron-board (2x2 = 32x32, Class A)
# Padded tailor pressing board with brass coal iron and neatly folded wizard
# capes.
# ---------------------------------------------------------------------------
def make_iron_board() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    nav = R["navy"]
    mpl = R["maple"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 28, 30, asp[0])

    # --- Collapsible X-Trestle Wooden Legs & Lower Folded Cape Shelf (y=16..29) ---
    # Rear dark X-struts (offset higher)
    for i in range(11):
        c.px(9 + i, 17 + i, wod[1])
        c.px(21 - i, 17 + i, wod[1])
    # Front sunlit X-struts
    for i in range(13):
        lx1 = 7 + (i * 15) // 12
        lx2 = 23 - (i * 15) // 12
        ly = 16 + i
        c.rect(lx1, ly, lx1 + 1, ly, ced[4])
        c.px(lx1 + 1, ly, dkw[0])
        c.rect(lx2, ly, lx2 + 1, ly, wod[3])
        c.px(lx2 - 1, ly, dkw[0])
    # Trestle floor feet & central brass pivot rivet
    c.rect(6, 27, 9, 29, dkw[1])
    c.px(7, 28, ced[4])
    c.rect(22, 27, 25, 29, dkw[1])
    c.px(23, 28, wod[3])

    # Lower Slatted Rack & Neatly Folded Wizard Capes (x=9..22, y=21..26)
    c.hline(8, 23, 26, wod[2])
    c.hline(8, 23, 25, ced[4])
    # Bottom folded midnight-blue cape (x=10..21, y=23..25)
    c.rect(10, 23, 21, 25, nav[0])
    c.hline(11, 20, 23, nav[3])
    c.hline(11, 20, 24, nav[2])
    c.px(20, 24, yel[4])            # gold hem piping at fold
    # Top folded burgundy velvet cape showing 3/4 top plane (x=11..20, y=20..22)
    c.rect(11, 20, 20, 22, mpl[0])
    c.hline(12, 19, 20, mpl[4])     # 3/4 folded top surface
    c.hline(12, 19, 21, mpl[3])
    c.px(15, 22, yel[5])            # brass pivot bolt in front

    # --- 3/4 Padded Tailor Pressing Board Top (x=1..30, y=8..16 -> 8px deep plane!) ---
    # Tapered rounded nose on left (x=1..7, y=9..15) + main bed (x=7..24, y=8..16)
    c.rect(7, 8, 24, 16, kin[0])
    c.rect(4, 9, 7, 15, kin[0])
    c.rect(2, 10, 4, 14, kin[0])
    c.px(1, 11, kin[0])
    c.px(1, 12, kin[0])

    # Sunlit padded cream-linen 3/4 top surface
    c.rect(7, 9, 23, 14, cre[5])
    c.hline(8, 22, 9, cre[4])       # rear edge bevel
    c.rect(4, 10, 7, 13, cre[5])
    c.rect(2, 11, 4, 12, cre[6])    # sunlit tapered nose tip
    c.hline(5, 23, 14, whi[5])      # crisp padded front roll highlight
    c.hline(7, 24, 15, kin[2])      # quilted skirt thickness
    c.hline(8, 24, 16, wod[2])      # wooden under-batten

    # Metal Perforated Trivet Iron-Rest on Right End (x=24..30, y=8..16)
    c.rect(24, 8, 30, 15, kur[1])
    c.rect(25, 9, 29, 13, stl[3])
    c.hline(25, 29, 14, stl[5])     # front chrome lip
    c.px(26, 11, kur[1])
    c.px(28, 11, kur[1])

    # --- Half-Pressed Emerald Wizard Sleeve Draped Across Board (x=9..19, y=9..19) ---
    c.rect(9, 9, 18, 15, grn[0])
    c.rect(10, 9, 17, 14, grn[3])
    c.hline(10, 14, 10, grn[4])     # smooth freshly ironed sheen!
    # Draped sleeve cuff hanging 4px over the front edge of the board (x=10..17, y=15..19)
    c.rect(10, 15, 17, 18, grn[0])
    c.rect(11, 15, 16, 17, grn[2])
    c.vline(11, 15, 17, grn[3])
    c.hline(11, 16, 18, yel[4])     # gold & silver embroidered sleeve cuff
    c.hline(11, 16, 19, grn[0])

    # --- Heavy Brass Charcoal Pressing Iron on Right + Rising White Steam (x=17..28, y=1..13) ---
    # Pointed-left brass & cast-iron coal box iron (x=20..28, y=5..13)
    c.rect(21, 11, 28, 13, kur[1])
    c.px(20, 12, stl[4])            # pointed iron toe
    c.hline(21, 27, 12, stl[4])     # thick cast-iron soleplate
    c.rect(21, 8, 28, 11, org[1])
    c.rect(22, 8, 27, 10, yel[4])   # gleaming brass coal body
    c.hline(22, 26, 8, yel[5])      # 3/4 brass top lid
    c.px(23, 10, org[4])            # warm glowing coal draft holes!
    c.px(25, 10, org[4])
    # Curved brass brackets & dark wooden grip handle (y=5..7)
    c.px(22, 7, yel[4])
    c.px(27, 7, yel[3])
    c.rect(22, 5, 27, 6, dkw[1])
    c.hline(23, 26, 5, wod[4])

    # Clustered pixel puffs of magical pressing steam (binary alpha 255!)
    for sx, sy, sc in [
        (18, 7, whi[6]), (19, 7, cwh[4]), (17, 5, whi[6]), (18, 5, whi[5]), (18, 6, cwh[4]),
        (19, 3, whi[6]), (20, 3, whi[5]), (20, 4, cwh[4]), (17, 2, whi[6]), (18, 2, cwh[5]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-cl-button-box (2x2 = 32x32, Class A)
# Compact wooden haberdashery cabinet with glass-front drawers of brass
# buttons and spools.
# ---------------------------------------------------------------------------
def make_button_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    pnk = R["pink"]
    tel = R["teal"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])

    # --- Compact Walnut Haberdashery Cabinet Body (x=2..29, y=5..29) ---
    # Strictly parallel vertical outer sides (zero trapezoid!)
    c.rect(2, 5, 29, 28, dkw[0])

    # 1) 3/4 Polished Walnut Top Plane (y=5..11 -> 7px deep flat top surface!)
    c.rect(3, 6, 28, 10, wod[4])
    c.hline(3, 28, 6, wod[3])       # rear bevel
    c.rect(4, 7, 16, 9, ced[3])     # top-left sunlit grain warmth
    c.hline(6, 14, 8, ced[4])
    c.hline(2, 29, 10, ced[5])      # crisp front cornice lip
    c.hline(3, 28, 11, dkw[0])      # 1px top overhang shadow

    # Charming Tabletop Haberdashery Clutter (y=1..11) breaking top line:
    # Left: Dual brass-spindle thread spool stand (x=5..13, y=2..8)
    c.rect(5, 7, 13, 8, dkw[1])
    c.hline(6, 12, 7, ced[4])
    # Upright crimson spool (x=6..8, y=2..6)
    c.hline(6, 8, 2, ced[5])
    c.rect(6, 3, 8, 5, red[4])
    c.vline(6, 3, 5, red[5])
    c.hline(6, 8, 6, ced[4])
    # Upright gold thread spool (x=10..12, y=3..6)
    c.hline(10, 12, 3, ced[5])
    c.rect(10, 4, 12, 5, yel[5])
    c.hline(10, 12, 6, ced[4])
    # Right: Satin ribbon spool with a pink ribbon tail curling over the front edge!
    c.ellipse(21.5, 6.5, 3.8, 1.8, dkw[1])
    c.ellipse(21.5, 6.2, 3.0, 1.2, pnk[4])
    c.px(21, 6, cre[6])
    for rx, ry, rc in [(23, 8, pnk[4]), (24, 9, pnk[5]), (24, 10, pnk[4]), (25, 11, pnk[3])]:
        c.px(rx, ry, rc)

    # 2) Front Elevation: 3x3 Grid of Glass-Front Display Drawers (x=3..28, y=12..26)
    c.rect(3, 12, 28, 26, dkw[1])
    c.vline(3, 12, 26, ced[3])      # sunlit left cabinet stile
    c.vline(28, 12, 26, wod[2])     # shaded right cabinet stile

    # 3x3 drawer cells: cols (4..10), (12..18), (20..26); rows (12..15), (17..20), (22..25)
    drawer_contents = [
        # Row 0: Gold buttons, Pearl buttons, Ruby clasps
        [(yel[4], yel[5], org[4]), (whi[6], cwh[4], whi[5]), (red[4], red[5], org[4])],
        # Row 1: Emerald spools, Sapphire spools, Pulled-open Ribbon/Gold drawer!
        [(grn[4], grn[5], tel[4]), (blu[4], blu[5], cwh[5]), (pnk[4], yel[5], tel[4])],
        # Row 2: Bronze buckles, Rose ribbons, Teal tassels
        [(org[4], yel[4], org[3]), (pnk[4], pnk[5], whi[5]), (tel[4], tel[5], yel[4])],
    ]
    col_ranges = [(4, 10), (12, 18), (20, 27)]
    row_ranges = [(12, 15), (17, 20), (22, 25)]

    for r_idx, (dy0, dy1) in enumerate(row_ranges):
        for c_idx, (dx0, dx1) in enumerate(col_ranges):
            c1, c2, c3 = drawer_contents[r_idx][c_idx]
            # Middle-right drawer (r=1, c=2) is pulled slightly open in 3/4!
            if r_idx == 1 and c_idx == 2:
                c.hline(dx0, dx1, dy0, dkw[0])          # dark cavity above pulled drawer
                c.hline(dx0, dx1 + 1, dy0 + 1, pnk[4])  # visible 3/4 open drawer interior!
                c.px(dx0 + 2, dy0 + 1, yel[5])
                c.px(dx0 + 4, dy0 + 1, tel[4])
                # Protruding drawer front shifted +1px down & right
                c.frame(dx0, dy0 + 2, dx1 + 1, dy1 + 1, ced[4])
                c.rect(dx0 + 1, dy0 + 3, dx1, dy1, gls[2])
                c.px(dx0 + 1, dy0 + 3, cwh[5])
                c.px(dx0 + 3, dy0 + 3, c1)
                c.px(dx0 + 5, dy0 + 3, c2)
                c.px((dx0 + dx1 + 1) // 2, dy1, yel[5])  # brass pull knob
                c.hline(dx0 + 1, dx1 + 1, dy1 + 2, dkw[0])  # cast shadow below open drawer
            else:
                c.frame(dx0, dy0, dx1, dy1, wod[3] if c_idx < 2 else wod[2])
                c.hline(dx0, dx1, dy0, ced[4])
                # Glass display window showing colorful notions + top-left glint
                c.rect(dx0 + 1, dy0 + 1, dx1 - 1, dy1 - 1, gls[1])
                c.px(dx0 + 1, dy0 + 1, gls[6])           # glass reflection glint
                c.px(dx0 + 2, dy0 + 2, c1)
                c.px(dx0 + 3, dy0 + 1, c2)
                c.px(dx0 + 4, dy0 + 2, c3)
                if dx1 - dx0 >= 6:
                    c.px(dx0 + 5, dy0 + 2, c2)
                # Tiny brass drawer knob on bottom rail
                c.px((dx0 + dx1) // 2, dy1, yel[5])

    # 3) Moulded Plinth Base & Bracket Feet (x=2..29, y=26..29)
    c.hline(2, 29, 26, ced[4])
    c.hline(2, 29, 27, wod[2])
    c.rect(2, 28, 7, 29, dkw[0])
    c.hline(3, 6, 28, wod[3])
    c.rect(24, 28, 29, 29, dkw[0])
    c.hline(25, 28, 28, wod[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-cl-robe-rack", 3, 2, "Class A", make_robe_rack),
    ("wz-w02-cl-mannequin", 2, 3, "Class A", make_mannequin),
    ("wz-w02-cl-hat-tree", 2, 3, "Class A", make_hat_tree),
    ("wz-w02-cl-fabric-sh", 3, 3, "Class A", make_fabric_sh),
    ("wz-w02-cl-sewing-tb", 3, 2, "Class A", make_sewing_tb),
    ("wz-w02-cl-fit-stool", 3, 3, "Class A", make_fit_stool),
    ("wz-w02-cl-scarf-bin", 2, 2, "Class A", make_scarf_bin),
    ("wz-w02-cl-boot-rack", 2, 2, "Class A", make_boot_rack),
    ("wz-w02-cl-iron-board", 2, 2, "Class A", make_iron_board),
    ("wz-w02-cl-button-box", 2, 2, "Class A", make_button_box),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon Alley & Hogsmeade Shops - Batch w02_b03 Wizard Clothier, Robes, Hats & Tailor (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
