#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 2 Batch 18 (b18_pond_interior).

Generates 6 Gold-standard 3/4 top-down RPG objects for `modern-city`:
  1. mc-ogv2-prop-pond-a.png            (112x64, 7x4) - Iconic Tokyo urban park natural koi pond
  2. mc-ogv2-in-r10-home-cat-bed.png    (16x16, 1x1)  - Cozy round quilted plush cat cushion bed + yarn toy
  3. mc-ogv2-in-r10-home-school-bag.png (16x16, 1x1)  - Classic crimson Japanese school randoseru in 3/4 view
  4. mc-ogv2-in-r11-home-tatami-h.png   (64x32, 4x2)  - Horizontal 4x2 pair of woven igusa tatami mats
  5. mc-ogv2-in-r11-home-tatami-v.png   (32x64, 2x4)  - Vertical 2x4 pair of woven igusa tatami mats
  6. mc-ogv2-in-r11-kinder-play-mat.png (48x32, 3x2)  - Interlocking pastel EVA foam puzzle play mat

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-pond-a.png (112x64, 7x4) - Tokyo Urban Park Natural Koi Pond
# =============================================================================
def _pond_water_field(x: float, y: float) -> float:
    """Implicit metaball field (> 1.0 = water interior) forming an asymmetric gourd/kidney basin."""
    # West-southwest deeper lobe
    dx1 = (x - 34.5) / 26.5
    dy1 = (y - 34.5) / 18.2
    f1 = 1.0 / (dx1 * dx1 + dy1 * dy1 + 0.08)

    # East-northeast cove lobe
    dx2 = (x - 77.5) / 25.0
    dy2 = (y - 29.0) / 16.5
    f2 = 0.92 / (dx2 * dx2 + dy2 * dy2 + 0.08)

    # Pronounced southern kidney promontory indentation
    dxp = (x - 58.0) / 14.5
    dyp = (y - 54.0) / 13.0
    indent_s = 0.44 * math.exp(-(dxp * dxp + dyp * dyp))

    # Subtle northern cove pinch
    dxn = (x - 54.0) / 12.0
    dyn = (y - 9.0) / 9.5
    indent_n = 0.24 * math.exp(-(dxn * dxn + dyn * dyn))

    # Organic shoreline micro-undulation so zero edges look geometric
    ang = math.atan2(y - 32.0, x - 56.0)
    und = 0.045 * math.sin(5.0 * ang + 0.7) + 0.03 * math.cos(9.0 * ang - 1.2)

    return (f1 + f2) - indent_s - indent_n + und


