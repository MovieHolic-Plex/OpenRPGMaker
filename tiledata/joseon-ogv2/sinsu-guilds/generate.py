#!/usr/bin/env python3
"""
1-Pass Carbon Medium Generator: Joseon / Baram-ui Nara Sinsu Guardian Shrines & Class Guild Halls
Produces 6 strict 16px-grid 3/4 top-down pixel-art landmark buildings locked to palettes/fable-city.json:
  1. js-ogv2-shrine-cheongryong (80x80) — 청룡 신전 (East Azure Dragon Shrine)
  2. js-ogv2-shrine-baekho      (80x80) — 백호 신전 (West White Tiger Shrine)
  3. js-ogv2-shrine-jujak       (80x80) — 주작 신전 (South Vermilion Phoenix Shrine)
  4. js-ogv2-shrine-hyeonmu     (80x80) — 현무 신전 (North Black Tortoise Shrine)
  5. js-ogv2-guild-martial      (80x64) — 무관 도장 (전사·도적 길드)
  6. js-ogv2-guild-arcane       (80x64) — 선관 도장 (주술사·도사 길드)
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


def hhash(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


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

    def shadow_base(self, x0: int, y0: int, x1: int, y1: int):
        """Opaque jagged bottom-right contact shadow (binary alpha 255, warm selout)."""
        outer = R["asphalt"][0]
        inner = R["ink"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                if self.get(x, y)[3] != 0:
                    continue
                # Rounded jagged corners
                dx_edge = min(x - x0, x1 - x)
                dy_edge = min(y - y0, y1 - y)
                if dx_edge + dy_edge < 2:
                    continue
                if (dx_edge == 0 or dy_edge == 0) and (x + y) % 2 == 0:
                    continue
                self.set(x, y, inner if (dx_edge >= 2 and dy_edge >= 1) else outer)


# ==============================================================================
# Shared Joseon Architectural Primitives (Parameterized by Material Theme)
# ==============================================================================

ROOF_THEMES = {
    "azure": {
        "outline": R["teal"][0],
        "soffit": R["navy"][0],
        "rib": [R["teal"][1], R["teal"][2], R["teal"][3], R["teal"][4], R["teal"][5], R["glass"][5]],
        "pan": [R["glass"][1], R["teal"][1], R["glass"][2], R["teal"][2], R["glass"][4], R["teal"][4]],
        "trough": [R["navy"][0], R["teal"][0], R["glass"][1], R["teal"][1]],
        "ridge": [R["teal"][0], R["glass"][2], R["teal"][4], R["glass"][5], R["yellow"][4], R["yellow"][5]],
        "hip": [R["teal"][3], R["glass"][5], R["yellow"][4]],
        "sumaksae": R["yellow"][4],
        "accent": R["glass"][6],
    },
    "frost": {
        "outline": R["steel"][1],
        "soffit": R["steel"][0],
        "rib": [R["steel"][3], R["coolwhite"][2], R["coolwhite"][3], R["coolwhite"][4], R["coolwhite"][5], R["white"][6]],
        "pan": [R["steel"][2], R["coolwhite"][1], R["coolwhite"][2], R["coolwhite"][3], R["coolwhite"][4], R["white"][5]],
        "trough": [R["steel"][1], R["steel"][2], R["coolwhite"][0], R["coolwhite"][1]],
        "ridge": [R["steel"][1], R["coolwhite"][2], R["coolwhite"][4], R["white"][5], R["white"][6], R["yellow"][4]],
        "hip": [R["coolwhite"][3], R["white"][5], R["white"][6]],
        "sumaksae": R["coolwhite"][5],
        "accent": R["white"][6],
    },
    "crimson": {
        "outline": R["maple"][0],
        "soffit": R["aka"][0],
        "rib": [R["maple"][2], R["red"][2], R["red"][3], R["aka"][5], R["red"][4], R["orange"][4]],
        "pan": [R["maple"][1], R["aka"][2], R["red"][2], R["aka"][4], R["red"][3], R["aka"][5]],
        "trough": [R["maple"][0], R["maple"][1], R["aka"][1], R["maple"][2]],
        "ridge": [R["yellow"][1], R["yellow"][2], R["yellow"][3], R["yellow"][4], R["yellow"][5], R["cream"][6]],
        "hip": [R["yellow"][3], R["yellow"][4], R["yellow"][5]],
        "sumaksae": R["yellow"][5],
        "accent": R["yellow"][4],
    },
    "basalt": {
        "outline": R["kuro"][0],
        "soffit": R["navy"][0],
        "rib": [R["kuro"][1], R["kuro"][2], R["kawara"][2], R["kuro"][4], R["kawara"][4], R["kuro"][5]],
        "pan": [R["kuro"][0], R["kuro"][1], R["asphalt"][2], R["kuro"][3], R["kawara"][3], R["kuro"][4]],
        "trough": [R["navy"][0], R["kuro"][0], R["kuro"][1], R["navy"][1]],
        "ridge": [R["kuro"][0], R["kawara"][2], R["kuro"][4], R["kawara"][5], R["teal"][3], R["teal"][4]],
        "hip": [R["kawara"][3], R["kuro"][5], R["teal"][4]],
        "sumaksae": R["teal"][4],
        "accent": R["blue"][4],
    },
    "dark_giwa": {
        "outline": R["kawara"][0],
        "soffit": R["kuro"][0],
        "rib": [R["kawara"][1], R["kawara"][2], R["kawara"][3], R["kawara"][4], R["kawara"][5], R["kawara"][6]],
        "pan": [R["ibushi"][1], R["ibushi"][2], R["ibushi"][3], R["ibushi"][4], R["ibushi"][5], R["ibushi"][6]],
        "trough": [R["kuro"][0], R["kawara"][0], R["kawara"][1], R["kawara"][2]],
        "ridge": [R["kawara"][0], R["ibushi"][3], R["kawara"][4], R["ibushi"][5], R["ibushi"][6], R["kawara"][7]],
        "hip": [R["kawara"][3], R["ibushi"][5], R["ibushi"][6]],
        "sumaksae": R["straw"][4],
        "accent": R["ibushi"][6],
    },
    "jade": {
        "outline": R["midori"][0],
        "soffit": R["green"][0],
        "rib": [R["midori"][2], R["midori"][3], R["teal"][3], R["midori"][5], R["teal"][4], R["teal"][5]],
        "pan": [R["midori"][1], R["midori"][2], R["midori"][3], R["midori"][4], R["midori"][5], R["midori"][6]],
        "trough": [R["midori"][0], R["green"][0], R["midori"][1], R["teal"][1]],
        "ridge": [R["midori"][0], R["teal"][2], R["midori"][5], R["teal"][4], R["yellow"][4], R["yellow"][5]],
        "hip": [R["teal"][3], R["teal"][4], R["yellow"][4]],
        "sumaksae": R["yellow"][4],
        "accent": R["midori"][7],
    },
}


def draw_paljak_roof(
    c: Canvas,
    cx: int,
    y_top: int,
    y_eave: int,
    half_w_top: int,
    half_w_bot: int,
    theme_key: str,
    eave_upturn: int = 5,
    paljak: bool = True,
    gold_ridge: bool = False,
):
    """
    Sculpts an unmistakable 3/4 top-down Joseon Paljak (hip-and-gable) tiled roof:
    - Broad sunlit 3/4 tile slope with convex sutgiwa & concave amgiwa courses
    - Sweeping diagonal hip ridges (추녀마루) + upturned flying eaves (처마 곡선)
    - Paljak triangular gable cheeks (합각) on upper left/right wings
    - Sculpted main ridge (용마루) + end Chimi / Mangwa finials (치미) + lotus sumaksae
    """
    th = ROOF_THEMES[theme_key]
    roof_h = y_eave - y_top

    # 1. Sloping main tile plane
    for y in range(y_top + 4, y_eave + 1):
        t = (y - (y_top + 4)) / max(1, roof_h - 4)
        hw = int(round(half_w_top + (half_w_bot - half_w_top) * (t ** 0.84)))
        hip_x = int(round((half_w_top - 3) + ((half_w_bot - 1) - (half_w_top - 3)) * t))

        for dx in range(-hw, hw + 1):
            x = cx + dx
            abs_dx = abs(dx)
            edge_ratio = abs_dx / max(1, hw)
            lift = int(round(eave_upturn * (edge_ratio ** 2.5)))
            yy = y - lift

            if abs_dx == hw:
                c.set(x, yy, th["outline"])
                c.set(x, yy + 1, th["outline"])
                continue

            dist_hip = abs(abs_dx - hip_x)

            # Paljak side gable wing (합각 & 측면 지붕) outside hip ridge
            if paljak and abs_dx > hip_x + 1 and t < 0.62:
                if t < 0.34 and abs_dx == hip_x + 2:
                    # Dark timber/plaster gable triangle trim (박공판)
                    c.set(x, yy, R["cream"][4] if dx < 0 else R["cream"][2])
                else:
                    rib = (dx + 90) % 3
                    idx = 3 if (dx < 0 and rib == 0) else (2 if rib == 1 else 1)
                    c.set(x, yy, th["rib"][idx] if rib == 0 else th["pan"][idx])
                continue

            # Raised diagonal hip ridge (추녀마루)
            if dist_hip == 0:
                if gold_ridge:
                    col = R["yellow"][5] if (dx < 0 and y % 2 == 0) else R["yellow"][4]
                else:
                    col = th["hip"][2] if (dx < 0 and y % 2 == 0) else (th["hip"][1] if dx < 0 else th["hip"][0])
                c.set(x, yy, col)
                continue
            elif dist_hip == 1:
                c.set(x, yy, th["trough"][1] if dx > 0 else th["trough"][2])
                continue

            # Radial/vertical sutgiwa & amgiwa courses (3px rib pitch, 4px horizontal step)
            fan_dx = dx - int(dx * (1.0 - t) * 0.14)
            rib = (fan_dx + 120) % 3
            course_step = (y - y_top) % 4

            sun_bias = 1 if (dx < hw * 0.22 and t < 0.68) else 0
            right_shade = -1 if (dx > hw * 0.42) else 0

            if rib == 0:
                idx = 3 + sun_bias + right_shade + (1 if course_step == 3 else 0)
                col = th["rib"][max(0, min(5, idx))]
            elif rib == 1:
                idx = 3 + sun_bias + right_shade - (1 if course_step == 0 else 0)
                col = th["pan"][max(0, min(5, idx))]
            else:
                idx = 2 if (dx < -4 and t < 0.42) else 1
                if course_step == 0:
                    idx = 0
                col = th["trough"][max(0, min(3, idx))]

            # Subtle glaze glint on sunlit upper-left slope
            hv = hhash(x, y, 41)
            if hv == 251 and 0.22 < t < 0.78 and dx < 6:
                col = th["accent"]
            c.set(x, yy, col)

    # 2. Lower eave drip-edge with lotus sumaksae (수막새) & soffit shadow
    for dx in range(-half_w_bot, half_w_bot + 1):
        x = cx + dx
        edge_ratio = abs(dx) / max(1, half_w_bot)
        lift = int(round(eave_upturn * (edge_ratio ** 2.5)))
        ye = y_eave - lift
        if abs(dx) == half_w_bot:
            c.set(x, ye, th["outline"])
            c.set(x, ye + 1, th["soffit"])
            continue
        rib = (dx + 120) % 3
        if rib == 0:
            c.set(x, ye, th["rib"][5] if dx < half_w_bot // 3 else th["rib"][3])
            c.set(x, ye + 1, th["sumaksae"] if abs(dx) % 6 == 0 else th["pan"][2])
        else:
            c.set(x, ye, th["pan"][2])
            c.set(x, ye + 1, th["outline"])
        c.set(x, ye + 2, th["soffit"])

    # 3. Main Horizontal Ridge (용마루)
    rx0 = cx - half_w_top + 1
    rx1 = cx + half_w_top - 1
    for x in range(rx0, rx1 + 1):
        c.set(x, y_top + 1, th["outline"])
        if gold_ridge:
            c.set(x, y_top + 2, R["cream"][6] if (x - rx0) % 3 == 0 else R["yellow"][5])
            c.set(x, y_top + 3, R["yellow"][4] if x < cx + 5 else R["yellow"][3])
            c.set(x, y_top + 4, R["yellow"][2] if (x - rx0) % 2 == 0 else R["orange"][3])
        else:
            c.set(x, y_top + 2, th["ridge"][4] if (x - rx0) % 4 == 0 else th["ridge"][3])
            c.set(x, y_top + 3, th["ridge"][2] if x < cx + 5 else th["ridge"][1])
            c.set(x, y_top + 4, th["ridge"][3] if (x - rx0) % 2 == 0 else th["pan"][2])
        c.set(x, y_top + 5, th["outline"])

    # 4. Sculpted End Chimi / Dragon-Phoenix Finials (치미/망와)
    for side, sx in ((-1, rx0), (1, rx1)):
        for dy in range(-1, 5):
            yy = y_top + dy
            for ox in range(-2, 3):
                xx = sx + ox
                if dy == -1 and abs(ox) <= 1:
                    c.set(xx, yy, th["ridge"][5] if ox == 0 else th["outline"])
                elif dy == 0 and abs(ox) <= 2:
                    c.set(xx, yy, th["outline"] if abs(ox) == 2 else th["ridge"][4])
                elif 1 <= dy <= 3 and abs(ox) <= 2:
                    c.set(xx, yy, th["outline"] if abs(ox) == 2 else (th["ridge"][3] if ox <= 0 else th["ridge"][2]))
                elif dy == 4 and abs(ox) <= 2:
                    c.set(xx, yy, th["outline"])

    # 5. Upturned Corner Eave Finial Figures (잡상/토수) on flying eave tips
    for side in (-1, 1):
        ex = cx + side * (half_w_bot - 2)
        ey = y_eave - eave_upturn - 1
        c.set(ex, ey, th["ridge"][4])
        c.set(ex, ey - 1, th["ridge"][5])


def draw_dancheong_eaves(c: Canvas, x0: int, x1: int, y0: int, style: str = "classic"):
    """Multi-step Joseon Dapo bracket frieze (공포 & 창방 단청) under roof soffit."""
    cx = (x0 + x1) // 2
    # Deep soffit shadow backing
    c.rect(x0, y0, x1, y0 + 5, R["navy"][0] if style != "crimson" else R["maple"][0])

    # Lintel dancheong beam (창방/평방) on lower 3 rows
    for y in range(y0 + 3, y0 + 6):
        ry = y - (y0 + 3)
        for x in range(x0 + 1, x1):
            m = abs(x - cx) % 6
            if ry == 2:
                col = R["darkwood"][0]
            elif style == "frost":
                if m in (0, 1):
                    col = R["coolwhite"][4] if ry == 0 else R["blue"][3]
                elif m == 2:
                    col = R["yellow"][4]
                else:
                    col = R["blue"][4] if ry == 0 else R["steel"][3]
            elif style == "crimson":
                if m in (0, 1):
                    col = R["yellow"][5] if ry == 0 else R["yellow"][3]
                elif m == 2:
                    col = R["teal"][4]
                else:
                    col = R["red"][4] if ry == 0 else R["aka"][4]
            elif style == "basalt":
                if m in (0, 1):
                    col = R["teal"][3] if ry == 0 else R["teal"][1]
                elif m == 2:
                    col = R["straw"][4]
                else:
                    col = R["navy"][4] if ry == 0 else R["navy"][2]
            else:
                # Classic celadon + vermilion + gold morucho/geumdancheong
                if m in (0, 1):
                    col = R["teal"][4] if ry == 0 else R["teal"][2]
                elif m == 2:
                    col = R["yellow"][4]
                elif m in (3, 4):
                    col = R["red"][4] if ry == 0 else R["red"][2]
                else:
                    col = R["midori"][5]
            c.set(x, y, col)

    # Stepped Gongpo bracket clusters (다포 공포) every 10px
    for gx in range(x0 + 6, x1 - 4, 10):
        for dx in range(-3, 4):
            if style == "frost":
                col = R["coolwhite"][5] if dx == 0 else (R["blue"][4] if abs(dx) <= 2 else R["steel"][2])
            elif style == "crimson":
                col = R["cream"][6] if dx == 0 else (R["yellow"][4] if abs(dx) <= 2 else R["red"][3])
            elif style == "basalt":
                col = R["teal"][4] if dx == 0 else (R["navy"][4] if abs(dx) <= 2 else R["kuro"][3])
            else:
                col = R["yellow"][4] if dx == 0 else (R["teal"][4] if abs(dx) == 2 else R["red"][3])
            c.set(gx + dx, y0 + 1, col)
        for dx in range(-2, 3):
            c.set(gx + dx, y0 + 2, R["yellow"][4] if dx == 0 else (R["red"][3] if style != "basalt" else R["teal"][2]))


def draw_pillar(c: Canvas, x0: int, x1: int, y0: int, y1: int, kind: str = "crimson"):
    """Cylindrical Joseon pillar with top meoricho collar and bottom stone drum plinth."""
    w = x1 - x0 + 1
    for y in range(y0, y1 - 2):
        ry = y - y0
        for x in range(x0, x1 + 1):
            rx = x - x0
            if rx == 0:
                c.set(x, y, R["darkwood"][0] if kind != "frost" else R["steel"][1])
                continue
            if rx == w - 1:
                c.set(x, y, R["darkwood"][0] if kind != "basalt" else R["kuro"][0])
                continue
            if ry < 3:
                # Meoricho collar
                c.set(x, y, R["yellow"][4] if (rx + ry) % 2 == 0 else R["teal"][3])
                continue
            t = rx / max(1, w - 1)
            if kind == "crimson":
                col = R["aka"][5] if t < 0.45 else (R["red"][3] if t < 0.75 else R["maple"][1])
            elif kind == "cedar":
                col = R["cedar"][5] if t < 0.45 else (R["cedar"][3] if t < 0.75 else R["wood"][2])
            elif kind == "frost":
                col = R["coolwhite"][4] if t < 0.45 else (R["steel"][4] if t < 0.75 else R["steel"][2])
            elif kind == "basalt":
                col = R["kuro"][4] if t < 0.45 else (R["kuro"][2] if t < 0.75 else R["kuro"][1])
            else:
                col = R["red"][4] if t < 0.5 else R["maple"][2]
            c.set(x, y, col)

    # Carved round stone pillar base (주초석)
    c.hline(x0 - 1, x1 + 1, y1 - 2, R["stone"][6] if kind != "basalt" else R["pavement"][4])
    c.hline(x0 - 1, x1 + 1, y1 - 1, R["stone"][4] if kind != "basalt" else R["pavement"][2])
    c.hline(x0 - 1, x1 + 1, y1, R["stone"][1] if kind != "basalt" else R["kuro"][0])


def draw_signboard(c: Canvas, x0: int, y0: int, x1: int, y1: int, frame_col, bg_col, strokes, stroke_col):
    """Framed Joseon signboard plaque (현판/편액) with crisp pixel calligraphy."""
    c.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, R["darkwood"][0])
    c.rect(x0, y0, x1, y1, frame_col)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, bg_col)
    # Corner brass studs
    for sx, sy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        c.set(sx, sy, R["yellow"][5])
    for gx, gy in strokes:
        c.set(gx + 1, gy + 1, R["darkwood"][0])
    for gx, gy in strokes:
        c.set(gx, gy, stroke_col)


def draw_lattice_doors(c: Canvas, x0: int, y0: int, x1: int, y1: int, glow_ramp: str = "yellow", frame_ramp: str = "wood"):
    """Back-lit Joseon changhoji lattice sanctuary/hall doors (분합문/꽃살문)."""
    fr = R[frame_ramp]
    gl = R[glow_ramp]
    c.rect(x0, y0, x1, y1, fr[0])
    w = x1 - x0 + 1
    panels = 4 if w >= 24 else 2
    pw = (w - 2) // panels
    for i in range(panels):
        px0 = x0 + 1 + i * pw
        px1 = px0 + pw - 1 if i < panels - 1 else x1 - 1
        # Outer door leaf wood stile
        c.rect(px0, y0 + 1, px1, y1 - 1, fr[3] if i < panels // 2 else fr[2])
        # Glowing hanji window pane in upper 70%
        wy1 = y0 + int((y1 - y0) * 0.72)
        for y in range(y0 + 2, wy1 + 1):
            for x in range(px0 + 1, px1):
                if (x - px0) % 3 == 0 or (y - y0) % 3 == 0:
                    c.set(x, y, fr[2])
                else:
                    # Warm interior candle/mystic glow brightest near center
                    dist_c = abs(y - (y0 + wy1) // 2)
                    c.set(x, y, gl[5] if dist_c <= 2 else (gl[4] if dist_c <= 5 else gl[3]))
        # Lower carved wood skirt board (머름/궁판)
        if wy1 + 2 <= y1 - 2:
            c.rect(px0 + 1, wy1 + 2, px1 - 1, y1 - 2, fr[4] if i < panels // 2 else fr[3])
            c.hline(px0 + 1, px1 - 1, wy1 + 1, fr[1])
    # Center brass door ring handles
    mid_x = (x0 + x1) // 2
    mid_y = (y0 + y1) // 2 + 1
    c.set(mid_x - 1, mid_y, R["yellow"][5])
    c.set(mid_x + 1, mid_y, R["yellow"][4])


def draw_stone_terrace_and_steps(
    c: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    sx0: int,
    sx1: int,
    ramp_name: str = "stone",
    carpet_col=None,
):
    """Two-tiered Joseon carved stone foundation (장대석 기단) + wide front stairs with cheekstones."""
    st = R[ramp_name]
    top_lip_h = 3
    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            if x == x0 or y == y0:
                c.set(x, y, st[2] if ry == 0 else st[1])
            elif x == x1 or y == y1:
                c.set(x, y, st[0])
            elif ry < top_lip_h:
                # Visible 3/4 stone deck surface
                c.set(x, y, st[6] if (ry == 1 and x < (x0 + x1) // 2) else st[5])
            elif ry == top_lip_h:
                # Projecting capstone cornice (갑석)
                c.set(x, y, st[6] if x < (x0 + x1) // 2 + 4 else st[4])
            elif ry == top_lip_h + 1:
                # Crisp shadow under capstone
                c.set(x, y, st[1])
            else:
                # Ashlar block courses + carved pillar/panel reliefs (탱주/안상)
                if (x - x0) % 12 == 0:
                    col = st[2]
                elif (x - x0) % 12 == 1 and x < (x0 + x1) // 2:
                    col = st[5]
                elif ry == (y1 - y0 + top_lip_h) // 2:
                    col = st[2]
                else:
                    col = st[4] if x < (x0 + x1) // 2 else st[3]
                c.set(x, y, col)

    # Central stepped stairs (소맷돌 돌계단) protruding 2px forward at base
    n_steps = max(3, (y1 - y0) // 3)
    step_h = max(2, (y1 + 2 - (y0 + 1)) // n_steps)
    for si in range(n_steps):
        sy = y0 + 1 + si * step_h
        for dy in range(step_h):
            yy = sy + dy
            if yy > y1 + 2 or yy >= c.h - 1:
                break
            # Cheekstone borders (소맷돌)
            c.set(sx0 - 2, yy, st[1])
            c.set(sx0 - 1, yy, st[6] if dy == 0 else st[5])
            c.set(sx1 + 1, yy, st[5] if dy == 0 else st[3])
            c.set(sx1 + 2, yy, st[0])
            # Step tread (bright) vs riser (shaded)
            tread_col = st[6] if dy == 0 else st[3]
            c.hline(sx0, sx1, yy, tread_col)
            if carpet_col is not None and sx1 - sx0 >= 10:
                cx_s = (sx0 + sx1) // 2
                c.hline(cx_s - 3, cx_s + 3, yy, carpet_col[0] if dy == 0 else carpet_col[1])
                c.set(cx_s - 4, yy, R["yellow"][4])
                c.set(cx_s + 4, yy, R["yellow"][3])


# ==============================================================================
# 1. js-ogv2-shrine-cheongryong (80x80) — 청룡 신전 (East Azure Dragon Shrine)
# ==============================================================================
def gen_shrine_cheongryong() -> Image.Image:
    c = Canvas(80, 80)

    # Bottom-right ground shadow
    c.shadow_base(9, 66, 74, 78)

    # Stepped carved granite plinth + wide central dragon stairs
    draw_stone_terrace_and_steps(c, 8, 71, 63, 75, 29, 50, ramp_name="stone")
    # Azure jade inlay medallions on left/right terrace panels
    for mx in (16, 62):
        c.rect(mx - 2, 68, mx + 2, 72, R["teal"][1])
        c.rect(mx - 1, 69, mx + 1, 71, R["teal"][4])
        c.set(mx, 70, R["teal"][5])

    # Recessed sanctuary wall & azure-curtained lattice doors (y=41..62)
    c.rect(12, 41, 67, 62, R["darkwood"][1])
    # Side sanctuary walls with celadon-jade lattice windows
    for wx0, wx1 in ((15, 23), (56, 64)):
        c.rect(wx0, 44, wx1, 59, R["cream"][4])
        c.rect(wx0 + 1, 46, wx1 - 1, 54, R["teal"][1])
        for wy in range(47, 54, 2):
            c.hline(wx0 + 2, wx1 - 2, wy, R["teal"][4])
        c.vline((wx0 + wx1) // 2, 46, 54, R["darkwood"][2])

    # Central sanctuary lattice doors + azure silk valance curtain
    draw_lattice_doors(c, 28, 43, 51, 62, glow_ramp="yellow", frame_ramp="darkwood")
    for x in range(28, 52):
        sag = 1 if (x - 28) % 6 in (2, 3) else 0
        c.vline(x, 42, 44 + sag, R["teal"][4] if x < 40 else R["teal"][3])
        c.set(x, 45 + sag, R["yellow"][4])

    # Outer crimson corner pillars
    draw_pillar(c, 11, 15, 41, 63, kind="crimson")
    draw_pillar(c, 64, 68, 41, 63, kind="crimson")

    # Twin Foreground Carved Dragon-Pillar Stone Porch Columns (운룡주, x=23..28 & x=51..56)
    for px0, px1 in ((23, 28), (51, 56)):
        draw_pillar(c, px0, px1, 41, 63, kind="frost")
        # Coiling sculpted azure-jade dragon spiraling up the stone shaft!
        for dy in range(4, 20):
            y = 41 + dy
            sx = px0 + 1 + int(round(1.5 + 1.5 * math.sin(dy * 0.65)))
            c.set(sx, y, R["teal"][5] if dy % 3 != 0 else R["yellow"][4])
            c.set(min(px1 - 1, sx + 1), y, R["teal"][3])
            if dy == 5:
                # Dragon head with golden horns & pearl near top of pillar
                c.rect(px0, y - 1, px0 + 3, y + 1, R["teal"][4])
                c.set(px0 + 1, y - 1, R["yellow"][5])
                c.set(px0, y, R["cream"][6])

    # Low vermilion & jade balustrade railings on left/right porch
    for rx0, rx1 in ((15, 23), (56, 64)):
        c.hline(rx0, rx1, 58, R["red"][4])
        c.hline(rx0, rx1, 59, R["maple"][1])
        for bx in range(rx0 + 2, rx1, 3):
            c.vline(bx, 60, 62, R["teal"][3])

    # Twin Glowing Jade Lanterns (청옥 등롱) hanging under left & right eaves
    for lx in (18, 61):
        c.vline(lx, 39, 43, R["yellow"][3])
        # Canopy roof of lantern
        c.hline(lx - 3, lx + 3, 44, R["teal"][1])
        c.hline(lx - 2, lx + 2, 43, R["teal"][4])
        # Glowing jade core
        c.rect(lx - 2, 45, lx + 2, 49, R["teal"][4])
        c.rect(lx - 1, 46, lx + 1, 48, R["teal"][5])
        c.set(lx, 47, R["cream"][6])
        # Gold rim & red silk tassel
        c.hline(lx - 2, lx + 2, 50, R["yellow"][4])
        c.vline(lx, 51, 53, R["red"][4])

    # Ornate Dancheong Eaves (y=35..40)
    draw_dancheong_eaves(c, 8, 71, 35, style="classic")

    # Azure-Teal Paljak Roof (y=2..34, ~41% height visible 3/4 top surface!)
    draw_paljak_roof(
        c, cx=39, y_top=2, y_eave=34, half_w_top=23, half_w_bot=37,
        theme_key="azure", eave_upturn=5, paljak=True
    )

    # Extra sculpted Golden-Jade Dragon Horns on ridge ends + Central Azure Dragon Plaque
    for side, rx in ((-1, 17), (1, 61)):
        c.set(rx - side, 1, R["yellow"][5])
        c.set(rx, 0, R["teal"][5])
        c.set(rx + side, 1, R["yellow"][4])

    # Signboard Plaque (현판: 靑龍 emblem)
    strokes = [
        # Left glyph 靑
        (34, 34), (35, 34), (36, 34), (35, 33), (33, 35), (34, 35), (35, 35), (36, 35), (37, 35),
        (34, 36), (36, 36), (34, 37), (35, 37), (36, 37), (34, 38), (36, 38),
        # Right glyph 龍
        (42, 33), (43, 34), (41, 35), (42, 35), (43, 35), (41, 36), (43, 36), (41, 37), (42, 38),
        (45, 34), (46, 34), (45, 35), (45, 36), (46, 36), (45, 37), (45, 38), (46, 38), (47, 38),
    ]
    draw_signboard(c, 30, 32, 49, 40, R["yellow"][4], R["navy"][0], strokes, R["teal"][5])

    return c.img


# ==============================================================================
# 2. js-ogv2-shrine-baekho (80x80) — 백호 신전 (West White Tiger Shrine)
# ==============================================================================
def draw_white_tiger_statue(c: Canvas, cx: int, y_base: int, facing: int = 1):
    """
    Sculpts a fierce 3/4 White-Stone Tiger Guardian (백호 석상) atop a carved lotus pedestal.
    `y_base` is bottom of stone pedestal (around y=76); statue spans ~20px tall, 12px wide.
    """
    # 1. Carved Granite Pedestal (y_base-8 .. y_base)
    px0, px1 = cx - 6, cx + 6
    c.rect(px0, y_base - 8, px1, y_base, R["stone"][1])
    c.hline(px0 + 1, px1 - 1, y_base - 8, R["white"][5])
    c.hline(px0, px1, y_base - 7, R["coolwhite"][4])
    c.rect(px0 + 1, y_base - 6, px1 - 1, y_base - 2, R["stone"][4])
    c.vline(cx - 2, y_base - 6, y_base - 2, R["stone"][5])
    c.vline(cx + 2, y_base - 6, y_base - 2, R["stone"][2])
    c.hline(px0, px1, y_base - 1, R["stone"][2])

    # 2. Seated White Tiger Body & Muscular Forelegs (y_base-16 .. y_base-9)
    ty = y_base - 9
    # Hindquarters & curled tail on outer side
    tail_x = cx - facing * 5
    c.vline(tail_x, ty - 5, ty - 1, R["coolwhite"][3])
    c.set(tail_x - facing, ty - 6, R["white"][5])
    c.set(tail_x, ty - 6, R["steel"][2])  # Tiger tail stripe

    # Broad chest & torso
    for dy in range(0, 7):
        y = ty - dy
        hw = 4 if dy < 5 else 3
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = R["steel"][1]
            elif abs(dx) <= 1 and dy <= 4:
                # Bright white chest fur plate
                col = R["white"][6] if dx <= 0 else R["white"][5]
            elif (dy + abs(dx)) % 3 == 0:
                # Dark slate tiger stripes!
                col = R["steel"][2]
            else:
                col = R["coolwhite"][5] if dx < 0 else R["coolwhite"][3]
            c.set(x, y, col)
    # Front paws planted firmly on pedestal rim
    c.rect(cx - 3, ty, cx - 2, ty + 1, R["white"][6])
    c.rect(cx + 2, ty, cx + 3, ty + 1, R["coolwhite"][4])

    # 3. Sculpted Tiger Head, Ears, Amber Eyes & Fangs (ty-11 .. ty-6)
    hy = ty - 9
    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if abs(dx) == 4 and abs(dy) == 2:
                continue
            x, y = cx + dx, hy + dy
            if abs(dx) == 4 or dy == -2:
                col = R["steel"][1]
            elif dx < 0:
                col = R["white"][6]
            else:
                col = R["coolwhite"][4]
            c.set(x, y, col)
    # Pricked tiger ears
    for ex in (cx - 3, cx + 3):
        c.set(ex, hy - 3, R["steel"][1])
        c.set(ex, hy - 2, R["white"][6])
    # Forehead '王' stripe + glowing golden eyes + roaring muzzle
    c.hline(cx - 1, cx + 1, hy - 1, R["steel"][1])
    c.set(cx - 2, hy, R["yellow"][5])
    c.set(cx + 2, hy, R["yellow"][5])
    c.hline(cx - 1, cx + 1, hy + 1, R["white"][6])
    c.set(cx - 1, hy + 2, R["red"][3])
    c.set(cx + 1, hy + 2, R["red"][3])


def gen_shrine_baekho() -> Image.Image:
    c = Canvas(80, 80)

    # Bottom-right ground shadow
    c.shadow_base(7, 65, 74, 78)

    # Broad Pale-Granite Terrace (화강암 월대, x=8..71, y=62..74) + central ceremonial steps
    draw_stone_terrace_and_steps(c, 8, 71, 62, 74, 29, 50, ramp_name="concrete")

    # Sanctuary Pale-Plaster & Dark Timber Walls + Silver-Studded Lattice Doors (y=41..61)
    c.rect(12, 41, 67, 61, R["darkwood"][1])
    for wx0, wx1 in ((15, 25), (54, 64)):
        c.rect(wx0, 43, wx1, 59, R["white"][5])
        c.hline(wx0, wx1, 52, R["steel"][2])
        # Circular tiger-crest lattice window
        wcx = (wx0 + wx1) // 2
        c.rect(wcx - 3, 45, wcx + 3, 50, R["steel"][1])
        c.rect(wcx - 2, 46, wcx + 2, 49, R["coolwhite"][4])
        c.vline(wcx, 45, 50, R["steel"][1])

    draw_lattice_doors(c, 28, 43, 51, 61, glow_ramp="coolwhite", frame_ramp="darkwood")

    # Four Silver-Capped Granite/Timber Pillars
    for px0, px1 in ((11, 14), (25, 28), (51, 54), (65, 68)):
        draw_pillar(c, px0, px1, 41, 62, kind="frost")

    # Twin Fluttering White Silk Shrine Banners (백색 비단 신기) flanking the hall doors!
    for side, bx in ((-1, 20), (1, 59)):
        # Horizontal iron/gold banner crossbar under eave
        c.hline(bx - 4, bx + 4, 42, R["yellow"][4])
        for dy in range(0, 15):
            y = 43 + dy
            sway = int(round(math.sin(dy * 0.45) * 1.0)) * side
            for dx in range(-3, 4):
                x = bx + dx + sway
                if dy >= 13 and abs(dx) == 0:
                    continue  # Swallowtail notch at bottom!
                if abs(dx) == 3:
                    col = R["coolwhite"][1]
                elif dy in (2, 10):
                    # Gold brocade border bands
                    col = R["yellow"][4]
                elif abs(dx) <= 1 and dy in (4, 6, 8):
                    # Crisp dark tiger-claw / talismanic ink strokes on white silk!
                    col = R["steel"][1]
                else:
                    col = R["white"][6] if dx <= 0 else R["coolwhite"][4]
                c.set(x, y, col)

    # Frost & Silver-Blue Dancheong Eaves (y=35..40)
    draw_dancheong_eaves(c, 8, 71, 35, style="frost")

    # Silver-Grey & Pale Frost Giwa Paljak Roof (y=2..34)
    draw_paljak_roof(
        c, cx=39, y_top=2, y_eave=34, half_w_top=23, half_w_bot=37,
        theme_key="frost", eave_upturn=5, paljak=True
    )

    # Signboard Plaque (현판: 白虎)
    strokes = [
        # Left glyph 白
        (35, 33), (34, 34), (35, 34), (36, 34), (34, 35), (36, 35), (34, 36), (35, 36), (36, 36),
        (34, 37), (36, 37), (34, 38), (35, 38), (36, 38),
        # Right glyph 虎
        (43, 33), (44, 33), (42, 34), (43, 34), (44, 34), (45, 34), (42, 35), (44, 35),
        (42, 36), (43, 36), (44, 36), (45, 36), (41, 37), (43, 37), (45, 37), (43, 38), (45, 38),
    ]
    draw_signboard(c, 30, 32, 49, 40, R["coolwhite"][5], R["steel"][0], strokes, R["white"][6])

    # Twin White-Stone Tiger Guardian Pedestals flanking the entrance terrace!
    draw_white_tiger_statue(c, cx=16, y_base=76, facing=1)
    draw_white_tiger_statue(c, cx=63, y_base=76, facing=-1)

    return c.img


# ==============================================================================
# 3. js-ogv2-shrine-jujak (80x80) — 주작 신전 (South Vermilion Phoenix Shrine)
# ==============================================================================
def draw_brass_fire_brazier(c: Canvas, cx: int, y_base: int):
    """
    Sculpts an ornate Joseon Tripod Brass Fire Brazier (황동 봉황 화로) with roaring sacred flames.
    `y_base` is bottom of tripod feet (~76); spans ~22px tall with multi-layered flame tongues.
    """
    # Stone fireproof pad under tripod
    c.hline(cx - 6, cx + 6, y_base, R["stone"][1])
    c.hline(cx - 5, cx + 5, y_base - 1, R["stone"][4])

    # Three lion-paw brass legs (삼족)
    for lx in (cx - 4, cx, cx + 4):
        c.vline(lx, y_base - 5, y_base - 2, R["yellow"][3] if lx <= cx else R["yellow"][1])
        c.set(lx - 1 if lx < cx else lx + 1, y_base - 2, R["yellow"][4] if lx <= cx else R["yellow"][2])

    # Sculpted Golden-Brass Bowl with Phoenix-Wing Handles (y_base-11 .. y_base-6)
    for dy in range(6, 12):
        y = y_base - dy
        hw = 4 if dy == 6 else (6 if dy in (9, 10) else 5)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = R["yellow"][1] if dx > 0 else R["yellow"][2]
            elif dy == 11:
                # Glowing hot brass rim lit by fire from above!
                col = R["yellow"][5] if abs(dx) <= 3 else R["yellow"][4]
            elif dy == 9 and abs(dx) % 2 == 0:
                col = R["orange"][4]
            else:
                col = R["yellow"][4] if dx < 0 else (R["yellow"][3] if dx <= 2 else R["yellow"][2])
            c.set(x, y, col)
    # Upturned phoenix-wing brass handles on left & right of bowl
    for side in (-1, 1):
        c.set(cx + side * 7, y_base - 10, R["yellow"][4])
        c.set(cx + side * 7, y_base - 11, R["yellow"][5] if side == -1 else R["yellow"][3])
        c.set(cx + side * 6, y_base - 12, R["orange"][4])

    # Roaring Sacred Vermilion-Gold Flames (y_base-22 .. y_base-12)
    flame_rows = [
        (12, [-4, -3, -2, -1, 0, 1, 2, 3, 4]),
        (13, [-4, -3, -2, -1, 0, 1, 2, 3, 4]),
        (14, [-4, -3, -2, -1, 0, 1, 2, 3]),
        (15, [-3, -2, -1, 0, 1, 2, 3]),
        (16, [-3, -2, -1, 0, 1, 2]),
        (17, [-2, -1, 0, 1, 2]),
        (18, [-2, -1, 0, 1]),
        (19, [-1, 0, 1]),
        (20, [-1, 0]),
        (21, [0]),
    ]
    for dy, dxs in flame_rows:
        y = y_base - dy
        for dx in dxs:
            x = cx + dx
            dist_edge = min(dx - dxs[0], dxs[-1] - dx)
            if dy <= 14 and abs(dx) <= 1:
                col = R["cream"][6]  # White-hot core
            elif dist_edge >= 2 or (dy <= 16 and abs(dx) <= 1):
                col = R["yellow"][5]
            elif dist_edge == 1 and dy <= 18:
                col = R["orange"][4]
            else:
                col = R["red"][4] if dy < 18 else R["red"][3]
            c.set(x, y, col)
    # Rising golden sparks above flame tip!
    c.set(cx - 2, y_base - 20, R["orange"][4])
    c.set(cx + 2, y_base - 21, R["yellow"][5])
    c.set(cx, y_base - 23, R["orange"][4])


def gen_shrine_jujak() -> Image.Image:
    c = Canvas(80, 80)

    # Bottom-right ground shadow
    c.shadow_base(7, 65, 74, 78)

    # Stepped Altar Terrace + Crimson-Gold Royal Carpet Steps (어도 계단)
    draw_stone_terrace_and_steps(
        c, 8, 71, 62, 74, 29, 50, ramp_name="stone",
        carpet_col=(R["red"][4], R["maple"][2])
    )

    # Rich Vermilion & Gold Sanctuary Facade (y=41..61)
    c.rect(12, 41, 67, 61, R["maple"][0])
    for wx0, wx1 in ((15, 24), (55, 64)):
        c.rect(wx0, 43, wx1, 58, R["red"][2])
        # Golden floral lattice side windows (꽃살창)
        c.rect(wx0 + 1, 45, wx1 - 1, 53, R["orange"][4])
        for wy in range(46, 53, 2):
            c.hline(wx0 + 2, wx1 - 2, wy, R["yellow"][5])
        c.vline((wx0 + wx1) // 2, 45, 53, R["red"][3])

    # Radiant warm-lit sanctuary doors + crimson-gold phoenix curtain
    draw_lattice_doors(c, 28, 43, 51, 61, glow_ramp="orange", frame_ramp="maple")
    for x in range(28, 52):
        c.set(x, 42, R["yellow"][5] if x % 2 == 0 else R["red"][4])
        c.set(x, 43, R["red"][4])
        if (x - 28) % 6 == 3:
            c.vline(x, 44, 46, R["yellow"][5])

    # Four Vermilion & Gold-Collared Pillars
    for px0, px1 in ((11, 14), (24, 27), (52, 55), (65, 68)):
        draw_pillar(c, px0, px1, 41, 62, kind="crimson")
        # Extra gold phoenix band at mid-shaft
        c.hline(px0 + 1, px1 - 1, 49, R["yellow"][4])

    # Carved Red- & Gold-Lacquer Altar Balustrades
    for rx0, rx1 in ((14, 24), (55, 65)):
        c.hline(rx0, rx1, 57, R["yellow"][4])
        c.hline(rx0, rx1, 58, R["red"][4])
        for bx in range(rx0 + 2, rx1, 3):
            c.vline(bx, 59, 61, R["red"][3])

    # Royal Gold-Trimmed Geumdancheong Eaves (y=35..40)
    draw_dancheong_eaves(c, 8, 71, 35, style="crimson")

    # Crimson-Red & Gold-Trimmed Paljak Roof (y=2..34, gold_ridge=True!)
    draw_paljak_roof(
        c, cx=39, y_top=2, y_eave=34, half_w_top=23, half_w_bot=37,
        theme_key="crimson", eave_upturn=6, paljak=True, gold_ridge=True
    )

    # Soaring Golden Phoenix-Crest Center Finial & Winged Chimi on Main Ridge!
    c.vline(39, 0, 3, R["cream"][6])
    for dx in (-2, -1, 1, 2):
        c.set(39 + dx, 1 + (1 if abs(dx) == 2 else 0), R["yellow"][5])
        c.set(39 + dx, 2 + (1 if abs(dx) == 2 else 0), R["orange"][4])
    for side, rx in ((-1, 16), (1, 62)):
        c.set(rx + side, 0, R["yellow"][5])
        c.set(rx + side * 2, 1, R["orange"][4])

    # Signboard Plaque (현판: 朱雀)
    strokes = [
        # Left glyph 朱
        (35, 33), (33, 34), (34, 34), (35, 34), (36, 34), (35, 35),
        (33, 36), (34, 36), (35, 36), (36, 36), (37, 36), (34, 37), (35, 37), (36, 37), (35, 38),
        # Right glyph 雀
        (43, 33), (42, 34), (43, 34), (44, 34), (41, 35), (43, 35), (45, 35),
        (42, 36), (43, 36), (44, 36), (45, 36), (42, 37), (44, 37), (42, 38), (43, 38), (44, 38), (45, 38),
    ]
    draw_signboard(c, 30, 32, 49, 40, R["yellow"][5], R["maple"][0], strokes, R["cream"][6])

    # Twin Glowing Brass Fire Braziers flanking the stepped altar entrance!
    draw_brass_fire_brazier(c, cx=16, y_base=76)
    draw_brass_fire_brazier(c, cx=63, y_base=76)

    return c.img


# ==============================================================================
# 4. js-ogv2-shrine-hyeonmu (80x80) — 현무 신전 (North Black Tortoise Shrine)
# ==============================================================================
def draw_tortoise_stonework(c: Canvas, x0: int, y0: int, x1: int, y1: int):
    """Hexagonal dark basalt tortoise-shell masonry pattern (귀갑문 현무암 석벽)."""
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_grp = ry // 4
        ry_in = ry % 4
        offset = 3 if (row_grp % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            rx = (x - x0 + offset) % 6
            if ry_in == 0 and rx in (1, 2, 3, 4):
                col = R["kuro"][0]  # Horizontal mortar joint
            elif ry_in == 1 and rx in (0, 5):
                col = R["kuro"][0]  # Diagonal hex corner joint
            elif ry_in in (2, 3) and rx == 0:
                col = R["kuro"][0]  # Vertical hex joint
            elif ry_in == 1 and rx in (2, 3):
                col = R["pavement"][3] if x < 40 else R["asphalt"][4]  # Top hex bevel highlight
            else:
                col = R["asphalt"][3] if x < 40 else R["asphalt"][2]
            c.set(x, y, col)


def gen_shrine_hyeonmu() -> Image.Image:
    c = Canvas(80, 80)

    # Bottom-right ground shadow
    c.shadow_base(7, 65, 74, 78)

    # Dark Basalt Stepped Foundation + Twin Side Steps flanking the central Sacred Water Basin!
    draw_stone_terrace_and_steps(c, 8, 71, 61, 74, 12, 21, ramp_name="pavement")
    # Mirror right-side basalt stairs (x=58..67)
    for si, sy in enumerate((62, 65, 68, 71, 74)):
        if sy >= 77:
            break
        c.hline(58, 67, sy, R["pavement"][5])
        if sy + 1 < 77:
            c.hline(58, 67, sy + 1, R["pavement"][2])
        c.vline(57, sy, min(76, sy + 1), R["pavement"][4])
        c.vline(68, sy, min(76, sy + 1), R["kuro"][0])

    # Central Carved Basalt Sacred Water Basin (현무 신수지/수반, x=24..55, y=63..76) at front steps!
    # Outer thick octagonal/stepped dark basalt rim (3/4 top bevel + vertical front wall)
    c.rect(24, 63, 55, 76, R["kuro"][0])
    c.rect(25, 64, 54, 75, R["asphalt"][3])
    c.hline(25, 54, 64, R["pavement"][5])  # Sunlit top rim of stone basin
    c.hline(25, 54, 65, R["pavement"][4])
    c.hline(25, 54, 73, R["pavement"][5])  # Front rim top lip!
    c.hline(25, 54, 74, R["asphalt"][2])   # Front rim vertical face
    c.hline(25, 54, 75, R["kuro"][1])
    # Hexagonal tortoise-carved front relief on basin wall
    for bx in range(28, 53, 5):
        c.set(bx, 74, R["teal"][3])

    # Deep Misty Indigo Water Surface inside the basin (x=27..52, y=66..72)
    for y in range(66, 73):
        for x in range(27, 53):
            if y == 66:
                col = R["navy"][1]  # Inner rim cast shadow on water
            elif (x + y * 2) % 7 == 0:
                col = R["glass"][5]  # Shimmering ripple highlight
            elif y >= 70 and 33 <= x <= 46:
                col = R["blue"][4] if (x + y) % 2 == 0 else R["glass"][4]
            else:
                col = R["navy"][3] if y < 69 else R["blue"][3]
            c.set(x, y, col)

    # Sculpted Black-Stone Tortoise Water Spout in center of basin (x=37..42, y=63..68) + Mist Wisps!
    c.rect(37, 64, 42, 67, R["kuro"][3])
    c.hline(38, 41, 63, R["pavement"][5])
    c.set(38, 65, R["teal"][4])
    c.set(41, 65, R["teal"][3])
    # Cascading water stream & ethereal pale-cyan mist wisps rising over the rim
    c.vline(39, 67, 70, R["glass"][6])
    c.vline(40, 67, 70, R["glass"][5])
    for mx, my in ((30, 65), (31, 65), (34, 69), (35, 69), (44, 68), (45, 68), (48, 66), (49, 66), (36, 71), (42, 71)):
        c.set(mx, my, R["coolwhite"][5] if (mx + my) % 2 == 0 else R["glass"][6])

    # Dark Basalt Tortoise-Pattern Sanctuary Walls & Glowing Indigo Sanctum Doors (y=41..60)
    draw_tortoise_stonework(c, 12, 41, 67, 60)
    # Side mystic indigo-barred windows
    for wx0, wx1 in ((16, 23), (56, 63)):
        c.rect(wx0, 46, wx1, 54, R["navy"][0])
        c.rect(wx0 + 1, 47, wx1 - 1, 53, R["blue"][3])
        c.vline((wx0 + wx1) // 2, 47, 53, R["kuro"][1])
        c.hline(wx0 + 1, wx1 - 1, 50, R["glass"][5])

    draw_lattice_doors(c, 28, 43, 51, 60, glow_ramp="glass", frame_ramp="kuro")

    # Four Heavy Dark Basalt & Bronze-Bound Pillars
    for px0, px1 in ((11, 14), (24, 27), (52, 55), (65, 68)):
        draw_pillar(c, px0, px1, 41, 61, kind="basalt")

    # Deep Indigo & Verdigris Dancheong Eaves (y=35..40)
    draw_dancheong_eaves(c, 8, 71, 35, style="basalt")

    # Deep Charcoal-Slate Curved Paljak Roof (y=3..34)
    draw_paljak_roof(
        c, cx=39, y_top=3, y_eave=34, half_w_top=23, half_w_bot=37,
        theme_key="basalt", eave_upturn=5, paljak=True
    )

    # Signboard Plaque (현판: 玄武)
    strokes = [
        # Left glyph 玄
        (35, 33), (33, 34), (34, 34), (35, 34), (36, 34), (37, 34),
        (34, 35), (35, 36), (33, 37), (34, 37), (36, 37), (34, 38), (35, 38), (36, 38), (37, 38),
        # Right glyph 武
        (42, 34), (43, 34), (44, 34), (41, 35), (42, 35), (43, 35), (44, 35), (45, 35), (46, 35),
        (43, 36), (45, 36), (42, 37), (43, 37), (45, 37), (41, 38), (42, 38), (43, 38), (46, 38), (46, 33),
    ]
    draw_signboard(c, 30, 32, 49, 40, R["teal"][3], R["navy"][0], strokes, R["glass"][6])

    return c.img


# ==============================================================================
# 5. js-ogv2-guild-martial (80x64) — 무관 도장 (전사·도적 길드)
# ==============================================================================
def gen_guild_martial() -> Image.Image:
    c = Canvas(80, 64)

    # Bottom-right contact shadow
    c.shadow_base(7, 52, 75, 62)

    # Wide Granite Foundation + Extra-Wide Stone Training Steps (x=21..54, y=50..61)
    draw_stone_terrace_and_steps(c, 6, 73, 50, 59, 21, 54, ramp_name="stone")

    # Main Hall Timber Walls, Wooden Veranda Porch & Open Sliding Dojo Doors (y=30..49)
    c.rect(10, 30, 69, 49, R["darkwood"][1])
    # Wooden veranda deck (툇마루) on left & right of steps
    c.rect(10, 47, 70, 49, R["cedar"][4])
    c.hline(10, 70, 47, R["cedar"][5])

    # Left plaster/timber wall panel behind banner + Right dark-timber dojo alcove behind weapon rack (so steel blades pop!)
    c.rect(13, 32, 23, 46, R["cream"][3])
    c.hline(13, 23, 40, R["wood"][2])
    c.rect(15, 34, 21, 39, R["darkwood"][1])
    for bx in range(16, 21, 2):
        c.vline(bx, 34, 39, R["cedar"][4])

    # Right porch dark timber board wall (판벽) providing crisp dark contrast behind bright steel spear & woldo blades
    c.rect(53, 32, 66, 46, R["darkwood"][1])
    for vx in range(54, 66, 3):
        c.vline(vx, 32, 46, R["wood"][1])
    c.hline(53, 66, 33, R["wood"][2])

    # Open Central Martial Hall Sliding Doors (x=26..50, y=32..49) revealing dojo mat & scroll!
    c.rect(26, 32, 50, 49, R["darkwood"][0])
    # Sliding wooden lattice leaves on left (x=27..31) & right (x=45..49)
    draw_lattice_doors(c, 26, 32, 32, 48, glow_ramp="straw", frame_ramp="cedar")
    draw_lattice_doors(c, 44, 32, 50, 48, glow_ramp="straw", frame_ramp="cedar")
    # Warm interior dojo wooden floor & rear hanging scroll ('武') visible inside open doorway (x=33..43)
    c.rect(33, 33, 43, 44, R["darkwood"][2])
    c.rect(33, 45, 43, 48, R["floorwood"][3])
    c.hline(33, 43, 45, R["floorwood"][4])
    # Hanging white/gold scroll inside dojo
    c.rect(36, 34, 40, 41, R["cream"][5])
    c.hline(35, 41, 34, R["red"][3])
    c.hline(35, 41, 41, R["yellow"][4])
    for gx, gy in ((37, 36), (38, 36), (39, 36), (38, 37), (37, 38), (38, 38), (39, 38), (37, 39), (39, 39)):
        c.set(gx, gy, R["darkwood"][0])

    # Sturdy Cedar Pillars across main hall facade
    for px0, px1 in ((9, 12), (23, 26), (50, 53), (67, 70)):
        draw_pillar(c, px0, px1, 30, 50, kind="cedar")

    # PROP 1 (Left Porch, x=11..19, y=31..53): Bold Red Vertical Martial Banner (적색 무관 깃발)!
    # Tall brass-spear pole anchored in stone socket
    c.vline(19, 29, 54, R["wood"][2])
    c.set(19, 28, R["yellow"][5])
    c.set(19, 29, R["red"][4])
    c.hline(11, 19, 31, R["yellow"][4])
    # Vertical crimson martial banner cloth with gold serrated border & bold crest
    for y in range(32, 51):
        ry = y - 32
        for x in range(12, 19):
            if x == 12:
                col = R["yellow"][4] if ry % 2 == 0 else R["red"][3]  # Gold toothed fringe!
            elif x == 18 or ry in (0, 18):
                col = R["maple"][1]
            elif ry in (1, 17):
                col = R["yellow"][4]
            elif 6 <= ry <= 12 and 14 <= x <= 16 and ((x - 15) == 0 or ry in (6, 9, 12)):
                col = R["cream"][6]  # Crisp white/gold martial glyph on red cloth
            else:
                col = R["red"][4] if x <= 15 else R["red"][3]
            c.set(x, y, col)

    # PROP 2 (Right Porch, x=55..70, y=36..51): Wooden Weapon Rack (병장기 거치대) with Spears & Woldo!
    # Heavy cedar A-frame rack legs & horizontal notched rails
    c.vline(56, 41, 50, R["wood"][4])
    c.vline(69, 41, 50, R["wood"][3])
    c.hline(55, 70, 43, R["cedar"][5])
    c.hline(55, 70, 47, R["cedar"][3])
    c.hline(55, 70, 50, R["darkwood"][0])
    # Upright polearms: 2 steel spears, 1 curved Woldo halberd (월도) with red tassel, 1 iron greatsword!
    for wx, blade_kind in ((58, "spear"), (61, "spear"), (64, "woldo"), (67, "sword")):
        c.vline(wx, 39, 49, R["cedar"][4] if blade_kind != "sword" else R["darkwood"][2])
        if blade_kind == "spear":
            c.vline(wx, 35, 38, R["steel"][5])
            c.set(wx, 34, R["coolwhite"][5])
            c.set(wx - 1, 39, R["red"][4])  # Red horsehair spear tuft!
        elif blade_kind == "woldo":
            # Heavy curved crescent halberd blade!
            c.vline(wx, 34, 38, R["steel"][5])
            c.vline(wx + 1, 34, 37, R["coolwhite"][5])
            c.set(wx + 2, 35, R["coolwhite"][4])
            c.set(wx - 1, 39, R["yellow"][4])
            c.set(wx + 1, 39, R["red"][4])
        else:
            # Broad iron sword with brass guard
            c.vline(wx, 36, 41, R["steel"][6])
            c.hline(wx - 1, wx + 1, 42, R["yellow"][4])

    # DOUBLE-TIERED DARK GIWA ROOF (중층 팔작지붕)!
    # Tier 1 (Lower broad skirt roof over main hall & porch, y=18..29, x=2..77)
    c.rect(8, 29, 71, 30, R["darkwood"][0])
    draw_paljak_roof(
        c, cx=39, y_top=17, y_eave=29, half_w_top=27, half_w_bot=37,
        theme_key="dark_giwa", eave_upturn=4, paljak=False
    )

    # Upper Story Clerestory Wall & Louvered Transom (y=13..18, x=17..61)
    c.rect(17, 13, 61, 18, R["darkwood"][1])
    for lx in range(20, 59, 6):
        c.vline(lx, 14, 18, R["cedar"][3])
        c.rect(lx + 1, 15, lx + 4, 17, R["cream"][3])

    # Tier 2 (Upper command roof, y=1..14, x=11..67)
    draw_paljak_roof(
        c, cx=39, y_top=1, y_eave=14, half_w_top=17, half_w_bot=28,
        theme_key="dark_giwa", eave_upturn=4, paljak=True
    )

    # Bold Martial Guild Signboard Plaque ('무관 / 武館') centered on upper-tier eave (x=29..49, y=14..22)
    strokes = [
        # Left 武
        (33, 16), (34, 16), (35, 16), (32, 17), (33, 17), (34, 17), (35, 17), (36, 17),
        (34, 18), (36, 18), (33, 19), (34, 19), (36, 19), (32, 20), (33, 20), (34, 20), (36, 20),
        # Right 館
        (41, 16), (42, 17), (40, 17), (41, 18), (41, 19), (41, 20),
        (44, 16), (45, 16), (46, 16), (44, 17), (46, 17), (44, 18), (45, 18), (46, 18), (44, 19), (44, 20), (45, 20), (46, 20),
    ]
    draw_signboard(c, 29, 14, 49, 22, R["cedar"][5], R["darkwood"][0], strokes, R["yellow"][5])

    return c.img


# ==============================================================================
# 6. js-ogv2-guild-arcane (80x64) — 선관 도장 (주술사·도사 길드)
# ==============================================================================
def draw_stone_balustrade(c: Canvas, x0: int, x1: int, y_rail: int, y_deck: int):
    """Carved white-granite lotus balustrade (투각 화강암 돌난간) along mystic pavilion terrace."""
    # Top rounded stone handrail (돌난간 두겁석)
    c.hline(x0, x1, y_rail, R["white"][5])
    c.hline(x0, x1, y_rail + 1, R["stone"][4])
    # Pierced cloud/lotus stone panels & lotus-bud pillars (동자석)
    for x in range(x0, x1 + 1):
        rel = (x - x0) % 5
        if rel == 0 or x == x1:
            # Carved lotus post sticking 1px above rail!
            c.set(x, y_rail - 1, R["white"][6])
            c.vline(x, y_rail, y_deck, R["stone"][5])
        elif rel == 2:
            # Pierced lotus/cloud medallion
            c.vline(x, y_rail + 2, y_deck, R["coolwhite"][4])
        else:
            # Recessed dark shadow opening through balustrade
            c.vline(x, y_rail + 2, y_deck - 1, R["darkwood"][1])
            c.set(x, y_deck, R["stone"][3])


def draw_bronze_incense_burner(c: Canvas, cx: int, y_base: int):
    """
    Ornate Joseon Celadon-Patina & Bronze Tripod Incense Burner (청동 삼족 박산향로)
    with curling mystic incense smoke rising softly upward.
    """
    # Carved stone lotus plinth
    c.hline(cx - 5, cx + 5, y_base, R["stone"][1])
    c.rect(cx - 4, y_base - 2, cx + 4, y_base - 1, R["stone"][5])

    # Three bronze legs
    for lx in (cx - 3, cx, cx + 3):
        c.vline(lx, y_base - 5, y_base - 3, R["straw"][3] if lx <= cx else R["straw"][1])

    # Bulbous bronze & verdigris body + dragon-ear handles (y_base-10 .. y_base-6)
    for dy in range(6, 11):
        y = y_base - dy
        hw = 4 if dy in (7, 8, 9) else 3
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if abs(dx) == hw:
                col = R["midori"][1] if dx > 0 else R["straw"][2]
            elif dy == 9:
                col = R["yellow"][4] if (dx % 2 == 0) else R["teal"][4]
            else:
                col = R["straw"][4] if dx < 0 else (R["straw"][3] if dx <= 1 else R["midori"][3])
            c.set(x, y, col)
    # Curved S-ear bronze handles
    for side in (-1, 1):
        c.vline(cx + side * 5, y_base - 10, y_base - 8, R["yellow"][4] if side == -1 else R["straw"][3])

    # Pierced mountain-peak bronze lid (박산향로 뚜껑, y_base-14 .. y_base-11)
    c.hline(cx - 3, cx + 3, y_base - 11, R["yellow"][4])
    c.hline(cx - 2, cx + 2, y_base - 12, R["teal"][4])
    c.hline(cx - 1, cx + 1, y_base - 13, R["yellow"][4])
    c.set(cx, y_base - 14, R["yellow"][5])

    # Delicate curling mystic celadon/ivory incense smoke wisps rising upward!
    smoke_pts = [
        (cx, y_base - 16, R["coolwhite"][5]),
        (cx - 1, y_base - 17, R["teal"][5]),
        (cx - 1, y_base - 18, R["coolwhite"][5]),
        (cx, y_base - 19, R["coolwhite"][4]),
        (cx + 1, y_base - 20, R["teal"][5]),
        (cx + 1, y_base - 21, R["coolwhite"][5]),
        (cx, y_base - 23, R["coolwhite"][4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.set(sx, sy, scol)


def gen_guild_arcane() -> Image.Image:
    c = Canvas(80, 64)

    # Bottom-right contact shadow
    c.shadow_base(7, 52, 75, 62)

    # Elevated White-Granite Mystic Terrace (백화강암 월대, x=8..71, y=50..59) + central steps
    draw_stone_terrace_and_steps(c, 8, 71, 50, 59, 28, 49, ramp_name="stone")

    # Pavilion Facade, Mystic Talisman Curtains & Glowing Lattice Doors (y=29..49)
    c.rect(12, 29, 67, 49, R["darkwood"][1])
    # Side sanctuary walls with octagonal Bagua windows (팔각 창호)
    for wx0, wx1 in ((15, 24), (55, 64)):
        c.rect(wx0, 31, wx1, 46, R["cream"][5])
        wcx = (wx0 + wx1) // 2
        for dy in range(-3, 4):
            hw = 3 if abs(dy) <= 1 else 2
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw or abs(dy) == 3:
                    col = R["darkwood"][1]
                elif dx == 0 or dy == 0:
                    col = R["teal"][2]
                else:
                    col = R["teal"][5] if (dx + dy) <= 0 else R["glass"][4]
                c.set(wcx + dx, 38 + dy, col)

    # Central Glowing Lattice Doors (아자살 격자 창호, x=28..51, y=34..49)
    draw_lattice_doors(c, 28, 34, 51, 49, glow_ramp="cream", frame_ramp="wood")
    # Hanging yellow/jade mystic talisman charms (부적/풍경) under left & right eave corners
    for tx in (14, 65):
        c.vline(tx, 29, 32, R["yellow"][4])
        c.rect(tx - 1, 32, tx + 1, 35, R["teal"][4])
        c.vline(tx, 36, 38, R["yellow"][5])

    # Four Crimson-Jade Pavilion Pillars
    for px0, px1 in ((11, 14), (24, 27), (52, 55), (65, 68)):
        draw_pillar(c, px0, px1, 29, 50, kind="crimson")

    # Carved White-Granite Balustrades (투각 돌난간) wrapping left & right of central steps!
    draw_stone_balustrade(c, 10, 27, y_rail=45, y_deck=49)
    draw_stone_balustrade(c, 50, 69, y_rail=45, y_deck=49)

    # Grand Bronze Tripod Incense Burner (청동 삼족 향로) on right forecourt plinth!
    draw_bronze_incense_burner(c, cx=60, y_base=60)
    # Matching Carved Jade Celestial Lantern / Spirit Brazier on left forecourt plinth (x=18)
    c.hline(14, 22, 60, R["stone"][1])
    c.rect(15, 57, 21, 59, R["stone"][5])
    c.rect(17, 52, 19, 56, R["stone"][4])
    c.rect(16, 48, 20, 51, R["teal"][4])
    c.set(18, 49, R["cream"][6])
    c.set(18, 50, R["yellow"][5])
    c.hline(14, 22, 47, R["stone"][5])
    c.hline(15, 21, 46, R["white"][5])
    c.set(18, 45, R["yellow"][4])

    # Celadon & Gold Dancheong Eaves (y=25..30)
    draw_dancheong_eaves(c, 8, 71, 25, style="classic")

    # Graceful Jade-Green Curved Celadon Giwa Roof (y=1..25)
    draw_paljak_roof(
        c, cx=39, y_top=1, y_eave=25, half_w_top=22, half_w_bot=36,
        theme_key="jade", eave_upturn=5, paljak=True
    )
    # Golden Lotus Cintamani Finial (보주) crowning the center of the jade ridge!
    c.hline(38, 40, 2, R["yellow"][4])
    c.hline(38, 40, 1, R["yellow"][5])
    c.set(39, 0, R["cream"][6])

    # PROMINENT TAEGEUK & BAGUA WOODEN PLAQUE (태극·팔괘 현판) above lattice doors (x=27..52, y=24..34)!
    c.rect(26, 24, 53, 34, R["darkwood"][0])
    c.rect(27, 25, 52, 33, R["cedar"][5])
    c.rect(28, 26, 51, 32, R["darkwood"][1])
    for sx, sy in ((27, 25), (52, 25), (27, 33), (52, 33)):
        c.set(sx, sy, R["yellow"][5])

    # Central Swirling Red & Blue Taegeuk Circle (태극 문양, center x=39..40, y=29, radius ~3px)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                x, y = 39 + dx, 29 + dy
                # S-curve yin-yang division
                s_val = dy + (1 if dx < 0 else (-1 if dx > 0 else 0))
                if abs(dx) == 3 or abs(dy) == 3:
                    col = R["yellow"][4]  # Gold ring around Taegeuk!
                elif s_val < 0 or (s_val == 0 and dx <= 0):
                    col = R["red"][4] if dy < 0 else R["red"][3]
                else:
                    col = R["blue"][4] if dy > 0 else R["blue"][3]
                c.set(x, y, col)

    # Crisp Golden Bagua Trigram Bars (팔괘: 건·곤·감·리) flanking left & right of Taegeuk!
    # Left top/bottom trigrams (x=30..33): Geon (☰ three solid) & Ri (☲ broken mid)
    c.hline(30, 33, 27, R["yellow"][5])
    c.hline(30, 33, 29, R["yellow"][5])
    c.hline(30, 33, 31, R["yellow"][4])
    c.set(34, 28, R["teal"][4])
    c.set(34, 30, R["teal"][4])
    # Right trigrams (x=46..49): Gam / Gon broken trigram bars (☷)
    c.set(45, 28, R["teal"][4])
    c.set(45, 30, R["teal"][4])
    for gy in (27, 29, 31):
        c.hline(46, 47, gy, R["yellow"][5] if gy < 31 else R["yellow"][4])
        c.hline(49, 50, gy, R["yellow"][5] if gy < 31 else R["yellow"][4])

    return c.img


# ==============================================================================
# Validation & Entry Point
# ==============================================================================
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
        ("js-ogv2-shrine-cheongryong", gen_shrine_cheongryong(), (80, 80)),
        ("js-ogv2-shrine-baekho",      gen_shrine_baekho(),      (80, 80)),
        ("js-ogv2-shrine-jujak",       gen_shrine_jujak(),       (80, 80)),
        ("js-ogv2-shrine-hyeonmu",     gen_shrine_hyeonmu(),     (80, 80)),
        ("js-ogv2-guild-martial",      gen_guild_martial(),      (80, 64)),
        ("js-ogv2-guild-arcane",       gen_guild_arcane(),       (80, 64)),
    ]
    for name, img, sz in targets:
        validate_and_save(name, img, sz)


if __name__ == "__main__":
    main()
