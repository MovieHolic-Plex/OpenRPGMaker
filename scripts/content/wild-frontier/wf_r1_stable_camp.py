#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 4: Hyrule Stable & Traveler Outpost Full Kit.

Generates 8 iconic 3/4 top-down BoTW Stable & Traveler Outpost sprites locked strictly
to `fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255):
  1. hyrule-stable-tent.png   (96x64, 6x4)
  2. stable-signpost.png      (16x32, 1x2)
  3. horse-trough-post.png    (32x16, 2x1)
  4. hay-bale-cart.png        (48x32, 3x2)
  5. road-waypost.png         (16x32, 1x2)
  6. traveler-tent-blue.png   (48x32, 3x2)
  7. campfire-unlit.png       (16x16, 1x1)
  8. cooking-pot-unlit.png    (32x32, 2x2)

Also renders a 4x zoomed meadow QA sheet alongside existing camp references and
a 24x32 adventurer from FantasyPeople1.png.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "props" / "camp"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r1_b4_stable_camp_4x.png"
)

Color = tuple[int, int, int, int]
Ramps = dict[str, list[Color]]


def load_ramps(path: Path) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_shadow(
        self, cx: float, cy: float, rx: float, ry: float,
        core: Color, rim: Color,
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.74:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.87:
                        self.put(x, y, rim)


def draw_small_lantern(cv: PixCanvas, cx: int, top_y: int) -> None:
    """Crisp 3x5 glowing brass & amber glass lantern with top hook."""
    c = cv.c
    cv.put(cx, top_y, c("steel", 3))
    cv.hline(cx - 1, cx + 1, top_y + 1, c("wood", 1))
    cv.put(cx, top_y + 1, c("yellow", 4))
    cv.put(cx - 1, top_y + 2, c("orange", 4))
    cv.put(cx, top_y + 2, c("cream", 6))
    cv.put(cx + 1, top_y + 2, c("yellow", 5))
    cv.put(cx - 1, top_y + 3, c("yellow", 5))
    cv.put(cx, top_y + 3, c("yellow", 5))
    cv.put(cx + 1, top_y + 3, c("orange", 4))
    cv.hline(cx - 1, cx + 1, top_y + 4, c("darkwood", 1))
    cv.put(cx, top_y + 4, c("yellow", 3))


# ---------------------------------------------------------------------------
# 1. hyrule-stable-tent.png (96x64, 6x4 tiles — HERO LANDMARK)
# ---------------------------------------------------------------------------
def build_hyrule_stable_tent(R: Ramps) -> Image.Image:
    cv = PixCanvas(96, 64, R)
    c = cv.c

    # --- 1) GROUNDED CAST SHADOW (y: 50..62, x: 3..93) ---
    cv.ellipse_shadow(48.5, 54.5, 42.5, 7.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(31.0, 57.5, 17.5, 4.5, c("kuro", 0), c("pavement", 0))
    cv.ellipse_shadow(58.0, 57.5, 16.0, 4.5, c("kuro", 0), c("pavement", 0))
    cv.ellipse_shadow(80.0, 56.0, 11.5, 4.2, c("kuro", 0), c("asphalt", 0))

    # --- 2) GUY-ROPES & SUPPORT STAKES FLANKING PAVILION ---
    rear_stakes = [
        ((9, 36), (2, 47)),
        ((13, 41), (5, 53)),
        ((86, 36), (93, 47)),
        ((82, 41), (90, 53)),
    ]
    for (rx0, ry0), (sx, sy) in rear_stakes:
        cv.line(rx0, ry0, sx, sy, c("straw", 4))
        cv.line(rx0, ry0 + 1, sx, sy + 1, c("wood", 1))
        cv.put(sx, sy - 1, c("cedar", 5))
        cv.put(sx, sy, c("wood", 3))
        cv.put(sx, sy + 1, c("wood", 0))

    # --- 3) CIRCULAR LOWER YURT WALLS & LATTICE WAINSCOTING (x: 11..84, y: 38..56) ---
    for y in range(38, 57):
        for x in range(11, 85):
            nx = (x - 47.5) / 37.0
            bot_y = 53.0 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 4.2
            if y > bot_y:
                continue
            is_edge = (x in (11, 84)) or (y >= int(bot_y))
            if is_edge:
                col = c("darkwood", 0) if x > 48 or y >= int(bot_y) else c("wood", 1)
            elif y <= 41:
                col = c("darkwood", 1)
            else:
                in_lattice = ((x + y) % 6 == 0 or (x - y) % 6 == 0) and (y < int(bot_y) - 2)
                if y >= int(bot_y) - 2:
                    col = c("wood", 2) if x < 48 else c("wood", 1)
                elif in_lattice:
                    col = c("cedar", 3) if x < 48 else c("wood", 2)
                else:
                    if x < 24:
                        col = c("cha", 6) if y < 48 else c("cha", 5)
                    elif x > 72:
                        col = c("cha", 4) if y < 48 else c("cha", 3)
                    else:
                        col = c("cream", 3) if x < 50 else c("cha", 5)
            cv.put(x, y, col)

    # Sturdy perimeter timber posts with rope lashings
    for px_post in (12, 82):
        for py in range(39, 55):
            cv.put(px_post, py, c("cedar", 4) if px_post < 48 else c("wood", 3))
            cv.put(px_post + 1, py, c("wood", 2) if px_post < 48 else c("wood", 0))
        cv.hline(px_post, px_post + 1, 44, c("straw", 4))

    # --- 4) GRAND 3/4 CONICAL YURT PAVILION ROOF (y: 19..44, x: 6..89) ---
    # Exact analytical cone with gentle catenary canvas sag from crown collar to wide eave!
    collar_cx, collar_cy, collar_rx, collar_ry = 47.5, 20.4, 8.6, 2.3
    eave_cx, eave_cy, eave_rx, eave_ry = 47.5, 34.4, 41.5, 9.3

    roof_mask: set[tuple[int, int]] = set()
    roof_is_crimson: dict[tuple[int, int], bool] = {}

    for y in range(18, 46):
        for x in range(6, 90):
            in_collar = (((x - collar_cx) / (collar_rx - 0.9)) ** 2 + ((y - collar_cy) / (collar_ry - 0.5)) ** 2) <= 1.0
            if in_collar:
                continue

            best_t = None
            best_theta = 0.0
            best_err = 999.0
            for step in range(52):
                t = step / 48.0
                # Gentle downward catenary sag (+1.1px at mid-span) for authentic heavy tent canvas!
                sag = 1.15 * t * (1.0 - t) * 4.0 * 0.25
                cy_t = collar_cy + (eave_cy - collar_cy) * t + sag
                rx_t = collar_rx + (eave_rx - collar_rx) * t
                ry_t = collar_ry + (eave_ry - collar_ry) * t
                nx = (x - collar_cx) / rx_t
                ny = (y - cy_t) / ry_t
                err = abs(nx * nx + ny * ny - 1.0)
                if ny < -0.20 and t > 0.32:
                    err += 0.40
                if err < best_err:
                    best_err = err
                    best_t = t
                    best_theta = math.atan2(ny, nx)

            if best_t is None or best_err > 0.15 or best_t > 1.02:
                continue

            t = best_t
            deg = math.degrees(best_theta)
            if deg < 0:
                deg += 360.0
            if 202.0 < deg < 338.0 and t > 0.26:
                continue

            sector_f = deg / 20.0
            sector_idx = int(math.floor(sector_f)) % 18
            frac_in_sector = sector_f - math.floor(sector_f)
            is_rib = (frac_in_sector < 0.07 or frac_in_sector > 0.93) and t > 0.10
            is_crimson_panel = (sector_idx % 2 == 0)

            # Clean BoTW gold-trimmed eave border stripe (no noisy outer-corner checker!)
            in_border_band = 0.80 <= t <= 0.92
            on_gold_trim = (0.76 <= t < 0.80) or (0.92 < t <= 0.96)

            sun = 0.56 + 0.38 * math.cos(math.radians(deg - 142.0)) - 0.15 * t
            sun = max(0.05, min(0.98, sun))

            if t >= 0.97:
                col = c("maple", 1) if is_crimson_panel else c("wood", 1)
            elif is_rib:
                col = c("cedar", 5) if sun > 0.64 else (c("cedar", 4) if sun > 0.38 else c("wood", 2))
            elif on_gold_trim:
                col = c("yellow", 5) if sun > 0.60 else (c("yellow", 4) if sun > 0.36 else c("orange", 3))
            elif in_border_band:
                # Crisp alternating border contrast band with centered diamond motif on broad front gores
                on_center_diamond = (28.0 <= deg <= 152.0) and (0.36 <= frac_in_sector <= 0.64) and (0.83 <= t <= 0.89)
                if is_crimson_panel:
                    if on_center_diamond:
                        col = c("yellow", 5) if sun > 0.5 else c("yellow", 4)
                    else:
                        col = c("maple", 2) if sun > 0.5 else c("maple", 1)
                else:
                    if on_center_diamond:
                        col = c("cream", 6) if sun > 0.5 else c("cream", 4)
                    else:
                        col = c("red", 4) if sun > 0.52 else c("brick", 3)
            else:
                if is_crimson_panel:
                    if sun > 0.78:
                        col = c("red", 5)
                    elif sun > 0.62:
                        col = c("red", 4)
                    elif sun > 0.46:
                        col = c("brick", 4)
                    elif sun > 0.30:
                        col = c("red", 2)
                    else:
                        col = c("maple", 2)
                else:
                    if sun > 0.78:
                        col = c("cream", 6)
                    elif sun > 0.60:
                        col = c("cream", 5)
                    elif sun > 0.44:
                        col = c("cream", 4)
                    elif sun > 0.28:
                        col = c("cream", 3)
                    else:
                        col = c("cha", 5)

            cv.put(x, y, col)
            roof_mask.add((x, y))
            roof_is_crimson[(x, y)] = is_crimson_panel

    # Crisp material-colored upper roof slope contour so conical tent edges look razor-clean against turf!
    for (rx, ry) in list(roof_mask):
        if ry <= 35:
            empty_up = (rx, ry - 1) not in roof_mask
            empty_lt = (rx - 1, ry) not in roof_mask
            empty_rt = (rx + 1, ry) not in roof_mask
            if (empty_up and empty_lt) or (empty_lt and rx < 20):
                is_cr = roof_is_crimson[(rx, ry)]
                cv.put(rx, ry, c("brick", 3) if is_cr else c("cha", 5))
            elif (empty_up and empty_rt) or (empty_rt and rx > 75):
                is_cr = roof_is_crimson[(rx, ry)]
                cv.put(rx, ry, c("maple", 1) if is_cr else c("wood", 2))

    # Scalloped Draped Valance Skirt along front eave curve (x: 8..87)
    for x in range(8, 88):
        nx = (x - 47.5) / 41.2
        if abs(nx) > 1.0:
            continue
        ey = int(round(34.4 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 9.3))
        scallop = 1 + int((x % 6) in (2, 3, 4))
        is_red_drop = ((x // 6) % 2 == 0)
        for dy in range(scallop + 1):
            py = ey + dy
            if dy == scallop:
                col = c("yellow", 4) if (x % 6 == 3) else (c("maple", 1) if is_red_drop else c("wood", 1))
            else:
                if is_red_drop:
                    col = c("red", 4) if x < 48 else c("brick", 3)
                else:
                    col = c("cream", 5) if x < 48 else c("cream", 3)
            cv.put(x, py, col)

    # --- 5) LASHED TIMBER CROWN RING AT ROOF PEAK (x: 37..58, y: 17..23) ---
    for y in range(17, 24):
        for x in range(37, 59):
            d = ((x - 47.5) / 9.8) ** 2 + ((y - 20.3) / 2.9) ** 2
            d_in = ((x - 47.5) / 6.2) ** 2 + ((y - 20.1) / 1.5) ** 2
            if d_in <= 1.0:
                cv.put(x, y, c("darkwood", 0) if y < 20 else c("darkwood", 1))
            elif d <= 1.0:
                if y >= 22:
                    col = c("wood", 1)
                elif (x + y) % 4 == 0:
                    col = c("straw", 5) if x < 48 else c("straw", 3)
                else:
                    col = c("cedar", 5) if x < 48 else c("wood", 3)
                cv.put(x, y, col)

    for sx, sy in [(36, 19), (35, 18), (59, 19), (60, 18), (37, 22), (58, 22)]:
        cv.put(sx, sy, c("cedar", 5) if sx < 48 else c("wood", 3))
        cv.put(sx, sy + 1, c("wood", 1))

    # --- 6) ICONIC BOTW CARVED WOODEN HORSE-HEAD FINIAL CREST (x: 36..60, y: 1..20) ---
    horse_rows: dict[int, list[tuple[int, int, str, int]]] = {
        1: [(47, 47, "cedar", 6), (51, 51, "cedar", 5)],
        2: [(46, 48, "cedar", 5), (50, 52, "cedar", 4)],
        3: [(46, 48, "cedar", 6), (49, 49, "wood", 2), (50, 52, "cedar", 5), (53, 54, "straw", 5)],
        4: [(44, 49, "cedar", 6), (50, 52, "cedar", 4), (53, 56, "straw", 5)],
        5: [(42, 47, "cedar", 6), (48, 51, "cedar", 5), (52, 53, "wood", 2), (54, 57, "straw", 4)],
        6: [(39, 43, "cedar", 6), (44, 45, "darkwood", 1), (46, 51, "cedar", 5), (52, 53, "wood", 3), (54, 58, "straw", 5)],
        7: [(37, 41, "cedar", 6), (42, 48, "cedar", 5), (49, 52, "cedar", 4), (53, 54, "wood", 2), (55, 58, "straw", 4)],
        8: [(37, 38, "cedar", 5), (39, 39, "darkwood", 1), (40, 46, "cedar", 5), (47, 52, "cedar", 4), (53, 54, "wood", 2), (55, 59, "straw", 5)],
        9: [(37, 41, "cedar", 4), (42, 45, "wood", 3), (46, 52, "cedar", 4), (53, 54, "wood", 2), (55, 58, "straw", 3)],
        10: [(38, 41, "wood", 2), (44, 46, "wood", 2), (47, 52, "cedar", 5), (53, 54, "wood", 3), (55, 59, "straw", 4)],
        11: [(44, 48, "cedar", 5), (49, 52, "cedar", 4), (53, 54, "wood", 2), (55, 58, "straw", 5)],
        12: [(44, 48, "cedar", 5), (49, 53, "cedar", 4), (54, 55, "wood", 2), (56, 59, "straw", 3)],
        13: [(43, 48, "cedar", 5), (49, 53, "wood", 4), (54, 55, "wood", 2), (56, 58, "straw", 4)],
        14: [(43, 48, "cedar", 4), (49, 53, "wood", 3), (54, 57, "straw", 3)],
        15: [(43, 53, "red", 4), (54, 56, "straw", 4)],
        16: [(43, 47, "yellow", 5), (48, 53, "red", 3), (54, 55, "wood", 2)],
        17: [(43, 48, "cedar", 4), (49, 53, "wood", 3), (54, 54, "wood", 1)],
        18: [(43, 48, "cedar", 3), (49, 53, "wood", 2)],
        19: [(44, 48, "wood", 3), (49, 52, "wood", 1)],
    }
    for y, segs in horse_rows.items():
        for x0, x1, rmp, idx in segs:
            cv.hline(x0, x1, y, c(rmp, idx))

    horse_accents = [
        (46, 2, ("cream", 5)), (50, 2, ("cream", 4)),
        (43, 5, ("cream", 5)), (41, 6, ("cream", 5)), (38, 7, ("cream", 5)),
        (45, 6, ("yellow", 5)), (44, 6, ("darkwood", 0)),
        (41, 7, ("red", 4)), (41, 8, ("red", 3)), (41, 9, ("yellow", 5)),
        (42, 8, ("red", 3)), (43, 8, ("red", 3)), (44, 8, ("red", 3)), (45, 8, ("yellow", 5)),
        # Crisp wood-colored outline around muzzle, chin & carved mane tips
        (36, 7, ("wood", 2)), (36, 8, ("wood", 2)), (36, 9, ("wood", 1)),
        (37, 10, ("darkwood", 1)), (38, 10, ("darkwood", 1)), (39, 10, ("darkwood", 1)), (40, 10, ("darkwood", 1)),
        (42, 10, ("darkwood", 0)), (43, 10, ("darkwood", 0)),
        (55, 3, ("wood", 2)), (57, 4, ("wood", 2)), (58, 5, ("wood", 2)), (59, 6, ("wood", 2)),
        (59, 7, ("wood", 1)), (60, 8, ("wood", 1)), (59, 9, ("wood", 1)), (60, 10, ("wood", 1)),
        (59, 11, ("wood", 1)), (60, 12, ("wood", 1)), (59, 13, ("wood", 1)), (58, 14, ("wood", 1)),
        (43, 11, ("wood", 2)), (43, 12, ("wood", 2)), (42, 13, ("wood", 2)),
        (42, 14, ("wood", 2)), (42, 15, ("maple", 1)), (42, 16, ("wood", 2)), (42, 17, ("wood", 1)),
    ]
    for ax, ay, (rmp, idx) in horse_accents:
        cv.put(ax, ay, c(rmp, idx))

    # --- 7) OVERHANGING RUSTIC TIMBER & THATCHED/CANVAS RECEPTION PORCH (x: 19..45, y: 36..58) ---
    # Warm rustic Hyrule timber-rafter & olive-ochre canvas canopy (harmonizes naturally with yurt!)
    for y in range(36, 43):
        t_p = (y - 36) / 6.0
        x0 = int(round(20 - t_p * 2))
        x1 = int(round(44 + t_p * 1))
        for x in range(x0, x1 + 1):
            if y == 36:
                col = c("wood", 2)
            elif y == 42:
                col = c("wood", 0) if (x % 4 != 0) else c("straw", 4)
            elif x in (x0, x0 + 1) or x in (x1 - 1, x1):
                col = c("cedar", 5) if x <= x0 + 1 else c("wood", 2)
            elif (x - x0) % 6 == 0:
                # Exposed lashed cedar roof rafters
                col = c("cedar", 5) if y < 40 else c("wood", 3)
            else:
                # Warm weathered olive-sage & parchment traveler awning
                stripe = ((x - x0) // 6) % 2
                if stripe == 0:
                    col = c("midori", 5) if y <= 38 else (c("midori", 4) if y <= 40 else c("midori", 3))
                else:
                    col = c("cream", 5) if y <= 38 else (c("cream", 4) if y <= 40 else c("cha", 6))
            cv.put(x, y, col)

    # Cozy warm-lit reception booth behind counter (x: 22..42, y: 43..49)
    for y in range(43, 50):
        for x in range(22, 43):
            if y == 43:
                col = c("darkwood", 0)
            elif 29 <= x <= 34 and 44 <= y <= 48:
                if y <= 45 and 30 <= x <= 33:
                    col = c("kinari", 4)
                else:
                    col = c("midori", 3) if x < 32 else c("midori", 2)
            elif x in (25, 26) and 45 <= y <= 48:
                col = c("orange", 4) if y == 46 else c("rooftile", 3)
            else:
                col = c("rooftile", 1) if y >= 46 else c("darkwood", 1)
            cv.put(x, y, col)

    # Reception porch corner support posts (x=20..21 and x=43..44, y=42..58)
    for px_p in (20, 43):
        for y in range(42, 59):
            cv.put(px_p, y, c("cedar", 5) if y < 52 else c("cedar", 4))
            cv.put(px_p + 1, y, c("wood", 2) if y < 55 else c("wood", 0))

    # Sturdy Wooden Reception Counter Desk (x: 21..43, y: 49..58)
    for y in range(49, 52):
        for x in range(21, 44):
            if y == 49:
                col = c("cedar", 6) if x < 35 else c("cedar", 5)
            elif y == 50:
                col = c("cedar", 5) if x < 35 else c("cedar", 4)
            else:
                col = c("wood", 2)
            cv.put(x, y, col)

    # Open Stable Registration Ledger Book & Feather Quill on counter (x: 34..40, y: 47..51)
    cv.rect(34, 49, 38, 50, c("cream", 6))
    cv.vline(36, 49, 50, c("red", 3))
    cv.put(36, 51, c("red", 4))
    cv.put(39, 48, c("white", 6))
    cv.put(40, 47, c("white", 6))

    # Front vertical counter paneling (y: 52..58, x: 22..42)
    for y in range(52, 59):
        for x in range(22, 43):
            if y == 58:
                col = c("darkwood", 0)
            elif y == 52:
                col = c("wood", 1)
            elif (x - 22) % 5 == 0:
                col = c("wood", 2)
            else:
                col = c("floorwood", 4) if (x < 33 and y < 56) else c("floorwood", 3)
            cv.put(x, y, col)

    # --- 8) COZY DARK ARCHED INN ENTRANCE (x: 47..68, y: 37..58) ---
    for y in range(37, 59):
        for x in range(47, 69):
            nx_e = (x - 57.5) / 10.5
            arch_top = 37.5 + (nx_e * nx_e) * 4.5
            if y < arch_top:
                continue
            if x in (47, 48) or x in (67, 68) or y < arch_top + 1.8:
                if x >= 67 or y == 58:
                    col = c("wood", 1)
                elif x <= 48 or y < arch_top + 1.2:
                    col = c("cedar", 5)
                else:
                    col = c("wood", 3)
                cv.put(x, y, col)
                continue

            curtain_w = 4 if y < 46 else (3 if y < 51 else 2)
            if x <= 48 + curtain_w:
                if y == 50:
                    col = c("straw", 5)
                else:
                    col = c("red", 4) if x == 49 else c("red", 3)
            elif x >= 67 - curtain_w:
                if y == 50:
                    col = c("straw", 4)
                else:
                    col = c("brick", 3) if x == 66 - curtain_w + 1 else c("maple", 2)
            else:
                if y <= 49:
                    col = c("kuro", 0) if y <= 46 else c("darkwood", 0)
                elif y <= 53:
                    dist_mid = abs(x - 57.5)
                    col = c("rooftile", 2) if dist_mid < 4.5 else c("darkwood", 1)
                else:
                    if 53 <= x <= 62 and 55 <= y <= 58:
                        if y in (55, 58) or x in (53, 62):
                            col = c("yellow", 4)
                        else:
                            col = c("red", 3) if (x + y) % 2 == 0 else c("rooftile", 3)
                    else:
                        col = c("floorwood", 3) if y < 58 else c("wood", 1)
            cv.put(x, y, col)

    # --- 9) DRAPED TRAVEL BANNERS & RIGHT-SIDE STABLE SUPPLIES ---
    def draw_stable_banner(bx: int, by: int, is_blue: bool) -> None:
        cv.hline(bx - 1, bx + 4, by, c("wood", 3))
        for dy in range(1, 12):
            y = by + dy
            for dx in range(4):
                if dy == 11 and dx in (1, 2):
                    continue
                x = bx + dx
                if (dx in (1, 2)) and (dy in (4, 5, 6)):
                    col = c("cream", 5) if (dx + dy) % 2 == 0 else c("yellow", 4)
                elif is_blue:
                    col = c("blue", 4) if dx == 0 and dy < 8 else (c("blue", 3) if dx < 3 else c("navy", 2))
                else:
                    col = c("red", 4) if dx == 0 and dy < 8 else (c("red", 3) if dx < 3 else c("maple", 2))
                cv.put(x, y, col)

    draw_stable_banner(14, 43, is_blue=True)
    draw_stable_banner(71, 43, is_blue=False)

    # Supply barrel & bound rectangular golden straw bale tucked under right eave (x: 76..88, y: 48..57)
    for y in range(48, 57):
        for x in range(76, 83):
            if y == 48 and x in (76, 82):
                continue
            if x == 82 or y == 56:
                col = c("wood", 0)
            elif y in (50, 54):
                col = c("steel", 3) if x < 80 else c("steel", 1)
            elif y == 48:
                col = c("cedar", 4)
            else:
                col = c("wood", 4) if x < 79 else c("wood", 2)
            cv.put(x, y, col)

    # Crisp 3/4 bound hay bale beside barrel (x: 81..88, y: 51..57)
    for y in range(51, 58):
        for x in range(81, 89):
            if (x in (81, 88) and y in (51, 57)):
                continue
            if x == 88 or y == 57:
                col = c("straw", 1)
            elif x in (83, 86):
                col = c("wood", 2)  # bale twine
            elif y <= 52:
                col = c("yellow", 5) if (x + y) % 2 == 0 else c("straw", 5)
            else:
                col = c("straw", 4) if (x + y) % 2 == 0 else c("yellow", 4)
            cv.put(x, y, col)

    # --- 10) HANGING WARM AMBER LANTERNS ---
    draw_small_lantern(cv, 19, 42)
    draw_small_lantern(cv, 45, 42)
    draw_small_lantern(cv, 69, 42)

    return cv.im


# ---------------------------------------------------------------------------
# 2. stable-signpost.png (16x32, 1x2 tiles)
# ---------------------------------------------------------------------------
def build_stable_signpost(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(7.5, 28.5, 6.2, 2.3, c("kuro", 0), c("asphalt", 0))

    # Mossy stone & timber collar base (x: 2..8, y: 25..29)
    for y in range(25, 30):
        for x in range(2, 9):
            if x in (2, 8) and y in (25, 29):
                continue
            if y == 29 or x == 8:
                col = c("stone", 0)
            elif y == 25 and x in (3, 4):
                col = c("foliage", 4)
            elif y == 26 and x == 3:
                col = c("green", 3)
            elif x <= 5 and y <= 27:
                col = c("stone", 4)
            else:
                col = c("stone", 2)
            cv.put(x, y, col)

    # Vertical carved timber post shifted to x: 4..6 so 9px-wide Horse Plaque fits cleanly!
    cv.put(5, 1, c("cedar", 6))
    cv.hline(4, 6, 2, c("cedar", 5))
    for y in range(3, 27):
        cv.put(4, y, c("cedar", 5) if y < 13 else c("orange", 3) if y <= 18 else c("cedar", 4))
        cv.put(5, y, c("wood", 4) if y % 5 != 0 else c("wood", 3))
        cv.put(6, y, c("wood", 1))

    # Top horizontal crossbar arm + diagonal wooden brace (y: 4..8)
    cv.hline(3, 15, 4, c("cedar", 5))
    cv.hline(3, 15, 5, c("wood", 2))
    cv.put(15, 4, c("cedar", 6))
    cv.put(7, 6, c("wood", 3))
    cv.put(6, 7, c("wood", 2))

    # Hanging iron rings at x=9 and x=13 (y=6)
    cv.put(9, 6, c("steel", 4))
    cv.put(13, 6, c("steel", 3))

    # Hanging 9x11 Horse-Head Emblem Signboard (x: 7..15, y: 7..17)
    for y in range(7, 18):
        for x in range(7, 16):
            if y == 17 and x in (7, 15):
                continue
            if x in (7, 15) or y in (7, 17):
                col = c("wood", 1) if (x == 15 or y == 17) else c("cedar", 5)
            else:
                col = c("maple", 1) if (x + y) % 3 == 0 else c("maple", 2)
            cv.put(x, y, col)

    # Unmistakable side-profile Golden-Cream Horse-Head Silhouette (x: 8..14, y: 8..16)!
    # Facing left: pointed ear at (12,8), forehead/eye (10..12, 9..10), projecting muzzle (8..10, 10..11),
    # clear dark crimson jaw cutout at (8..10, 12..15), muscular arched neck (11..13, 11..15) + mane (14, 9..14)!
    horse_emblem = [
        (12, 8, ("cream", 6)), (13, 8, ("yellow", 5)),
        (11, 9, ("cream", 6)), (12, 9, ("cream", 5)), (13, 9, ("cream", 5)), (14, 9, ("yellow", 4)),
        (9, 10, ("cream", 6)), (10, 10, ("cream", 6)), (11, 10, ("darkwood", 1)), (12, 10, ("cream", 5)), (13, 10, ("cream", 5)), (14, 10, ("yellow", 4)),
        (8, 11, ("cream", 6)), (9, 11, ("cream", 5)), (10, 11, ("cream", 4)), (11, 11, ("cream", 5)), (12, 11, ("cream", 5)), (13, 11, ("cream", 4)), (14, 11, ("yellow", 4)),
        (8, 12, ("yellow", 4)), (11, 12, ("cream", 5)), (12, 12, ("cream", 5)), (13, 12, ("cream", 4)), (14, 12, ("yellow", 3)),
        (11, 13, ("cream", 5)), (12, 13, ("cream", 5)), (13, 13, ("cream", 4)), (14, 13, ("yellow", 4)),
        (10, 14, ("cream", 5)), (11, 14, ("cream", 5)), (12, 14, ("cream", 4)), (13, 14, ("yellow", 4)),
        (10, 15, ("yellow", 5)), (11, 15, ("yellow", 5)), (12, 15, ("yellow", 4)), (13, 15, ("orange", 3)),
    ]
    for hx, hy, (rmp, idx) in horse_emblem:
        cv.put(hx, hy, c(rmp, idx))

    # Left iron bracket & Small Hanging Warm Lantern (x: 0..3, y: 11..18)
    cv.hline(1, 3, 11, c("steel", 3))
    cv.put(1, 12, c("steel", 4))
    draw_small_lantern(cv, 1, 13)

    return cv.im


# ---------------------------------------------------------------------------
# 3. horse-trough-post.png (32x16, 2x1 tiles)
# ---------------------------------------------------------------------------
def build_horse_trough_post(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 16, R)
    c = cv.c

    cv.ellipse_shadow(17.0, 13.0, 14.2, 2.4, c("kuro", 0), c("asphalt", 0))

    # --- LEFT: STURDY WOODEN HITCHING POST & TIE RAIL (x: 2..11, y: 0..14) ---
    cv.hline(2, 12, 4, c("cedar", 5))
    cv.hline(2, 12, 5, c("wood", 2))
    cv.put(5, 0, c("cedar", 6))
    cv.hline(4, 6, 1, c("cedar", 5))
    for y in range(2, 14):
        cv.put(4, y, c("cedar", 5) if y < 10 else c("cedar", 4))
        cv.put(5, y, c("wood", 4))
        cv.put(6, y, c("wood", 1))
    cv.hline(10, 11, 2, c("cedar", 5))
    for y in range(3, 13):
        cv.put(10, y, c("cedar", 4))
        cv.put(11, y, c("wood", 1))

    # Iron hitching ring & hanging coiled hemp rope
    cv.put(3, 6, c("steel", 5))
    cv.put(3, 7, c("steel", 3))
    for rx, ry, idx in [(7, 4, 5), (8, 4, 4), (7, 5, 4), (8, 6, 5), (8, 7, 4), (7, 8, 3)]:
        cv.put(rx, ry, c("straw", idx))

    # --- RIGHT: 3/4 TIMBER WATER TROUGH WITH SHIMMERING CLEAR WATER (x: 11..30, y: 3..14) ---
    for y in range(3, 9):
        for x in range(11, 31):
            if y == 3 and x in (11, 30):
                continue
            if y == 3:
                col = c("cedar", 5) if x < 24 else c("cedar", 4)
            elif y == 8:
                col = c("cedar", 6) if x < 24 else c("cedar", 5)
            elif x in (11, 12):
                col = c("cedar", 5) if x == 11 else c("wood", 2)
            elif x in (29, 30):
                col = c("wood", 3) if x == 29 else c("wood", 1)
            elif y == 4:
                col = c("wood", 1) if x < 20 else c("wood", 2)
            else:
                if (x, y) in [(15, 5), (16, 5), (22, 6), (23, 6), (18, 7)]:
                    col = c("white", 6)
                elif (x, y) in [(17, 5), (24, 6), (14, 6), (20, 5), (26, 7)]:
                    col = c("glass", 6)
                elif y == 5:
                    col = c("teal", 4) if (x % 3 != 0) else c("glass", 4)
                elif y == 6:
                    col = c("glass", 5) if (x + y) % 2 == 0 else c("teal", 4)
                else:
                    col = c("teal", 5) if x < 23 else c("glass", 4)
            cv.put(x, y, col)

    for y in range(9, 14):
        for x in range(11, 31):
            if y == 13 and x not in (12, 13, 14, 27, 28, 29):
                col = c("kuro", 0)
            elif x == 30 or y == 13:
                col = c("wood", 0)
            elif x in (14, 27):
                col = c("steel", 4) if y == 10 else (c("steel", 3) if y < 12 else c("steel", 1))
            elif y == 11:
                col = c("wood", 2)
            else:
                col = c("wood", 4) if x < 22 else c("wood", 3)
            cv.put(x, y, col)

    hay_wisps = [
        (12, 7, ("straw", 5)), (13, 8, ("yellow", 5)), (12, 9, ("straw", 4)), (11, 8, ("yellow", 4)),
        (2, 12, ("straw", 4)), (3, 13, ("yellow", 4)), (7, 12, ("straw", 5)), (8, 13, ("straw", 4)),
        (9, 12, ("yellow", 4)), (28, 13, ("straw", 5)), (29, 14, ("yellow", 4)), (30, 13, ("straw", 3)),
    ]
    for hx, hy, (rmp, idx) in hay_wisps:
        cv.put(hx, hy, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 4. hay-bale-cart.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def build_hay_bale_cart(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(28.0, 26.5, 17.5, 4.0, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(9.0, 26.2, 7.0, 2.4, c("kuro", 0), c("pavement", 0))

    # Far-side wheel rim peeking behind cart bed
    for y in range(16, 26):
        for x in range(15, 25):
            d = math.sqrt((x - 20.0) ** 2 + (y - 21.0) ** 2)
            if 3.5 <= d <= 4.6:
                cv.put(x, y, c("wood", 1) if d < 4.1 else c("darkwood", 0))
            elif d <= 1.3:
                cv.put(x, y, c("wood", 1))

    # Piled Golden Straw Hay Bales, Wooden Crate & Tucked Canvas Tarp
    def draw_hay_bale(x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) and y in (y0, y1):
                    continue
                is_top = (y <= y0 + 2)
                twine = (x in (x0 + 4, x1 - 4))
                if x == x1 or y == y1:
                    col = c("straw", 1)
                elif twine:
                    col = c("cha", 4) if is_top else c("wood", 2)
                elif is_top:
                    if (x + y) % 3 == 0:
                        col = c("cream", 5)
                    else:
                        col = c("yellow", 5) if x < (x0 + x1) // 2 else c("straw", 5)
                else:
                    if (x * 3 + y * 2) % 5 == 0:
                        col = c("yellow", 5)
                    elif (x + y) % 2 == 0:
                        col = c("straw", 4) if y < y1 - 1 else c("straw", 3)
                    else:
                        col = c("yellow", 4) if x < x1 - 3 else c("straw", 2)
                cv.put(x, y, col)

    draw_hay_bale(13, 9, 27, 17)
    draw_hay_bale(15, 4, 28, 11)
    for wx, wy in [(12, 11), (14, 4), (18, 3), (24, 3), (29, 6), (12, 14)]:
        cv.put(wx, wy, c("yellow", 5) if wy < 10 else c("straw", 4))

    # Wooden Supply Crate stacked beside hay (x: 28..37, y: 7..16)
    for y in range(7, 17):
        for x in range(28, 38):
            if y == 7 and x in (28, 37):
                continue
            if x == 37 or y == 16:
                col = c("wood", 1)
            elif y <= 9:
                col = c("cedar", 6) if y == 7 else c("cedar", 5)
            elif x in (28, 36) or y in (10, 15) or (x - 28) == (y - 10):
                col = c("cedar", 4)
            else:
                col = c("wood", 3) if y % 2 == 0 else c("wood", 2)
            cv.put(x, y, col)

    # Tucked Olive-Sage Canvas Tarp draped over rear cargo (x: 35..45, y: 9..18)
    for y in range(9, 19):
        for x in range(35, 46):
            if (y == 9 and x in (35, 44, 45)) or (y == 10 and x == 45) or (y == 18 and x == 45):
                continue
            if (x - 36) == (y - 10) or (x - 40) == (y - 10):
                col = c("straw", 5) if y < 15 else c("straw", 3)
            elif x == 45 or y == 18:
                col = c("midori", 1)
            elif y <= 11:
                col = c("midori", 6) if x < 41 else c("midori", 5)
            elif y <= 14:
                col = c("midori", 4) if (x + y) % 4 != 0 else c("midori", 5)
            else:
                col = c("midori", 3) if x < 42 else c("midori", 2)
            cv.put(x, y, col)

    # Left pulling shafts & wooden kickstand
    cv.line(4, 21, 13, 18, c("wood", 3))
    cv.line(4, 22, 13, 19, c("wood", 1))
    cv.line(2, 24, 13, 20, c("cedar", 5))
    cv.line(2, 25, 13, 21, c("wood", 2))
    cv.put(1, 25, c("steel", 4))
    cv.vline(7, 23, 27, c("wood", 2))
    cv.vline(8, 23, 27, c("darkwood", 0))

    # Slatted Side Rails & Wagon Bed (x: 11..45, y: 14..23)
    cv.hline(11, 44, 14, c("cedar", 5))
    cv.hline(11, 44, 15, c("wood", 3))
    cv.hline(11, 44, 17, c("cedar", 4))
    cv.hline(11, 44, 18, c("wood", 2))

    for y in range(20, 24):
        for x in range(11, 46):
            if y == 23 or x == 45:
                col = c("darkwood", 0)
            elif y == 20:
                col = c("cedar", 5) if x < 34 else c("cedar", 4)
            else:
                col = c("wood", 4) if (x < 32 and y == 21) else c("wood", 3)
            cv.put(x, y, col)

    # 4 clean structural side stakes so golden straw & crate peek nicely between rails!
    for sx in (12, 22, 34, 44):
        for y in range(13, 23):
            cv.put(sx, y, c("cedar", 5) if sx < 35 else c("cedar", 4))
            cv.put(sx + 1, y, c("wood", 1))

    # Foreground 8-spoke wooden farm wheel (cx=28, cy=23, r=5.6)
    w_cx, w_cy = 28.0, 23.0
    for y in range(17, 30):
        for x in range(22, 35):
            dx = x - w_cx
            dy = y - w_cy
            d = math.sqrt(dx * dx + dy * dy)
            if 4.7 <= d <= 5.8:
                col = c("steel", 4) if (dx < 0 and dy < 0) else (c("steel", 2) if dy < 2 else c("kuro", 0))
                cv.put(x, y, col)
            elif 3.6 <= d < 4.7:
                col = c("cedar", 5) if (dx + dy < 0) else c("wood", 3)
                cv.put(x, y, col)
            elif d <= 1.6:
                col = c("steel", 5) if (abs(dx) < 0.6 and abs(dy) < 0.6) else c("wood", 1)
                cv.put(x, y, col)
            elif d < 3.6:
                on_hv = (abs(dx) <= 0.55 or abs(dy) <= 0.55)
                on_diag = (abs(abs(dx) - abs(dy)) <= 0.55)
                if on_hv or on_diag:
                    cv.put(x, y, c("cedar", 4) if dy <= 0 else c("wood", 2))
                elif y <= 23:
                    cv.put(x, y, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 5. road-waypost.png (16x32, 1x2 tiles)
# ---------------------------------------------------------------------------
def build_road_waypost(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 28.5, 6.2, 2.4, c("kuro", 0), c("asphalt", 0))

    cv.put(7, 2, c("cedar", 5))
    cv.put(8, 2, c("cedar", 4))
    cv.put(8, 1, c("foliage", 4))
    for y in range(3, 27):
        cv.put(7, y, c("cedar", 4) if y % 4 != 0 else c("cedar", 5))
        cv.put(8, y, c("wood", 3))
        cv.put(9, y, c("wood", 1))

    # Top arrow pointing LEFT / NW (y: 5..8, x: 1..11)
    for y in range(5, 9):
        x0 = 3 if y in (5, 8) else (1 if y == 6 else 2)
        for x in range(x0, 12):
            if y == 8 or x == 11:
                col = c("wood", 1)
            elif x == 8 and y == 6:
                col = c("steel", 4)
            elif y == 6 and x in (4, 5, 6, 10):
                col = c("wood", 2)
            elif y == 5:
                col = c("cream", 4) if x < 8 else c("cedar", 5)
            else:
                col = c("cedar", 5) if x < 7 else c("cedar", 4)
            cv.put(x, y, col)

    # Middle arrow pointing RIGHT / EAST (y: 11..14, x: 5..14)
    for y in range(11, 15):
        x1 = 12 if y in (11, 14) else (14 if y == 12 else 13)
        for x in range(5, x1 + 1):
            if y == 14 or x == x1:
                col = c("wood", 0) if y == 14 else c("wood", 2)
            elif x == 8 and y == 12:
                col = c("steel", 4)
            elif y == 12 and x in (6, 10, 11):
                col = c("darkwood", 2)
            elif y == 11:
                col = c("floorwood", 5)
            else:
                col = c("floorwood", 4) if x < 11 else c("floorwood", 3)
            cv.put(x, y, col)

    # Lower arrow angled FRONT-LEFT / SW (y: 16..20, x: 2..12)
    for x in range(2, 13):
        y_off = 1 if x <= 6 else 0
        for dy in range(4):
            y = 16 + y_off + dy
            if x == 2 and dy in (0, 3):
                continue
            if x == 3 and dy == 3:
                continue
            if x == 12 and dy == 1:
                continue
            if dy == 3 or x == 12:
                col = c("wood", 0)
            elif x == 8 and dy == 1:
                col = c("steel", 3)
            elif dy == 1 and x in (4, 5, 10):
                col = c("wood", 2)
            elif dy == 0:
                col = c("cha", 7) if x < 8 else c("cha", 6)
            else:
                col = c("cha", 5) if x < 8 else c("cha", 4)
            cv.put(x, y, col)

    # Mossy cobblestone cairn base (x: 3..13, y: 24..29)
    for sx, sy, sw, sh in [(3, 25, 5, 4), (9, 25, 5, 4), (6, 24, 5, 5)]:
        for dy in range(sh):
            for dx in range(sw):
                if dx in (0, sw - 1) and dy in (0, sh - 1):
                    continue
                px, py = sx + dx, sy + dy
                if dy == sh - 1 or dx == sw - 1:
                    col = c("stone", 0)
                elif dy == 0 and dx <= 2:
                    col = c("stone", 5)
                elif dx == 0:
                    col = c("stone", 4)
                else:
                    col = c("stone", 3) if (dx + dy) % 2 == 0 else c("concrete", 2)
                cv.put(px, py, col)

    for mx, my, (rmp, idx) in [
        (4, 25, ("foliage", 5)), (5, 25, ("green", 3)), (4, 26, ("foliage", 3)),
        (7, 24, ("foliage", 5)), (8, 24, ("green", 4)), (8, 25, ("foliage", 3)), (9, 25, ("moss", 3)),
        (10, 26, ("foliage", 3)), (11, 26, ("green", 2)), (11, 27, ("foliage", 2)),
    ]:
        cv.put(mx, my, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 6. traveler-tent-blue.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def build_traveler_tent_blue(R: Ramps) -> Image.Image:
    """Distinct curved blue-and-cream ribbed explorer tent with crisp continuous bent
    wooden hoop poles, open front-left arch flap, golden sleeping roll & strapped gear!
    """
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(28.5, 25.0, 17.0, 5.0, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(9.5, 25.2, 7.5, 3.8, c("kuro", 0), c("pavement", 0))

    # --- 1) EXACT CONTINUOUS BARREL-VAULT BLUE & CREAM CANVAS ROOF ---
    # Parametrize cleanly by dense surface raster (u along barrel axis [0..1], phi along arch [0..1.95])
    # so bent wooden hoop ribs at u=0.48 and u=0.96 draw as 100% smooth continuous arches!
    def eval_tent_point(u: float, phi: float) -> tuple[float, float]:
        cx_u = 23.0 + u * 11.5
        cy_u = 23.8 - u * 4.8
        rx_u = 8.6 - u * 0.6
        ry_u = 14.4 - u * 1.1
        return (cx_u + rx_u * math.cos(phi), cy_u - ry_u * math.sin(phi))

    # Paint canvas surface back-to-front (u from 1.0 down to 0.02)
    for u_step in range(80, 0, -1):
        u = u_step / 80.0
        for p_step in range(96):
            phi = (p_step / 95.0) * 1.92
            fx, fy = eval_tent_point(u, phi)
            px, py = int(round(fx)), int(round(fy))

            is_blue_gore = (phi >= 1.24) or (0.44 <= phi < 0.86) or (phi < 0.10)
            sun = 0.26 + 0.72 * min(1.0, phi / 1.45) - 0.10 * u

            if phi < 0.08 or u >= 0.985:
                col = c("navy", 1) if is_blue_gore else c("wood", 1)
            elif is_blue_gore:
                if sun > 0.80:
                    col = c("blue", 5)
                elif sun > 0.62:
                    col = c("blue", 4)
                elif sun > 0.44:
                    col = c("blue", 3)
                elif sun > 0.28:
                    col = c("blue", 2)
                else:
                    col = c("navy", 1)
            else:
                if sun > 0.80:
                    col = c("cream", 6)
                elif sun > 0.60:
                    col = c("cream", 5)
                elif sun > 0.42:
                    col = c("cream", 4)
                else:
                    col = c("kinari", 2)
            cv.put(px, py, col)

    # Draw crisp continuous bent wooden hoop ribs at mid-barrel (u=0.48) and rear arch (u=0.96)
    for u_rib in (0.96, 0.48):
        for p_step in range(96):
            phi = (p_step / 95.0) * 1.88
            fx, fy = eval_tent_point(u_rib, phi)
            px, py = int(round(fx)), int(round(fy))
            sun = 0.26 + 0.72 * min(1.0, phi / 1.45) - 0.10 * u_rib
            col = c("cedar", 5) if sun > 0.62 else (c("wood", 4) if sun > 0.36 else c("wood", 1))
            cv.put(px, py, col)

    # Taut guy-ropes & wooden stakes along right eave
    for (ex, ey), (sx, sy) in [((31, 23), (35, 27)), ((37, 21), (41, 25)), ((42, 19), (46, 23))]:
        cv.line(ex, ey, sx, sy, c("straw", 4))
        cv.put(sx, sy - 1, c("cedar", 5))
        cv.put(sx, sy, c("wood", 3))
        cv.put(sx, sy + 1, c("wood", 0))

    # --- 2) CURVED ARCHED FRONT OPENING, TIED FLAPS & GOLDEN SLEEPING ROLL ---
    for y in range(9, 26):
        t_h = max(0.0, min(1.0, (24.5 - y) / 15.5))
        half_w = math.sqrt(max(0.0, 1.0 - t_h * t_h)) * 8.6
        xl = int(round(23.0 - half_w))
        xr = int(round(23.0 + half_w))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y <= 10:
                if x == xl and y < 20:
                    col = c("cedar", 6)
                elif x == xr:
                    col = c("wood", 2)
                else:
                    col = c("cedar", 5)
            elif x <= xl + 2:
                col = c("straw", 5) if y == 18 else (c("cream", 5) if x == xl + 1 else c("blue", 4))
            elif x >= xr - 2:
                col = c("straw", 4) if y == 18 else (c("blue", 3) if x == xr - 1 else c("cream", 3))
            else:
                if y <= 17:
                    col = c("kuro", 0) if y <= 14 else c("navy", 0)
                elif y <= 19:
                    col = c("darkwood", 1)
                else:
                    if 18 <= x <= 27 and 20 <= y <= 24:
                        if x in (26, 27) and 20 <= y <= 23:
                            col = c("cream", 6) if y <= 21 else c("cream", 4)
                        elif y == 20:
                            col = c("yellow", 5) if x <= 23 else c("yellow", 4)
                        elif y == 21:
                            col = c("orange", 4) if x % 3 == 0 else c("yellow", 4)
                        elif y == 22:
                            col = c("orange", 3)
                        else:
                            col = c("rooftile", 2)
                    else:
                        col = c("soil", 1) if y < 25 else c("darkwood", 0)
            cv.put(x, y, col)

    cv.put(22, 8, c("cedar", 6))
    cv.put(23, 8, c("cedar", 5))
    cv.put(21, 9, c("cedar", 5))
    draw_small_lantern(cv, 15, 13)
    cv.line(15, 13, 17, 12, c("wood", 3))

    # --- 3) STRAPPED EXPLORER GEAR ON LEFT: TRAVEL TRUNK + BLUE/LEATHER RUCKSACK ---
    for y in range(17, 26):
        for x in range(2, 11):
            if y == 17 and x in (2, 10):
                continue
            if x == 10 or y == 25:
                col = c("darkwood", 0)
            elif x in (4, 8):
                col = c("yellow", 5) if y == 21 else (c("straw", 4) if y < 20 else c("floorwood", 2))
            elif y <= 19:
                col = c("cedar", 5) if x < 7 else c("cedar", 4)
            elif y == 20:
                col = c("wood", 1)
            else:
                col = c("wood", 4) if x < 7 else c("wood", 2)
            cv.put(x, y, col)

    for y in range(19, 22):
        for x in range(8, 15):
            if y == 19 and x in (8, 14):
                continue
            if x in (10, 12):
                col = c("straw", 5)
            elif y == 19:
                col = c("blue", 5)
            else:
                col = c("blue", 3) if x < 13 else c("navy", 2)
            cv.put(x, y, col)

    for y in range(22, 28):
        for x in range(8, 15):
            if y == 27 and x in (8, 14):
                continue
            if x == 14 or y == 27:
                col = c("darkwood", 0)
            elif y == 24 and x in (10, 12):
                col = c("yellow", 5)
            elif x in (10, 12) and y <= 25:
                col = c("darkwood", 2)
            elif y <= 24:
                col = c("cha", 6) if x < 12 else c("cha", 5)
            else:
                col = c("cha", 4) if x < 12 else c("cha", 3)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 7. campfire-unlit.png (16x16, 1x1 tile)
# ---------------------------------------------------------------------------
def build_campfire_unlit(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 16, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 9.6, 6.8, 5.0, c("kuro", 0), c("asphalt", 0))

    for y in range(5, 13):
        for x in range(3, 13):
            d = ((x - 7.5) / 4.8) ** 2 + ((y - 8.8) / 3.4) ** 2
            if d <= 1.0:
                if d < 0.45:
                    cv.put(x, y, c("asphalt", 1) if (x + y) % 2 == 0 else c("kuro", 1))
                else:
                    cv.put(x, y, c("kuro", 0))

    def mini_cobble(sx: int, sy: int, sw: int, sh: int) -> None:
        for dy in range(sh):
            for dx in range(sw):
                if sw >= 3 and sh >= 3 and dx in (0, sw - 1) and dy in (0, sh - 1):
                    continue
                px, py = sx + dx, sy + dy
                if dy == sh - 1 or dx == sw - 1:
                    col = c("stone", 0) if dy == sh - 1 else c("stone", 1)
                elif dx == 0 and dy == 0:
                    col = c("stone", 5)
                elif dy == 0 or dx == 0:
                    col = c("stone", 4)
                else:
                    col = c("stone", 3) if (dx + dy) % 2 == 0 else c("concrete", 2)
                cv.put(px, py, col)

    mini_cobble(6, 3, 4, 3)
    mini_cobble(2, 4, 4, 3)
    mini_cobble(10, 4, 4, 3)
    mini_cobble(1, 7, 3, 3)
    mini_cobble(12, 7, 3, 3)

    for tx, ty in [(5, 9), (7, 10), (10, 9), (8, 6)]:
        cv.put(tx, ty, c("straw", 4))

    cv.line(4, 9, 11, 5, c("cedar", 5))
    cv.line(4, 10, 11, 6, c("wood", 3))
    cv.line(5, 10, 11, 7, c("wood", 1))
    cv.put(11, 5, c("cream", 5))
    cv.put(12, 6, c("cedar", 4))

    cv.line(4, 5, 11, 9, c("cedar", 6))
    cv.line(4, 6, 11, 10, c("wood", 4))
    cv.line(4, 7, 10, 10, c("wood", 1))
    cv.put(4, 5, c("cream", 5))
    cv.put(11, 9, c("cream", 5))
    cv.put(11, 10, c("cedar", 4))

    cv.line(6, 8, 9, 4, c("straw", 5))
    cv.put(9, 4, c("cream", 6))

    mini_cobble(2, 10, 4, 3)
    mini_cobble(10, 10, 4, 3)
    mini_cobble(6, 11, 4, 3)

    return cv.im


# ---------------------------------------------------------------------------
# 8. cooking-pot-unlit.png (32x32, 2x2 tiles — EXACT GEOMETRIC MATCH!)
# ---------------------------------------------------------------------------
def build_cooking_pot_unlit(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(14.5, 25.0, 11.8, 5.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(25.5, 25.8, 5.0, 2.8, c("kuro", 0), c("pavement", 0))

    for y in range(20, 28):
        for x in range(6, 23):
            d = ((x - 14.0) / 8.0) ** 2 + ((y - 24.0) / 3.6) ** 2
            if d <= 1.0:
                if d < 0.38:
                    cv.put(x, y, c("asphalt", 2) if (x + y) % 2 == 0 else c("asphalt", 1))
                elif d < 0.72:
                    cv.put(x, y, c("kuro", 1) if (x * 3 + y) % 2 == 0 else c("asphalt", 0))
                else:
                    cv.put(x, y, c("kuro", 0))

    def draw_cold_cobble(cx: int, cy: int, w: int, h: int) -> None:
        for dy in range(h):
            for dx in range(w):
                if w >= 4 and h >= 3 and dx in (0, w - 1) and dy in (0, h - 1):
                    continue
                px, py = cx + dx, cy + dy
                is_edge = (dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1)
                if dy == h - 1:
                    col = c("stone", 0)
                elif is_edge and dx == w - 1:
                    col = c("stone", 1)
                elif dx <= 1 and dy <= 1:
                    col = c("stone", 5) if (dx == 0 and dy == 0) else c("concrete", 4)
                else:
                    col = c("stone", 3) if (dx + dy) % 2 == 0 else c("concrete", 2)
                cv.put(px, py, col)

    draw_cold_cobble(8, 19, 4, 3)
    draw_cold_cobble(12, 18, 4, 3)
    draw_cold_cobble(16, 19, 4, 3)
    draw_cold_cobble(5, 21, 4, 3)
    draw_cold_cobble(19, 21, 4, 3)

    for y in range(5, 11):
        cv.put(14, y, c("wood", 2))
        cv.put(15, y, c("wood", 0))

    for tx, ty in [(9, 23), (11, 25), (16, 25), (18, 23)]:
        cv.put(tx, ty, c("straw", 4))
    cv.line(8, 24, 18, 22, c("cedar", 5))
    cv.line(8, 25, 18, 23, c("wood", 3))
    cv.line(9, 25, 18, 24, c("wood", 1))
    cv.put(18, 22, c("cream", 5))
    cv.line(9, 22, 19, 24, c("cedar", 5))
    cv.line(9, 23, 19, 25, c("wood", 3))
    cv.line(10, 24, 18, 26, c("wood", 0))
    cv.put(9, 22, c("cream", 5))
    cv.put(19, 24, c("cream", 5))
    cv.put(19, 25, c("cedar", 4))

    row_spans = {
        13: (8, 20),
        14: (7, 21),
        15: (7, 21),
        16: (7, 21),
        17: (7, 21),
        18: (8, 20),
        19: (9, 19),
        20: (10, 18),
        21: (12, 16),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            is_left = x == x0
            is_right = x == x1
            is_bot = y == 21 or (y == 20 and x in (10, 11, 17, 18)) or (y == 19 and x in (9, 19))
            if is_left or is_right or is_bot:
                col = c("kuro", 0)
            elif y >= 19:
                col = c("kuro", 1) if x <= 14 else c("kuro", 0)
            else:
                if x in (x0 + 1, x0 + 2) and y in (15, 16):
                    col = c("steel", 4) if (x == x0 + 2 and y == 15) else c("steel", 3)
                elif x <= 12:
                    col = c("kuro", 3) if y <= 16 else c("kuro", 2)
                elif x <= 16:
                    col = c("kuro", 2)
                else:
                    col = c("kuro", 1)
            cv.put(x, y, col)

    for hx, hy in [(6, 14), (6, 15), (22, 14), (22, 15)]:
        cv.put(hx, hy, c("steel", 3) if hx == 6 else c("kuro", 1))
    cv.put(6, 13, c("steel", 4))
    cv.put(22, 13, c("steel", 2))

    for y in range(10, 16):
        for x in range(7, 22):
            d_outer = ((x - 14.0) / 7.0) ** 2 + ((y - 12.3) / 2.6) ** 2
            d_inner = ((x - 14.0) / 5.5) ** 2 + ((y - 12.4) / 1.75) ** 2
            if d_inner <= 1.0:
                if (x, y) in [(11, 12), (12, 12)]:
                    col = c("glass", 5)
                elif y <= 11:
                    col = c("kuro", 1)
                else:
                    col = c("tile", 2) if (x + y) % 2 == 0 else c("tile", 1)
                cv.put(x, y, col)
            elif d_outer <= 1.0:
                if y <= 11:
                    col = c("steel", 4) if x <= 14 else c("steel", 2)
                elif y >= 14:
                    col = c("steel", 5) if 10 <= x <= 16 else c("steel", 3)
                elif x <= 9:
                    col = c("steel", 5)
                elif x >= 19:
                    col = c("kuro", 1)
                else:
                    col = c("kuro", 3)
                cv.put(x, y, col)

    for bx, by in [(8, 12), (8, 10), (9, 9), (10, 8), (12, 8), (16, 8), (18, 8), (19, 9), (20, 10), (20, 12)]:
        cv.put(bx, by, c("steel", 4) if bx < 14 else c("steel", 2))
    cv.put(14, 6, c("steel", 3))
    cv.put(14, 7, c("steel", 5))
    cv.put(14, 8, c("steel", 4))

    draw_cold_cobble(4, 24, 4, 3)
    draw_cold_cobble(20, 24, 4, 3)
    draw_cold_cobble(7, 26, 4, 3)
    draw_cold_cobble(17, 26, 4, 3)
    draw_cold_cobble(12, 27, 5, 3)

    for step in range(25):
        t = step / 24.0
        lx = round(14 - t * 12.2)
        ly = round(3 + t * 24.0)
        cv.put(lx, ly, c("cedar", 4) if step % 4 != 0 else c("cedar", 5))
        cv.put(lx + 1, ly, c("wood", 2))
        if ly >= 25:
            cv.put(lx, ly + 1, c("wood", 0))

    for step in range(24):
        t = step / 23.0
        rx = round(14 + t * 11.5)
        ry = round(3 + t * 23.0)
        cv.put(rx, ry, c("wood", 4) if ry < 20 else c("wood", 3))
        cv.put(rx + 1, ry, c("wood", 1))
        if ry >= 24:
            cv.put(rx + 1, ry + 1, c("wood", 0))

    cv.put(13, 2, c("cedar", 5))
    cv.put(12, 1, c("cedar", 4))
    cv.put(15, 2, c("wood", 4))
    cv.put(16, 1, c("wood", 3))
    for lx in range(13, 16):
        cv.put(lx, 3, c("straw", 5) if lx == 14 else c("straw", 4))
        cv.put(lx, 4, c("straw", 4) if lx == 13 else c("straw", 3))
        cv.put(lx, 5, c("straw", 2))

    def draw_small_log(x0: int, y0: int) -> None:
        for dx in range(5):
            cv.put(x0 + dx, y0, c("wood", 4) if dx < 3 else c("wood", 3))
            cv.put(x0 + dx, y0 + 1, c("wood", 2))
            cv.put(x0 + dx, y0 + 2, c("wood", 0))
        cv.put(x0 + 5, y0, c("cedar", 6))
        cv.put(x0 + 6, y0, c("cedar", 4))
        cv.put(x0 + 5, y0 + 1, c("cream", 5))
        cv.put(x0 + 6, y0 + 1, c("cedar", 5))
        cv.put(x0 + 5, y0 + 2, c("wood", 1))

    draw_small_log(22, 24)
    draw_small_log(24, 25)
    draw_small_log(23, 22)

    return cv.im


# ---------------------------------------------------------------------------
# 4x Meadow Visual QA Sheet Builder
# ---------------------------------------------------------------------------
def extract_scale_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    x0, y0 = 7 * 24, 2 * 32
    return sheet.crop((x0, y0, x0 + 24, y0 + 32))


def render_qa_sheet(
    sprites: dict[str, Path],
    R: Ramps,
    out_path: Path,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    scene_w, scene_h = 304, 176
    scene = Image.new("RGBA", (scene_w, scene_h), R["lawn"][2])
    spx = scene.load()

    turf_cols = [R["lawn"][2], R["lawn"][3], R["lawn"][3], R["moss"][3], R["lawn"][4]]
    dirt_cols = [R["earth"][1], R["earth"][2], R["earth"][3], R["earth"][2], R["earth"][4]]
    for y in range(scene_h):
        for x in range(scene_w):
            edge_jitter = ((x // 4) * 13 + (y // 2) * 7) % 3 - 1
            in_road = (71 + edge_jitter <= y <= 91 + edge_jitter)
            if in_road:
                did = (((x // 4) * 19 + (y // 2) * 23) ^ ((x // 3) * 7)) % len(dirt_cols)
                spx[x, y] = dirt_cols[did]
            else:
                cid = ((x // 3) * 11 + (y // 2) * 17 + ((x + y) // 4) * 5) % len(turf_cols)
                spx[x, y] = turf_cols[cid]
                if x % 16 == 0 and y % 16 == 0:
                    spx[x, y] = R["lawn"][1]

    char_im = extract_scale_character(CHARSET_PATH)
    loaded = {name: Image.open(p).convert("RGBA") for name, p in sprites.items()}
    ref_tent_p = OUT_DIR / "traveler-camp-tent.png"
    ref_pot_p = OUT_DIR / "cooking-pot-campfire.png"
    ref_tent = Image.open(ref_tent_p).convert("RGBA") if ref_tent_p.exists() else None
    ref_pot = Image.open(ref_pot_p).convert("RGBA") if ref_pot_p.exists() else None

    placements: list[tuple[Image.Image, int, int]] = [
        (loaded["hyrule-stable-tent"], 18, 8),
        (loaded["stable-signpost"], 122, 40),
        (char_im, 144, 42),
        (loaded["horse-trough-post"], 174, 54),
        (loaded["hay-bale-cart"], 214, 38),
        (loaded["road-waypost"], 274, 40),
        (loaded["campfire-unlit"], 84, 134),
        (loaded["cooking-pot-unlit"], 108, 120),
        (char_im, 182, 120),
        (loaded["traveler-tent-blue"], 214, 118),
    ]
    if ref_tent is not None:
        placements.insert(6, (ref_tent, 18, 118))
    if ref_pot is not None:
        placements.insert(9, (ref_pot, 144, 120))

    for im, px, py in placements:
        scene.alpha_composite(im, (px, py))

    zoomed = scene.resize((scene_w * scale, scene_h * scale), Image.NEAREST)
    header_h = 40
    footer_h = 34
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (24, 28, 36, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 12),
        "Wild-Frontier R1 Batch 4 (4x) -- Hyrule Stable (96x64) | Signpost | Trough | Hay Cart | Waypost | Blue Tent | Unlit Fire & Pot",
        fill=(238, 242, 248, 255),
    )
    draw.text(
        (14, header_h + zoomed.height + 10),
        "Palette: fable-city.json (pv=0, av=0, #000000=0px) | Includes existing ochre tent & lit pot for state/craft comparison | Scale: 24x32",
        fill=(180, 210, 185, 255),
    )
    canvas.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("hyrule-stable-tent", build_hyrule_stable_tent),
        ("stable-signpost", build_stable_signpost),
        ("horse-trough-post", build_horse_trough_post),
        ("hay-bale-cart", build_hay_bale_cart),
        ("road-waypost", build_road_waypost),
        ("traveler-tent-blue", build_traveler_tent_blue),
        ("campfire-unlit", build_campfire_unlit),
        ("cooking-pot-unlit", build_cooking_pot_unlit),
    ]

    written: dict[str, Path] = {}
    all_ok = True
    for name, fn in builders:
        im = fn(R)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{status} | {out_p.name:24s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            all_ok = False
        written[name] = out_p

    render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"QA Sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