def gen_pond_a() -> Path:
    W, H = 112, 64
    c = Canvas(W, H)

    glass, teal, midori = R["glass"], R["teal"], R["midori"]
    stone, flag, ibushi = R["stone"], R["flagstone"], R["ibushi"]
    moss, fol, grn = R["moss"], R["foliage"], R["green"]
    red, org, yel, pnk = R["red"], R["orange"], R["yellow"], R["pink"]
    white, cw, wood, cedar = R["white"], R["coolwhite"], R["wood"], R["cedar"]
    navy, blue = R["navy"], R["blue"]

    # 1) Classify water mask
    water = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if 7 <= x <= 104 and 9 <= y <= 55:
                water[y][x] = _pond_water_field(x + 0.5, y + 0.5) > 1.05

    water_edge: list[tuple[int, int]] = []
    land_edge: list[tuple[int, int]] = []
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if water[y][x]:
                if not (water[y - 1][x] and water[y + 1][x] and water[y][x - 1] and water[y][x + 1]):
                    water_edge.append((x, y))
            else:
                if water[y - 1][x] or water[y + 1][x] or water[y][x - 1] or water[y][x + 1]:
                    land_edge.append((x, y))

    dist_in = [[0.0] * W for _ in range(H)]
    dist_out = [[99.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if water[y][x]:
                dist_in[y][x] = min(math.hypot(x - lx, y - ly) for lx, ly in land_edge)
            else:
                dist_out[y][x] = min(math.hypot(x - wx, y - wy) for wx, wy in water_edge)

    # Distance straight south from northern bank inside water (3/4 sunken rock wall + overhang shadow)
    north_drop = [[99] * W for _ in range(H)]
    for x in range(W):
        d = 99
        for y in range(H):
            if not water[y][x]:
                d = 0
            else:
                d += 1
                north_drop[y][x] = d

    # 2) Voronoi stone segmentation around the irregular outer stone embankment
    rim_seeds: list[tuple[float, float, int]] = []
    n_seeds = 30
    for i in range(n_seeds):
        theta = (2.0 * math.pi * i) / n_seeds
        cx0 = 36.0 if math.cos(theta) < -0.15 else (76.0 if math.cos(theta) > 0.2 else 56.0)
        cy0 = 34.0 if cx0 < 45 else (29.5 if cx0 > 65 else 32.0)
        r_hit = 12.0
        for step in range(10, 80):
            rr = step * 0.6
            tx = cx0 + math.cos(theta) * rr * 1.25
            ty = cy0 + math.sin(theta) * rr * 0.85
            ix, iy = int(round(tx)), int(round(ty))
            if 0 <= ix < W and 0 <= iy < H and not water[iy][ix]:
                r_hit = rr
                break
        sx = cx0 + math.cos(theta) * (r_hit + 2.2) * 1.25
        sy = cy0 + math.sin(theta) * (r_hit + 2.2) * 0.85
        rim_seeds.append((sx, sy, i))

    stone_mask = [[False] * W for _ in range(H)]
    stone_cell = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if water[y][x]:
                continue
            ang = math.atan2(y - 32.0, x - 56.0)
            best_d1 = 999.0
            best_id = 0
            for sx, sy, sid in rim_seeds:
                dd = math.hypot(x - sx, (y - sy) * 1.18)
                if dd < best_d1:
                    best_d1 = dd
                    best_id = sid
            stone_cell[y][x] = best_id
            bulge = 0.85 * math.sin(best_id * 2.7 + 0.4) + 0.45 * math.cos(ang * 7.0)
            north_bonus = 1.3 if y < 24 else (0.9 if y > 44 else 0.4)
            max_w = 4.6 + north_bonus + bulge
            if dist_out[y][x] <= max_w:
                stone_mask[y][x] = True

    # Ground contact shadow around south & east perimeter of the stone bank
    for y in range(H):
        for x in range(W):
            if stone_mask[y][x]:
                for dx, dy, inner in [(1, 1, True), (0, 1, True), (2, 1, False), (1, 2, False), (0, 2, False)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and not stone_mask[ny][nx] and not water[ny][nx]:
                        if ny >= 22:
                            c.shadow(nx, ny, inner=inner)

    # Paint individual fitted shoreline stones
    for y in range(H):
        for x in range(W):
            if not stone_mask[y][x]:
                continue
            sid = stone_cell[y][x]
            sx, sy, _ = rim_seeds[sid]
            is_outer_n = (y == 0) or (not stone_mask[y - 1][x] and not water[y - 1][x])
            is_outer_s = (y == H - 1) or (not stone_mask[y + 1][x] and not water[y + 1][x])
            is_outer_w = (x == 0) or (not stone_mask[y][x - 1] and not water[y][x - 1])
            is_outer_e = (x == W - 1) or (not stone_mask[y][x + 1] and not water[y][x + 1])

            diff_r = (x + 1 < W and stone_mask[y][x + 1] and stone_cell[y][x + 1] != sid)
            diff_d = (y + 1 < H and stone_mask[y + 1][x] and stone_cell[y + 1][x] != sid)

            fam = sid % 3
            pal = flag if fam == 0 else (stone if fam == 1 else ibushi)
            hi_idx = 5 if fam == 0 else 6

            if is_outer_s or is_outer_e:
                c.set(x, y, pal[0] if is_outer_s else pal[1])
                continue
            if is_outer_n or is_outer_w:
                c.set(x, y, pal[1] if x > 60 else pal[2])
                continue
            if diff_r or diff_d:
                c.set(x, y, pal[1] if ((x // 2 + y) % 2 == 0) else pal[0])
                continue

            if y + 1 < H and not stone_mask[y + 1][x] and not water[y + 1][x]:
                c.set(x, y, pal[1])
                continue

            lx = (x - sx) * 0.22 + (y - sy) * 0.28
            mottle = math.sin(x * 0.8 + sid) * math.cos(y * 0.9)
            if y < 24 and mottle > 0.15 and lx < 0.35:
                c.set(x, y, moss[4] if lx < -0.2 else moss[3])
            elif lx < -0.45:
                c.set(x, y, pal[hi_idx] if mottle > -0.4 else pal[hi_idx - 1])
            elif lx < 0.2:
                c.set(x, y, pal[hi_idx - 1] if mottle > -0.35 else pal[hi_idx - 2])
            elif lx < 0.85:
                c.set(x, y, pal[hi_idx - 2])
            else:
                c.set(x, y, pal[2] if fam != 2 else pal[3])

    # 3) Render Pond Water: smooth concentric/horizontal stepped depth (NO diagonal dither!)
    for y in range(H):
        for x in range(W):
            if not water[y][x]:
                continue
            din = dist_in[y][x]
            nd = north_drop[y][x]

            # 3/4 vertical submerged stone wall along northern bank (nd = 1..3)
            if nd == 1 and y < 38:
                c.set(x, y, flag[1] if ((x // 3) % 2 == 0) else stone[0])
                continue
            if nd == 2 and y < 36:
                c.set(x, y, teal[0] if ((x // 4) % 2 == 0) else flag[0])
                continue
            if nd == 3 and y < 34:
                c.set(x, y, glass[1] if ((x // 4) % 2 == 0) else teal[0])
                continue

            # Horizontal wave modulation for organic band transitions (strictly non-diagonal!)
            h_wave = 0.55 * math.sin(x * 0.16 + math.sin(y * 0.55) * 1.3) + 0.35 * math.cos(y * 0.42)
            eff_d = din + h_wave

            if din < 1.55:
                # Wet shoreline rim & shallowest submerged rock lip
                col = teal[1] if y < 33 else midori[3]
            elif eff_d < 3.4:
                # Stepped underwater stone shelf with horizontal 2x1 submerged pebbles
                pebble = (((x + (y % 2) * 3) // 2 + y * 3) % 7 == 0)
                if pebble and y > 20:
                    col = flag[2] if din < 2.2 else midori[2]
                else:
                    col = teal[1] if y < 25 else teal[2]
            elif eff_d < 6.2:
                # Mid-depth turquoise-teal water shelf
                if nd <= 5 or y < 21:
                    col = glass[2]
                elif y > 38 and eff_d < 4.6:
                    col = teal[3]
                else:
                    col = teal[2]
            elif eff_d < 9.2:
                # Cerulean transition basin
                if nd <= 7 or y < 24:
                    col = glass[2]
                else:
                    col = glass[3] if (y % 3 != 0 or eff_d < 7.5) else glass[2]
            else:
                # Deep tranquil cerulean heart of the pond
                if y < 27:
                    col = glass[1]
                elif y < 33:
                    col = glass[2]
                else:
                    col = glass[3] if (eff_d < 10.6) else glass[2]

            c.set(x, y, col)

    # 4) Sculpted Hero Mossy Boulders along the Northern 3/4 Bank & Promontory
    def draw_mossy_boulder(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        moss_amt: float = 0.55,
        pal_name: str = "ibushi",
    ) -> None:
        pal = R[pal_name]
        hi = 6 if len(pal) >= 7 else 5
        x0, x1 = int(cx - rx - 2), int(cx + rx + 2)
        y0, y1 = int(cy - ry - 2), int(cy + ry + 3)

        # Cast subtle dark shadow onto adjacent stone/water to bottom-right
        for yy in range(y0 + 2, y1 + 2):
            for xx in range(x0 + 2, x1 + 2):
                dx = (xx - (cx + 1.4)) / rx
                dy = (yy - (cy + 1.5)) / ry
                if dx * dx + dy * dy <= 1.02 and 0 <= xx < W and 0 <= yy < H:
                    if water[yy][xx]:
                        c.set(xx, yy, glass[0] if dy < 0.7 else glass[1])
                    elif stone_mask[yy][xx]:
                        c.set(xx, yy, flag[0])
                    else:
                        c.shadow(xx, yy, inner=(dx * dx + dy * dy < 0.85))

        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                if not (0 <= xx < W and 0 <= yy < H):
                    continue
                ang = math.atan2(yy - cy, xx - cx)
                facet = 1.0 + 0.08 * math.sin(3.0 * ang + cx * 0.3) + 0.05 * math.cos(5.0 * ang)
                dx = (xx - cx) / (rx * facet)
                dy = (yy - cy) / (ry * facet)
                r2 = dx * dx + dy * dy
                if r2 > 1.0:
                    continue

                if r2 >= 0.74:
                    if dy > 0.35 and water[min(H - 1, yy + 1)][xx]:
                        c.set(xx, yy, teal[0])
                    elif dx + dy < -0.25:
                        c.set(xx, yy, moss[1] if moss_amt > 0.3 else pal[2])
                    else:
                        c.set(xx, yy, pal[0] if dy > 0.2 else pal[1])
                    continue

                # Organic clumped moss shading (zero diagonal stripe artifacts!)
                lit = -(dx * 0.62 + dy * 0.78)
                clump = math.sin(xx * 0.75 + cy) * math.cos(yy * 0.85 - cx * 0.2)
                moss_zone = dy < (-0.05 + moss_amt * 0.55 + 0.16 * math.sin(xx * 0.8))
                crevice = abs((xx - cx) * 0.45 + (yy - cy) * 0.25 - 0.6) < 0.26 and dy > -0.2

                if crevice and not moss_zone:
                    c.set(xx, yy, pal[1])
                elif moss_zone and moss_amt > 0.05:
                    if lit > 0.38:
                        c.set(xx, yy, fol[5] if clump > 0.1 else moss[5])
                    elif lit > 0.05:
                        c.set(xx, yy, moss[4] if clump > -0.15 else fol[4])
                    elif lit > -0.25:
                        c.set(xx, yy, moss[3] if clump > 0.0 else fol[3])
                    else:
                        c.set(xx, yy, moss[2])
                else:
                    if dy > 0.42:
                        c.set(xx, yy, pal[1] if dx > 0 else pal[2])
                    elif lit > 0.35:
                        c.set(xx, yy, pal[hi])
                    elif lit > 0.05:
                        c.set(xx, yy, pal[hi - 1])
                    elif lit > -0.3:
                        c.set(xx, yy, pal[hi - 2])
                    else:
                        c.set(xx, yy, pal[2])

    draw_mossy_boulder(17.5, 14.5, 5.8, 4.2, moss_amt=0.45, pal_name="flagstone")
    draw_mossy_boulder(26.5, 10.5, 8.2, 5.8, moss_amt=0.65, pal_name="ibushi")
    draw_mossy_boulder(40.5, 10.5, 5.8, 3.6, moss_amt=0.20, pal_name="stone")
    draw_mossy_boulder(54.5, 12.5, 6.8, 4.8, moss_amt=0.70, pal_name="flagstone")
    draw_mossy_boulder(88.5, 12.5, 5.8, 4.3, moss_amt=0.50, pal_name="stone")
    draw_mossy_boulder(79.0, 9.5, 7.6, 5.4, moss_amt=0.65, pal_name="ibushi")
    draw_mossy_boulder(58.0, 48.5, 5.6, 3.6, moss_amt=0.35, pal_name="stone")
    draw_mossy_boulder(65.0, 50.0, 4.2, 3.0, moss_amt=0.50, pal_name="flagstone")

    # 5) Calm Horizontal Shimmering Water Ripples & Specular Glints
    ripple_streaks = [
        (26, 33, 21, glass[4], 29),
        (44, 51, 20, glass[4], 47),
        (71, 78, 19, glass[4], 74),
        (17, 22, 24, teal[3], -1),
        (35, 43, 25, glass[5], 39),
        (63, 70, 24, glass[4], 66),
        (80, 86, 21, teal[3], -1),
        (48, 56, 31, glass[5], 52),
        (65, 71, 29, teal[4], 68),
        (29, 36, 39, glass[5], 32),
        (45, 52, 42, teal[4], 48),
        (22, 28, 45, glass[4], -1),
        (36, 42, 48, glass[4], 39),
        (76, 84, 40, glass[5], 80),
        (85, 91, 36, teal[3], -1),
        (68, 74, 43, teal[3], -1),
    ]
    for rx0, rx1, ry, rcol, hix in ripple_streaks:
        for xx in range(rx0, rx1 + 1):
            if 0 <= xx < W and 0 <= ry < H and water[ry][xx] and dist_in[ry][xx] >= 2.2:
                c.set(xx, ry, glass[6] if xx == hix else rcol)

    for sx, sy in [(38, 29), (53, 35), (61, 27), (82, 32), (32, 43)]:
        if water[sy][sx]:
            c.set(sx, sy, cw[5])

    # 6) 3 Bright Swimming Koi Fish (Nishikigoi) with Underwater Shadow & Wake Glint
    def paint_pixels(ox: int, oy: int, rows: list[tuple[int, int, list[tuple[int, int, int, int]]]]) -> None:
        for dx0, dy, cols in rows:
            for i, col in enumerate(cols):
                if col[3] != 0:
                    c.set(ox + dx0 + i, oy + dy, col)

    # Koi 1: Kohaku (snow-white & vermilion-orange) swimming ENE at (39, 32)
    for sx, sy in [(41, 36), (42, 36), (43, 36), (44, 35), (45, 35), (46, 34)]:
        c.set(sx, sy, glass[0])
    c.set(37, 35, glass[5]); c.set(38, 36, glass[4])
    paint_pixels(39, 32, [
        (5, 0, [white[4]]),
        (4, 1, [red[3], org[4], white[6], red[4], white[6]]),
        (1, 2, [white[5], white[6], org[4], red[3], white[5], org[3]]),
        (0, 3, [white[6], glass[4], white[4]]),
    ])

    # Koi 2: Golden-Orange Yamabuki/Ogon curving WSW at (50, 24)
    for sx, sy in [(51, 27), (52, 27), (53, 27), (54, 28), (55, 28)]:
        c.set(sx, sy, glass[0])
    c.set(59, 25, glass[5]); c.set(60, 26, glass[4])
    paint_pixels(50, 24, [
        (2, 0, [yel[4]]),
        (0, 1, [org[4], yel[5], org[4], org[3], yel[4]]),
        (1, 2, [org[3], org[4], yel[4], org[3], org[5], yel[5]]),
        (6, 3, [org[4]]),
    ])

    # Koi 3: Calico / Kohaku swimming ESE in eastern cove at (71, 33)
    for sx, sy in [(73, 36), (74, 36), (75, 37), (76, 37), (77, 37)]:
        c.set(sx, sy, glass[0])
    c.set(69, 34, glass[5]); c.set(70, 35, glass[4])
    paint_pixels(71, 33, [
        (0, 0, [white[6]]),
        (1, 1, [white[5], red[3], org[4], white[6], white[4]]),
        (0, 2, [white[4], glass[3], white[5], org[3], red[4], white[6]]),
    ])

    # 7) Floating Green Lily Pads + Pink Lotus Buds
    def draw_lily_pad(
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        notch_dir: str = "e",
        lotus: str = "none",
    ) -> None:
        for yy in range(cy - ry + 1, cy + ry + 2):
            for xx in range(cx - rx, cx + rx + 1):
                dx = (xx - cx) / (rx + 0.35)
                dy = (yy - (cy + 1)) / (ry + 0.35)
                if dx * dx + dy * dy <= 1.0 and water[yy][xx]:
                    c.set(xx, yy, teal[0])

        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                dx = (xx - cx) / (rx + 0.35)
                dy = (yy - cy) / (ry + 0.35)
                r2 = dx * dx + dy * dy
                if r2 > 1.0:
                    continue
                if notch_dir == "e" and xx >= cx + 1 and abs(yy - cy) <= (1 if xx == cx + rx else 0):
                    continue
                if notch_dir == "w" and xx <= cx - 1 and abs(yy - cy) <= (1 if xx == cx - rx else 0):
                    continue
                if notch_dir == "nw" and xx <= cx - 1 and yy <= cy - 1 and abs((xx - cx) - (yy - cy)) <= 0:
                    continue
                if notch_dir == "sw" and xx <= cx - 1 and yy >= cy + 1 and abs((xx - cx) + (yy - cy)) <= 0:
                    continue

                if r2 >= 0.68:
                    c.set(xx, yy, fol[1] if (dx + dy > 0.1) else fol[3])
                elif xx == cx and yy == cy:
                    c.set(xx, yy, fol[2])
                elif dx + dy < -0.25:
                    c.set(xx, yy, fol[5] if xx <= cx else grn[4])
                else:
                    c.set(xx, yy, grn[3] if yy <= cy else fol[4])

        if lotus == "bloom":
            c.set(cx - 1, cy - 1, pnk[4]); c.set(cx, cy - 2, white[6]); c.set(cx + 1, cy - 1, pnk[4])
            c.set(cx - 1, cy, pnk[3]);     c.set(cx, cy - 1, yel[5]);   c.set(cx + 1, cy, pnk[2])
            c.set(cx, cy, pnk[5])
        elif lotus == "bud":
            c.set(cx, cy - 2, white[6])
            c.set(cx - 1, cy - 1, pnk[4]); c.set(cx, cy - 1, pnk[5])
            c.set(cx, cy, pnk[2])

    draw_lily_pad(24, 28, 3, 2, notch_dir="e", lotus="bloom")
    draw_lily_pad(31, 33, 3, 2, notch_dir="nw", lotus="none")
    draw_lily_pad(21, 35, 2, 1, notch_dir="e", lotus="bud")
    draw_lily_pad(86, 26, 3, 2, notch_dir="sw", lotus="bud")
    draw_lily_pad(93, 30, 2, 2, notch_dir="w", lotus="none")
    draw_lily_pad(64, 39, 2, 1, notch_dir="e", lotus="none")

    # 8) Shoreline Reed / Cattail / Water-Iris Tufts
    def draw_reed_blade(bx: int, by: int, height: int, lean: int = 0, bright: bool = True) -> None:
        for i in range(height):
            yy = by - i
            xx = bx + (lean * i) // max(1, height - 1)
            if i == 0:
                col = fol[1]
            elif i < height // 2:
                col = fol[2] if not bright else fol[3]
            elif i < height - 2:
                col = grn[3] if bright else fol[4]
            else:
                col = fol[5] if bright else grn[4]
            c.set(xx, yy, col)

    draw_reed_blade(10, 29, 8, lean=-1, bright=False)
    draw_reed_blade(12, 30, 11, lean=-1, bright=True)
    draw_reed_blade(14, 31, 12, lean=0, bright=False)
    draw_reed_blade(16, 30, 9, lean=1, bright=True)
    draw_reed_blade(17, 31, 6, lean=1, bright=False)
    c.vline(12, 21, 24, wood[3]); c.set(12, 20, cedar[5]); c.set(13, 22, wood[1])
    c.vline(15, 22, 25, wood[4]); c.set(15, 21, cedar[5]); c.set(15, 26, fol[2])

    draw_reed_blade(62, 16, 8, lean=-1, bright=True)
    draw_reed_blade(64, 17, 10, lean=0, bright=False)
    draw_reed_blade(66, 16, 9, lean=1, bright=True)
    draw_reed_blade(68, 17, 7, lean=1, bright=False)
    c.set(63, 9, blue[5]); c.set(64, 8, navy[4]); c.set(64, 9, yel[5])
    c.set(67, 10, pnk[4]); c.set(67, 9, pnk[5])

    draw_reed_blade(96, 40, 7, lean=-1, bright=True)
    draw_reed_blade(98, 41, 9, lean=0, bright=False)
    draw_reed_blade(100, 41, 8, lean=1, bright=True)
    draw_reed_blade(101, 42, 5, lean=1, bright=False)

    return c.save("mc-ogv2-prop-pond-a.png")


# =============================================================================
# 2. mc-ogv2-in-r10-home-cat-bed.png (16x16, 1x1) - Round Plush Cat Cushion Bed
# =============================================================================
def gen_cat_bed() -> Path:
    c = Canvas(16, 16)
    aka, brk = R["aka"], R["brick"]
    cream, kinari = R["cream"], R["kinari"]
    teal, blue, cw = R["teal"], R["blue"], R["coolwhite"]

    # Soft floor contact shadow under round cushion + yarn ball (zero corner pinholes!)
    for x in range(3, 13):
        c.shadow(x, 13, inner=True)
    for x in range(4, 12):
        c.shadow(x, 14, inner=(5 <= x <= 10))
    c.shadow(14, 13, inner=True)
    c.shadow(15, 13, inner=False)
    c.shadow(12, 14, inner=True)
    c.shadow(13, 14, inner=True)
    c.shadow(14, 14, inner=False)

    # Plump 3/4 round quilted terracotta bolster rim + soft cream fleece inner depression
    for y in range(2, 14):
        for x in range(1, 14):
            dx = (x - 7.0) / 6.2
            dy = (y - 7.5) / 5.7
            r2 = dx * dx + dy * dy
            if r2 > 1.05:
                continue

            idx = (x - 7.0) / 3.5
            idy = (y - 6.8) / 2.6
            in_well = (idx * idx + idy * idy) <= 1.0

            if in_well:
                if y == 5:
                    c.set(x, y, cream[2] if x >= 7 else cream[3])
                elif y == 6 and x in (4, 10):
                    c.set(x, y, cream[3])
                elif x <= 6 and y <= 7:
                    c.set(x, y, cream[5])
                else:
                    c.set(x, y, cream[6] if (x <= 8 and y <= 8) else kinari[5])
                continue

            if r2 >= 0.76:
                if dy < -0.35:
                    c.set(x, y, brk[3] if dx < 0 else brk[2])
                elif dx < -0.4 and dy < 0.3:
                    c.set(x, y, brk[2])
                else:
                    c.set(x, y, aka[1] if dy < 0.55 else aka[0])
                continue

            is_quilt_seam = (y in (3, 4) and x in (5, 9)) or (x in (2, 12) and y == 7) or (y in (10, 11) and x in (5, 9))
            is_front_dip = (6 <= x <= 8 and y >= 10)

            if is_front_dip:
                if y == 10:
                    c.set(x, y, cream[5] if x == 7 else cream[4])
                elif y == 11:
                    c.set(x, y, aka[5] if x == 6 else aka[4])
                else:
                    c.set(x, y, aka[2])
            elif is_quilt_seam:
                c.set(x, y, aka[4] if (dx + dy < 0) else aka[3])
            else:
                if y == 9 and (3 <= x <= 5 or 9 <= x <= 11):
                    c.set(x, y, aka[7] if x <= 5 else aka[6])
                elif dx + dy < -0.35:
                    c.set(x, y, aka[7] if (x <= 5 and y <= 5) else aka[6])
                elif dx + dy < 0.25:
                    c.set(x, y, aka[5] if y < 11 else aka[4])
                else:
                    c.set(x, y, aka[4] if y < 11 else aka[3])

    # Delicate quilted center tuft & tiny stitched paw dots on the soft cream fleece
    c.set(6, 6, aka[5])      # tiny left toe stitch
    c.set(8, 6, aka[5])      # tiny right toe stitch
    c.set(7, 7, aka[4])      # main central paw-pad / quilt tuft stitch
    c.set(6, 8, cream[4])    # soft fleece dimple fold
    c.set(8, 8, cream[4])

    # Small Mint-Sky Yarn Toy Ball tucked beside bottom-right + trailing yarn thread
    c.set(9, 13, teal[3])
    c.set(10, 14, teal[4])
    c.set(11, 13, teal[2])
    c.set(12, 10, teal[3]); c.set(13, 10, teal[2])
    c.set(11, 11, teal[3]); c.set(12, 11, cw[5]);   c.set(13, 11, teal[4]); c.set(14, 11, blue[2])
    c.set(11, 12, teal[2]); c.set(12, 12, teal[4]); c.set(13, 12, teal[3]); c.set(14, 12, blue[1])
    c.set(12, 13, blue[1]); c.set(13, 13, blue[1])

    return c.save("mc-ogv2-in-r10-home-cat-bed.png")


# =============================================================================
# 3. mc-ogv2-in-r10-home-school-bag.png (16x16, 1x1) - Classic Crimson Randoseru
# =============================================================================
def gen_school_bag() -> Path:
    c = Canvas(16, 16)
    red, maple = R["red"], R["maple"]
    steel, cw = R["steel"], R["coolwhite"]
    cream, pnk = R["cream"], R["pink"]

    # Grounded contact shadow (bottom & 3/4 right, zero pinholes!)
    for x in range(3, 14):
        c.shadow(x, 14, inner=(4 <= x <= 12))
    for x in range(5, 11):
        c.shadow(x, 15, inner=False)
    c.shadow(13, 13, inner=True)
    c.shadow(14, 13, inner=False)
    c.shadow(13, 12, inner=True)
    c.shadow(14, 12, inner=False)

    # Top metal hanging ring (kanagu) & arched leather carry handle (y=1..2)
    c.set(6, 1, maple[2]); c.set(7, 1, steel[6]); c.set(8, 1, maple[1])
    c.set(4, 2, maple[2]); c.set(5, 2, red[3]); c.set(6, 2, cream[5]); c.set(7, 2, maple[1])
    c.set(8, 2, cream[4]); c.set(9, 2, red[2]); c.set(10, 2, cream[5]); c.set(11, 2, maple[1])

    # 3/4 Right Side Gusset (oomachi) + Cream Back Cushion + Tucked Strap (x=10..13, y=3..13)
    for y in range(4, 12):
        c.set(12, y, cream[5] if y < 7 else cream[4])
        c.set(13, y, maple[0] if y >= 7 else maple[1])
    c.set(11, 3, maple[2]); c.set(12, 3, maple[1])

    for y in range(4, 13):
        c.set(11, y, red[2] if y < 7 else (red[1] if y < 11 else maple[1]))

    c.set(12, 7, red[3])
    c.set(12, 8, red[3])
    c.set(12, 9, red[2])
    c.set(12, 10, maple[2])
    c.set(12, 11, steel[4])
    c.set(12, 12, maple[1])
    c.set(13, 12, maple[0])

    # Signature silver side safety hook (nasukan)
    c.set(11, 7, steel[6])
    c.set(11, 8, steel[4])

    # Front Glossy Crimson Leather Body & Long Kabuse Flap (x=2..10, y=3..13)
    c.set(3, 3, maple[2])
    c.hline(4, 8, 3, red[4])
    c.set(4, 3, red[5]); c.set(5, 3, red[5])
    c.set(9, 3, red[2]); c.set(10, 3, maple[1])

    for y in range(4, 11):
        c.set(2, y, maple[2] if y < 7 else maple[1])
        c.set(10, y, maple[1] if y < 8 else maple[0])

        for x in range(3, 10):
            if x == 3:
                col = red[4] if (y % 2 == 0 and y < 9) else red[3]
            elif x == 9:
                col = red[2] if (y % 2 == 0) else red[1]
            else:
                if y == 4 and x in (4, 5, 6):
                    col = pnk[5] if x == 5 else red[5]
                elif y == 5 and x in (4, 5):
                    col = red[5]
                elif x + y <= 11:
                    col = red[4]
                elif x + y <= 15:
                    col = red[3]
                else:
                    col = red[2]
            c.set(x, y, col)

    # Decorative silver rivets (byou) near bottom of kabuse flap
    c.set(4, 9, steel[5])
    c.set(8, 9, steel[4])

    # Rounded kabuse bottom hem & recessed lower bag base (y=11..13)
    c.set(2, 11, maple[1]); c.set(3, 11, red[2]); c.set(4, 11, maple[2])
    c.set(8, 11, maple[2]); c.set(9, 11, red[1]); c.set(10, 11, maple[0])

    c.set(2, 12, maple[0])
    c.hline(3, 9, 12, red[1])
    c.set(3, 12, red[2]); c.set(10, 12, maple[0]); c.set(11, 12, maple[0])
    c.hline(3, 12, 13, maple[0])
    c.set(3, 13, maple[1]); c.set(10, 13, maple[1])

    # Curved Silver Bottom Clasp / Twist-Lock Escutcheon (x=5..7, y=10..12)
    c.set(5, 10, steel[4]); c.set(6, 10, cw[5]);    c.set(7, 10, steel[3])
    c.set(5, 11, steel[5]); c.set(6, 11, steel[6]); c.set(7, 11, steel[2])
    c.set(6, 12, steel[4])

    return c.save("mc-ogv2-in-r10-home-school-bag.png")


# =============================================================================
# 4. mc-ogv2-in-r11-home-tatami-h.png (64x32, 4x2) - Horizontal 4x2 Tatami Pair
# =============================================================================
def _brocade_heri_color(u: int, v: int, lit_boost: int = 0) -> tuple[int, int, int, int]:
    """Calm traditional dark-indigo & deep forest-green silk brocade tatami-beri."""
    midori, navy, moss, straw = R["midori"], R["navy"], R["moss"], R["straw"]
    if v == 1 and (u % 4 == 1):
        return moss[3] if lit_boost >= 0 else straw[2]
    if (u + v) % 2 == 0:
        idx = max(1, min(3, 2 + lit_boost))
        return midori[idx]
    idx = max(1, min(3, 2 + (1 if lit_boost > 0 else 0)))
    return navy[idx]


def _igusa_weave_tone(along: int, across: int, sun_val: float) -> tuple[int, int, int, int]:
    """Strictly aligned (horizontal or vertical) fine low-contrast igusa rush weave.

    `along`: coordinate parallel to the rush reed length (x for horizontal tatami, y for vertical).
    `across`: coordinate perpendicular to reeds (y for horizontal tatami, x for vertical).
    Uses a non-monotonic Halton-like phase `[0, 3, 1, 4, 2]` so zero diagonal bands ever appear!
    """
    straw, moss = R["straw"], R["moss"]
    phase = (0, 3, 1, 4, 2)[across % 5]
    # Long 5px rush fiber segments running strictly along `along`, interrupted by subtle warp ticks
    seg = ((along + phase) // 5) % 2
    warp_tick = ((along + (across % 2) * 3) % 6 == 0)

    if sun_val < 0.30:
        # Subtle warm sunlit sheen in top-left third of mat
        if across % 2 == 0:
            return straw[5] if (seg == 0 and not warp_tick) else straw[4]
        return moss[5] if (seg == 1 and not warp_tick) else straw[4]

    if sun_val > 0.74:
        # Calm gently shaded olive-straw in bottom-right corner
        if across % 2 == 0:
            return straw[4] if (seg == 0 and not warp_tick) else moss[4]
        return straw[3] if warp_tick else (moss[4] if seg == 0 else straw[3])

    # Main tranquil warm olive-straw body (ultra-low contrast horizontal/vertical reed courses)
    if across % 2 == 0:
        if warp_tick:
            return moss[4]
        return straw[4] if seg == 0 else moss[5]
    if warp_tick:
        return straw[3]
    return moss[4] if seg == 0 else straw[4]


def gen_tatami_h() -> Path:
    W, H = 64, 32
    c = Canvas(W, H)
    straw, moss, midori = R["straw"], R["moss"], R["midori"]

    for x in range(2, 63):
        c.shadow(x, 31, inner=(x < 62))
    for y in range(2, 31):
        c.shadow(63, y, inner=False)

    # Two side-by-side mats: Left (x=1..31), Right (x=32..62), y=1..30
    for mat_idx, (x0, x1) in enumerate([(1, 31), (32, 62)]):
        for y in range(1, 31):
            for x in range(x0, x1 + 1):
                lx = x - x0
                mw = x1 - x0

                if y == 30:
                    if x in (1, 62) or lx == mw:
                        c.set(x, y, midori[0])
                    else:
                        c.set(x, y, midori[1] if lx < 20 else midori[0])
                    continue

                is_left_outer = (mat_idx == 0 and x == 1)
                is_right_outer = (mat_idx == 1 and x == 62)
                is_seam_left = (mat_idx == 0 and x == 31)
                is_seam_right = (mat_idx == 1 and x == 32)

                # Top & bottom brocade heri borders along horizontal long edges (y=1..3, y=27..29)
                if 1 <= y <= 3:
                    if y == 1:
                        c.set(x, y, midori[1] if x < 40 else midori[0])
                    elif is_left_outer or is_right_outer or is_seam_left:
                        c.set(x, y, midori[0] if not is_left_outer else midori[1])
                    elif is_seam_right:
                        c.set(x, y, midori[3])
                    else:
                        c.set(x, y, _brocade_heri_color(x, y - 1, lit_boost=(1 if x < 24 else 0)))
                    continue

                if 27 <= y <= 29:
                    if is_left_outer or is_right_outer or is_seam_left:
                        c.set(x, y, midori[0] if not is_left_outer else midori[1])
                    elif is_seam_right:
                        c.set(x, y, midori[3])
                    elif y == 29:
                        c.set(x, y, midori[3] if (x % 3 != 0) else _brocade_heri_color(x, 2, 1))
                    else:
                        c.set(x, y, _brocade_heri_color(x, y - 27, lit_boost=0))
                    continue

                # Woven igusa rush interior (y=4..26)
                if is_left_outer:
                    c.set(x, y, straw[2] if y < 18 else straw[1])
                    continue
                if mat_idx == 0 and x == 2:
                    c.set(x, y, straw[5] if y < 18 else straw[4])
                    continue
                if is_seam_left:
                    c.set(x, y, straw[1] if (y % 2 == 0) else moss[2])
                    continue
                if is_seam_right:
                    c.set(x, y, straw[5] if y < 20 else straw[4])
                    continue
                if mat_idx == 1 and x == 61:
                    c.set(x, y, moss[3])
                    continue
                if is_right_outer:
                    c.set(x, y, straw[1])
                    continue

                if y == 4:
                    c.set(x, y, moss[3] if (x % 3 != 0) else straw[3])
                    continue
                if y == 26:
                    c.set(x, y, straw[4] if (x % 3 != 0) else moss[4])
                    continue

                sun_val = (lx / 30.0) * 0.52 + ((y - 4) / 22.0) * 0.48
                c.set(x, y, _igusa_weave_tone(along=lx, across=y - 4, sun_val=sun_val))

    return c.save("mc-ogv2-in-r11-home-tatami-h.png")


# =============================================================================
# 5. mc-ogv2-in-r11-home-tatami-v.png (32x64, 2x4) - Vertical 2x4 Tatami Pair
# =============================================================================
def gen_tatami_v() -> Path:
    W, H = 32, 64
    c = Canvas(W, H)
    straw, moss, midori = R["straw"], R["moss"], R["midori"]

    for x in range(2, 31):
        c.shadow(x, 63, inner=(x < 30))
    for y in range(2, 63):
        c.shadow(31, y, inner=False)

    # Two front-to-back vertical mats: North (y=1..31), South (y=32..62), x=1..30
    for mat_idx, (y0, y1) in enumerate([(1, 31), (32, 62)]):
        for y in range(y0, y1 + 1):
            for x in range(1, 31):
                ly = y - y0

                if mat_idx == 1 and y == 62:
                    if x <= 3 or x >= 28:
                        c.set(x, y, midori[0])
                    else:
                        c.set(x, y, straw[1] if x < 20 else straw[0])
                    continue

                is_top_outer = (mat_idx == 0 and y == 1)
                is_seam_north = (mat_idx == 0 and y == 31)
                is_seam_south = (mat_idx == 1 and y == 32)

                # Left vertical brocade heri border (x=1..3)
                if 1 <= x <= 3:
                    if x == 1:
                        c.set(x, y, midori[1] if y < 40 else midori[0])
                    elif is_top_outer or is_seam_north:
                        c.set(x, y, midori[0] if is_seam_north else midori[1])
                    elif is_seam_south:
                        c.set(x, y, midori[3])
                    else:
                        c.set(x, y, _brocade_heri_color(y, x - 1, lit_boost=(1 if y < 24 else 0)))
                    continue

                # Right vertical brocade heri border (x=28..30)
                if 28 <= x <= 30:
                    if x == 30:
                        c.set(x, y, midori[0])
                    elif is_top_outer or is_seam_north:
                        c.set(x, y, midori[0])
                    elif is_seam_south:
                        c.set(x, y, midori[2])
                    else:
                        c.set(x, y, _brocade_heri_color(y, 30 - x, lit_boost=-1 if y > 44 else 0))
                    continue

                # Woven igusa rush interior (x=4..27)
                if is_top_outer:
                    c.set(x, y, straw[2] if x < 20 else straw[1])
                    continue
                if mat_idx == 0 and y == 2:
                    c.set(x, y, straw[5] if x < 20 else straw[4])
                    continue
                if is_seam_north:
                    c.set(x, y, straw[1] if (x % 2 == 0) else moss[2])
                    continue
                if is_seam_south:
                    c.set(x, y, straw[5] if x < 22 else straw[4])
                    continue
                if mat_idx == 1 and y == 61:
                    c.set(x, y, straw[5] if x < 18 else straw[4])
                    continue

                if x == 4:
                    c.set(x, y, moss[3] if (y % 3 != 0) else straw[3])
                    continue
                if x == 27:
                    c.set(x, y, straw[3] if (y % 3 != 0) else moss[3])
                    continue

                sun_val = ((x - 4) / 23.0) * 0.48 + (ly / 30.0) * 0.52
                c.set(x, y, _igusa_weave_tone(along=ly, across=x - 4, sun_val=sun_val))

    return c.save("mc-ogv2-in-r11-home-tatami-v.png")


# =============================================================================
# 6. mc-ogv2-in-r11-kinder-play-mat.png (48x32, 3x2) - Interlocking EVA Play Mat
# =============================================================================
def gen_kinder_play_mat() -> Path:
    W, H = 48, 32
    c = Canvas(W, H)

    blue, glass = R["blue"], R["glass"]
    cream, yel = R["cream"], R["yellow"]
    teal, grn, cw = R["teal"], R["green"], R["coolwhite"]
    pnk, red = R["pink"], R["red"]
    navy, white = R["navy"], R["white"]
    aka, kinari = R["aka"], R["kinari"]

    # 3x2 pastel tile palette specs:
    # (outline_dark, side_foam, seam_shade, base_pastel, lit_pastel, hi_bevel, motif_recess)
    tiles = {
        # Row 0: Sky, Butter-Cream, Mint
        (0, 0): (blue[2], blue[3], blue[4], blue[5], blue[5], glass[6], blue[4]),
        (1, 0): (yel[1], cream[3], yel[4], yel[5], cream[5], cream[6], yel[3]),
        (2, 0): (teal[1], teal[3], teal[4], teal[5], grn[5], cw[5], teal[3]),
        # Row 1: Coral, Lavender, Peach
        (0, 1): (pnk[1], red[3], pnk[3], pnk[4], pnk[5], pnk[5], pnk[2]),
        (1, 1): (navy[2], navy[4], navy[5], white[3], white[4], white[5], navy[4]),
        (2, 1): (aka[3], aka[5], aka[6], aka[7], kinari[5], kinari[5], aka[5]),
    }

    motifs: dict[tuple[int, int], list[str]] = {
        (0, 0): [  # Cute Star
            "..#..",
            ".###.",
            "#####",
            ".###.",
            ".#.#.",
        ],
        (1, 0): [  # Minimal rounded 'A'
            ".###.",
            "#...#",
            "#####",
            "#...#",
            "#...#",
        ],
        (2, 0): [  # Cute Heart
            ".#.#.",
            "#####",
            "#####",
            ".###.",
            "..#..",
        ],
        (0, 1): [  # Minimal rounded 'B'
            "####.",
            "#...#",
            "####.",
            "#...#",
            "####.",
        ],
        (1, 1): [  # Cute Flower / Blossom
            "..#..",
            ".#.#.",
            "##.##",
            ".#.#.",
            "..#..",
        ],
        (2, 1): [  # Minimal rounded 'C'
            ".###.",
            "#....",
            "#....",
            "#....",
            ".###.",
        ],
    }

    def owner_tile(x: int, y: int) -> tuple[int, int]:
        tc = 0 if x <= 15 else (1 if x <= 30 else 2)
        tr = 0 if y <= 14 else 1

        ry_local = (y - 1) % 14
        if x == 15 and ry_local in (2, 3, 10, 11):
            tc = 1
        elif x == 16 and ry_local in (6, 7):
            tc = 0

        if x == 30 and ry_local in (6, 7):
            tc = 2
        elif x == 31 and ry_local in (2, 3, 10, 11):
            tc = 1

        cx_local = (x - 1) % 15
        if y == 14 and cx_local in (3, 4, 11, 12) and x not in (15, 16, 30, 31):
            tr = 1
        elif y == 15 and cx_local in (7, 8) and x not in (15, 16, 30, 31):
            tr = 0

        return (tc, tr)

    def in_mat_top(x: int, y: int) -> bool:
        if not (1 <= x <= 45 and 1 <= y <= 28):
            return False
        if (x in (1, 45)) and (y in (1, 28)):
            return False
        return True

    # Soft floor contact shadow at bottom (y=31) & right (x=45..46, zero pinholes!)
    for x in range(2, 47):
        c.shadow(x, 31, inner=(3 <= x <= 45))
    c.shadow(45, 30, inner=True)
    for y in range(3, 31):
        c.shadow(46, y, inner=(y >= 29))

    grid_owner: dict[tuple[int, int], tuple[int, int]] = {}
    for y in range(1, 29):
        for x in range(1, 46):
            if in_mat_top(x, y):
                grid_owner[(x, y)] = owner_tile(x, y)

    for (x, y), tid in grid_owner.items():
        out_dk, side_foam, seam_sh, base_p, lit_p, hi_bev, motif_col = tiles[tid]
        tc, tr = tid
        cx0 = 1 + tc * 15
        cy0 = 1 + tr * 14

        up_out = (x, y - 1) not in grid_owner
        dn_out = (x, y + 1) not in grid_owner
        lf_out = (x - 1, y) not in grid_owner
        rt_out = (x + 1, y) not in grid_owner

        if up_out or lf_out:
            c.set(x, y, side_foam if (up_out and x < 38) else out_dk)
            continue
        if rt_out:
            c.set(x, y, out_dk)
            continue
        if dn_out:
            c.set(x, y, hi_bev if (x % 5 != 0) else base_p)
            continue

        seam_r = grid_owner.get((x + 1, y)) != tid
        seam_d = grid_owner.get((x, y + 1)) != tid
        seam_l = grid_owner.get((x - 1, y)) != tid
        seam_u = grid_owner.get((x, y - 1)) != tid

        inner_top_bevel = (y == 2 and tr == 0) or (x == 2 and tc == 0)

        if seam_r or seam_d:
            c.set(x, y, seam_sh)
            continue
        if seam_l or seam_u or inner_top_bevel:
            c.set(x, y, hi_bev)
            continue

        mx = x - (cx0 + 5)
        my = y - (cy0 + 4)
        grid5 = motifs[tid]
        if 0 <= mx < 5 and 0 <= my < 5 and grid5[my][mx] == "#":
            c.set(x, y, motif_col)
            continue
        if 1 <= mx <= 5 and 1 <= my <= 5 and 0 <= mx - 1 < 5 and 0 <= my - 1 < 5 and grid5[my - 1][mx - 1] == "#":
            if not (0 <= mx < 5 and 0 <= my < 5 and grid5[my][mx] == "#"):
                c.set(x, y, hi_bev)
                continue

        # Smooth matte cushioned EVA foam body with subtle 4-corner grip dots (zero diagonal stripes!)
        lx = x - cx0
        ly = y - cy0
        corner_dot = (lx in (3, 11) and ly in (3, 10))
        if corner_dot:
            c.set(x, y, seam_sh)
        elif lx + ly <= 7:
            c.set(x, y, lit_p)
        else:
            c.set(x, y, base_p)

    # 2px Cushioned 3/4 Front EVA Foam Thickness (y=29..30)
    for x in range(1, 46):
        tc = 0 if x <= 15 else (1 if x <= 30 else 2)
        out_dk, side_foam, _, _, _, _, _ = tiles[(tc, 1)]
        if x in (1, 45):
            c.set(x, 28, out_dk)
            c.set(x, 29, out_dk)
            continue
        if x in (15, 30):
            c.set(x, 29, out_dk)
            c.set(x, 30, out_dk)
        else:
            c.set(x, 29, side_foam)
            c.set(x, 30, out_dk)

    return c.save("mc-ogv2-in-r11-kinder-play-mat.png")


def main() -> None:
    generated = [
        gen_pond_a(),
        gen_cat_bed(),
        gen_school_bag(),
        gen_tatami_h(),
        gen_tatami_v(),
        gen_kinder_play_mat(),
    ]
    for p in generated:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
