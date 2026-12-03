#!/usr/bin/env python3
"""OGv2 Phase 6 W01: Post-Apocalyptic Wasteland 3/4 Buildings (6 pieces).

1-Pass procedural pixel architect locked to harness/object-gen-v2/palettes/fable-city.json
with strict binary alpha (0/255), zero #000000, zero English letters, and clear 3/4 roofs/decks.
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
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        k: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in v]
        for k, v in raw.items()
    }


R = _load_ramps()


def C(ramp: str, idx: int) -> RGBA:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


INK = C("ink", 0)
KURO = C("kuro", 0)


def hnoise(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.dot(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.dot(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, thick: int = 1) -> None:
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            if thick <= 1:
                self.dot(x0, y0, col)
            else:
                self.rect(x0 - thick // 2, y0 - thick // 2, x0 + (thick - 1) // 2, y0 + (thick - 1) // 2, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[int, int]], fill: RGBA, outline: RGBA | None = INK) -> None:
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs: list[float] = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[i])), int(round(xs[i + 1])), y, fill)
        if outline is not None:
            for i in range(len(pts)):
                self.line(pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1], outline)

    def ellipse(self, cx: int, cy: int, rx: int, ry: int, fill: RGBA, outline: RGBA | None = INK) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2
                if d <= 1.0:
                    self.dot(x, y, fill)
        if outline is not None:
            for a in range(0, 360, 2):
                rad = math.radians(a)
                self.dot(int(round(cx + rx * math.cos(rad))), int(round(cy + ry * math.sin(rad))), outline)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, hi: RGBA, sh: RGBA, out: RGBA = INK) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
        self.vline(x0 + 1, y0 + 1, y1 - 1, hi)
        self.hline(x0 + 1, x1 - 1, y1 - 1, sh)
        self.vline(x1 - 1, y0 + 1, y1 - 1, sh)
        self.hline(x0, x1, y0, out)
        self.hline(x0, x1, y1, out)
        self.vline(x0, y0, y1, out)
        self.vline(x1, y0, y1, out)

    def hazard(self, x0: int, y0: int, x1: int, y1: int, period: int = 6) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                band = ((x + y) // max(2, period // 2)) % 2
                col = C("yellow", 4 if y == y0 else 3) if band == 0 else C("kuro", 1 if y < y1 else 0)
                self.dot(x, y, col)

    def corrugated_roof(self, x0: int, y0: int, x1: int, y1: int, ramp: str, seed: int = 1) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rib = (x - x0) % 4
                idx = 4 if rib == 0 else (3 if rib in (1, 3) else 2)
                if y <= y0 + 2:
                    idx += 1
                elif y >= y1 - 2:
                    idx -= 1
                n = hnoise(x // 2, y // 2, seed)
                col = C("cha", 3 + (n & 1)) if n > 218 else (C("orange", 2) if n > 205 else C(ramp, idx))
                self.dot(x, y, col)
        mid = (y0 + y1) // 2
        self.hline(x0 + 1, x1 - 1, mid, C(ramp, 1))
        for x in range(x0 + 3, x1 - 2, 6):
            self.dot(x, mid - 1, C(ramp, 5))
        self.hline(x0, x1, y0, INK)
        self.hline(x0, x1, y1, INK)
        self.vline(x0, y0, y1, INK)
        self.vline(x1, y0, y1, INK)

    def sandbag(self, x: int, y: int, w: int = 9, h: int = 5, seed: int = 0) -> None:
        base = "straw" if (seed & 1) == 0 else "cream"
        self.rect(x + 1, y + 1, x + w - 2, y + h - 2, C(base, 3))
        self.hline(x + 2, x + w - 3, y + 1, C(base, 4))
        self.hline(x + 1, x + w - 2, y + h - 2, C("earth", 1))
        self.hline(x + 1, x + w - 2, y, INK)
        self.hline(x + 1, x + w - 2, y + h - 1, INK)
        self.vline(x, y + 1, y + h - 2, INK)
        self.vline(x + w - 1, y + 1, y + h - 2, INK)
        self.dot(x + w // 2, y + h // 2, C("earth", 0))

    def sandbag_wall(self, x0: int, y0: int, bags: int, rows: int, seed: int = 0) -> None:
        for r in range(rows):
            ry = y0 + r * 4
            off = 3 if (r % 2 == 1) else 0
            for b in range(bags):
                self.sandbag(x0 + off + b * 8, ry, 9, 5, seed + r * 7 + b)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, "PNG")
        return out


def build_vault_blastdoor() -> Path:
    cv = Canvas(96, 96)
    # 1. Subterranean Wasteland Earthen Hillock Roof (3/4 mound + turf/gravel)
    for y in range(5, 88):
        t = (y - 5) / 83.0
        half = int(43 * math.sin(min(1.0, t * 1.35) * math.pi * 0.5) + 3)
        half = min(45, half)
        for x in range(48 - half, 48 + half + 1):
            dx = abs(x - 48) / max(1, half)
            n = hnoise(x, y, 11)
            if y < 38 and dx < 0.72:
                idx = 4 if y < 18 else (3 if y < 28 else 2)
                col = C("moss", idx - 1) if n > 210 else (C("straw", 2) if n > 192 else C("earth", idx + (n & 1)))
            else:
                idx = 3 if y < 52 else (2 if y < 72 else 1)
                col = C("stone", idx) if n > 200 else C("soil", max(1, idx + (1 if x < 48 else 0)))
            cv.dot(x, y, col)
        cv.dot(48 - half, y, INK)
        cv.dot(48 + half, y, INK)
    cv.hline(34, 62, 5, INK)

    # 2. Reinforced 3/4 Concrete Bunker Roof Slab + Armored Air Vent
    cv.poly([(18, 16), (77, 16), (83, 42), (12, 42)], C("concrete", 3), INK)
    for y in range(18, 41):
        for x in range(16, 79):
            if cv.px[x, y] != INK:
                n = hnoise(x, y, 23)
                if y < 22:
                    cv.dot(x, y, C("concrete", 5 if n > 140 else 4))
                elif n > 225:
                    cv.dot(x, y, C("concrete", 2))
    cv.hline(16, 79, 29, C("concrete", 1))
    cv.vline(48, 17, 41, C("concrete", 1))
    # Armored air-vent turret on upper-left roof + exhaust hatch on upper-right
    cv.box(20, 9, 34, 26, C("steel", 3), C("steel", 5), C("steel", 1))
    cv.rect(22, 10, 32, 15, C("steel", 4))
    cv.hline(20, 34, 16, INK)
    for ly in (18, 20, 22, 24):
        cv.hline(23, 31, ly, KURO)
    cv.box(62, 18, 74, 29, C("steel", 2), C("steel", 4), C("steel", 0))
    cv.ellipse(68, 23, 3, 2, C("cha", 4), INK)

    # 3. Sloped Concrete Portal Buttresses & Recessed Vault Bay
    cv.poly([(12, 42), (83, 42), (86, 89), (9, 89)], C("concrete", 2), INK)
    cv.poly([(12, 42), (24, 48), (24, 90), (9, 89)], C("concrete", 3), INK)
    cv.poly([(83, 42), (71, 48), (71, 90), (86, 89)], C("concrete", 1), INK)
    cv.box(22, 44, 73, 91, C("kuro", 1), C("steel", 2), KURO)
    cv.hazard(24, 45, 71, 49, 6)
    cv.hazard(24, 87, 71, 91, 6)
    cv.hline(22, 73, 50, INK)
    cv.hline(22, 73, 86, INK)

    # 4. Massive Recessed Cogwheel Blast Door (dx=2..3 => x=32..63) + Stamped '07'
    cx, cy = 48, 68
    for a in range(0, 360, 45):
        rad = math.radians(a)
        tx, ty = int(round(cx + 17 * math.cos(rad))), int(round(cy + 17 * math.sin(rad)))
        cv.box(tx - 3, ty - 3, tx + 3, ty + 3, C("steel", 3), C("steel", 5), C("steel", 1))
    cv.ellipse(cx, cy, 15, 15, C("steel", 2), INK)
    cv.ellipse(cx, cy, 12, 12, C("steel", 3), C("steel", 0))
    cv.ellipse(cx, cy, 9, 9, C("steel", 2), C("steel", 4))
    # Hydraulic locking rams flanking blast door
    cv.box(25, 65, 34, 71, C("cha", 4), C("orange", 4), C("cha", 1))
    cv.box(61, 65, 70, 71, C("cha", 4), C("orange", 4), C("cha", 1))
    cv.rect(35, 67, 60, 69, C("steel", 1))
    # Stamped numerals '07' (strictly numeric, zero letters)
    zero = ["01110", "11011", "10001", "10001", "10001", "11011", "01110"]
    seven = ["11111", "11111", "00011", "00110", "01100", "01100", "01100"]
    for r, row in enumerate(zero):
        for c_i, ch in enumerate(row):
            if ch == "1":
                cv.dot(42 + c_i, 65 + r + 1, C("yellow", 1))
                cv.dot(42 + c_i, 65 + r, C("yellow", 4))
    for r, row in enumerate(seven):
        for c_i, ch in enumerate(row):
            if ch == "1":
                cv.dot(49 + c_i, 65 + r + 1, C("yellow", 1))
                cv.dot(49 + c_i, 65 + r, C("yellow", 4))
    # Heavy threshold apron
    cv.poly([(28, 91), (67, 91), (71, 94), (24, 94)], C("pavement", 2), INK)
    return cv.save("wl-ogv2-bld-vault-blastdoor.png")


def build_hydro_dome() -> Path:
    cv = Canvas(96, 80)
    cx = 48.0
    rx_base = 42.0
    rx_dome = 40.0

    # 1. Solid 3/4 Curved Reinforced Concrete & Rusted Steel Planter Retaining Base (zero void gap!)
    for x in range(6, 91):
        dx = x - cx
        if abs(dx) > rx_base:
            continue
        nx = dx / rx_base
        sq = math.sqrt(max(0.0, 1.0 - nx * nx))
        yt = int(round(47.0 + 11.0 * sq))
        yb = int(round(59.0 + 15.0 * sq))
        u = (nx + 1.0) * 0.5
        rib_b = abs(int(round(dx))) in (18, 30, 38)
        for y in range(yt, min(79, yb + 1)):
            if y == yb:
                col = INK
            elif y == yb - 1:
                col = C("asphalt", 1) if u < 0.6 else C("kuro", 1)
            elif y == yt:
                col = C("steel", 5) if u < 0.55 else C("steel", 2)
            elif y == yt + 1:
                col = C("cha", 5) if ((x // 3) % 2 == 0 and u < 0.72) else C("steel", 1)
            elif rib_b:
                col = C("steel", 4) if u < 0.5 else C("steel", 1)
            else:
                c_idx = 4 if u < 0.25 else (3 if u < 0.58 else (2 if u < 0.82 else 1))
                col = C("concrete", c_idx)
            cv.dot(x, y, col)

    # 2. 3D Spherical Geodesic Glass Dome + Curved Lush Hydroponic Crop Tiers + Warm Grow-Lamps
    #    Keep top corners (x<16 or x>=80 at y<16) strictly transparent so tile footprint stays identical (28 cells)!
    for x in range(8, 89):
        dx = x - cx
        if abs(dx) > rx_dome:
            continue
        nx = dx / rx_dome
        sq_x = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_d = 6.0 + 38.0 * (1.0 - sq_x)
        y_eq_d = 46.5 + 10.8 * sq_x
        for y in range(max(6, int(math.ceil(y_top_d))), int(math.floor(y_eq_d)) + 1):
            if y < 16 and (x < 16 or x >= 80):
                continue
            t_v = max(0.0, min(1.0, (y - y_top_d) / max(1.0, y_eq_d - y_top_d)))
            theta = t_v * (math.pi * 0.5)
            phi = math.asin(max(-1.0, min(1.0, nx)))
            sx_n = math.sin(theta) * math.sin(phi)
            sy_n = -math.cos(theta) * 0.78 + math.sin(theta) * math.cos(phi) * 0.34
            sz_n = math.sin(theta) * math.cos(phi) * 0.85 + math.cos(theta) * 0.48
            ndotl = max(0.0, min(1.0, (-0.56 * sx_n - 0.50 * sy_n + 0.66 * sz_n + 0.22) / 1.18))
            g_idx = 5 if ndotl > 0.78 else (4 if ndotl > 0.56 else (3 if ndotl > 0.36 else (2 if ndotl > 0.18 else 1)))
            cv.dot(x, y, C("glass", g_idx))

    # 3 Curved 3/4 Hydroponic Crop Planter Tiers inside the glass dome (following elliptical depth!)
    for base_y, half_w, seed_t in ((31, 25, 17), (39, 32, 31), (47, 36, 47)):
        for x in range(int(cx - half_w), int(cx + half_w) + 1):
            nx_t = (x - cx) / max(1.0, half_w)
            sag_c = int(round(4.5 * math.sqrt(max(0.0, 1.0 - nx_t * nx_t))))
            ty = base_y + sag_c
            # Galvanized hydroponic nutrient trough
            cv.dot(x, ty + 2, C("steel", 4 if nx_t < 0.2 else 2))
            cv.dot(x, ty + 3, C("steel", 2 if nx_t < 0.2 else 1))
            # Lush green foliage + occasional warm ripe tomato/pepper dots
            n = hnoise(x, base_y, seed_t)
            h_leaf = 3 + (n % 3)
            for ly in range(ty + 2 - h_leaf, ty + 2):
                if ly == ty + 2 - h_leaf and (n % 9 == 0):
                    cv.dot(x, ly, C("orange", 5) if (n & 1) else C("aka", 5))
                else:
                    f_i = 6 if (ly == ty + 2 - h_leaf and nx_t < 0.35) else (5 if (n & 1) else (4 if nx_t < 0.3 else 3))
                    cv.dot(x, ly, C("foliage", f_i))

    # Overhead warm amber grow-lamp bars & soft dithering glow
    for lx, ly0 in ((29, 20), (48, 17), (67, 21)):
        cv.vline(lx, ly0 - 5, ly0, C("steel", 2))
        cv.rect(lx - 4, ly0, lx + 4, ly0 + 1, C("orange", 4))
        cv.hline(lx - 3, lx + 3, ly0, C("yellow", 5))
        for gx in range(lx - 4, lx + 5):
            for gy in range(ly0 + 2, ly0 + 5):
                if (gx + gy) % 2 == 0:
                    cv.dot(gx, gy, C("yellow", 4 if gy == ly0 + 2 else 3))

    # 3. True 3/4 Curved Elliptical Geodesic Strut Lattice + Sphere-Conforming Salvage Facets (NO flat brown squares!)
    for x in range(8, 89):
        dx = x - cx
        if abs(dx) > rx_dome:
            continue
        nx = dx / rx_dome
        sq_x = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_d = 6.0 + 38.0 * (1.0 - sq_x)
        y_eq_d = 46.5 + 10.8 * sq_x
        y0_i = max(6, int(math.ceil(y_top_d)))
        y1_i = int(math.floor(y_eq_d))
        for y in range(y0_i, y1_i + 1):
            if y < 16 and (x < 16 or x >= 80):
                continue
            t_v = max(0.0, min(1.0, (y - y_top_d) / max(1.0, y_eq_d - y_top_d)))
            phi = math.asin(max(-1.0, min(1.0, nx)))
            u_lat = t_v * 3.0
            lat_i = int(math.floor(u_lat))
            f_lat = u_lat - lat_i
            u_lon = (phi / math.pi + 0.5) * 6.0
            f1 = (u_lon + u_lat * 0.62) % 1.0
            f2 = (u_lon - u_lat * 0.62) % 1.0
            is_ring = (lat_i > 0 and f_lat < 0.08) or (t_v > 0.95)
            is_strut = (f1 < 0.055 or f1 > 0.945) or (f2 < 0.055 or f2 > 0.945)
            is_strut_hi = ((0.055 <= f1 < 0.095) or (0.055 <= f2 < 0.095)) and (dx < 8 and t_v < 0.72)

            # Subtle triangular metal repair facet integrated INTO one geodesic triangle on upper-left & mid-right
            tri_a = int(math.floor(u_lon + u_lat * 0.62))
            tri_b = int(math.floor(u_lon - u_lat * 0.62))
            is_patch_l = (lat_i == 1 and tri_a == 2 and tri_b == 1 and f1 < 0.92 and f2 < 0.92)
            is_patch_r = (lat_i == 1 and tri_a == 5 and tri_b == 4 and f1 < 0.92 and f2 < 0.92)

            if y == y0_i or abs(dx) >= rx_dome - 1.0:
                cv.dot(x, y, INK)
            elif is_ring or is_strut:
                cv.dot(x, y, C("steel", 2 if (dx < 0 and t_v < 0.65) else 1))
            elif is_strut_hi:
                cv.dot(x, y, C("steel", 5))
            elif is_patch_l:
                cv.dot(x, y, C("cha", 5 if (x + y) % 4 != 0 else 4))
            elif is_patch_r:
                cv.dot(x, y, C("cha", 3 if (x + y) % 4 != 0 else 2))
            elif dx < -12 and -28 < dx and 0.22 < t_v < 0.48 and abs(f1 - 0.32) < 0.07:
                # Crisp diagonal glass specular glint on sunlit upper-left dome
                cv.dot(x, y, C("glass", 6))

    # 3/4 Elliptical Apex Ventilator Cupola Ring (`cx=48, y=4..11`, stays strictly inside x=35..61 so (0,0)/(5,0) stay clear!)
    cv.ellipse(48, 8, 12, 4, C("steel", 4), INK)
    cv.ellipse(48, 7, 7, 2, C("kuro", 1), C("steel", 2))
    cv.hline(43, 53, 5, C("cha", 5))

    # Left External Pressurized Nutrient Tank & Pipe Manifold (`x=3..14, y=47..68`)
    cv.box(3, 49, 13, 67, C("teal", 2), C("teal", 4), INK)
    cv.ellipse(8, 49, 5, 2, C("teal", 5), INK)
    cv.hline(4, 12, 56, C("steel", 4))
    cv.hline(4, 12, 62, C("steel", 3))
    cv.rect(13, 53, 16, 55, C("steel", 3))

    # 4. Protruding 3/4 Steel Airlock Vestibule & Double Greenhouse Door (`dx=2..3 => x=32..63`)
    cv.corrugated_roof(32, 44, 63, 53, "steel", 7)
    cv.box(33, 53, 62, 77, C("steel", 2), C("steel", 4), INK)
    cv.rect(38, 57, 57, 74, C("straw", 2))
    for y in range(58, 74):
        shade = 3 if (y % 3 == 0) else (1 if (y % 3 == 1) else 2)
        cv.hline(39, 56, y, C("moss", shade))
    cv.vline(47, 57, 74, INK)
    cv.vline(48, 57, 74, C("yellow", 3))
    cv.box(41, 60, 45, 65, C("glass", 4), C("glass", 6), C("glass", 1))
    cv.box(50, 60, 54, 65, C("glass", 4), C("glass", 6), C("glass", 1))
    cv.rect(45, 42, 50, 45, C("orange", 4))
    cv.hline(46, 49, 43, C("yellow", 5))
    cv.hazard(34, 75, 61, 77, 4)
    return cv.save("wl-ogv2-bld-hydro-dome.png")


def build_rust_gas_diner() -> Path:
    cv = Canvas(112, 80)
    # 1. Cracked Asphalt Forecourt Apron
    cv.poly([(6, 65), (107, 65), (109, 77), (4, 77)], C("asphalt", 2), INK)
    for y in range(66, 77):
        for x in range(7, 106):
            if hnoise(x, y, 41) > 220:
                cv.dot(x, y, C("asphalt", 4))

    # 2. Main Diner + Garage 3/4 Corrugated Roof & Canopy Wing
    cv.corrugated_roof(8, 19, 86, 42, "ibushi", 14)
    cv.corrugated_roof(78, 28, 108, 42, "steel", 29)
    # Rooftop swamp cooler + vent pipe
    cv.box(58, 12, 72, 23, C("steel", 3), C("steel", 5), C("steel", 1))
    for ly in (15, 17, 19):
        cv.hline(60, 70, ly, C("kuro", 1))
    cv.box(14, 10, 18, 21, C("cha", 3), C("cha", 5), C("cha", 1))

    # 3. Tilted Retro-Futuristic Googie Fin Spire + Starburst Orb (zero letters!)
    cv.poly([(22, 34), (36, 3), (42, 6), (34, 34)], C("teal", 3), INK)
    cv.poly([(26, 34), (38, 6), (41, 8), (33, 34)], C("cream", 4), INK)
    cv.line(18, 15, 47, 11, C("steel", 5), 2)
    cv.line(23, 8, 42, 19, C("steel", 4), 1)
    cv.ellipse(33, 13, 4, 4, C("orange", 4), INK)
    cv.ellipse(33, 13, 2, 2, C("yellow", 5), None)

    # 4. Weathered Teal/Rust Diner Walls & Doorway at dx=3 (x=48..63)
    cv.box(10, 42, 85, 67, C("teal", 2), C("teal", 4), C("teal", 0))
    for y in range(43, 67):
        for x in range(11, 85):
            n = hnoise(x, y, 52)
            if y > 61 or n > 222:
                cv.dot(x, y, C("cha", 3 if y > 63 else 4))
            elif n > 205:
                cv.dot(x, y, C("midori", 3))
    # Retro red/white checkerboard diner fascia band (pure pattern, zero letters)
    for y in (44, 45):
        for x in range(12, 84):
            cv.dot(x, y, C("white", 5) if ((x // 2 + y) % 2 == 0) else C("red", 3))
    cv.hline(11, 84, 46, C("steel", 5))
    # Panoramic diner booth windows (left & right of dx=3)
    for wx0, wx1 in ((14, 44), (66, 81)):
        cv.box(wx0, 49, wx1, 60, C("glass", 2), C("steel", 5), C("steel", 1))
        for x in range(wx0 + 2, wx1 - 1):
            cv.vline(x, 51, 58, C("glass", 4 if (x + wx0) % 7 < 2 else 2))
        cv.rect(wx0 + 3, 55, wx1 - 3, 58, C("orange", 3))
        cv.hline(wx0 + 4, wx1 - 4, 55, C("yellow", 4))
    # Central diner doorway at dx=3 (x=48..63)
    cv.box(49, 47, 62, 67, C("steel", 4), C("steel", 6), C("steel", 1))
    cv.rect(51, 49, 60, 66, C("kuro", 1))
    cv.box(52, 50, 59, 57, C("glass", 3), C("glass", 5), C("glass", 1))
    cv.rect(52, 59, 59, 65, C("teal", 3))
    cv.dot(58, 61, C("yellow", 4))
    cv.rect(48, 67, 63, 70, C("concrete", 4))

    # 5. Canopy Support Column & Rusted Fuel Pump Island (right forecourt)
    cv.box(102, 42, 105, 70, C("steel", 3), C("steel", 5), C("steel", 1))
    cv.box(73, 68, 107, 75, C("concrete", 3), C("concrete", 5), C("concrete", 1))
    cv.hazard(74, 72, 106, 74, 4)
    for px0, ramp in ((78, "red"), (91, "teal")):
        cv.ellipse(px0 + 3, 53, 3, 3, C("yellow", 4), INK)
        cv.box(px0, 56, px0 + 7, 70, C(ramp, 2), C(ramp, 4), C(ramp, 0))
        cv.rect(px0 + 2, 58, px0 + 5, 62, C("white", 5))
        cv.dot(px0 + 3, 60, INK)
        cv.dot(px0 + 4, 59, C("red", 3))
        cv.rect(px0 + 2, 64, px0 + 5, 68, C("cha", 3))
        cv.line(px0 + 7, 60, px0 + 9, 67, KURO)
        cv.line(px0 + 9, 67, px0 + 7, 69, KURO)
    return cv.save("wl-ogv2-bld-rust-gas-diner.png")


def build_scrap_clinic() -> Path:
    cv = Canvas(80, 80)
    # 1. 3/4 Ribbed Blue/Rust Shipping Container Roof (y=16..41)
    cv.corrugated_roof(6, 16, 73, 41, "blue", 63)
    for cx, cy in ((6, 16), (70, 16), (6, 38), (70, 38)):
        cv.box(cx, cy, cx + 3, cy + 3, C("steel", 3), C("steel", 5), C("steel", 1))
    # Rooftop angled photovoltaic solar panel (left) + elevated water drum (right)
    cv.poly([(11, 24), (15, 9), (38, 9), (34, 24)], C("navy", 2), INK)
    for sy in (13, 17, 21):
        cv.hline(14, 35, sy, C("glass", 4))
    for sx in (20, 26, 32):
        cv.line(sx, 10, sx - 2, 23, C("steel", 5))
    cv.box(52, 11, 67, 27, C("teal", 2), C("teal", 4), C("teal", 0))
    cv.ellipse(59, 11, 7, 3, C("teal", 4), INK)
    cv.hline(53, 66, 18, C("cha", 4))
    cv.vline(68, 22, 42, C("steel", 3))

    # 2. Ribbed Container Front Wall (y=41..72)
    cv.box(6, 41, 73, 72, C("blue", 2), C("blue", 4), C("blue", 0))
    for y in range(42, 72):
        for x in range(7, 73):
            rib = (x - 7) % 4
            idx = 3 if rib == 0 else (2 if rib in (1, 3) else 1)
            n = hnoise(x, y, 77)
            col = C("cha", 3) if (y > 66 or n > 226) else (C("orange", 2) if n > 214 else C("blue", idx))
            cv.dot(x, y, col)
    # Barred clinic window on left
    cv.box(11, 47, 27, 60, C("glass", 4), C("steel", 5), C("steel", 1))
    cv.rect(13, 49, 25, 58, C("glass", 5))
    for bx in (16, 20, 24):
        cv.vline(bx, 48, 59, C("steel", 1))
    cv.hline(12, 26, 53, C("steel", 1))

    # 3. White-and-Crimson Medical Cross Banner (pure '+' symbol, zero letters!)
    cv.box(51, 45, 69, 63, C("white", 5), C("white", 6), C("white", 2))
    cv.rect(58, 48, 62, 60, C("red", 3))
    cv.rect(54, 52, 66, 56, C("red", 3))
    cv.hline(58, 62, 48, C("red", 4))
    cv.hline(54, 66, 52, C("red", 4))

    # 4. Clinic Doorway at dx=2 (x=32..47) + Sandbag Barricades Flanking Entry
    cv.box(32, 45, 47, 72, C("steel", 3), C("steel", 5), C("steel", 0))
    cv.rect(34, 47, 45, 71, C("kuro", 1))
    cv.rect(35, 48, 44, 70, C("coolwhite", 2))
    cv.rect(38, 51, 41, 57, C("red", 3))
    cv.rect(36, 53, 43, 55, C("red", 3))
    cv.dot(43, 61, C("yellow", 4))
    cv.rect(36, 42, 43, 44, C("green", 4))
    cv.box(31, 72, 48, 76, C("steel", 2), C("steel", 4), C("steel", 0))
    cv.sandbag_wall(4, 64, 3, 3, 10)
    cv.sandbag_wall(49, 64, 3, 3, 25)
    return cv.save("wl-ogv2-bld-scrap-clinic.png")


def build_watchtower_sniper() -> Path:
    cv = Canvas(64, 112)
    # 1. Concrete Footings & Rusted Cross-Braced Steel-Girder Tower Legs (y=58..109)
    cv.box(7, 102, 17, 109, C("concrete", 3), C("concrete", 5), C("concrete", 1))
    cv.box(46, 102, 56, 109, C("concrete", 3), C("concrete", 5), C("concrete", 1))
    cv.box(15, 95, 23, 100, C("concrete", 2), C("concrete", 3), C("concrete", 0))
    cv.box(40, 95, 48, 100, C("concrete", 2), C("concrete", 3), C("concrete", 0))
    # Rear girders + X-bracing (darker for 3/4 depth)
    cv.line(19, 58, 18, 96, C("cha", 2), 2)
    cv.line(44, 58, 45, 96, C("cha", 2), 2)
    cv.line(19, 62, 45, 80, C("cha", 1), 1)
    cv.line(44, 62, 18, 80, C("cha", 1), 1)
    # Front heavy rusted steel girders + 2-tier X-braces
    for y0, y1 in ((62, 83), (83, 103)):
        cv.line(13, y0, 50, y1, C("cha", 3), 2)
        cv.line(50, y0, 13, y1, C("cha", 4), 2)
        cv.hline(12, 51, y0, C("steel", 2))
    cv.line(15, 58, 11, 103, INK, 3)
    cv.line(15, 58, 11, 103, C("cha", 4), 2)
    cv.line(48, 58, 52, 103, INK, 3)
    cv.line(48, 58, 52, 103, C("cha", 4), 2)
    # Central steel rung ladder leading up to deck hatch
    cv.vline(28, 56, 107, INK)
    cv.vline(29, 56, 107, C("steel", 4))
    cv.vline(34, 56, 107, C("steel", 4))
    cv.vline(35, 56, 107, INK)
    for ry in range(60, 106, 4):
        cv.hline(29, 34, ry, C("steel", 5))
        cv.hline(29, 34, ry + 1, INK)

    # 2. Elevated 3/4 Corrugated Lookout Deck + Sandbag Ring (y=36..62)
    cv.poly([(8, 38), (55, 38), (59, 52), (4, 52)], C("wood", 3), INK)
    for y in range(40, 51, 2):
        cv.hline(9, 54, y, C("wood", 4 if y < 45 else 2))
    cv.rect(26, 43, 37, 48, KURO)
    # Back & side sandbags + front sandbag parapet + scrap-metal deck skirt
    cv.sandbag_wall(8, 34, 5, 1, 3)
    cv.corrugated_roof(5, 53, 58, 62, "cha", 88)
    cv.sandbag_wall(5, 47, 6, 2, 17)
    # Canopy corner angle-iron posts
    for px in (9, 54):
        cv.vline(px, 24, 48, INK)
        cv.vline(px + 1, 24, 48, C("steel", 3))
    for px in (14, 49):
        cv.vline(px, 21, 38, C("steel", 1))

    # 3. Pivoting High-Power Searchlight on Right Deck Corner
    cv.vline(49, 41, 48, C("steel", 2))
    cv.box(43, 35, 56, 43, C("steel", 2), C("steel", 4), KURO)
    cv.ellipse(54, 39, 3, 4, C("yellow", 4), INK)
    cv.ellipse(54, 39, 2, 2, C("white", 6), None)

    # 4. Patched 3/4 Corrugated & Tarp Canopy Roof (y=5..26)
    cv.poly([(10, 5), (53, 5), (59, 22), (4, 22)], C("steel", 3), INK)
    cv.corrugated_roof(6, 7, 57, 23, "steel", 91)
    cv.poly([(32, 9), (50, 9), (52, 19), (34, 19)], C("straw", 3), INK)
    cv.hline(4, 59, 24, C("cha", 2))
    cv.hline(4, 59, 25, INK)
    return cv.save("wl-ogv2-bld-watchtower-sniper.png")


def build_water_purifier() -> Path:
    cv = Canvas(96, 96)
    # 1. Heavy Industrial Concrete Pad
    cv.poly([(6, 72), (90, 72), (93, 92), (3, 92)], C("concrete", 2), INK)

    # 2. Left 3/4 Riveted Cylindrical Settling Tank & Dome (x=7..45, y=6..76)
    cv.ellipse(26, 18, 19, 11, C("steel", 4), INK)
    cv.ellipse(26, 14, 13, 6, C("steel", 5), C("steel", 2))
    cv.ellipse(26, 10, 5, 2, C("cha", 4), INK)
    for y in range(18, 69):
        for x in range(7, 46):
            nx = (x - 26) / 19.0
            idx = 5 if -0.55 < nx < -0.15 else (4 if nx < 0.2 else (2 if nx < 0.65 else 1))
            n = hnoise(x, y, 99)
            col = C("cha", 3) if n > 226 else (C("orange", 2) if n > 216 else C("steel", idx))
            cv.dot(x, y, col)
        cv.dot(7, y, INK)
        cv.dot(45, y, INK)
    for by in (26, 42, 56):
        cv.hline(8, 44, by, C("steel", 1))
        for rx in range(10, 44, 4):
            cv.dot(rx, by - 1, C("steel", 5))
    cv.ellipse(26, 68, 19, 6, C("steel", 2), INK)
    for lx in (11, 24, 38):
        cv.box(lx, 69, lx + 4, 78, C("steel", 2), C("steel", 4), KURO)

    # 3. Upper-Right Glowing Cyan Clean-Water Cistern (3/4 open basin, x=50..90, y=12..54)
    cv.box(50, 25, 90, 53, C("concrete", 3), C("concrete", 5), C("concrete", 1))
    cv.ellipse(70, 25, 20, 11, C("concrete", 4), INK)
    cv.ellipse(70, 25, 17, 9, C("teal", 3), INK)
    cv.ellipse(70, 25, 13, 6, C("glass", 5), C("teal", 4))
    cv.ellipse(70, 25, 6, 3, C("glass", 6), C("white", 6))
    cv.box(66, 37, 74, 49, C("glass", 5), C("glass", 6), C("teal", 1))
    # Overhead transfer pipe between riveted tank & cyan cistern
    cv.rect(43, 21, 53, 25, C("steel", 4))
    cv.hline(43, 53, 21, INK)
    cv.hline(43, 53, 25, INK)

    # 4. Elevated Catwalk Railing Bridging Tank & Cistern
    cv.rect(14, 41, 86, 44, C("steel", 2))
    cv.hline(14, 86, 35, C("yellow", 4))
    cv.hline(14, 86, 38, C("yellow", 3))
    cv.hline(14, 86, 44, INK)
    for px in range(15, 87, 8):
        cv.vline(px, 35, 44, C("yellow", 2))

    # 5. Front-Right 3/4 Control Shack & Doorway in dx=2..3 (x=32..63)
    cv.corrugated_roof(31, 47, 88, 62, "tile", 44)
    cv.box(32, 62, 87, 90, C("concrete", 3), C("concrete", 4), C("concrete", 1))
    cv.hazard(34, 63, 61, 65, 4)
    # Control shack window with cyan/green purifier telemetry bars
    cv.box(65, 67, 83, 78, C("glass", 2), C("steel", 5), C("steel", 1))
    cv.rect(68, 70, 71, 76, C("teal", 4))
    cv.rect(73, 72, 76, 76, C("green", 4))
    cv.rect(78, 69, 80, 76, C("glass", 5))
    # Armored control doorway centered in dx=2..3 (x=37..58)
    cv.box(37, 66, 58, 90, C("steel", 3), C("steel", 5), C("steel", 0))
    cv.rect(39, 68, 56, 89, C("kuro", 1))
    cv.rect(40, 69, 55, 88, C("steel", 2))
    cv.vline(47, 69, 88, INK)
    cv.box(42, 72, 45, 77, C("glass", 5), C("glass", 6), C("teal", 1))
    cv.box(50, 72, 53, 77, C("glass", 5), C("glass", 6), C("teal", 1))

    # 6. Left-Front Pipe Manifold, Flanges & Valve Handwheels
    cv.rect(8, 76, 37, 80, C("steel", 3))
    cv.hline(8, 37, 76, INK)
    cv.hline(8, 37, 80, INK)
    cv.rect(12, 83, 37, 87, C("teal", 3))
    cv.hline(12, 37, 83, INK)
    cv.hline(12, 37, 87, INK)
    for vx in (15, 27):
        cv.rect(vx - 1, 67, vx + 2, 88, C("steel", 4))
        cv.ellipse(vx, 74, 4, 4, C("red", 3), INK)
        cv.dot(vx, 74, C("yellow", 4))
    return cv.save("wl-ogv2-bld-water-purifier.png")


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    paths = [
        build_vault_blastdoor(),
        build_hydro_dome(),
        build_rust_gas_diner(),
        build_scrap_clinic(),
        build_watchtower_sniper(),
        build_water_purifier(),
    ]
    failed = 0
    for p in paths:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{status} {p.name:34s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            failed += 1
    print(f"Summary: {len(paths) - failed}/{len(paths)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
