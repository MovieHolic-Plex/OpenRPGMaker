#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W02 batch w02_b08.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b08
Title: 빗자루·퀴디치 용품점 진열대·장비함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane 25-45% height + front elevation, top-left light)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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

    def ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx_out, 0.1)
                dy_o = (y - cy) / max(ry_out, 0.1)
                dx_i = (x - cx) / max(rx_in, 0.1)
                dy_i = (y - cy) / max(ry_in, 0.1)
                if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i >= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-qd-broom-dsp (3x2 = 48x32, Class A)
# 최신 경주용 비행 빗자루 유리 진열대
# Spotlighted velvet podium showcasing a sleek varnished racing broomstick
# with brass footrests inside a beveled glass display vitrine.
# ---------------------------------------------------------------------------
def make_broom_dsp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    cre = R["cream"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.ellipse(25.0, 29.0, 21.0, 2.2, asp[0])
    c.hline(6, 44, 30, asp[1])

    # Stepped mahogany display podium base (x=3..44, y=16..29)
    # Tapered corner cutout silhouette (non-boxy carved bracket feet)
    c.rect(4, 16, 43, 28, dkw[0])
    c.rect(3, 26, 44, 29, dkw[0])
    c.hline(9, 18, 29, None)
    c.hline(29, 38, 29, None)
    c.shadow_under(9, 39, 29, 29, asp[0])

    # 3/4 Top Velvet Deck of Podium (y=16..22 -> 7px deep top plane!)
    c.rect(5, 17, 42, 22, mpl[1])
    c.rect(6, 17, 41, 21, red[2])
    # Warm golden spotlight cones illuminating velvet deck center
    c.ellipse(23.5, 19.2, 12.5, 2.2, red[3])
    c.ellipse(23.0, 19.0, 7.5, 1.4, red[4])
    # Brass rim & braided cord border around velvet top
    c.hline(5, 42, 16, yel[2])
    c.hline(5, 42, 22, yel[4])
    c.vline(5, 17, 22, yel[3])
    c.vline(42, 17, 22, yel[2])

    # Front mahogany wood elevation & carved molding (y=23..28)
    c.hline(4, 43, 23, dkw[1])  # under-molding shadow
    c.rect(5, 24, 42, 27, dkw[3])
    c.hline(5, 42, 24, wod[4])  # top-left sunlit wood rail
    c.vline(5, 24, 27, wod[4])
    c.vline(42, 24, 27, dkw[2])
    # Carved side recessed panels
    c.rect(7, 25, 15, 26, dkw[2])
    c.hline(7, 15, 25, wod[3])
    c.rect(32, 25, 40, 26, dkw[2])
    c.hline(32, 40, 25, wod[3])
    # Center gilded brass model nameplate ("FIREBOLT" plaque, x=18..29, y=24..27)
    c.rect(18, 24, 29, 27, dkw[1])
    c.rect(19, 25, 28, 26, yel[4])
    c.hline(19, 26, 25, yel[5])
    c.px(21, 26, org[2])
    c.px(23, 26, org[2])
    c.px(26, 26, org[2])
    # Carved bracket feet highlights at x=4..8, x=19..28, x=39..43
    for fx0, fx1 in ((4, 8), (19, 28), (39, 43)):
        c.hline(fx0, fx1, 28, wod[3])

    # Glass Vitrine Showcase Hood (x=4..43, y=2..21) — back/interior depth first
    c.rect(5, 3, 42, 16, gls[0])
    # 3/4 Top Glass Pane of Vitrine (y=2..6 -> 5px deep beveled glass roof)
    c.rect(6, 3, 41, 6, gls[1])
    c.hline(5, 42, 2, gls[3])
    c.hline(6, 41, 3, gls[4])
    c.hline(5, 42, 6, gls[5])  # crisp front upper glass bevel!
    # Diagonal top-glass reflection streaks
    c.line(10, 3, 13, 5, gls[5])
    c.line(26, 3, 29, 5, gls[4])

    # Mini brass corner spotlights inside vitrine (left x=7..8, right x=39..40 at y=18..20)
    for sx, dir_x in ((7, 1), (39, -1)):
        c.rect(sx, 19, sx + 1, 20, org[2])
        c.px(sx, 18, yel[4])
        c.px(sx + dir_x, 18, yel[5])  # bright warm spotlight lens

    # Twin Brass Y-Cradle Stanchions rising from velvet deck (x=15, x=29)
    for px_s in (15, 29):
        c.rect(px_s - 1, 19, px_s + 1, 20, org[2])
        c.px(px_s, 19, yel[4])
        c.vline(px_s, 13, 18, yel[3])
        c.vline(px_s - 1, 13, 17, yel[4])
        c.px(px_s - 1, 12, yel[5])
        c.px(px_s + 1, 12, yel[3])

    # --- Featured Sleek Varnished Racing Broomstick (x=7..41, y=7..17) ---
    # Slight dynamic upward-left flight tilt (nose at x=7, y=10; tail at x=41, y=11)
    # 1) Curved Brass Stirrup Footrests hanging below handle shaft (x=21..26, y=12..17)
    c.line(22, 12, 20, 16, yel[3])
    c.line(23, 12, 22, 16, yel[4])
    c.hline(20, 23, 16, yel[5])  # front stirrup pedal bar
    c.line(25, 12, 25, 15, org[3])
    c.hline(24, 26, 15, yel[3])  # rear stirrup pedal bar

    # 2) Sculpted Aerodynamic Birch-Twig Racing Tail (x=28..41, y=7..14)
    # Teardrop tapered bristle cone with layered dark/warm birch twig streaks
    for tx in range(28, 42):
        # Teardrop profile: widens at x=31..36, tapers sharply to tip at x=41
        if tx <= 30:
            half_h = 2 + (tx - 28)
        elif tx <= 36:
            half_h = 4
        elif tx <= 39:
            half_h = 3 - (tx - 37)
        else:
            half_h = 1
        cy_t = 11
        for ty in range(cy_t - half_h, cy_t + half_h + 1):
            if ty == cy_t - half_h:
                col = dkw[2] if tx > 38 else flw[4]  # sunlit top twig edge
            elif ty == cy_t - half_h + 1:
                col = ced[4] if (tx + ty) % 3 != 0 else strw[4]
            elif ty == cy_t + half_h:
                col = dkw[1]  # dark bottom twig contour
            else:
                col = wod[3] if (tx + ty) % 2 == 0 else flw[2]
            c.px(tx, ty, col)
    # Crisp twig feathering notches at tail tip (x=40..41)
    c.px(41, 10, strw[4])
    c.px(41, 12, wod[2])
    # Twin gleaming golden tail-binding bands (x=29..30 and x=34..35)
    c.vline(29, 8, 13, yel[4])
    c.vline(30, 8, 13, org[3])
    c.px(29, 9, yel[5])
    c.vline(34, 7, 14, yel[4])
    c.vline(35, 7, 14, yel[3])
    c.px(34, 8, yel[5])

    # 3) Sleek S-Curved Varnished Mahogany/Cherry Handle Shaft (x=7..28, y=9..12)
    shaft_y = [
        (7, 10), (8, 10), (9, 9), (10, 9), (11, 9), (12, 9), (13, 10),
        (14, 10), (15, 11), (16, 11), (17, 11), (18, 11), (19, 11), (20, 11),
        (21, 11), (22, 11), (23, 11), (24, 10), (25, 10), (26, 10), (27, 10), (28, 11),
    ]
    for sx, sy in shaft_y:
        c.px(sx, sy - 1, dkw[1])       # soft dark-wood upper contour
        c.px(sx, sy, flw[4])           # high-gloss varnished cherry top
        c.px(sx, sy + 1, mpl[3])       # rich crimson-mahogany underside
        if sx in (10, 11, 12, 18, 19, 25):
            c.px(sx, sy, cre[5])       # razor-sharp varnish specular gleam!
    # Golden nose tip & mid-shaft racing ferrule
    c.px(7, 10, yel[5])
    c.px(8, 10, yel[4])
    c.vline(26, 9, 11, yel[5])
    c.vline(27, 9, 11, yel[3])

    # Front & Side Vitrine Glass Frame Edges & Specular Glints (drawn last over corners only!)
    c.vline(4, 3, 21, gls[3])
    c.vline(5, 6, 21, gls[5])   # front-left glass pillar highlight
    c.vline(43, 3, 21, gls[2])
    c.vline(42, 6, 21, gls[4])  # front-right glass pillar highlight
    # Subtle glass reflection streaks on front pane without obscuring broom
    c.line(8, 8, 11, 14, gls[5])
    c.px(9, 8, R["white"][6])
    c.line(37, 15, 39, 18, gls[4])
    # Brass corner caps on vitrine top
    for cx_b in (4, 42):
        c.rect(cx_b, 2, cx_b + 1, 3, yel[4])
        c.rect(cx_b, 6, cx_b + 1, 7, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-qd-broom-rk (3x3 = 48x48, Class A)
# 빗자루 상점 벽면 다단 거치대
# Timber wall rack holding five assorted broomsticks with polished ash and oak handles.
# ---------------------------------------------------------------------------
def make_broom_rk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    strw = R["straw"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    stl = R["steel"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 45, 46, asp[0])
    c.hline(6, 44, 47, asp[1])

    # --- Timber Wall Display Rack Structure (x=3..44, y=3..45) ---
    # Rear dark oak wainscot backboard (x=5..42, y=8..38)
    c.rect(5, 8, 42, 38, dkw[1])
    for vx in range(7, 42, 4):
        c.vline(vx, 9, 37, dkw[2])
        c.vline(vx + 1, 9, 37, dkw[0])

    # 3/4 Top Timber Canopy Cornice (x=3..44, y=3..10 -> 6px flat top + 2px fascia)
    c.rect(3, 3, 44, 10, dkw[0])
    c.rect(4, 4, 43, 8, ced[4])
    c.hline(4, 43, 4, wod[4])   # rear top edge
    c.hline(4, 43, 6, ced[3])   # plank seam
    c.hline(4, 43, 8, ced[5])   # bright front cornice lip
    c.hline(4, 43, 9, wod[3])   # front carved fascia
    # Small golden broom-shop crest plaque centered on top fascia (x=20..27, y=8..10)
    c.rect(20, 8, 27, 10, dkw[1])
    c.hline(21, 26, 9, yel[4])
    c.px(23, 9, yel[5])

    # Side heavy timber uprights (x=4..6 and x=41..43, y=10..43)
    for ux0, is_left in ((4, True), (41, False)):
        c.rect(ux0, 10, ux0 + 2, 43, dkw[0])
        c.vline(ux0 + 1, 10, 42, wod[4] if is_left else wod[3])
        c.vline(ux0 + (2 if is_left else 0), 10, 42, wod[2])
        # Brass bolt studs
        for by in (12, 23, 35):
            c.px(ux0 + 1, by, yel[4])

    # Upper & Lower horizontal notched clamping bars (y=17..19 and y=29..31)
    for ry in (17, 29):
        c.rect(6, ry, 41, ry + 2, dkw[0])
        c.hline(7, 40, ry, ced[4])      # 3/4 top edge of rail
        c.hline(7, 40, ry + 1, wod[3])  # front face of rail

    # 3/4 Stepped Timber Foot Trough Base (x=3..44, y=36..45 -> 6px deep 3/4 top trough!)
    c.rect(3, 36, 44, 45, dkw[0])
    c.rect(4, 37, 43, 41, wod[3])
    c.rect(6, 38, 41, 40, dkw[2])  # recessed padded trough holding broom tails
    c.hline(4, 43, 41, ced[5])     # front lip of base trough
    c.rect(4, 42, 43, 44, wod[3])  # front base plinth
    c.hline(4, 43, 42, wod[4])
    # Brass corner reinforcements on base
    c.rect(4, 42, 6, 44, yel[3])
    c.px(4, 42, yel[5])
    c.rect(41, 42, 43, 44, org[3])
    c.px(42, 42, yel[4])
    # Carved notch cutout under center apron so silhouette isn't a flat rectangle
    c.hline(12, 35, 45, None)
    c.shadow_under(12, 35, 45, 45, asp[0])

    # --- Five Assorted Handcrafted Broomsticks (x=10, 17, 24, 31, 38) ---
    brooms = [
        # (cx, shaft_ramp, tail_ramp, band_col, grip_col, top_y, tail_style)
        (10, cre, strw, yel[4], red[3], 7, "straw"),     # 1. Pale Ash Silver-Arrow broom
        (17, ced, wod, stl[5], cha[3], 6, "sleek"),      # 2. Warm Honey-Oak Cleansweep
        (24, dkw, cha, yel[5], red[4], 5, "racing"),     # 3. Center Dark-Ebony Nimbus flagship
        (31, flw, ced, yel[4], R["green"][3], 7, "wide"),# 4. Golden-Birch Comet broom
        (38, wod, strw, org[4], R["blue"][3], 8, "twig"),# 5. Seasoned Willow Shooting-Star
    ]
    for idx, (bx, s_rmp, t_rmp, band_c, grip_c, top_y, style) in enumerate(brooms):
        # Upper handle shaft (top_y .. 28) with slight carved wood taper & curve at tip
        tip_dx = -1 if idx % 2 == 0 else (1 if idx == 4 else 0)
        for sy in range(top_y, 29):
            sx = bx + (tip_dx if sy < top_y + 3 else 0)
            c.px(sx - 1, sy, dkw[0])
            c.px(sx, sy, s_rmp[min(5, len(s_rmp) - 1)] if sy < top_y + 5 else s_rmp[min(4, len(s_rmp) - 1)])
            c.px(sx + 1, sy, s_rmp[min(2, len(s_rmp) - 1)])
        # Rounded pommel cap
        c.px(bx + tip_dx, top_y - 1, band_c)
        # Leather rider hand-grip wrap around y=12..15
        for gy in range(12, 16):
            c.px(bx, gy, grip_c)
        # Brass wall-clip latch on upper rail (y=17..18)
        c.hline(bx - 1, bx + 1, 18, yel[4])

        # Lower Bound Bristle Tail resting in base trough (y=28..40)
        for ty in range(28, 41):
            spread = 1 if ty < 30 else (3 if (ty >= 33 and style in ("wide", "straw")) else 2)
            if ty == 40 and style == "racing":
                spread = 1  # razor-tapered tail point
            for dx in range(-spread, spread + 1):
                if dx == -spread:
                    col = t_rmp[min(4, len(t_rmp) - 1)]
                elif dx == -spread + 1:
                    col = t_rmp[min(5, len(t_rmp) - 1)] if (ty + dx) % 2 == 0 else t_rmp[min(3, len(t_rmp) - 1)]
                elif dx == spread:
                    col = dkw[1]
                else:
                    col = t_rmp[min(2, len(t_rmp) - 1)] if (ty + bx) % 2 == 0 else t_rmp[min(3, len(t_rmp) - 1)]
                c.px(bx + dx, ty, col)
        # Twin metallic tail binding ferrules at y=29 and y=33
        c.hline(bx - 1, bx + 1, 29, band_c)
        c.hline(bx - 2, bx + 2, 33, band_c)
        c.px(bx - 1, 33, yel[5])

        # Tiny hanging parchment price tag on alternating brooms!
        if idx in (0, 2, 4):
            c.rect(bx + 1, 20, bx + 2, 22, cre[5])
            c.px(bx + 1, 20, red[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-qd-ball-chest (2x2 = 32x32, Class A)
# 퀴디치 시합 공 3종 가죽 궤짝
# Strapped brown leather trunk open to show red quaffle, iron bludgers,
# and winged gold snitch.
# ---------------------------------------------------------------------------
def make_ball_chest() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    stl = R["steel"]
    kur = R["kuro"]
    grn = R["green"]
    mid = R["midori"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Soft bottom-right drop shadow
    c.rect(4, 28, 30, 30, asp[0])
    c.px(3, 29, asp[1])

    # --- Open Tilted-Back Leather Trunk Lid (x=3..28, y=2..12) ---
    c.rect(3, 3, 28, 12, dkw[0])
    c.hline(5, 26, 2, dkw[1])  # slightly arched steamer-trunk lid crown
    # Saddle-leather top & brass corner plates on lid
    c.rect(4, 3, 27, 5, cha[4])
    c.hline(5, 26, 3, cha[5])
    # Quilted emerald-baize interior lining inside open lid (x=5..26, y=5..11)
    c.rect(5, 5, 26, 11, grn[1])
    c.rect(6, 6, 25, 10, mid[3])
    for qx in range(8, 25, 4):
        c.px(qx, 7, grn[1])
        c.px(qx + 2, 9, grn[1])
        c.px(qx, 6, mid[5])
    # Brass corner caps & leather strap bands across lid
    for lx in (4, 26):
        c.rect(lx, 3, lx + 1, 4, yel[4])
    for sx in (9, 21):
        c.vline(sx, 3, 5, ced[5])
        c.vline(sx + 1, 3, 5, wod[3])
    # Brass folding lid-stay hinges on left & right (x=4, x=27, y=9..13)
    c.vline(4, 9, 13, yel[4])
    c.vline(27, 9, 13, yel[3])

    # --- Main Lower Leather Trunk Body (x=2..29, y=11..29) ---
    c.rect(2, 11, 29, 28, dkw[0])
    # 3/4 Open Padded Tray Plane (y=11..20 -> 10px visible top compartment plane!)
    c.rect(3, 12, 28, 20, wod[4])  # wooden/leather tray rim
    c.hline(3, 28, 11, cha[5])     # sunlit rear inner rim
    c.rect(4, 12, 27, 19, dkw[1])  # recessed dark velvet compartments
    # Wooden internal dividers separating Left Bludger | Center Quaffle+Snitch | Right Bludger
    c.vline(11, 12, 19, wod[4])
    c.vline(20, 12, 19, wod[3])

    # 1) Left & Right Heavy Iron Bludgers (chained down in side pockets!)
    for bcx in (7.5, 23.8):
        c.ellipse(bcx, 16.0, 3.0, 2.8, kur[1])
        c.ellipse(bcx - 0.4, 15.6, 2.3, 2.1, stl[2])
        c.ellipse(bcx - 0.8, 15.0, 1.3, 1.2, stl[4])
        c.px(int(bcx - 1), 14, stl[6])  # metallic iron glint
        # Crossed brass/leather restraining strap locking the bludger down!
        ix = int(bcx)
        c.line(ix - 2, 14, ix + 2, 18, cha[4])
        c.px(ix, 16, yel[4])  # brass locking ring on strap

    # 2) Center Scarlet Dimpled Leather Quaffle (cx=15.5, cy=16.5)
    c.ellipse(15.5, 16.5, 3.6, 3.2, red[1])
    c.ellipse(15.3, 16.2, 3.0, 2.6, red[3])
    c.ellipse(14.6, 15.4, 1.8, 1.5, red[4])
    c.px(14, 15, red[5])
    c.px(15, 14, pnk[5])  # shiny leather specular gleam
    c.px(17, 17, red[1])  # finger-grip dimple seam

    # 3) Winged Golden Snitch perched in upper-center niche (x=11..20, y=9..12)
    # Outstretched fluttering silver-white wings
    c.hline(11, 13, 9, whi[6])
    c.hline(12, 14, 10, cwh[4])
    c.hline(18, 20, 9, whi[6])
    c.hline(17, 19, 10, cwh[4])
    # Gleaming golden walnut-sized Snitch body (x=15..16, y=10..11)
    c.rect(15, 10, 16, 11, yel[4])
    c.px(15, 10, yel[5])
    c.px(16, 11, org[3])

    # Crisp 3/4 Front Brass-Bound Rim Lip of Open Chest (y=20..21)
    c.hline(3, 28, 20, cha[6])
    c.hline(3, 28, 21, dkw[1])
    # Brass corner guards on front top rim
    c.rect(2, 20, 4, 22, yel[4])
    c.px(2, 20, yel[5])
    c.rect(27, 20, 29, 22, org[3])
    c.px(28, 20, yel[4])

    # --- Front Saddle-Leather Elevation, Buckled Straps & Brass Lock (y=22..28) ---
    c.rect(3, 22, 28, 27, cha[3])
    c.hline(3, 28, 22, cha[4])
    c.vline(3, 22, 27, cha[4])
    c.vline(28, 22, 27, cha[2])
    # Brass bottom corner brackets & bracket feet (non-flat bottom edge)
    c.rect(2, 26, 4, 28, yel[3])
    c.px(3, 27, yel[5])
    c.rect(27, 26, 29, 28, org[2])
    c.px(28, 27, yel[4])
    c.hline(7, 24, 28, dkw[0])

    # Two heavy vertical leather straps with golden buckles (x=8..9 and x=22..23)
    for sx in (8, 22):
        c.vline(sx, 20, 28, ced[4])
        c.vline(sx + 1, 20, 28, wod[2])
        c.rect(sx, 24, sx + 1, 25, yel[5])  # gleaming brass buckle!

    # Ornate center brass lock-plate escutcheon (x=14..17, y=22..26)
    c.rect(14, 22, 17, 26, org[2])
    c.rect(14, 22, 17, 25, yel[4])
    c.hline(14, 16, 22, yel[5])
    c.vline(15, 24, 25, dkw[0])  # keyhole slot

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-qd-gear-rack (2x3 = 32x48, Class A)
# 퀴디치 보호대·방망이 장비 선반
# Sports shop wooden rack stacked with leather beater bats, shin guards,
# and flight goggles.
# ---------------------------------------------------------------------------
def make_gear_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    cre = R["cream"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 29, 46, asp[0])

    # Outer Wooden Shop Rack Frame (x=3..28, y=4..45)
    c.rect(3, 5, 28, 44, dkw[0])
    # Carved leg gap at bottom center
    c.rect(4, 43, 6, 45, dkw[0])
    c.vline(5, 43, 44, wod[4])
    c.rect(25, 43, 27, 45, dkw[0])
    c.vline(26, 43, 44, wod[3])

    # --- 3/4 Top Shelf Deck (y=5..10 -> 6px visible top shelf plane!) ---
    c.rect(4, 6, 27, 9, ced[4])
    c.hline(4, 27, 6, wod[4])
    c.hline(4, 27, 10, ced[5])  # front edge highlight
    c.hline(4, 27, 11, dkw[1])

    # Top Shelf Gear: Padded Leather Keeper Helmet (left, x=6..13, y=2..9) + Brass Flight Goggles (right, x=16..25, y=4..9)
    # 1) Leather Quidditch Keeper Helmet
    c.ellipse(9.5, 5.8, 4.0, 3.6, dkw[1])
    c.ellipse(9.3, 5.5, 3.2, 2.8, cha[4])
    c.px(8, 4, cha[6])          # leather crown sheen
    c.vline(9, 3, 8, ced[5])    # padded ridge rib
    c.hline(7, 11, 7, yel[4])   # brass brow band
    # 2) Pair of Brass-Rimmed Flight Goggles with cyan lenses
    c.hline(15, 26, 7, dkw[2])  # leather headstrap
    for gx in (17, 22):
        c.rect(gx, 5, gx + 3, 8, org[3])
        c.hline(gx, gx + 3, 5, yel[5])      # brass lens bezel
        c.rect(gx + 1, 6, gx + 2, 7, gls[4])
        c.px(gx + 1, 6, gls[6])             # bright glass reflection!
    c.hline(20, 21, 6, yel[4])  # nose bridge

    # Vertical wooden side pillars (x=4..5 and x=26..27, y=11..43)
    c.rect(4, 11, 5, 43, wod[4])
    c.vline(5, 11, 43, wod[3])
    c.rect(26, 11, 27, 43, wod[3])
    c.vline(27, 11, 43, wod[2])

    # --- Tier 1 (y=12..23): Three Heavy Hardwood Beater Bats! ---
    c.rect(6, 12, 25, 22, dkw[1])  # recessed dark shelf interior
    # Bat retaining horizontal wood bar across middle (y=16)
    c.hline(6, 25, 16, wod[2])
    bats = [
        (8, flw, cre[5], yel[4]),    # Left polished ash-oak bat
        (15, dkw, red[4], yel[5]),   # Center heavy mahogany/ebony club bat
        (21, ced, grn[4], org[4]),   # Right cedar beater bat
    ]
    for bx, b_rmp, tape_c, pom_c in bats:
        # Thick club barrel at top (y=12..18, 4px wide) tapering to grip handle (y=19..22, 2px wide)
        c.rect(bx, 12, bx + 3, 18, dkw[0])
        c.vline(bx + 1, 13, 18, b_rmp[min(4, len(b_rmp) - 1)])
        c.vline(bx + 2, 13, 18, b_rmp[min(2, len(b_rmp) - 1)])
        c.hline(bx + 1, bx + 2, 12, b_rmp[min(5, len(b_rmp) - 1)])  # rounded barrel crown
        c.px(bx + 1, 14, cre[4])                                     # wood varnish glint
        # Taped grip handle & brass pommel knob
        c.vline(bx + 1, 19, 21, tape_c)
        c.vline(bx + 2, 19, 21, dkw[2])
        c.hline(bx + 1, bx + 2, 22, pom_c)

    # Shelf 1 Ledge (y=23..24 -> 2px visible 3/4 shelf edge)
    c.hline(5, 26, 23, ced[5])
    c.hline(5, 26, 24, wod[3])

    # --- Tier 2 (y=25..34): Buckled Dragon-Hide Shin Guards & Bracers ---
    c.rect(6, 25, 25, 33, dkw[1])
    # Pair 1 (Left x=7..14, y=26..33): Crimson-trimmed brown leather shin guards
    for gx in (7, 11):
        c.rect(gx, 26, gx + 3, 33, dkw[0])
        c.rect(gx + 1, 26, gx + 2, 32, cha[4])
        c.vline(gx + 1, 26, 32, cha[5])
        c.hline(gx + 1, gx + 2, 26, red[4])  # padded scarlet knee-cap trim
        c.px(gx + 1, 28, yel[5])             # upper brass buckle
        c.px(gx + 1, 31, yel[4])             # lower brass buckle
    # Pair 2 (Right x=17..24, y=26..33): Ribbed tan leather arm bracers
    for gx in (17, 21):
        c.rect(gx, 27, gx + 3, 33, dkw[0])
        c.rect(gx + 1, 27, gx + 2, 32, ced[4])
        c.hline(gx + 1, gx + 2, 27, ced[6])
        c.hline(gx + 1, gx + 2, 29, wod[2])  # ribbed leather seam
        c.px(gx + 2, 30, yel[4])

    # Shelf 2 Ledge (y=34..35)
    c.hline(5, 26, 34, ced[5])
    c.hline(5, 26, 35, wod[3])

    # --- Tier 3 / Bottom Bin (y=36..43): Padded Gloves, Spare Goggles & Shop Tag ---
    c.rect(6, 36, 25, 40, dkw[1])
    # Stacked padded Quidditch gloves & rolled crimson/emerald knee wraps
    c.rect(7, 37, 12, 40, cha[3])
    c.hline(7, 11, 37, cha[5])
    c.rect(14, 37, 19, 40, red[3])
    c.hline(14, 18, 37, red[4])
    c.px(16, 38, yel[4])
    c.rect(20, 37, 24, 40, grn[3])
    c.hline(20, 23, 37, grn[4])
    # Front wooden bin kickboard (y=41..43) with small cream stock label
    c.hline(4, 27, 41, ced[5])
    c.rect(5, 42, 26, 43, wod[3])
    c.rect(13, 41, 18, 42, cre[5])
    c.px(14, 42, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-qd-polish-tb (2x2 = 32x32, Class A)
# 빗자루 손질 왁스·가위 관리대
# Workbench with broom tail clippers, tin of handle polish, brass compass,
# and handbook.
# ---------------------------------------------------------------------------
def make_polish_tb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    stl = R["steel"]
    gls = R["glass"]
    grn = R["green"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow under 4 workbench legs
    c.rect(4, 28, 29, 30, asp[0])

    # --- Lower Workbench Frame, Drawer, Stretcher Shelf & Legs (y=17..29) ---
    # Rear legs peeking slightly behind lower shelf
    c.rect(5, 19, 7, 26, dkw[1])
    c.rect(24, 19, 26, 26, dkw[1])

    # Lower 3/4 stretcher shelf (x=5..26, y=23..26) holding chamois cloth & spare twigs
    c.rect(5, 23, 26, 26, dkw[0])
    c.rect(6, 24, 25, 25, wod[3])
    c.hline(6, 25, 25, ced[4])
    # Folded buffing chamois cloth on left of lower shelf
    c.rect(8, 22, 14, 24, cre[4])
    c.hline(8, 13, 22, cre[6])
    # Small bundle of spare birch tail-twigs on right of lower shelf
    c.hline(17, 23, 23, strw[4])
    c.hline(16, 24, 24, flw[3])
    c.px(20, 23, red[4])  # twine tie

    # Front apron & tool drawer (x=4..27, y=17..22)
    c.rect(4, 17, 27, 22, dkw[0])
    c.rect(5, 18, 26, 21, wod[3])
    # Left sliding drawer (x=6..15, y=18..21) + Right sliding drawer (x=17..25, y=18..21)
    for dx0, dx1 in ((6, 15), (17, 25)):
        c.frame(dx0, 18, dx1, 21, dkw[2])
        c.hline(dx0 + 1, dx1 - 1, 19, ced[3])
        c.px((dx0 + dx1) // 2, 19, yel[5])  # brass drawer knob

    # Front sturdy oak legs (x=3..5 and x=26..28, y=17..29)
    for lx in (3, 26):
        c.rect(lx, 17, lx + 2, 29, dkw[0])
        c.vline(lx + 1, 18, 28, ced[4] if lx == 3 else wod[3])
        c.px(lx + 1, 28, wod[2])

    # --- Prominent 3/4 Oak Workbench Tabletop (x=1..30, y=5..17 -> 12px deep top plane!) ---
    c.rect(1, 5, 30, 17, dkw[0])
    # Raised rear tool lip guard along back of bench (y=4..5)
    c.rect(2, 4, 29, 6, dkw[1])
    c.hline(3, 28, 5, ced[5])
    # Seasoned oak plank surface (y=6..15)
    c.rect(2, 6, 29, 15, ced[4])
    c.hline(2, 29, 6, ced[3])
    for py in (9, 12):
        c.hline(2, 29, py, wod[3])      # horizontal plank seam
        c.hline(2, 29, py + 1, ced[5])  # sunlit plank edge
    # Crisp 3/4 front tabletop bevel & thickness (y=15..17)
    c.hline(2, 29, 15, ced[6])
    c.hline(2, 29, 16, flw[3])
    c.hline(2, 29, 17, dkw[1])

    # --- Four Broom-Care Kit Items on the 3/4 Tabletop ---
    # 1) Open Round Red/Gold Tin of Handle Polish Wax (x=4..9, y=7..12) + Lid beside it
    c.rect(4, 8, 9, 12, red[1])
    c.rect(5, 8, 8, 11, red[4])
    c.hline(5, 8, 8, yel[4])          # golden tin rim
    c.rect(5, 9, 8, 10, cre[5])       # creamy beeswax polish inside!
    c.px(6, 9, cre[6])
    # Small round tin lid resting at x=4..6, y=12..14
    c.rect(4, 12, 6, 14, yel[3])
    c.px(5, 13, red[4])

    # 2) Silver Broom-Tail Twig Clippers / Shears (x=11..17, y=9..14)
    # Crossed gleaming steel shear blades pointing top-left
    c.line(11, 9, 14, 12, stl[6])
    c.line(13, 9, 14, 12, stl[4])
    c.px(13, 11, yel[5])              # brass pivot screw
    # Curved dark-wood / brass grip handles pointing bottom-right
    c.line(14, 12, 13, 14, dkw[3])
    c.line(15, 12, 17, 14, dkw[2])
    c.px(13, 14, org[4])
    c.px(17, 14, org[4])

    # 3) Clip-on Brass Broom Compass (x=14..17, y=6..8)
    c.rect(14, 6, 17, 8, org[3])
    c.hline(14, 16, 6, yel[5])        # gleaming brass bezel
    c.rect(15, 7, 16, 7, gls[5])      # glass compass dial
    c.px(15, 7, red[4])               # tiny red north needle!

    # 4) Open "Handbook of Do-It-Yourself Broomcare" (x=19..28, y=7..14)
    c.rect(19, 8, 28, 14, grn[0])     # emerald hardcover binding & shadow
    c.rect(19, 7, 27, 13, grn[3])     # hardcover edges
    # Open left & right cream parchment pages (x=20..27, y=8..12)
    c.rect(20, 8, 23, 12, cre[6])     # sunlit left page
    c.rect(24, 8, 27, 12, cre[5])     # right page
    c.vline(23, 8, 12, cre[3])        # center book spine crease
    # Tiny broom diagram & ink lines on open pages!
    c.hline(21, 22, 9, dkw[3])
    c.hline(21, 22, 11, dkw[2])
    c.line(25, 9, 26, 11, flw[3])     # mini broom illustration on right page!
    c.px(26, 11, yel[4])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-qd-jersey-mn (2x3 = 32x48, Class A)
# 퀴디치 선수 유니폼 마네킹
# Shop mannequin wearing crimson-and-gold quilted Quidditch robe with padded
# leather gloves.
# ---------------------------------------------------------------------------
def make_jersey_mn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow under round wooden stand
    c.ellipse(16.5, 44.5, 9.0, 2.2, asp[0])

    # --- Turned Mahogany & Brass Tailor Mannequin Stand (y=35..45) ---
    # 3/4 Circular Wooden Plinth Base (x=9..22, y=40..45 -> 4px top + 2px rim)
    c.ellipse(15.5, 42.8, 7.0, 2.5, dkw[0])
    c.ellipse(15.5, 42.0, 6.2, 2.0, wod[3])
    c.ellipse(15.2, 41.6, 5.0, 1.4, ced[4])
    c.hline(12, 19, 43, ced[5])  # front bevel highlight
    # Brass ferrule & wooden center pole (x=14..17, y=34..41)
    c.rect(14, 34, 17, 41, dkw[1])
    c.vline(15, 34, 40, wod[4])
    c.vline(16, 34, 40, wod[2])
    c.rect(14, 40, 17, 41, yel[4])
    c.px(15, 40, yel[5])

    # --- Turned Wooden Neck Finial Knob & 3/4 Collar Top (y=3..11) ---
    # Wooden neck spindle & finial ball (x=14..17, y=3..8)
    c.rect(14, 3, 17, 7, dkw[1])
    c.rect(15, 3, 16, 5, ced[4])
    c.px(15, 3, ced[6])  # top-left finial sheen
    c.hline(14, 17, 6, yel[4])  # brass neck collar

    # 3/4 Broad Padded Quidditch Shoulders & Open Collar Plane (x=6..25, y=7..12)
    c.ellipse(15.5, 10.0, 9.8, 3.4, mpl[0])
    c.ellipse(15.5, 9.6, 9.0, 2.7, red[3])
    # Golden-yellow ribbed knit team jersey visible inside open V-collar (x=12..19, y=7..12)
    c.rect(12, 7, 19, 11, org[3])
    c.rect(13, 8, 18, 11, yel[4])
    c.vline(14, 8, 11, yel[5])
    c.vline(16, 8, 11, org[3])  # knit rib groove
    # Quilted padded crimson shoulder pauldrons with bright gold piping!
    c.rect(7, 8, 11, 11, red[4])
    c.hline(7, 11, 8, red[5])
    c.hline(7, 11, 11, yel[4])
    c.rect(20, 8, 24, 11, red[3])
    c.hline(20, 23, 8, red[4])
    c.hline(20, 24, 11, yel[4])

    # --- Quilted Crimson-and-Gold Match Tunic & Laced Chest (y=12..24) ---
    c.rect(9, 12, 22, 24, mpl[0])
    c.rect(10, 12, 21, 23, red[3])
    # Left sunlit torso side vs right shaded side + quilted diamond stitch lines
    c.rect(10, 12, 14, 22, red[4])
    for qy in (14, 17, 20):
        c.hline(10, 13, qy, red[3])
        c.hline(18, 21, qy, mpl[2])
    # Front laced leather plastron cords down center chest (x=14..17, y=12..21)
    c.rect(14, 12, 17, 21, mpl[1])
    for ly in (13, 15, 17, 19):
        c.hline(14, 17, ly, cre[5])
        c.px(14, ly, yel[4])  # brass eyelets
        c.px(17, ly, yel[3])
    # Golden House Lion/Shield Crest on left breast (x=11..12, y=13..15)
    c.rect(11, 13, 12, 15, yel[4])
    c.px(11, 13, yel[5])
    c.px(12, 15, org[3])

    # Cinched Dragon-Hide Waist Belt & Gleaming Gold Buckle (x=9..22, y=22..24)
    c.rect(9, 22, 22, 24, dkw[1])
    c.hline(10, 21, 23, cha[4])
    c.rect(14, 22, 17, 24, yel[4])
    c.px(14, 22, yel[5])
    c.px(15, 23, dkw[1])

    # --- Sleeves & Padded Leather Quidditch Gauntlet Gloves (x=5..9 & x=22..26, y=11..29) ---
    # Left Sleeve & Gauntlet (top-left lit)
    c.rect(5, 11, 9, 21, mpl[0])
    c.rect(6, 11, 8, 20, red[4])
    c.vline(6, 12, 19, red[5])
    c.hline(6, 8, 16, yel[4])   # gold armband stripe
    # Left Padded Brown Leather Glove (x=5..8, y=21..28)
    c.rect(5, 21, 8, 28, dkw[1])
    c.rect(6, 21, 7, 27, cha[5])
    c.hline(5, 8, 21, cha[6])   # flared gauntlet cuff
    c.hline(6, 7, 23, wod[2])   # knuckle rib
    c.px(6, 22, yel[5])         # cuff strap buckle
    c.px(8, 25, cha[4])         # thumb

    # Right Sleeve & Gauntlet (shaded side)
    c.rect(22, 11, 26, 21, mpl[0])
    c.rect(23, 11, 25, 20, red[2])
    c.vline(23, 12, 19, red[3])
    c.hline(23, 25, 16, yel[3])  # gold armband stripe
    # Right Padded Brown Leather Glove (x=23..26, y=21..28)
    c.rect(23, 21, 26, 28, dkw[1])
    c.rect(24, 21, 25, 27, cha[3])
    c.hline(23, 26, 21, cha[4])  # flared gauntlet cuff
    c.hline(24, 25, 23, dkw[2])
    c.px(24, 22, yel[4])
    c.px(23, 25, cha[3])         # thumb

    # --- Flared Split Crimson-and-Gold Match Robe Skirt (x=7..24, y=25..37) ---
    for sy in range(25, 38):
        flare = (sy - 25) // 4
        lx = 9 - flare
        rx = 22 + flare
        c.px(lx, sy, mpl[0])
        c.px(rx, sy, mpl[0])
        # Left skirt panel (crimson + gold outer/bottom border)
        for sx in range(lx + 1, 15):
            if sx == lx + 1 or sy == 36:
                col = yel[5] if sx < 12 else yel[4]
            elif sx <= lx + 3:
                col = red[4]
            else:
                col = red[3]
            c.px(sx, sy, col)
        # Center split showing tan riding breeches & dark inner lining (x=15..16)
        if sy <= 33:
            c.px(15, sy, cre[4])
            c.px(16, sy, cre[3])
        else:
            c.px(15, sy, dkw[1])
            c.px(16, sy, wod[4])
        # Right skirt panel
        for sx in range(17, rx):
            if sx == rx - 1 or sy == 36:
                col = yel[3]
            elif sx == 17:
                col = yel[4]
            else:
                col = red[2] if sx > 19 else red[3]
            c.px(sx, sy, col)
        if sy == 37:
            c.hline(lx + 1, 14, 37, mpl[0])
            c.hline(17, rx - 1, 37, mpl[0])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-qd-trophy-pd (2x3 = 32x48, Class A)
# 황금 퀴디치 우승컵 대리석 좌대
# Polished stone display pedestal holding a gleaming twin-handled silver
# championship cup (with gilded Quidditch reliefs & golden winged-snitch finial).
# ---------------------------------------------------------------------------
def make_trophy_pd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    con = R["concrete"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 44, 28, 46, asp[0])
    c.hline(7, 27, 47, asp[1])

    # --- Polished White Marble Display Pedestal (x=5..26, y=23..45) ---
    # 1) Stepped Wider Marble Plinth Foot (x=5..26, y=40..45)
    c.rect(5, 40, 26, 45, con[0])
    c.rect(6, 41, 25, 42, whi[5])  # 3/4 plinth top bevel
    c.hline(6, 25, 42, whi[6])
    c.rect(6, 43, 25, 44, cwh[3])  # plinth front face
    c.hline(6, 25, 40, yel[4])     # gilded brass base molding ring

    # 2) Fluted Marble Column Shaft (x=7..24, y=29..39)
    c.rect(7, 29, 24, 39, con[1])
    c.rect(8, 29, 23, 39, whi[5])
    c.vline(8, 29, 39, whi[6])     # sunlit left column corner
    c.vline(9, 29, 39, whi[6])
    c.vline(22, 29, 39, cwh[3])    # shaded right column corner
    c.vline(23, 29, 39, cwh[2])
    # Subtle fluting & natural diagonal grey marble veining
    for fx in (11, 15, 19):
        c.vline(fx, 30, 38, cwh[3])
    c.line(9, 31, 12, 34, cwh[2])
    c.line(18, 35, 21, 38, cwh[2])
    # Engraved Gilded Brass Championship Plaque on front of marble shaft (x=11..20, y=32..36)
    c.rect(11, 32, 20, 36, org[2])
    c.rect(12, 33, 19, 35, yel[4])
    c.hline(12, 18, 33, yel[5])
    c.px(14, 34, org[3])
    c.px(16, 34, org[3])

    # 3) 3/4 Polished Marble Capital Slab & Velvet Cushion (x=6..25, y=22..28 -> 6px top plane!)
    c.rect(6, 22, 25, 28, con[0])
    c.rect(7, 23, 24, 26, whi[5])
    c.hline(7, 24, 23, cwh[4])
    c.hline(7, 24, 27, whi[6])     # crisp front marble cornice edge
    c.hline(7, 24, 28, yel[4])     # gilded under-cornice trim
    # Crimson velvet trophy cushion inset on top of pedestal (x=9..22, y=23..26)
    c.rect(9, 23, 22, 25, red[2])
    c.hline(10, 21, 24, red[4])
    c.hline(9, 22, 26, yel[4])     # gold braid around cushion

    # --- Gleaming Twin-Handled Silver & Gold Quidditch Championship Cup (y=2..24) ---
    # Stepped Silver-and-Gold Trophy Foot & Baluster Stem (x=11..20, y=17..24)
    c.ellipse(15.5, 23.2, 4.8, 1.6, stl[1])
    c.ellipse(15.5, 22.8, 4.2, 1.3, cwh[4])
    c.hline(12, 18, 22, whi[6])
    c.hline(12, 19, 21, yel[4])    # golden foot ring
    # Slender stem & knop (x=14..17, y=17..20)
    c.rect(14, 17, 17, 20, stl[2])
    c.vline(15, 17, 20, whi[6])
    c.hline(13, 18, 18, yel[5])    # golden knop collar

    # Twin Ornate Sweeping Silver Scroll Handles (Left x=5..10, Right x=21..26, y=7..16)
    # Left handle
    c.line(10, 8, 6, 8, whi[6])
    c.vline(5, 9, 12, whi[6])
    c.vline(6, 9, 13, cwh[4])
    c.line(6, 13, 10, 15, cwh[4])
    c.line(7, 14, 11, 16, stl[2])
    c.px(5, 8, yel[5])             # gilded acanthus scroll tip!
    # Right handle
    c.line(21, 8, 25, 8, cwh[5])
    c.vline(26, 9, 12, stl[3])
    c.vline(25, 9, 13, cwh[4])
    c.line(25, 13, 21, 15, stl[3])
    c.line(24, 14, 20, 16, stl[1])
    c.px(26, 8, yel[4])            # gilded acanthus scroll tip!

    # Sculpted Sterling-Silver Chalice Bowl (x=9..22, y=6..17)
    for by in range(7, 18):
        shrink = 0 if by <= 12 else (1 if by <= 15 else 2)
        lx = 9 + shrink
        rx = 22 - shrink
        c.px(lx, by, stl[1])
        c.px(rx, by, stl[1])
        for bx in range(lx + 1, rx):
            if bx in (lx + 1, lx + 2):
                col = whi[6]       # dazzling vertical specular reflection!
            elif bx <= 15:
                col = cwh[5]
            elif bx <= 18:
                col = cwh[4]
            else:
                col = stl[3]       # cylindrical shaded right side
            c.px(bx, by, col)

    # Embossed Golden Quidditch Triple-Hoop Relief Medallion on Cup Chest (x=13..18, y=10..14)
    c.hline(10, 21, 10, yel[4])    # upper gilded frieze band
    c.px(12, 10, yel[5])
    c.rect(14, 11, 17, 14, org[3])
    c.rect(14, 11, 16, 13, yel[4])
    c.px(15, 11, yel[5])           # miniature raised gold crest

    # 3/4 Elliptical Rim, Domed Silver Lid & Golden Winged-Snitch Finial (y=2..8)
    c.ellipse(15.5, 7.2, 6.6, 1.8, stl[2])
    c.ellipse(15.5, 6.8, 5.8, 1.4, cwh[5])
    c.hline(10, 20, 8, whi[6])     # crisp front lip of cup rim
    # Stepped domed silver lid (y=5..6)
    c.ellipse(15.5, 5.6, 4.2, 1.2, cwh[5])
    c.hline(13, 16, 5, whi[6])
    # Tiny Golden Winged Snitch Finial crowning the championship trophy (y=2..4)!
    c.rect(15, 3, 16, 4, yel[5])
    c.px(16, 4, org[4])
    c.hline(12, 14, 2, whi[6])     # left silver finial wing
    c.px(13, 3, yel[5])
    c.hline(17, 19, 2, cwh[5])     # right silver finial wing
    c.px(18, 3, yel[4])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-qd-hoop-mini (2x3 = 32x48, Class A)
# 상점 장식용 미니 황금 퀴디치 골대
# Decorative miniature triple brass goal-hoop model standing on a carved oak base.
# ---------------------------------------------------------------------------
def make_hoop_mini() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    fol = R["foliage"]
    grn = R["green"]
    cre = R["cream"]
    red = R["red"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow under carved oval oak base
    c.ellipse(16.5, 44.5, 12.5, 2.4, asp[0])

    # --- Carved Oval Oak Base Inset with Miniature Green Pitch Turf (x=3..28, y=35..45) ---
    # Front carved mahogany plinth elevation (y=38..45)
    c.ellipse(15.5, 41.8, 12.2, 3.2, dkw[0])
    c.ellipse(15.5, 41.2, 11.4, 2.6, wod[3])
    # 3/4 Top Oval Oak Rim (y=35..41 -> 7px deep 3/4 horizontal top surface!)
    c.ellipse(15.5, 38.5, 12.0, 3.3, dkw[1])
    c.ellipse(15.5, 38.3, 11.2, 2.7, ced[4])
    c.hline(7, 23, 41, ced[5])     # sunlit front lip of carved oak rim
    # Miniature lush green Quidditch pitch oval inlaid inside oak top (x=6..25, y=36..40)
    c.ellipse(15.5, 38.2, 9.2, 1.9, fol[2])
    c.ellipse(15.3, 38.0, 8.2, 1.5, grn[3])
    # Crisp white pitch boundary & goal-crease chalk arc on miniature turf!
    c.hline(10, 21, 38, fol[4])
    c.px(9, 38, cre[5])
    c.px(15, 37, cre[5])
    c.px(22, 38, cre[5])
    # Engraved brass commemorative plaque on front base (x=13..18, y=42..43)
    c.rect(13, 42, 18, 43, org[3])
    c.hline(13, 17, 42, yel[5])

    # --- Three Staggered Polished Brass Goal Masts & Hollow Brass Goal Hoops ---
    # Left Hoop (medium height), Center Hoop (tallest flagship), Right Hoop (lower height)
    posts = [
        # (px_col, base_y, neck_y, hoop_cy, rx_o, ry_o, ribbon_c)
        (8, 38, 18, 13.0, 4.2, 4.6, red[4]),    # Left brass goal post
        (16, 37, 12, 6.8, 4.4, 4.8, yel[5]),    # Center tallest brass goal post
        (24, 38, 22, 17.0, 4.2, 4.6, blu[4]),   # Right brass goal post
    ]

    for px_c, base_y, neck_y, h_cy, rx_o, ry_o, rib_c in posts:
        # Brass mounting flange socket on miniature turf
        c.rect(px_c - 1, base_y - 1, px_c + 1, base_y, org[3])
        c.px(px_c - 1, base_y - 1, yel[5])

        # Slender turned brass mast pole with 2px shaded cylinder + ornamental ring collars
        for py in range(neck_y, base_y):
            c.px(px_c - 1, py, yel[4] if py % 6 != 0 else yel[5])
            c.px(px_c, py, org[3] if py % 6 != 0 else yel[4])
        # Ornamental brass knop collar just below hoop neck
        c.hline(px_c - 2, px_c + 1, neck_y, org[3])
        c.hline(px_c - 1, px_c, neck_y - 1, yel[5])
        # Tiny fluttering house-color silk pennant ribbon tied below collar!
        c.px(px_c - 2, neck_y + 2, rib_c)
        c.px(px_c - 3, neck_y + 3, rib_c)

        # Hollow 3/4 Circular Brass Goal Hoop Ring (transparent interior!)
        cx_f = px_c - 0.5
        # Outer dark-brass contour ring + gleaming gold inner body
        c.ring(cx_f, h_cy, rx_o, ry_o, rx_o - 2.0, ry_o - 2.1, org[2])
        c.ring(cx_f, h_cy, rx_o - 0.4, ry_o - 0.4, rx_o - 1.7, ry_o - 1.8, yel[4])
        # Top-left bright gold specular highlights on the ring!
        c.px(int(cx_f - 2), int(h_cy - 3), yel[5])
        c.px(int(cx_f - 1), int(h_cy - 4), cre[6])
        c.px(int(cx_f - 3), int(h_cy - 1), yel[5])
        c.px(int(cx_f - 3), int(h_cy), yel[5])
        c.px(int(cx_f + 1), int(h_cy + 3), yel[5])  # inner bottom-right rebound highlight

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-qd-flag-rack (2x2 = 32x32, Class A)
# 팀 응원 깃발·스카프 판매 거치대
# Retail wooden stand bristling with colorful house team pennants and megaphones.
# ---------------------------------------------------------------------------
def make_flag_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    cre = R["cream"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow under barrel stand
    c.ellipse(16.5, 29.2, 10.5, 2.0, asp[0])

    # --- Fan of Colorful House Pennants & Dowel Sticks Rising Above Stand (y=1..17) ---
    # 1) Upper-Center Emerald & Silver Pennant (x=13..24, y=2..8)
    c.vline(13, 2, 16, cre[4])     # pale birch flagstick
    c.px(13, 1, yel[5])            # brass ball tip
    for dx in range(1, 11):
        half = max(0, (10 - dx) // 3)
        cy_p = 5
        for fy in range(cy_p - half, cy_p + half + 1):
            col = cwh[5] if fy == cy_p else (grn[4] if fy < cy_p else grn[2])
            c.px(13 + dx, fy, col)

    # 2) Upper-Left Crimson & Gold Pennant waving left (x=2..11, y=4..11)
    c.line(11, 16, 10, 4, cre[5])  # slightly angled flagstick
    c.px(10, 3, yel[5])
    for dx in range(1, 9):
        half = max(0, (9 - dx) // 3)
        cy_p = 7
        for fy in range(cy_p - half, cy_p + half + 1):
            col = yel[5] if (dx in (2, 5) or fy == cy_p) else (red[4] if fy < cy_p else red[2])
            c.px(10 - dx, fy, col)

    # 3) Upper-Right Royal-Blue & Bronze Pennant waving right (x=19..29, y=5..11)
    c.line(18, 16, 19, 5, cre[4])
    c.px(19, 4, yel[5])
    for dx in range(1, 10):
        half = max(0, (10 - dx) // 3)
        cy_p = 8
        for fy in range(cy_p - half, cy_p + half + 1):
            col = org[4] if fy == cy_p else (blu[4] if fy < cy_p else blu[2])
            c.px(19 + dx, fy, col)

    # 4) Mid-Front Golden-Yellow & Charcoal Badger Pennant (x=7..16, y=10..15)
    c.vline(15, 9, 17, cre[5])
    c.px(15, 8, yel[5])
    for dx in range(1, 8):
        half = max(0, (8 - dx) // 3)
        cy_p = 12
        for fy in range(cy_p - half, cy_p + half + 1):
            col = kur[1] if dx % 3 == 0 else (yel[5] if fy <= cy_p else yel[3])
            c.px(15 - dx, fy, col)

    # --- Slatted Oak Barrel Retail Stand (x=6..25, y=14..29) ---
    # 3/4 Open Top Rim of Wooden Barrel Stand (y=14..18 -> 5px deep visible opening!)
    c.ellipse(15.5, 16.2, 9.2, 2.5, dkw[0])
    c.ellipse(15.5, 16.2, 8.2, 1.9, ced[4])
    c.ellipse(15.5, 16.3, 6.8, 1.3, dkw[1])  # dark open barrel interior
    # Extra rolled scarf ends & flag dowels peeking inside barrel mouth
    c.rect(10, 15, 12, 16, red[4])
    c.rect(16, 15, 18, 16, blu[4])
    c.hline(9, 22, 18, ced[5])               # crisp sunlit front wooden rim!

    # Cylindrical wooden staves body (y=18..28) with iron hoops
    for by in range(18, 29):
        taper = 1 if by >= 27 else 0
        lx = 7 + taper
        rx = 24 - taper
        c.px(lx, by, dkw[0])
        c.px(rx, by, dkw[0])
        for bx in range(lx + 1, rx):
            if (bx - 8) % 3 == 0:
                col = dkw[2]                 # vertical stave groove
            elif bx <= 12:
                col = ced[4]                 # sunlit left staves
            elif bx <= 18:
                col = wod[4]
            else:
                col = wod[2]                 # shaded right staves
            c.px(bx, by, col)

    # Riveted wrought-iron barrel hoops at y=20 and y=26
    for hy in (20, 26):
        c.hline(7, 24, hy, kur[2])
        c.hline(8, 15, hy, stl[3])
        c.px(10, hy, stl[5])                 # iron rivet glint
        c.px(19, hy, stl[4])

    # --- Draped Striped House Supporter Scarf over Front-Left Rim (x=7..13, y=17..26) ---
    for sy in range(17, 25):
        stripe_gold = (sy // 2) % 2 == 0
        c.px(8, sy, dkw[1])
        c.px(9, sy, yel[5] if stripe_gold else red[4])
        c.px(10, sy, yel[4] if stripe_gold else red[3])
        c.px(11, sy, org[3] if stripe_gold else red[2])
        c.px(12, sy, dkw[1])
    # Knitted golden tassel fringe at bottom of scarf (y=25)
    c.px(9, 25, yel[5])
    c.px(11, 25, yel[4])

    # --- Conical Painted Supporter Megaphone Hooked/Protruding on Right (x=18..29, y=12..19) ---
    # Brass mouthpiece at barrel rim (x=18..19, y=16..17) flaring up-right to wide cone mouth (x=26..28, y=12..17)
    c.rect(18, 16, 19, 17, yel[5])
    for step in range(1, 8):
        mx = 19 + step
        top_m = 16 - (step * 3) // 5
        bot_m = 17 + (step // 4)
        for my in range(top_m, bot_m + 1):
            if step in (3, 4):
                col = yel[5] if my == top_m else yel[4]  # gold stripe around megaphone cone
            else:
                col = red[4] if my <= top_m + 1 else red[2]
            c.px(mx, my, col)
    # 3/4 Oval Open Mouth of Megaphone at right end (x=27..29, y=12..18)
    c.ellipse(28.0, 15.0, 1.4, 2.8, yel[4])
    c.vline(28, 13, 17, dkw[0])              # dark acoustic cone interior!
    c.px(27, 12, yel[5])
    # Tiny brass megaphone grip handle underneath (x=22..24, y=18..19)
    c.hline(22, 24, 18, yel[4])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-qd-snitch-cs (1x2 = 16x32, Class A)
# 황금 스니치 유리 구체 진열 받침
# Bell-jar glass case on velvet plinth displaying a fluttering golden winged snitch.
# ---------------------------------------------------------------------------
def make_snitch_cs() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(8.2, 29.2, 5.8, 1.6, asp[0])

    # --- Turned Mahogany Pedestal & 3/4 Velvet Plinth Base (x=2..13, y=18..29) ---
    # Stepped circular mahogany base foot (x=2..13, y=24..29)
    c.rect(3, 24, 12, 28, dkw[0])
    c.hline(2, 13, 27, dkw[0])
    c.hline(4, 11, 29, dkw[0])
    c.hline(3, 12, 26, wod[3])
    c.hline(3, 10, 27, ced[4])     # sunlit front base molding
    c.hline(4, 11, 25, yel[4])     # brass decorative ring around pedestal waist
    c.px(5, 25, yel[5])

    # Upper pedestal collar & 3/4 Crimson Velvet Cushion Plinth (x=2..13, y=18..24 -> 6px 3/4 top!)
    c.rect(2, 19, 13, 24, dkw[0])
    c.hline(3, 12, 23, ced[4])     # mahogany rim under glass
    c.hline(3, 12, 22, yel[4])     # gleaming brass bell-jar seating channel
    c.px(4, 22, yel[5])
    # 3/4 Crimson velvet dome pad inside base of jar (x=4..11, y=18..21)
    c.rect(4, 19, 11, 21, red[2])
    c.hline(5, 10, 18, red[3])
    c.hline(5, 9, 19, red[4])      # warm spotlight glow on velvet cushion

    # --- Crystal Bell-Jar Glass Dome (x=3..12, y=3..21) ---
    # Glass dome top knob finial (x=7..8, y=3..4)
    c.rect(7, 3, 8, 4, gls[4])
    c.px(7, 3, whi[6])

    # Deep rich glass interior backing so the golden snitch & silver wings gleam (y=6..18)
    c.rect(4, 7, 11, 18, gls[0])
    c.hline(5, 10, 6, gls[0])

    # Rounded glass dome arch & side cylinder contours (soft dark-blue glass outline, zero black!)
    c.hline(5, 10, 5, gls[3])
    c.px(4, 6, gls[4])
    c.px(11, 6, gls[2])
    c.vline(3, 7, 20, gls[3])      # left glass contour
    c.vline(12, 7, 20, gls[2])     # right glass contour
    c.hline(4, 11, 21, gls[5])     # front curved glass base rim resting in brass channel

    # --- Fluttering Golden Winged Snitch Inside the Bell-Jar (y=8..17) ---
    # Delicate brass hover-pin / magical golden sparkle motes below snitch
    c.px(7, 17, yel[3])
    c.px(9, 16, yel[4])

    # Outstretched swept-upward silver-white feathered wings!
    # Left wing (x=4..6, y=8..12)
    c.px(4, 8, whi[6])
    c.hline(4, 5, 9, whi[6])
    c.hline(5, 6, 10, cwh[5])
    c.px(6, 11, yel[5])            # golden wing-joint hinge
    # Right wing (x=9..11, y=8..12)
    c.px(11, 8, whi[6])
    c.hline(10, 11, 9, cwh[5])
    c.hline(9, 10, 10, cwh[4])
    c.px(9, 11, yel[4])            # golden wing-joint hinge

    # Gleaming Golden Snitch Sphere (x=6..9, y=12..15)
    c.rect(6, 12, 9, 15, yel[4])
    c.px(6, 12, cre[6])            # brilliant specular gold pinpoint
    c.px(7, 12, yel[5])
    c.px(6, 13, yel[5])
    c.px(9, 14, org[3])            # warm golden core shadow
    c.hline(7, 9, 15, org[3])

    # Curved Bell-Jar Glass Specular Highlight Streaks (drawn subtly along left edge)
    c.px(5, 6, whi[6])
    c.vline(4, 7, 13, gls[6])
    c.px(4, 15, gls[5])
    c.vline(11, 14, 18, gls[3])    # subtle back-right glass refraction

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-qd-broom-dsp", 3, 2, "Class A", make_broom_dsp),
    ("wz-w02-qd-broom-rk", 3, 3, "Class A", make_broom_rk),
    ("wz-w02-qd-ball-chest", 2, 2, "Class A", make_ball_chest),
    ("wz-w02-qd-gear-rack", 2, 3, "Class A", make_gear_rack),
    ("wz-w02-qd-polish-tb", 2, 2, "Class A", make_polish_tb),
    ("wz-w02-qd-jersey-mn", 2, 3, "Class A", make_jersey_mn),
    ("wz-w02-qd-trophy-pd", 2, 3, "Class A", make_trophy_pd),
    ("wz-w02-qd-hoop-mini", 2, 3, "Class A", make_hoop_mini),
    ("wz-w02-qd-flag-rack", 2, 2, "Class A", make_flag_rack),
    ("wz-w02-qd-snitch-cs", 1, 2, "Class A", make_snitch_cs),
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
        "W02 Diagon Alley & Hogsmeade Shops - Batch w02_b08 Quidditch & Broomstick Supplies (4x QA + 1x | fable-city.json)",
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

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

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
