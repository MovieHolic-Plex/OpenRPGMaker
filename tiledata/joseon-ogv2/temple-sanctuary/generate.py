#!/usr/bin/env python3
"""
1-Pass Carbon Medium Generator: Joseon/Baram Mountain Temple, Shamanic & Celestial Sanctuary
Produces 6 strict 16px-grid 3/4 top-down pixel-art objects locked to palettes/fable-city.json.
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for hx in hex_list:
            hx = hx.lstrip("#")
            rgb = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append(rgb)
            allowed.add(rgb[:3])
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED = load_palette()


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col):
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[x, y] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col=None, inner_col=None):
        """Jagged organic contact shadow (never anti-aliased, anchored bottom-right)."""
        if col is None:
            col = R["asphalt"][0]
        if inner_col is None:
            inner_col = R["ink"][0]
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                if 0 <= x < self.w and 0 <= y < self.h:
                    dx = (x - cx) / max(1.0, rx)
                    dy = (y - cy) / max(1.0, ry)
                    # Slight pixel-art dithered edge tooth like keyaki standard
                    tooth = 0.06 * (((x * 7 + y * 13) % 5) - 2)
                    d2 = dx * dx + dy * dy + tooth
                    if d2 <= 0.62:
                        if self.get(x, y)[3] == 0:
                            self.set(x, y, inner_col)
                    elif d2 <= 1.0:
                        if self.get(x, y)[3] == 0:
                            self.set(x, y, col)


def hhash(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


def draw_dancheong_beam(c: Canvas, x0: int, x1: int, y0: int, h: int = 5):
    """Authentic Joseon morucho/geumdancheong eaves beam (teal, vermilion, gold, indigo)."""
    cx = (x0 + x1) // 2
    for y in range(y0, y0 + h):
        ry = y - y0
        for x in range(x0, x1 + 1):
            dx = abs(x - cx)
            if ry == 0:
                c.set(x, y, R["darkwood"][0])
            elif ry == h - 1:
                c.set(x, y, R["teal"][0] if dx % 4 != 0 else R["maple"][0])
            else:
                # Alternating lotus/bracket motifs every 6px
                m = dx % 6
                if m in (0, 1):
                    col = R["teal"][4] if ry == 1 else R["teal"][2]
                elif m == 2:
                    col = R["yellow"][4] if ry == 2 else R["teal"][3]
                elif m in (3, 4):
                    col = R["red"][4] if ry == 1 else R["red"][2]
                else:
                    col = R["midori"][5] if ry == 2 else R["navy"][1]
                # Darken slightly toward outer ends under eave shadow
                if x < x0 + 3 or x > x1 - 3:
                    col = R["teal"][1] if m < 3 else R["maple"][1]
                c.set(x, y, col)


def draw_gongpo_cluster(c: Canvas, cx: int, y0: int):
    """Multi-step Korean dapo bracket set (공포) in crimson, celadon teal, and gold."""
    # Upper wide bracket arm
    for dx in range(-4, 5):
        col = R["teal"][3] if abs(dx) in (2, 3) else (R["red"][3] if abs(dx) <= 1 else R["teal"][1])
        c.set(cx + dx, y0, col)
    c.set(cx, y0, R["yellow"][4])
    # Middle bracket step
    for dx in range(-3, 4):
        col = R["red"][3] if abs(dx) == 2 else (R["teal"][4] if abs(dx) == 1 else R["yellow"][3])
        c.set(cx + dx, y0 + 1, col)
    # Lower bracket block (주두/소로)
    for dx in range(-2, 3):
        col = R["maple"][1] if abs(dx) == 2 else R["red"][2]
        c.set(cx + dx, y0 + 2, col)
    c.set(cx, y0 + 2, R["yellow"][4])


def draw_crimson_pillar(c: Canvas, x0: int, x1: int, y0: int, y1: int, collar_h: int = 5):
    """Cylindrical Joseon baeheullim vermilion pillar with top meoricho dancheong collar."""
    w = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            rx = x - x0
            # Outer contour
            if rx == 0:
                c.set(x, y, R["maple"][0])
                continue
            if rx == w - 1:
                c.set(x, y, R["darkwood"][0])
                continue
            if ry < collar_h:
                # Meoricho dancheong collar (teal + gold lotus band)
                if ry == 0:
                    c.set(x, y, R["navy"][0])
                elif ry == collar_h - 1:
                    c.set(x, y, R["yellow"][3] if 1 < rx < w - 2 else R["teal"][1])
                else:
                    if (rx + ry) % 3 == 0:
                        c.set(x, y, R["yellow"][4] if rx < w // 2 + 1 else R["yellow"][2])
                    elif rx <= w // 2:
                        c.set(x, y, R["teal"][4] if ry == 1 else R["teal"][3])
                    else:
                        c.set(x, y, R["teal"][2] if ry == 1 else R["teal"][1])
            else:
                # Cylindrical crimson lacquer wood shading (top-left light)
                t = rx / max(1, w - 1)
                grain = 1 if hhash(x, y // 4, 11) > 210 else 0
                if t < 0.28:
                    col = R["red"][3]
                elif t < 0.52:
                    col = R["aka"][5] if (ry > collar_h + 2 and grain == 0) else R["red"][4]
                elif t < 0.75:
                    col = R["red"][2] if grain == 0 else R["red"][3]
                else:
                    col = R["maple"][2] if ry < (y1 - y0) // 2 else R["maple"][1]
                # Subtle shadow directly below collar
                if ry == collar_h:
                    col = R["maple"][1] if t >= 0.5 else R["red"][2]
                c.set(x, y, col)


def draw_granite_plinth(c: Canvas, x0: int, x1: int, y0: int, y1: int, lotus: bool = True):
    """3/4 carved granite礎石/기단 block with sunlit top bevel, vertical facets, and moss."""
    top_h = max(2, (y1 - y0 + 1) // 3)
    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            # Rounded corner cutouts on top/bottom corners
            if (ry == 0 or ry == y1 - y0) and (x == x0 or x == x1):
                continue
            if x == x0 or y == y0:
                if ry == 0:
                    c.set(x, y, R["stone"][2])
                else:
                    c.set(x, y, R["stone"][1])
            elif x == x1 or y == y1:
                c.set(x, y, R["stone"][0])
            elif ry < top_h:
                # 3/4 visible top granite surface
                col = R["stone"][6] if x < (x0 + x1) // 2 and ry == 1 else R["stone"][5]
                if hhash(x, y, 31) > 220:
                    col = R["concrete"][4]
                c.set(x, y, col)
            elif ry == top_h:
                # Crisp front lip bevel
                c.set(x, y, R["stone"][6] if x < (x0 + x1) // 2 + 2 else R["stone"][4])
            else:
                # Front vertical face with lotus petal or ashlar reliefs
                if lotus and (x - x0) % 4 == 0:
                    col = R["stone"][2]
                elif lotus and (x - x0) % 4 == 2 and ry == top_h + 1:
                    col = R["stone"][5]
                else:
                    col = R["stone"][4] if x < (x0 + x1) // 2 else R["stone"][3]
                    if ry == y1 - y0 - 1:
                        col = R["stone"][2]
                # Occasional moss tuft near base
                if ry >= y1 - y0 - 2 and hhash(x, y, 77) > 215:
                    col = R["moss"][2] if x > (x0 + x1) // 2 else R["moss"][3]
                c.set(x, y, col)


def draw_curved_giwa_roof(
    c: Canvas,
    cx: int,
    y_top: int,
    y_eave: int,
    half_w_top: int,
    half_w_bot: int,
    eave_upturn: int = 4,
    paljak_gable: bool = False,
):
    """
    Sculpts a rich 3/4 Korean traditional dark giwa roof:
    - Main ridge (용마루) with layered tiles + end chimi finials (치미/망와)
    - Sloping sutgiwa (convex) & amgiwa (concave) vertical/radial tile ribs
    - Diagonal hip ridges (추녀마루) sweeping out to upturned flying eaves (처마 곡선)
    - Round lotus sumaksae (수막새) eave end-caps + occasional moss pixels
    """
    roof_h = y_eave - y_top
    # 1. Sloping main tile plane
    for y in range(y_top + 4, y_eave + 1):
        t = (y - (y_top + 4)) / max(1, roof_h - 4)
        # Concave swoop widening faster toward bottom flying eaves
        hw = int(round(half_w_top + (half_w_bot - half_w_top) * (t ** 0.85)))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            abs_dx = abs(dx)
            edge_ratio = abs_dx / max(1, hw)
            # Upturned flying eave curve near left/right wingtips
            lift = int(round(eave_upturn * (edge_ratio ** 2.6)))
            yy = y - lift

            # Outer roof contour
            if abs_dx == hw:
                c.set(x, yy, R["kawara"][0])
                c.set(x, yy + 1, R["kawara"][0])
                continue

            # Diagonal hip ridge (추녀마루) running from ridge ends to eave corners
            hip_x = int(round((half_w_top - 2) + ((half_w_bot - 1) - (half_w_top - 2)) * t))
            dist_hip = abs(abs_dx - hip_x)

            if paljak_gable and abs_dx > hip_x + 1 and t < 0.55:
                # Paljak side wing roof outside hip ridge
                rib = (dx + 80) % 3
                col = R["kawara"][4] if (dx < 0 and rib == 0) else R["kawara"][2]
                if rib == 2:
                    col = R["kawara"][1]
                c.set(x, yy, col)
                continue

            if dist_hip == 0:
                # Raised hip ridge spine (추녀마루)
                col = R["ibushi"][5] if dx < 0 else R["ibushi"][4]
                if int(y) % 2 == 0:
                    col = R["kawara"][5] if dx < 0 else R["kawara"][3]
                c.set(x, yy, col)
                continue
            elif dist_hip == 1:
                c.set(x, yy, R["kawara"][1] if dx > 0 else R["kawara"][2])
                continue

            # Radial/vertical sutgiwa & amgiwa tile courses (3px pitch, overlapping every 4px row)
            # Slight fan-out perspective from center
            fan_dx = dx - int(dx * (1.0 - t) * 0.14)
            rib = (fan_dx + 120) % 3
            course_step = (y - y_top) % 4

            # Top-left daylight gradient across the curved slope
            sun_bias = 1 if (dx < hw * 0.25 and t < 0.68) else 0
            right_shade = -1 if (dx > hw * 0.45) else 0

            if rib == 0:
                # Sutgiwa convex ridge (brightest)
                idx = 4 + sun_bias + right_shade
                if course_step == 3:
                    idx += 1  # Tile lip highlight
                col = R["kawara"][max(1, min(6, idx))]
            elif rib == 1:
                # Mid slope of concave amgiwa
                idx = 3 + sun_bias + right_shade
                if course_step == 0:
                    idx -= 1  # Horizontal overlap shadow under upper tile
                col = R["ibushi"][max(1, min(5, idx))]
            else:
                # Deep trough of amgiwa channel
                idx = 1 + (1 if dx < -4 and t < 0.4 else 0)
                if course_step == 0:
                    idx = 0
                col = R["kawara"][max(0, min(3, idx))]

            # Occasional weathered bright slate or moss tuft (like jp-bldg-c-teishoku)
            hv = hhash(x, y, 53)
            if hv == 251 and t > 0.25 and t < 0.85:
                col = R["ibushi"][6]
            elif hv in (252, 253) and t > 0.5:
                col = R["moss"][3] if dx < 0 else R["moss"][2]

            c.set(x, yy, col)

    # 2. Lower eave drip-edge with sumaksae (수막새 lotus end-tiles) & dark shadow soffit
    for dx in range(-half_w_bot, half_w_bot + 1):
        x = cx + dx
        edge_ratio = abs(dx) / max(1, half_w_bot)
        lift = int(round(eave_upturn * (edge_ratio ** 2.6)))
        ye = y_eave - lift
        if abs(dx) == half_w_bot:
            c.set(x, ye, R["kawara"][0])
            c.set(x, ye + 1, R["kuro"][0])
            continue
        rib = (dx + 120) % 3
        if rib == 0:
            # Round sumaksae lotus medallion
            c.set(x, ye, R["ibushi"][6] if dx < half_w_bot // 3 else R["ibushi"][5])
            c.set(x, ye + 1, R["yellow"][3] if abs(dx) % 6 == 0 else R["kawara"][2])
        else:
            # Curved ammakase lip
            c.set(x, ye, R["kawara"][2])
            c.set(x, ye + 1, R["kawara"][0])
        c.set(x, ye + 2, R["kuro"][0])

    # 3. Top Main Ridge (용마루) + End Chimi / Mangwa Finials (치미)
    rx0 = cx - half_w_top + 1
    rx1 = cx + half_w_top - 1
    for x in range(rx0, rx1 + 1):
        c.set(x, y_top + 1, R["kawara"][0])
        c.set(x, y_top + 2, R["ibushi"][6] if (x - rx0) % 3 != 2 else R["ibushi"][4])
        c.set(x, y_top + 3, R["kawara"][4] if x < cx + 4 else R["kawara"][3])
        c.set(x, y_top + 4, R["ibushi"][5] if (x - rx0) % 2 == 0 else R["kawara"][2])
        c.set(x, y_top + 5, R["kawara"][0])

    # Sculpted Chimi finials at left and right ends of main ridge
    for side, sx in ((-1, rx0), (1, rx1)):
        for dy in range(-1, 5):
            yy = y_top + dy
            for ox in range(-2, 3):
                xx = sx + ox
                if dy == -1 and abs(ox) <= 1:
                    c.set(xx, yy, R["kawara"][0] if ox == side else R["ibushi"][5])
                elif dy == 0 and abs(ox) <= 2:
                    if abs(ox) == 2:
                        c.set(xx, yy, R["kawara"][0])
                    else:
                        c.set(xx, yy, R["ibushi"][6] if ox <= 0 else R["ibushi"][4])
                elif 1 <= dy <= 3 and abs(ox) <= 2:
                    if abs(ox) == 2:
                        c.set(xx, yy, R["kawara"][0])
                    else:
                        c.set(xx, yy, R["kawara"][4] if ox < 0 else R["kawara"][2])
                elif dy == 4 and abs(ox) <= 2:
                    c.set(xx, yy, R["kawara"][0])


# ==============================================================================
# 1. js-ogv2-tpl-iljumun.png (5x5 = 80x80px) — 산사 단청 일주문
# ==============================================================================
def gen_iljumun() -> Image.Image:
    c = Canvas(80, 80)

    # Contact shadows under left & right pillar plinths + soft roof overhang shadow
    c.shadow_oval(20, 74, 11, 4)
    c.shadow_oval(62, 74, 11, 4)

    # Carved granite drum/lotus plinths (주초석) — leaving x=28..51 completely open walkthrough!
    draw_granite_plinth(c, 10, 26, 66, 75, lotus=True)
    draw_granite_plinth(c, 53, 69, 66, 75, lotus=True)
    # Extra rounded top stone drum seat (고막이) right under crimson pillars
    c.hline(13, 23, 65, R["stone"][5])
    c.hline(12, 24, 66, R["stone"][6])
    c.hline(56, 66, 65, R["stone"][5])
    c.hline(55, 67, 66, R["stone"][6])

    # Open walkthrough lintel & dancheong crossbeam (창방/평방) high above walkway
    draw_dancheong_beam(c, 12, 67, 36, h=6)
    # Decorative carved dragon-head end projections (보머리) sticking out left & right of pillars
    for side, bx in ((-1, 8), (1, 68)):
        c.rect(bx, 37, bx + 3, 40, R["red"][2])
        c.hline(bx, bx + 3, 36, R["teal"][3])
        c.set(bx + (0 if side == -1 else 3), 38, R["yellow"][4])
        c.hline(bx, bx + 3, 41, R["maple"][0])

    # Two thick baeheullim crimson pillars (x=14..23 and x=56..65), open center x=24..55!
    draw_crimson_pillar(c, 14, 23, 41, 66, collar_h=5)
    draw_crimson_pillar(c, 56, 65, 41, 66, collar_h=5)

    # Under-eave deep shadow band & multi-cluster Dapo dancheong brackets (다포 공포)
    c.rect(8, 31, 71, 35, R["navy"][0])
    for gx in (13, 21, 29, 50, 58, 66):
        draw_gongpo_cluster(c, gx, 32)

    # Curved 3/4 dark giwa roof (y=3..31, ~36% top plane visible, sweeping upturned eaves x=2..77)
    draw_curved_giwa_roof(c, cx=39, y_top=3, y_eave=30, half_w_top=26, half_w_bot=37, eave_upturn=5)

    # Ornate Gold-Trimmed Temple Signboard Plaque (현판/편액, x=26..53, y=28..39)
    c.rect(25, 28, 54, 40, R["darkwood"][0])
    # Gold frame with corner studs
    c.hline(26, 53, 29, R["yellow"][4])
    c.hline(26, 53, 39, R["yellow"][2])
    c.vline(26, 29, 39, R["yellow"][4])
    c.vline(53, 29, 39, R["yellow"][2])
    c.rect(27, 30, 52, 38, R["darkwood"][1])
    for sx, sy in ((26, 29), (53, 29), (26, 39), (53, 39)):
        c.set(sx, sy, R["yellow"][5])
    # Crisp 3-character golden calligraphy glyphs (산사일주문 / 曹溪山 style strokes)
    glyphs = [
        # Right glyph (門/山)
        [(46, 32), (47, 32), (49, 32), (50, 32), (46, 33), (50, 33), (46, 34), (47, 34), (49, 34), (50, 34), (46, 35), (50, 35), (46, 36), (50, 36)],
        # Center glyph (山)
        [(39, 31), (39, 32), (39, 33), (37, 33), (41, 33), (37, 34), (39, 34), (41, 34), (37, 35), (39, 35), (41, 35), (37, 36), (38, 36), (39, 36), (40, 36), (41, 36)],
        # Left glyph (古/寺)
        [(30, 32), (31, 32), (32, 32), (31, 31), (29, 34), (30, 34), (31, 34), (32, 34), (33, 34), (32, 35), (30, 36), (31, 36), (32, 36)],
    ]
    for g in glyphs:
        for gx, gy in g:
            c.set(gx + 1, gy + 1, R["darkwood"][0])
        for gx, gy in g:
            c.set(gx, gy, R["yellow"][5] if gy <= 33 else R["yellow"][4])

    return c.img


# ==============================================================================
# 2. js-ogv2-tpl-bell-pavilion.png (4x5 = 64x80px) — 사찰 범종각 & 대형 동종
# ==============================================================================
def gen_bell_pavilion() -> Image.Image:
    c = Canvas(64, 80)

    # Bottom-right contact shadow around granite platform
    c.shadow_oval(34, 73, 27, 6)

    # Raised Granite Foundation Platform (기단, x=6..57, y=62..75)
    draw_granite_plinth(c, 6, 57, 63, 74, lotus=True)
    # Pavilion darkwood floor deck + resonant stone sound pit (명동) under the bell
    c.rect(9, 58, 54, 63, R["darkwood"][2])
    c.hline(9, 54, 58, R["wood"][4])
    c.hline(9, 54, 59, R["wood"][3])
    # Recessed dark sound pit directly below the bronze bell
    c.rect(24, 60, 37, 63, R["asphalt"][0])
    c.hline(25, 36, 60, R["stone"][2])
    c.hline(25, 36, 63, R["stone"][4])

    # Central stone front steps (계단, x=23..38, y=65..76)
    for step_i, sy in enumerate((65, 68, 71, 74)):
        c.hline(23, 38, sy, R["stone"][6])
        c.hline(23, 38, sy + 1, R["stone"][4] if step_i < 3 else R["stone"][2])
        c.set(22, sy, R["stone"][1])
        c.set(22, sy + 1, R["stone"][0])
        c.set(39, sy, R["stone"][0])
        c.set(39, sy + 1, R["stone"][0])

    # Interior dark space & two inset rear pillars (for 3/4 open pavilion depth)
    c.rect(12, 35, 51, 57, R["ink"][0])
    # Open sky/mountain light peeking through left & right sides behind pillars
    for py in range(39, 57):
        for px in list(range(14, 18)) + list(range(45, 49)):
            c.set(px, py, R["ink"][1])
    # Rear crimson pillars (shaded deeper for 3/4 depth)
    for rx0, rx1 in ((17, 20), (42, 45)):
        for y in range(37, 58):
            c.set(rx0, y, R["maple"][0])
            c.set(rx0 + 1, y, R["maple"][2])
            c.set(rx0 + 2, y, R["maple"][1])
            c.set(rx1, y, R["darkwood"][0])

    # Large Oxidized Bronze Temple Bell (범종, x=21..39, y=36..58)
    # Dragon suspension loop (용뉴 & 음통)
    c.rect(29, 35, 32, 38, R["yellow"][3])
    c.set(30, 36, R["yellow"][5])
    c.vline(33, 35, 38, R["teal"][3])  # Sound pipe (음통)
    # Domed bronze bell body with verdigris patina (teal/midori + antique bronze straw/yellow)
    for y in range(38, 59):
        ry = y - 38
        if ry < 3:
            hw = 5 + ry * 2
        elif ry < 16:
            hw = 9
        else:
            hw = 10  # Flared bell mouth (하대)
        cx_bell = 30
        for dx in range(-hw, hw + 1):
            x = cx_bell + dx
            if abs(dx) == hw:
                c.set(x, y, R["midori"][0] if dx < 0 else R["ink"][0])
                continue
            t = (dx + hw) / max(1, 2 * hw)
            # Decorative bands: sangdae (top), yugwak (nipple boxes), dangjwa (lotus strike), hadae (rim)
            if ry in (2, 3):
                # Ornate verdigris shoulder band (상대)
                col = R["teal"][4] if (dx % 2 == 0 and t < 0.6) else R["midori"][3]
            elif 5 <= ry <= 9 and abs(abs(dx) - 4) <= 2:
                # Yugwak square lotus nipple box (유곽)
                if ry in (5, 9) or abs(abs(dx) - 4) == 2:
                    col = R["straw"][3] if dx < 0 else R["straw"][2]
                else:
                    col = R["yellow"][4] if (dx + ry) % 2 == 0 else R["midori"][2]
            elif 12 <= ry <= 16 and abs(dx - 2) <= 2:
                # Circular lotus striking medallion (당좌) facing striker on the right!
                dist = abs(dx - 2) + abs(ry - 14)
                col = R["yellow"][4] if dist <= 1 else (R["teal"][4] if dist == 2 else R["straw"][3])
            elif ry >= 18:
                # Scalloped bottom lip (하대)
                col = R["teal"][3] if (dx % 3 == 0 and t < 0.65) else R["straw"][2]
                if ry == 20:
                    col = R["ink"][0] if abs(dx) < 6 else R["midori"][1]
            else:
                # Cylindrical oxidized bronze body shading (warm antique brass + celadon patina)
                if t < 0.22:
                    col = R["midori"][3]
                elif t < 0.44:
                    col = R["teal"][4] if ry < 11 else R["straw"][4]
                elif t < 0.65:
                    col = R["straw"][3] if (x + y) % 3 != 0 else R["midori"][4]
                elif t < 0.82:
                    col = R["straw"][1]
                else:
                    col = R["midori"][1]
            c.set(x, y, col)

    # Foreground Two Crimson Pillars (x=8..14 and x=49..55)
    draw_crimson_pillar(c, 8, 14, 36, 62, collar_h=5)
    draw_crimson_pillar(c, 49, 55, 36, 62, collar_h=5)

    # Low Temple Balustrade Railings (계자난간) on left & right of central steps
    for rx0, rx1 in ((8, 22), (39, 55)):
        c.hline(rx0, rx1, 56, R["red"][4])
        c.hline(rx0, rx1, 57, R["maple"][1])
        for bx in range(rx0 + 2, rx1, 4):
            c.vline(bx, 58, 62, R["red"][3])
            c.vline(bx + 1, 58, 62, R["maple"][0])

    # Suspended Wooden Striker Beam (당목, x=36..58, y=49..53) + hanging ropes!
    # Two taut hemp ropes from right eave beam
    for rx in (41, 52):
        c.vline(rx, 37, 49, R["straw"][4])
        c.vline(rx + 1, 37, 49, R["straw"][1])
    # Heavy horizontal cedar beam aimed at the bell's lotus medallion
    c.hline(36, 58, 49, R["darkwood"][0])
    c.hline(36, 58, 50, R["cedar"][5])
    c.hline(36, 58, 51, R["cedar"][3])
    c.hline(36, 58, 52, R["wood"][2])
    c.hline(36, 58, 53, R["darkwood"][0])
    # Brass striking cap on left tip (x=35..37) + iron rings at rope ties
    c.rect(35, 50, 37, 52, R["yellow"][4])
    c.set(35, 50, R["yellow"][5])
    c.vline(41, 49, 53, R["straw"][5])
    c.vline(52, 49, 53, R["straw"][5])

    # Dancheong lintel & Dapo brackets under eaves
    draw_dancheong_beam(c, 7, 56, 32, h=5)
    for gx in (11, 20, 31, 43, 52):
        draw_gongpo_cluster(c, gx, 30)

    # Curved 3/4 Paljak Giwa Roof (y=2..29, x=2..61)
    draw_curved_giwa_roof(
        c, cx=31, y_top=2, y_eave=29, half_w_top=17, half_w_bot=29, eave_upturn=4, paljak_gable=True
    )

    return c.img


# ==============================================================================
# 3. js-ogv2-tpl-pagoda5.png (3x5 = 48x80px) — 화강암 5층 석탑
# ==============================================================================
def gen_pagoda5() -> Image.Image:
    c = Canvas(48, 80)
    cx = 23

    # Ground contact shadow shifted bottom-right
    c.shadow_oval(26, 74, 19, 4)

    # 1. Lower Two-Tiered Stepped Granite Base Plinth (하층기단 & 상층기단)
    draw_granite_plinth(c, 5, 41, 69, 75, lotus=True)
    draw_granite_plinth(c, 9, 37, 62, 69, lotus=False)
    # Carved pillar reliefs (우주/탱주) on upper plinth
    for px in (11, 18, 23, 28, 35):
        c.vline(px, 65, 68, R["stone"][2])
        if px < 25:
            c.vline(px + 1, 65, 68, R["stone"][5])
    # Flat lotus capstone (갑석) on top of upper plinth
    c.hline(8, 38, 61, R["stone"][6])
    c.hline(8, 38, 62, R["stone"][4])
    c.set(7, 61, R["stone"][1])
    c.set(39, 61, R["stone"][0])

    # 2. Five Tapering Granite Stories (1F..5F)
    # Each tuple: (body_y0, body_y1, body_hw, roof_y0, roof_y1, roof_hw)
    stories = [
        (54, 60, 10, 48, 53, 16),  # 1F (tallest body with carved door relief)
        (44, 47, 8,  39, 43, 14),  # 2F
        (35, 38, 7,  30, 34, 12),  # 3F
        (26, 29, 6,  21, 25, 10),  # 4F
        (18, 20, 5,  13, 17, 8),   # 5F
    ]

    for idx, (by0, by1, bhw, ry0, ry1, rhw) in enumerate(stories):
        # Body stone (탑신석)
        for y in range(by0, by1 + 1):
            for dx in range(-bhw, bhw + 1):
                x = cx + dx
                if dx == -bhw:
                    col = R["stone"][1]
                elif dx == bhw:
                    col = R["stone"][0]
                elif y == by0:
                    # Deep corbel cast shadow directly under roof stone!
                    col = R["pavement"][1] if dx > 0 else R["stone"][2]
                else:
                    # Corner pillar reliefs (우주) + sunlit granite face
                    if abs(dx) == bhw - 1:
                        col = R["stone"][5] if dx < 0 else R["stone"][2]
                    elif dx < 0:
                        col = R["stone"][5] if y < by1 else R["stone"][4]
                    elif dx < bhw // 2:
                        col = R["stone"][4]
                    else:
                        col = R["stone"][3]
                c.set(x, y, col)

        # 1F Carved Sanctuary Door Relief (문비 + 자물쇠/고리)
        if idx == 0:
            c.rect(cx - 3, 55, cx + 3, 60, R["stone"][2])
            c.rect(cx - 2, 56, cx + 2, 60, R["stone"][4])
            c.vline(cx, 56, 60, R["stone"][1])
            c.set(cx - 1, 58, R["yellow"][4])
            c.set(cx + 1, 58, R["yellow"][3])

        # Roof stone (옥개석) — 3/4 sloped top plane + upturned corner eaves + stepped corbel underside!
        rh = ry1 - ry0 + 1
        for y in range(ry0, ry1 + 1):
            t = (y - ry0) / max(1, rh - 1)
            # Taper outward from top neck to upturned eave tips
            hw = int(round((bhw + 1) + (rhw - (bhw + 1)) * (t ** 0.75)))
            if y == ry1:
                # Stepped underside corbel (옥개받침) narrower than eave tip
                hw = rhw - 2
            for dx in range(-hw, hw + 1):
                x = cx + dx
                # Upturned Korean stone eave corners (전각 반전) on second-to-last row
                yy = y - 1 if (y == ry1 - 1 and abs(dx) >= hw - 1) else y

                if y == ry1:
                    # Stepped corbel shadow under roof
                    col = R["stone"][0] if abs(dx) == hw else (R["stone"][2] if dx < 0 else R["stone"][1])
                    c.set(x, yy, col)
                    continue

                if abs(dx) == hw:
                    c.set(x, yy, R["stone"][1] if dx < 0 else R["stone"][0])
                    continue

                # 3/4 sunlit granite roof slope
                if y == ry0:
                    col = R["stone"][2] if dx > 2 else R["stone"][5]
                elif y == ry1 - 1:
                    # Bright crisp front eave lip
                    col = R["coolwhite"][4] if dx < 0 else (R["stone"][6] if dx < hw // 2 else R["stone"][4])
                else:
                    if dx < -2:
                        col = R["stone"][6]
                    elif dx <= 3:
                        col = R["stone"][5]
                    else:
                        col = R["stone"][4] if y < ry1 - 2 else R["stone"][3]

                # Weathered moss accents on pagoda roof ledges
                hv = hhash(x, y, 91 + idx * 17)
                if hv > 228 and y < ry1 - 1:
                    col = R["moss"][3] if dx <= 0 else R["moss"][2]

                c.set(x, yy, col)

    # 3. Carved Stone & Bronze Spire Finial (상륜부: 노반·복발·보륜·보주, y=2..13)
    # Square noban base (노반, y=11..13)
    c.rect(cx - 4, 11, cx + 4, 12, R["stone"][5])
    c.vline(cx - 4, 11, 12, R["stone"][1])
    c.vline(cx + 4, 11, 12, R["stone"][0])
    # Hemispherical bokbal lotus dome (복발, y=9..10)
    c.hline(cx - 3, cx + 3, 10, R["stone"][4])
    c.hline(cx - 2, cx + 2, 9, R["stone"][6])
    # Tiered bronze/granite dharma rings (보륜, y=5..8)
    for ry, rhw in ((8, 3), (7, 2), (6, 3), (5, 2)):
        for dx in range(-rhw, rhw + 1):
            if abs(dx) == rhw:
                col = R["straw"][1] if dx > 0 else R["straw"][3]
            else:
                col = R["yellow"][4] if dx <= 0 else R["straw"][3]
            c.set(cx + dx, ry, col)
    # Sacred lotus flame jewel (보주, y=2..4)
    c.hline(cx - 1, cx + 1, 4, R["yellow"][3])
    c.set(cx - 1, 3, R["yellow"][4])
    c.set(cx, 3, R["yellow"][5])
    c.set(cx + 1, 3, R["straw"][2])
    c.set(cx, 2, R["cream"][6])

    return c.img


# ==============================================================================
# 4. js-ogv2-tpl-sacred-tree.png (4x5 = 64x80px) — 오색 천·금줄 감긴 거대 당산나무
# ==============================================================================
def draw_leaf_cluster(c: Canvas, cx: int, cy: int, rx: int, ry: int, bias_light: int, seed: int):
    """
    Sculpts an irregular jagged multi-tuft leaf cluster (anchored to mc-c-city-tree-keyaki).
    NEVER smooth circular gradients — builds 2-3px organic leaf tufts with crisp crevices.
    """
    for y in range(cy - ry - 3, cy + ry + 4):
        for x in range(cx - rx - 3, cx + rx + 4):
            if not (0 <= x < c.w and 0 <= y < c.h):
                continue
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            # Multi-frequency organic tuft silhouette (spiky leaf clusters, zero smooth ellipse!)
            lobe = (
                0.16 * math.sin(ang * 5.0 + seed)
                + 0.11 * math.cos(ang * 9.0 - seed * 1.7)
                + 0.07 * (((hhash(x // 2, y // 2, seed) % 7) - 3) / 3.0)
            )
            dist = math.sqrt(dx * dx + dy * dy) - lobe
            if dist > 1.0:
                continue

            # Outer silhouette dark foliage contour (especially underside & right)
            if dist > 0.84:
                col = R["foliage"][0] if (dy > -0.2 or dx > 0.2) else R["foliage"][1]
                c.set(x, y, col)
                continue

            # Internal 2x2 / 3x2 leaf tuft illumination (top-left daylight)
            tuft_h = (hhash(x // 2, (y + (x % 2)) // 2, seed + 19) % 5) - 2
            light = (-dx * 0.55 - dy * 0.72) + bias_light * 0.22 + tuft_h * 0.13

            if light > 0.48:
                col = R["foliage"][6] if (x + y) % 3 != 0 else R["green"][5]
            elif light > 0.22:
                col = R["foliage"][5] if tuft_h >= 0 else R["green"][4]
            elif light > -0.05:
                col = R["foliage"][4]
            elif light > -0.32:
                col = R["foliage"][3] if tuft_h >= 0 else R["foliage"][2]
            elif light > -0.58:
                col = R["foliage"][2]
            else:
                col = R["foliage"][1]

            # Crisp deep inter-leaf shadow pockets (keyaki hallmark)
            if dy > 0.35 and (x % 3 == 0 and y % 2 == 1) and light < 0.0:
                col = R["foliage"][0] if dy > 0.55 else R["foliage"][1]

            c.set(x, y, col)


def draw_ribbon(c: Canvas, x0: int, y0: int, length: int, ramp_name: str, sway_dir: int = 1):
    """Fluttering 2px-wide silk shamanic prayer ribbon (오색천) with highlight & shadow."""
    ramp = R[ramp_name]
    for i in range(length):
        sway = int(round(math.sin(i * 0.55) * 1.3)) * sway_dir
        x = x0 + sway
        y = y0 + i
        if i == length - 1:
            # Forked swallowtail tip
            c.set(x, y, ramp[4])
            c.set(x + 1, y + 1, ramp[2])
        else:
            c.set(x - 1, y, ramp[0])
            c.set(x, y, ramp[5] if i % 4 in (1, 2) else ramp[4])
            c.set(x + 1, y, ramp[3] if i < length // 2 else ramp[2])


def gen_sacred_tree() -> Image.Image:
    c = Canvas(64, 80)

    # Jagged keyaki-style ground shadow spanning trunk roots & stone cairn
    c.shadow_oval(34, 71, 24, 5)
    c.shadow_oval(17, 72, 10, 4)

    # Upper spreading gnarled limbs (visible inside deep canopy gaps)
    for i in range(16):
        # Left limb & right limb reaching into lower canopy
        lx = 29 - i
        ly = 49 - int(i * 0.65)
        c.rect(lx, ly, lx + 3, ly + 2, R["wood"][3] if i % 2 == 0 else R["wood"][2])
        c.set(lx, ly, R["wood"][4])
        c.set(lx + 3, ly + 2, R["darkwood"][0])

        rx = 34 + i
        ry = 49 - int(i * 0.6)
        c.rect(rx, ry, rx + 3, ry + 2, R["wood"][2])
        c.set(rx, ry, R["wood"][3])
        c.set(rx + 3, ry + 2, R["darkwood"][0])

    # Twisted Ancient Zelkova Trunk & Flaring Roots (x=19..46, y=42..73)
    for y in range(42, 74):
        ry = y - 42
        twist = int(round(math.sin(ry * 0.22) * 1.6))
        if ry < 16:
            left_x = 26 + twist
            right_x = 38 + twist
        else:
            # Gnarled root flare spreading wide at the ground
            flare = (ry - 15) / 16.0
            left_x = int(round(26 + twist - 8 * (flare ** 1.35)))
            right_x = int(round(38 + twist + 9 * (flare ** 1.35)))

        for x in range(left_x, right_x + 1):
            # Root toe cutouts at very bottom for organic root claws
            if ry >= 29 and ((x - left_x) in (4, 5, 11, 12, 18)):
                continue
            w = max(1, right_x - left_x)
            t = (x - left_x) / w
            if x == left_x:
                col = R["wood"][0]
            elif x == right_x:
                col = R["darkwood"][0]
            else:
                # Diagonal twisted bark furrows
                furrow = (x + ry // 2) % 4
                if furrow == 0:
                    col = R["darkwood"][2] if t < 0.6 else R["darkwood"][1]
                elif t < 0.28:
                    col = R["wood"][4]
                elif t < 0.52:
                    col = R["cedar"][4] if ry < 22 else R["wood"][5]
                elif t < 0.76:
                    col = R["wood"][3]
                else:
                    col = R["wood"][1]
                # Mystical dark hollow knot on lower trunk (옹이 구멍)
                if 17 <= ry <= 21 and abs(x - (left_x + w // 2 + 1)) <= 2:
                    col = R["darkwood"][0] if abs(x - (left_x + w // 2 + 1)) <= 1 else R["wood"][2]
                # Moss growing on gnarled root ridges
                if ry >= 25 and hhash(x, y, 43) > 212:
                    col = R["moss"][3] if t < 0.5 else R["moss"][2]
            c.set(x, y, col)

    # 9 Overlapping Multi-Lobed Keyaki-Standard Leaf Clusters (back-to-front depth order!)
    clusters = [
        # Lower/back shadow boughs first
        (15, 34, 12, 10, -2, 11),
        (48, 35, 12, 10, -2, 23),
        (32, 37, 15, 10, -2, 37),
        # Mid-level spreading boughs
        (13, 22, 11, 10,  0, 41),
        (49, 23, 12, 10, -1, 53),
        (33, 26, 15, 11,  0, 67),
        # Sunlit upper & foreground multi-lobed crowns
        (31, 12, 13, 9,   2, 79),
        (21, 18, 12, 10,  2, 83),
        (41, 19, 12, 9,   1, 97),
    ]
    for cx_l, cy_l, rx_l, ry_l, bias, sd in clusters:
        draw_leaf_cluster(c, cx_l, cy_l, rx_l, ry_l, bias, sd)

    # Fluttering Osaekcheon Five-Color Shamanic Ribbons hanging from lower left & right sacred boughs!
    draw_ribbon(c, 13, 41, 13, "red", sway_dir=-1)
    draw_ribbon(c, 18, 43, 11, "yellow", sway_dir=1)
    draw_ribbon(c, 45, 43, 12, "blue", sway_dir=1)
    draw_ribbon(c, 50, 41, 14, "pink", sway_dir=-1)

    # Braided Golden Straw Geumjul (금줄) wrapped twice around the trunk (y=51..56)
    for row_off in (0, 3):
        yy = 51 + row_off
        for x in range(25, 41):
            braid = (x + row_off) % 3
            c.set(x, yy - 1, R["straw"][0] if row_off == 0 else c.get(x, yy - 1))
            if braid == 0:
                c.set(x, yy, R["yellow"][4] if x < 34 else R["straw"][4])
                c.set(x, yy + 1, R["straw"][3])
            elif braid == 1:
                c.set(x, yy, R["straw"][5] if x < 33 else R["straw"][3])
                c.set(x, yy + 1, R["straw"][2])
            else:
                c.set(x, yy, R["straw"][2])
                c.set(x, yy + 1, R["straw"][1])
        c.hline(25, 40, yy + 2, R["straw"][0])

    # White Hanji paper talismans (백지 고깔) + Osaek ribbons tucked into trunk geumjul!
    for hx in (27, 39):
        c.vline(hx, 54, 59, R["white"][6])
        c.vline(hx + 1, 55, 60, R["white"][4])
    draw_ribbon(c, 30, 55, 10, "teal", sway_dir=-1)
    draw_ribbon(c, 33, 56, 11, "red", sway_dir=1)
    draw_ribbon(c, 36, 55, 9, "yellow", sway_dir=1)

    # Small Shamanic Stone Cairn (서낭당 돌무더기, x=7..22, y=60..74) at left roots
    cobbles = [
        # Bottom ring
        (9, 72, 4, 2), (14, 73, 4, 2), (19, 72, 4, 2),
        # Second tier
        (10, 69, 4, 2), (15, 70, 4, 2), (18, 69, 3, 2),
        # Third tier
        (11, 66, 3, 2), (15, 66, 4, 2),
        # Fourth tier + top wish stone
        (13, 63, 3, 2), (14, 60, 2, 2),
    ]
    for sx, sy, srx, sry in cobbles:
        for y in range(sy - sry, sy + sry + 1):
            for x in range(sx - srx, sx + srx + 1):
                dx = (x - sx) / max(1.0, srx)
                dy = (y - sy) / max(1.0, sry)
                if dx * dx + dy * dy <= 1.05:
                    if dx * dx + dy * dy > 0.72:
                        col = R["stone"][0] if (dx > 0 or dy > 0) else R["stone"][1]
                    elif dx < -0.15 and dy < 0.1:
                        col = R["stone"][6]
                    elif dx < 0.25:
                        col = R["stone"][5] if dy < 0 else R["stone"][4]
                    else:
                        col = R["stone"][3]
                    if dy > 0.2 and hhash(x, y, 61) > 220:
                        col = R["moss"][3]
                    c.set(x, y, col)

    # Small flat altar stone + white porcelain Jeonghwasu water bowl (정화수 사발) at front root
    draw_granite_plinth(c, 34, 45, 70, 74, lotus=False)
    # Bowl (x=37..42, y=67..70)
    c.hline(37, 42, 67, R["white"][6])
    c.hline(38, 41, 68, R["glass"][5])  # Pure spring water glint
    c.hline(37, 42, 69, R["white"][5])
    c.hline(38, 41, 70, R["white"][2])
    c.set(36, 68, R["white"][1])
    c.set(43, 68, R["white"][0])

    return c.img


# ==============================================================================
# 5. js-ogv2-tpl-buddha-shrine.png (3x3 = 48x48px) — 산중 석조 미륵불 & 향로 제단
# ==============================================================================
def gen_buddha_shrine() -> Image.Image:
    c = Canvas(48, 48)
    cx = 23

    # Ground contact shadow bottom-right
    c.shadow_oval(25, 43, 17, 4)

    # 1. Carved Boat-Shaped Granite Mandorla Halo (주형 거신광배, y=2..28)
    for y in range(2, 29):
        t = (y - 2) / 26.0
        # Pointed lotus-bud apex widening smoothly at shoulders then tapering slightly
        hw = int(round(13.5 * math.sin(math.pi * (0.08 + 0.78 * (t ** 0.8)))))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw or (y == 2 and abs(dx) <= 1):
                col = R["stone"][1] if dx < 0 else R["stone"][0]
            elif abs(dx) == hw - 1:
                # Sunlit carved rim bevel
                col = R["coolwhite"][4] if (dx < 0 and y < 20) else R["stone"][5]
            elif abs(dx) == hw - 2:
                # Carved flame scroll groove
                col = R["stone"][3] if (y + dx) % 3 == 0 else R["stone"][2]
            else:
                # Recessed inner halo plane with sacred head-halo circle (두광)
                d_head = math.sqrt(dx * dx + (y - 11) ** 2)
                if 5.2 <= d_head <= 6.6:
                    col = R["stone"][5] if dx <= 0 else R["stone"][4]
                else:
                    col = R["stone"][4] if dx < 0 else R["stone"][3]
            # Subtle mountain moss on upper-right halo rim
            if 4 <= y <= 11 and dx >= hw - 3 and hhash(x, y, 29) > 175:
                col = R["moss"][3] if dx == hw - 2 else R["moss"][2]
            c.set(x, y, col)

    # 2. Seated Granite Mireuk / Bodhisattva Statue (미륵보살 좌상, y=5..28)
    # Cylindrical Korean Mireuk Crown / Ushnisha (보관/육계, x=20..26, y=5..8)
    c.rect(cx - 3, 5, cx + 3, 7, R["stone"][5])
    c.hline(cx - 4, cx + 4, 8, R["stone"][6])
    c.vline(cx - 3, 5, 7, R["stone"][2])
    c.vline(cx + 3, 5, 7, R["stone"][1])
    c.set(cx, 6, R["yellow"][4])  # Crown jewel ornament

    # Serene Carved Granite Face (y=9..14, x=19..27) + Elongated Ears
    for y in range(9, 15):
        for dx in range(-4, 5):
            x = cx + dx
            if abs(dx) == 4:
                # Elongated compassionate ears (귀)
                col = R["stone"][4] if dx < 0 else R["stone"][2]
            else:
                col = R["stone"][6] if dx <= 0 else R["stone"][5]
                if y == 14:
                    col = R["stone"][3]  # Chin shadow
            c.set(x, y, col)
    # Urna forehead gem (백호) & serene closed eyes
    c.set(cx, 10, R["yellow"][4])
    c.hline(cx - 2, cx - 1, 11, R["stone"][2])
    c.hline(cx + 1, cx + 2, 11, R["stone"][2])
    c.set(cx, 13, R["stone"][3])

    # Monastic Robe Shoulders, Draped Folds & Crossed Lotus Knees (y=15..28)
    for y in range(15, 29):
        ry = y - 15
        if ry < 8:
            hw = 6 + ry // 2  # Sloping shoulders
        else:
            hw = 11  # Wide crossed lotus knees (결가부좌)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = R["stone"][1] if dx < 0 else R["stone"][0]
            elif ry < 4 and abs(dx) <= 2:
                # Chest & gold/warm granite necklace chest fold
                col = R["kinari"][4] if ry == 1 else R["stone"][4]
            elif 4 <= ry <= 9 and abs(dx) <= 3:
                # Meditation / Wish-granting Mudra hands at center
                col = R["stone"][6] if dx <= 0 else R["stone"][4]
                if ry in (6, 9):
                    col = R["stone"][2]
            else:
                # U-shaped carved robe folds
                fold = (abs(dx) + ry) % 4
                if fold == 0:
                    col = R["stone"][2] if dx > 0 else R["stone"][3]
                elif dx < 0:
                    col = R["stone"][6] if fold == 1 else R["stone"][5]
                else:
                    col = R["stone"][5] if fold == 1 else R["stone"][3]
            c.set(x, y, col)

    # 3. 3/4 Carved Lotus Pedestal (연화대좌, x=8..38, y=28..35)
    for y in range(28, 36):
        ry = y - 28
        hw = 14 if ry in (1, 2, 3) else (12 if ry in (0, 4) else 13)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                c.set(x, y, R["stone"][0] if dx > 0 else R["stone"][1])
                continue
            if ry <= 1:
                # Flat lotus seat rim visible in 3/4
                c.set(x, y, R["stone"][6] if dx < 2 else R["stone"][4])
            elif ry in (2, 3, 4):
                # Sculpted upturned lotus petals around pedestal
                petal = (dx + 16) % 4
                if petal == 0:
                    col = R["stone"][2]
                elif petal in (1, 2) and ry == 2:
                    col = R["kinari"][4] if dx < 2 else R["stone"][5]
                else:
                    col = R["stone"][5] if dx < 0 else R["stone"][3]
                c.set(x, y, col)
            else:
                c.set(x, y, R["stone"][2] if dx > 0 else R["stone"][3])

    # 4. Foreground 3/4 Stone Offering Table (석조 불단/제단, x=9..37, y=35..44)
    # 3/4 top surface of stone offering table (y=35..39)
    for y in range(35, 40):
        for x in range(9, 38):
            if x == 9 or y == 35:
                col = R["stone"][2] if y == 35 else R["stone"][1]
            elif x == 37:
                col = R["stone"][0]
            elif y == 39:
                col = R["coolwhite"][4] if x < 25 else R["stone"][5]
            else:
                col = R["stone"][6] if x < 24 else R["stone"][5]
            c.set(x, y, col)
    # Carved front apron + two sturdy stone altar legs (y=40..44)
    c.hline(10, 36, 40, R["stone"][3])
    c.hline(10, 36, 41, R["stone"][1])
    draw_granite_plinth(c, 10, 16, 41, 45, lotus=False)
    draw_granite_plinth(c, 30, 36, 41, 45, lotus=False)

    # Offerings on Altar: Left celadon teacup (x=12..16), Right stacked tangerines (x=31..35)
    c.rect(13, 35, 16, 37, R["teal"][4])
    c.set(13, 35, R["teal"][5])
    c.set(16, 37, R["teal"][1])
    # Stacked golden fruit on brass dish
    c.hline(30, 35, 38, R["yellow"][3])
    c.rect(31, 36, 32, 37, R["orange"][4])
    c.rect(33, 36, 34, 37, R["orange"][3])
    c.rect(32, 34, 33, 35, R["orange"][5])

    # Center Three-Legged Oxidized Bronze Incense Burner (청동 향로, x=19..27, y=31..38) + Smoke!
    # Belly & rim
    c.hline(20, 26, 32, R["straw"][1])
    c.hline(20, 26, 33, R["yellow"][4])
    c.set(22, 32, R["red"][4])     # Glowing incense stick ember
    c.set(24, 32, R["orange"][4])
    for x in range(19, 28):
        col = R["teal"][4] if x in (20, 21) else (R["straw"][3] if x < 25 else R["midori"][2])
        if x in (19, 27):
            col = R["midori"][0]
        c.set(x, 34, col)
        c.set(x, 35, R["straw"][2] if 20 <= x <= 25 else R["midori"][1])
    c.hline(20, 26, 36, R["midori"][0])
    # Three bronze tripod legs on altar top
    for lx in (20, 23, 26):
        c.vline(lx, 37, 38, R["straw"][3] if lx <= 23 else R["straw"][1])
    # Delicate curling incense smoke wisp (향 연기)
    for sx, sy, scol in ((23, 30, R["coolwhite"][5]), (22, 29, R["coolwhite"][4]), (23, 27, R["coolwhite"][5]), (24, 25, R["coolwhite"][3])):
        c.set(sx, sy, scol)

    return c.img


# ==============================================================================
# 6. js-ogv2-tpl-lotus-lantern.png (3x3 = 48x48px) — 사찰 연등 아치 & 석등
# ==============================================================================
def draw_lotus_lantern(c: Canvas, cx: int, cy: int, color_kind: str):
    """
    Draws a glowing Korean paper lotus lantern (연등, ~7x7px) + hanging wish tag!
    color_kind in ('pink', 'gold', 'jade').
    """
    if color_kind == "pink":
        outer, mid, bright, core = R["pink"][1], R["pink"][3], R["pink"][5], R["white"][6]
        tag_col = R["red"][4]
    elif color_kind == "gold":
        outer, mid, bright, core = R["orange"][1], R["orange"][4], R["yellow"][5], R["cream"][6]
        tag_col = R["red"][4]
    else:  # jade
        outer, mid, bright, core = R["teal"][1], R["teal"][3], R["teal"][5], R["white"][6]
        tag_col = R["yellow"][4]

    # Top hanger cap
    c.hline(cx - 1, cx + 1, cy - 3, R["darkwood"][1])
    # Layered lotus petal globe
    rows = [
        (-2, 2),
        (-1, 3),
        (0,  3),
        (1,  3),
        (2,  2),
    ]
    for dy, hw in rows:
        y = cy + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = outer
            elif abs(dx) <= 1 and abs(dy) <= 1:
                col = core if (dx == 0 and dy == 0) else bright
            elif (dx + dy) % 2 == 0:
                col = bright if dx <= 0 else mid
            else:
                col = mid
            c.set(x, y, col)
    # Bottom green sepal + fluttering paper wish slip (소원지)
    c.hline(cx - 1, cx + 1, cy + 3, R["green"][2])
    c.set(cx, cy + 4, tag_col)
    c.set(cx, cy + 5, R["white"][5])
    c.set(cx + 1, cy + 6, tag_col)


def gen_lotus_lantern() -> Image.Image:
    c = Canvas(48, 48)

    # Contact shadows under left arch post, central granite lantern, and right arch post
    c.shadow_oval(8, 43, 5, 3)
    c.shadow_oval(25, 44, 9, 3)
    c.shadow_oval(41, 43, 5, 3)

    # 1. Festive Timber & Seasoned Bamboo Arch (연등 목재·대나무 아치, x=2..45, y=2..43)
    # Left & Right Carved Granite Post Plinths
    draw_granite_plinth(c, 3, 11, 38, 43, lotus=False)
    draw_granite_plinth(c, 36, 44, 38, 43, lotus=False)

    # Left & Right Crimson-and-Cedar Timber Arch Posts (x=5..9 and x=38..42, y=7..38)
    draw_crimson_pillar(c, 5, 9, 7, 38, collar_h=4)
    draw_crimson_pillar(c, 38, 42, 7, 38, collar_h=4)

    # Secondary lowerbamboo cross-rail + corner cloud brackets (귀잡이)
    for y_rail, rcol in ((9, R["straw"][4]), (10, R["straw"][2])):
        c.hline(9, 38, y_rail, rcol)
    # Bamboo node joints
    for bx in (14, 21, 27, 33):
        c.vline(bx, 9, 10, R["straw"][5])

    # Top Stepped Cedar & Dancheong Arch Crossbeam (x=2..45, y=3..7) with 3/4 top edge!
    c.hline(3, 44, 2, R["darkwood"][0])
    c.hline(2, 45, 3, R["cedar"][6])  # 3/4 sunlit top plane of crossbeam
    c.hline(2, 45, 4, R["cedar"][4])
    c.hline(2, 45, 5, R["red"][3])
    c.hline(3, 44, 6, R["teal"][3])
    c.hline(4, 43, 7, R["darkwood"][0])
    # Upturned carved wooden end tips
    for sx in (2, 45):
        c.set(sx, 2, R["cedar"][5])
        c.set(sx, 6, R["darkwood"][0])
    # Braided bamboo lashings where posts meet crossbeam
    for lx in (6, 7, 8, 39, 40, 41):
        c.set(lx, 5, R["straw"][5] if lx % 2 == 0 else R["straw"][3])
        c.set(lx, 6, R["straw"][4])

    # 2. Central Carved Octagonal Granite Temple Lantern (팔각석등, x=16..31, y=19..45)
    cx = 23
    # Lower lotus pedestal (하대석, y=39..45)
    draw_granite_plinth(c, 17, 29, 40, 45, lotus=True)
    # Slender octagonal granite shaft (간주석, y=35..39) + middle lotus stone (중대석, y=33..34)
    for y in range(35, 40):
        c.set(cx - 2, y, R["stone"][1])
        c.set(cx - 1, y, R["stone"][5])
        c.set(cx,     y, R["stone"][4])
        c.set(cx + 1, y, R["stone"][3])
        c.set(cx + 2, y, R["stone"][0])
    c.hline(cx - 4, cx + 4, 33, R["stone"][6])
    c.hline(cx - 4, cx + 4, 34, R["stone"][3])
    c.set(cx - 5, 33, R["stone"][1])
    c.set(cx + 5, 33, R["stone"][0])

    # Glowing Octagonal Fire Chamber (화사석, y=27..32) — warm candle flame inside stone mullions!
    for y in range(27, 33):
        for dx in range(-4, 5):
            x = cx + dx
            if abs(dx) == 4:
                col = R["stone"][1] if dx < 0 else R["stone"][0]
            elif abs(dx) == 2:
                # Stone window mullions warmed by candlelight
                col = R["cream"][4] if dx < 0 else R["stone"][4]
            else:
                # Glowing golden-orange lantern flame inside chamber!
                if abs(dx) <= 1 and 29 <= y <= 31:
                    col = R["cream"][6] if (dx == 0 and y == 30) else R["yellow"][5]
                elif y == 28:
                    col = R["orange"][4]
                else:
                    col = R["yellow"][4] if abs(dx) <= 1 else R["orange"][3]
            c.set(x, y, col)

    # 3/4 Upturned Octagonal Granite Roof (옥개석, y=22..26) + Boju Jewel Finial (y=19..21)
    for y, hw in ((22, 4), (23, 6), (24, 7), (25, 8), (26, 6)):
        for dx in range(-hw, hw + 1):
            x = cx + dx
            yy = y - 1 if (y == 25 and abs(dx) >= 7) else y  # Upturned corner eaves!
            if y == 26:
                col = R["stone"][1] if abs(dx) < hw else R["stone"][0]
            elif abs(dx) == hw:
                col = R["stone"][1] if dx < 0 else R["stone"][0]
            elif y == 25:
                col = R["coolwhite"][4] if dx < 2 else R["stone"][5]
            else:
                col = R["stone"][6] if dx < 0 else (R["stone"][5] if dx <= 2 else R["stone"][4])
                if y == 23 and dx == 3:
                    col = R["moss"][3]
            c.set(x, yy, col)
    # Finial (상륜 보주)
    c.hline(cx - 1, cx + 1, 21, R["stone"][4])
    c.hline(cx - 1, cx + 1, 20, R["stone"][6])
    c.set(cx, 19, R["yellow"][4])

    # 3. Catenary Garland Cord & Glowing Pink / Gold / Jade Lotus Lanterns!
    # Curved cord drooping across the arch
    garland = [
        (11, 13, "pink"),
        (17, 15, "jade"),
        (23, 12, "gold"),
        (30, 15, "jade"),
        (36, 13, "pink"),
    ]
    for x in range(9, 39):
        sag = int(round(2.5 * math.sin(math.pi * (x - 9) / 29.0)))
        c.set(x, 9 + sag, R["darkwood"][1])
    for lx, ly, lkind in garland:
        c.vline(lx, 10, ly - 3, R["darkwood"][1])
        draw_lotus_lantern(c, lx, ly, lkind)

    # Two additional lower flanking lotus lanterns hanging beside left & right posts!
    c.vline(12, 19, 23, R["darkwood"][1])
    draw_lotus_lantern(c, 12, 26, "gold")
    c.vline(35, 19, 23, R["darkwood"][1])
    draw_lotus_lantern(c, 35, 26, "pink")

    return c.img


def validate_and_save(name: str, img: Image.Image, expected_size: tuple[int, int]):
    assert img.size == expected_size, f"{name}: size {img.size} != {expected_size}"
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    black = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in ALLOWED:
                    pv += 1
    assert pv == 0, f"{name}: palette_violations={pv}"
    assert av == 0, f"{name}: alpha_violations={av}"
    assert black == 0, f"{name}: pure_black={black}"
    out_path = PIECES_DIR / f"{name}.png"
    img.save(out_path, format="PNG")
    print(f"OK  {name}.png  ({w}x{h}, opaque={opaque}, pv={pv}, av={av}, black={black})")


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("js-ogv2-tpl-iljumun",       gen_iljumun(),       (80, 80)),
        ("js-ogv2-tpl-bell-pavilion", gen_bell_pavilion(), (64, 80)),
        ("js-ogv2-tpl-pagoda5",       gen_pagoda5(),       (48, 80)),
        ("js-ogv2-tpl-sacred-tree",   gen_sacred_tree(),   (64, 80)),
        ("js-ogv2-tpl-buddha-shrine", gen_buddha_shrine(), (48, 48)),
        ("js-ogv2-tpl-lotus-lantern", gen_lotus_lantern(), (48, 48)),
    ]
    for name, img, sz in targets:
        validate_and_save(name, img, sz)


if __name__ == "__main__":
    main()
