#!/usr/bin/env python3
"""OGv2 Steampunk v3 Full-Spectrum Wave 03 (W03): Street Stalls, Café Terraces & Pub Vignette.

Pure 1-Pass procedural pixel-art generator locked to
`tiledata/steampunk-city/steampunk-fable-master.json` (`pv=0, av=0, pure_black=0`, zero text):
  1. sp-ogv2-v3-stall-flower-pavilion.png (48x48) - Victorian Botanical Flower-Seller Pavilion Stall
  2. sp-ogv2-v3-stall-pie-samovar.png     (48x48) - Crimson-Striped Hot Meat-Pie & Steam Samovar Hawker Cart
  3. sp-ogv2-v3-stall-antiquarian-books.png (48x48) - Royal-Navy Canopy Antiquarian Book, Map & Orrery Stall
  4. sp-ogv2-v3-tea-terrace-crimson.png   (32x32) - Octagonal Crimson-Parasol Victorian Café Table & Chairs
  5. sp-ogv2-v3-tea-terrace-emerald.png   (32x32) - Racing-Green & Marigold Parasol Tea Table with Samovar
  6. sp-ogv2-v3-pub-barrel-vignette.png   (32x32) - Victorian Taproom Standing Oak Barrel Table & Stools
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

PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v3-fullspectrum" / "pieces"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        ya = max(0, int(math.floor(cy - ry - 1)))
        yb = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        xa = max(0, int(math.floor(cx - rx - 1)))
        xb = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [p[1] for p in pts]
        ya = max(0, int(math.floor(min(ys))))
        yb = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ya, yb + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    self.px[x, y] = c


def draw_bouquet_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    ramp: list[Color],
    leaf_ramp: list[Color],
    *,
    spread: int = 3,
    seed: int = 0,
) -> None:
    """Sculpt an organic multi-pixel floral cluster with green calyx pockets (zero lollipop blobs)."""
    # Deep leaf cushion & stems underneath
    for dx, dy in [(-spread, 1), (spread, 1), (-spread + 1, 2), (spread - 1, 2), (0, 2)]:
        cv.dot(cx + dx, cy + dy, leaf_ramp[3 if dx > 0 else 6])
    cv.dot(cx - spread, cy, leaf_ramp[8])
    cv.dot(cx + spread, cy, leaf_ramp[4])

    # 4 overlapping 2x2 / 3-pixel flower heads across dark-pocket, mid, sunlit, specular
    heads = [
        (cx - 2, cy - 1, ramp[9], ramp[7], ramp[4]),
        (cx + 1, cy - 1, ramp[8], ramp[6], ramp[3]),
        (cx - 1, cy - 2, ramp[11], ramp[9], ramp[5]),
        (cx, cy, ramp[9], ramp[7], ramp[3]),
    ]
    for hx, hy, hi, mid, sh in heads:
        cv.dot(hx, hy, hi)
        cv.dot(hx + 1, hy, mid)
        cv.dot(hx, hy + 1, mid)
        cv.dot(hx + 1, hy + 1, sh)
    # Leaf tuck accents between flower heads
    if seed % 2 == 0:
        cv.dot(cx, cy - 1, leaf_ramp[9])
        cv.dot(cx - 2, cy + 1, leaf_ramp[7])
    else:
        cv.dot(cx + 2, cy - 2, leaf_ramp[8])
        cv.dot(cx + 1, cy + 1, leaf_ramp[5])


def draw_copper_bucket(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    flower_ramp: list[Color],
    accent_ramp: list[Color],
) -> None:
    """Draw a tapered 3/4 burnished-copper florist bucket overflowing with blooms."""
    cop = P["burnished_copper"]
    brs = P["gilded_brass"]
    ivy = P["english_ivy"]

    # Tapered bucket body (wider rim at y0, narrower base at y0+h-1)
    for dy in range(h):
        y = y0 + dy
        inset = 1 if dy >= (h * 2) // 3 else 0
        xl = x0 + inset
        xr = x0 + w - 1 - inset
        for x in range(xl, xr + 1):
            if x == xl or x == xr or dy == h - 1:
                cv.dot(x, y, cop[0] if x == xr or dy == h - 1 else cop[2])
            else:
                rel = (x - xl) / max(1, (xr - xl))
                if rel < 0.30:
                    c = cop[9] if dy < h // 2 else cop[8]
                elif rel < 0.52:
                    c = cop[11] if dy == 2 else cop[7]
                elif rel < 0.78:
                    c = cop[5]
                else:
                    c = cop[3]
                cv.dot(x, y, c)

    # Rolled silver-pewter top rim & mid hoop band
    slv = P["tarnished_silver"]
    cv.hline(x0, x0 + w - 1, y0, slv[10])
    cv.dot(x0 + 1, y0, slv[12])
    cv.dot(x0 + w - 1, y0, cop[1])
    mid_y = y0 + h // 2
    cv.hline(x0 + 1, x0 + w - 2, mid_y, slv[8])
    cv.dot(x0 + 2, mid_y, slv[11])

    # Overflowing organic bouquet crown above bucket rim
    bcx = x0 + w // 2
    draw_bouquet_cluster(cv, bcx, y0 - 2, flower_ramp, ivy, spread=w // 2, seed=x0)
    cv.dot(bcx - 2, y0 - 3, accent_ramp[10])
    cv.dot(bcx + 1, y0 - 2, accent_ramp[8])


# =============================================================================
# 1. sp-ogv2-v3-stall-flower-pavilion.png (48x48, 3x3 tiles)
# =============================================================================
def gen_stall_flower_pavilion() -> Canvas:
    cv = Canvas(48, 48)
    brg = P["british_racing_green"]
    cwh = P["coolwhite"]
    ivo = P["portland_ivory"]
    tek = P["teak_varnish"]
    wal = P["walnut_burl"]
    cop = P["burnished_copper"]
    slv = P["tarnished_silver"]
    vrd = P["verdigris_mint"]
    ivy = P["english_ivy"]
    ros = P["rose_petal"]
    lav = P["lavender_bloom"]
    emr = P["glazed_emerald"]
    cya = P["aether_cyan"]

    # 1) 2-Step Ground Contact Shadow (y=42..47)
    cv.ellipse(24.0, 45.0, 21.5, 2.6, P["pavement"][0])
    cv.ellipse(23.5, 44.8, 16.5, 1.8, P["asphalt"][0])

    # 2) Wrought-Copper Ridge Crest & 3/4 Pitched Scalloped Awning (y=1..19, ~36% top plane!)
    # Ridge bar (x=8..39, y=2..3) with scroll finials & central botanical trefoil
    cv.hline(9, 38, 3, cop[7])
    cv.hline(10, 25, 2, slv[10])
    cv.hline(26, 37, 2, cop[5])
    # Left & right wrought-copper scroll finials
    cv.dot(8, 2, slv[12])
    cv.dot(7, 3, cop[8])
    cv.dot(39, 2, slv[9])
    cv.dot(40, 3, cop[4])
    # Center botanical verdigris/silver crest (x=22..25, y=0..2)
    cv.vline(23, 0, 2, vrd[9])
    cv.vline(24, 1, 2, vrd[6])
    cv.dot(22, 1, slv[12])
    cv.dot(25, 1, slv[9])

    # Sloped 3/4 Canopy Top Plane (y=4..15): 9 perspective stripes flaring from x=8..39 to x=3..44
    n_stripes = 9
    for dy in range(12):
        y = 4 + dy
        t = dy / 11.0
        xl = int(round(8.0 - 5.0 * t))
        xr = int(round(39.0 + 5.0 * t))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl:
                cv.dot(x, y, brg[2] if dy < 6 else brg[0])
                continue
            if x == xr:
                cv.dot(x, y, brg[0])
                continue
            u = (x - xl) / span
            s_idx = min(n_stripes - 1, int(u * n_stripes))
            s_local = (u * n_stripes) - s_idx
            is_green = (s_idx % 2 == 0)

            # Sunlit top-left to shaded bottom-right cloth fold shading
            light_bias = (1.0 - t * 0.45) * (1.0 - u * 0.35)
            if is_green:
                if s_local < 0.14:
                    c = brg[2]
                elif light_bias > 0.62:
                    c = brg[8] if s_local < 0.55 else brg[7]
                elif light_bias > 0.40:
                    c = brg[6] if s_local < 0.6 else brg[5]
                else:
                    c = brg[4] if s_local < 0.6 else brg[3]
            else:
                if s_local < 0.14:
                    c = cwh[1]
                elif light_bias > 0.62:
                    c = cwh[5] if s_local < 0.55 else cwh[4]
                elif light_bias > 0.40:
                    c = cwh[4] if s_local < 0.6 else cwh[3]
                else:
                    c = cwh[2] if s_local < 0.6 else ivo[6]
            cv.dot(x, y, c)

    # Eaves crease line (y=15) & Scalloped Front Valance (x=3..44, y=15..19)
    eave_span = 44 - 3
    for i in range(n_stripes):
        sx0 = 3 + int(round(i * eave_span / n_stripes))
        sx1 = 3 + int(round((i + 1) * eave_span / n_stripes)) - 1
        if i == n_stripes - 1:
            sx1 = 44
        is_green = (i % 2 == 0)
        right_shade = 1 if i >= 5 else 0
        c_top = brg[5 - right_shade] if is_green else cwh[4 - right_shade]
        c_mid = brg[3 - right_shade] if is_green else cwh[3 - right_shade]
        c_out = brg[0] if is_green else ivo[2]

        cv.hline(sx0, sx1, 15, brg[2] if is_green else cwh[2])
        cv.hline(sx0, sx1, 16, c_top)
        cv.hline(sx0, sx1, 17, c_mid)
        # Rounded scallop bottom lobe at y=18..19 + verdigris/silver trim bead
        if sx1 - sx0 >= 2:
            cv.hline(sx0 + 1, sx1 - 1, 18, c_mid)
            cv.hline(sx0 + 1, sx1 - 1, 19, c_out)
            cv.dot(sx0, 18, c_out)
            cv.dot(sx1, 18, c_out)
            cv.dot((sx0 + sx1) // 2, 18, vrd[9 - right_shade])
        else:
            cv.hline(sx0, sx1, 18, c_out)

    # 3) Shaded Interior Backdrop & Wrought-Copper Pavilion Posts (y=19..43)
    cv.rect(7, 19, 40, 35, ivy[0])
    cv.hline(7, 40, 19, brg[0])  # deep under-canopy cast shadow
    cv.hline(7, 40, 20, wal[1])

    # Back shaded posts
    cv.vline(9, 20, 34, cop[2])
    cv.vline(38, 20, 34, cop[1])

    # Front fluted wrought-copper posts (left x=5..6, right x=41..42, y=18..43)
    for px, hi, sh in [(5, cop[9], cop[4]), (41, cop[7], cop[2])]:
        cv.vline(px, 18, 43, hi)
        cv.vline(px + 1, 18, 43, sh)
        cv.dot(px, 21, slv[11])
        cv.dot(px, 32, slv[9])
        cv.rect(px - 1, 42, px + 1, 43, cop[1])
        cv.dot(px, 42, slv[9])
    # Ornate copper scroll brackets under eaves
    cv.line(7, 22, 10, 19, cop[8])
    cv.dot(8, 21, vrd[8])
    cv.line(40, 22, 37, 19, cop[5])
    cv.dot(39, 21, vrd[6])

    # 4) Hanging Cool Botanical Glass Lantern on Right Bracket (x=42..46, y=19..28)
    cv.hline(42, 45, 20, cop[5])
    cv.dot(44, 21, slv[10])
    cv.hline(43, 46, 22, cop[7])
    cv.dot(44, 22, slv[12])
    cv.rect(43, 23, 45, 26, cya[9])
    cv.dot(44, 24, cwh[5])   # glowing arc-mantle core
    cv.dot(44, 25, cya[11])
    cv.vline(43, 23, 26, slv[8])
    cv.vline(46, 23, 26, cop[2])
    cv.hline(43, 45, 27, cop[3])
    cv.dot(44, 28, slv[7])

    # 5) Stepped Teak-Varnish Flower Stands & Multi-Pixel Organic Bouquets (x=8..39, y=21..43)
    # Tier 1 (Upper back shelf, y=24..27) + bouquets above (y=20..25)
    cv.hline(9, 38, 25, tek[8])
    cv.hline(9, 38, 26, tek[5])
    cv.hline(9, 38, 27, wal[0])
    # Lavender spikes (upper-left), crimson/pink roses (upper-center), aether-cyan hydrangeas (upper-right)
    for lx in (11, 13, 15):
        cv.vline(lx, 21, 24, ivy[5])
        cv.dot(lx, 20, lav[10])
        cv.dot(lx, 21, lav[8])
        cv.dot(lx + 1, 22, lav[6])
    draw_bouquet_cluster(cv, 22, 22, ros, ivy, spread=3, seed=1)
    draw_bouquet_cluster(cv, 27, 22, P["crimson_enamel"], ivy, spread=2, seed=2)
    draw_bouquet_cluster(cv, 34, 22, cya, ivy, spread=3, seed=3)

    # Tier 2 (Middle shelf + 3/4 florist wrapping counter, y=30..34)
    cv.poly([(8, 30), (39, 30), (40, 32), (7, 32)], tek[8])
    cv.hline(8, 24, 30, tek[10])
    cv.hline(7, 40, 33, tek[4])
    cv.hline(7, 40, 34, wal[0])
    # Middle tier terracotta pots & blooms: violets left, wrapping cone center, pink/emerald right
    cv.rect(10, 29, 13, 31, P["terracotta_ornament"][6])
    cv.dot(10, 29, P["terracotta_ornament"][9])
    draw_bouquet_cluster(cv, 12, 27, lav, ivy, spread=3, seed=4)
    draw_bouquet_cluster(cv, 18, 28, cya, ivy, spread=2, seed=5)

    # Florist linen paper wrap cone + silver shears on middle counter (x=22..29, y=29..32)
    cv.poly([(22, 31), (27, 29), (28, 31), (23, 32)], cwh[4])
    cv.dot(26, 29, ros[9])
    cv.dot(27, 30, lav[10])
    cv.hline(29, 31, 31, slv[11])  # miniature forged-silver garden shears

    cv.rect(33, 29, 36, 31, P["terracotta_ornament"][5])
    draw_bouquet_cluster(cv, 35, 27, ros, ivy, spread=3, seed=6)

    # Lower Paneled Teak Stall Apron (x=7..40, y=35..43)
    cv.rect(7, 35, 40, 42, tek[4])
    cv.hline(7, 40, 43, wal[0])
    for sx in range(9, 39, 4):
        cv.rect(sx, 36, sx + 2, 41, tek[6] if sx < 25 else tek[3])
        cv.vline(sx, 36, 41, tek[7] if sx < 25 else tek[5])
        cv.vline(sx + 3, 35, 42, wal[1])

    # 6) Trailing English-Ivy Vines Twining Left Post & Upper Beam
    ivy_pts = [
        (4, 19, 9), (5, 20, 7), (6, 21, 10), (4, 22, 8), (3, 23, 6),
        (5, 24, 10), (6, 25, 7), (4, 26, 9), (3, 27, 5), (5, 28, 8),
        (4, 30, 7), (5, 31, 5), (14, 19, 9), (15, 20, 11), (16, 19, 7),
        (29, 19, 8), (30, 20, 10), (31, 19, 6),
    ]
    for ix, iy, shade in ivy_pts:
        cv.dot(ix, iy, ivy[shade])
        cv.dot(ix + 1, iy + 1, ivy[max(2, shade - 4)])

    # 7) Foreground Burnished-Copper Flower Buckets & Watering Can (y=36..46)
    draw_copper_bucket(cv, 3, 38, 7, 8, flower_ramp=ros, accent_ramp=ivo)
    draw_copper_bucket(cv, 11, 39, 7, 7, flower_ramp=lav, accent_ramp=emr)
    draw_copper_bucket(cv, 34, 38, 7, 8, flower_ramp=cya, accent_ramp=ros)

    # Miniature burnished-copper florist watering can at front-center-right (x=25..31, y=40..45)
    cv.rect(26, 41, 29, 44, cop[6])
    cv.vline(26, 41, 44, cop[9])
    cv.hline(26, 29, 45, cop[0])
    cv.hline(27, 28, 40, slv[11])  # arched silver carry handle
    cv.line(29, 43, 32, 41, cop[8])  # long angled spout
    cv.dot(32, 40, vrd[9])  # verdigris rose sprinkler tip

    return cv


# =============================================================================
# 2. sp-ogv2-v3-stall-pie-samovar.png (48x48, 3x3 tiles)
# =============================================================================
def gen_stall_pie_samovar() -> Canvas:
    cv = Canvas(48, 48)
    crm = P["crimson_enamel"]
    cwh = P["coolwhite"]
    stn = P["stone"]
    ter = P["terracotta_ornament"]
    aka = P["aka"]
    slv = P["tarnished_silver"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    vel = P["burgundy_velvet"]
    ivo = P["portland_ivory"]
    soot = P["boiler_soot"]
    emb = P["furnace_ember"]
    gls = P["glass"]
    pew = P["pewter_zinc"]
    stl = P["steel"]

    # 1) 2-Step Ground Contact Shadow (y=42..47)
    cv.ellipse(24.0, 45.0, 21.0, 2.5, P["pavement"][0])
    cv.ellipse(23.5, 44.8, 15.5, 1.7, P["asphalt"][0])

    # 2) Russet-Copper Boiler Chimney & Curly White Steam Plumes (x=10..21, y=0..8)
    cv.rect(11, 3, 13, 8, ter[6])
    cv.vline(11, 3, 8, ter[9])
    cv.vline(13, 3, 8, aka[2])
    cv.hline(10, 14, 3, slv[10])
    cv.dot(11, 3, slv[12])
    # Curly white steam puffs drifting up-right from chimney
    steam_top = [
        (13, 1, ivo[10]), (14, 1, ivo[11]), (15, 0, ivo[11]), (16, 0, cwh[5]),
        (16, 1, ivo[9]), (17, 1, ivo[11]), (18, 1, cwh[4]),
        (19, 2, ivo[10]), (20, 2, ivo[8]),
    ]
    for sx, sy, sc in steam_top:
        cv.dot(sx, sy, sc)

    # 3) 3/4 Crimson-Enamel & Coolwhite Striped Canopy (y=5..18, ~30% visible top plane!)
    cv.hline(8, 39, 5, slv[9])
    cv.hline(8, 22, 5, slv[11])
    cv.dot(7, 5, slv[12])
    cv.dot(40, 5, slv[7])

    n_stripes = 8
    for dy in range(10):
        y = 6 + dy
        t = dy / 9.0
        xl = int(round(8.0 - 4.0 * t))
        xr = int(round(39.0 + 4.0 * t))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.dot(x, y, crm[0])
                continue
            u = (x - xl) / span
            s_idx = min(n_stripes - 1, int(u * n_stripes))
            s_local = (u * n_stripes) - s_idx
            is_crimson = (s_idx % 2 == 0)
            light = (1.0 - t * 0.42) * (1.0 - u * 0.32)
            if is_crimson:
                if s_local < 0.15:
                    c = crm[2]
                elif light > 0.62:
                    c = crm[9] if s_local < 0.55 else crm[8]
                elif light > 0.42:
                    c = crm[7] if s_local < 0.6 else crm[6]
                else:
                    c = crm[5] if s_local < 0.6 else crm[4]
            else:
                if s_local < 0.15:
                    c = cwh[1]
                elif light > 0.62:
                    c = cwh[5] if s_local < 0.55 else cwh[4]
                elif light > 0.42:
                    c = cwh[4] if s_local < 0.6 else cwh[3]
                else:
                    c = cwh[2] if s_local < 0.6 else ivo[6]
            cv.dot(x, y, c)

    # Scalloped front valance (x=4..43, y=15..18)
    v_span = 43 - 4
    for i in range(n_stripes):
        sx0 = 4 + int(round(i * v_span / n_stripes))
        sx1 = 4 + int(round((i + 1) * v_span / n_stripes)) - 1
        if i == n_stripes - 1:
            sx1 = 43
        is_crimson = (i % 2 == 0)
        sh = 1 if i >= 4 else 0
        c_mid = crm[6 - sh] if is_crimson else cwh[4 - sh]
        c_out = crm[0] if is_crimson else ivo[2]
        cv.hline(sx0, sx1, 16, c_mid)
        if sx1 - sx0 >= 2:
            cv.hline(sx0 + 1, sx1 - 1, 17, c_mid)
            cv.hline(sx0 + 1, sx1 - 1, 18, c_out)
            cv.dot(sx0, 17, c_out)
            cv.dot(sx1, 17, c_out)
            cv.dot((sx0 + sx1) // 2, 16, slv[11 - sh])
        else:
            cv.hline(sx0, sx1, 17, c_out)

    # Slender wrought-iron / steel canopy support poles (x=6, x=41, y=18..29)
    cv.vline(6, 18, 29, pew[9])
    cv.vline(7, 18, 29, pew[4])
    cv.vline(41, 18, 29, pew[7])
    cv.vline(42, 18, 29, pew[2])

    # 4) 3/4 Counter Top Plane (y=28..31) & Walnut/Burgundy Hawker Cart Body (y=32..39)
    # Visible 3/4 pale limestone & silver-rimmed counter deck
    cv.poly([(6, 28), (41, 28), (43, 31), (4, 31)], stn[5])
    cv.hline(6, 25, 28, stn[6])
    cv.hline(4, 43, 31, slv[9])
    cv.hline(4, 22, 31, slv[12])

    # Wooden push-handles on left (x=1..5, y=30..33)
    cv.line(1, 30, 5, 31, wal[8])
    cv.line(1, 31, 5, 32, wal[3])
    cv.dot(1, 30, slv[11])

    # Paneled walnut_burl & burgundy_velvet cart chassis (x=5..42, y=32..39, zero text!)
    cv.rect(5, 32, 42, 39, wal[4])
    cv.hline(5, 42, 32, wal[0])
    cv.hline(5, 42, 39, wal[0])
    # Left compartment: Glowing Red-Ember Firebox under the samovar! (x=8..19, y=33..38)
    cv.rect(8, 33, 19, 38, soot[1])
    cv.rect(9, 34, 18, 37, emb[5])
    cv.hline(10, 17, 35, emb[8])
    cv.hline(11, 16, 36, emb[9])
    cv.dot(13, 35, emb[10])
    # Vertical iron firebox grate bars over glowing embers
    for gx in (10, 12, 14, 16, 18):
        cv.vline(gx, 33, 38, soot[3])
    cv.hline(8, 19, 33, pew[7])

    # Right compartment: Burgundy-velvet decorative coffer with silver-pewter border (x=22..40, y=33..38)
    cv.rect(22, 33, 40, 38, vel[5])
    cv.hline(23, 39, 33, slv[10])
    cv.hline(23, 39, 38, pew[5])
    cv.vline(22, 33, 38, slv[9])
    cv.vline(40, 33, 38, pew[4])
    cv.vline(31, 33, 38, pew[7])
    cv.dot(26, 35, slv[12])
    cv.dot(35, 35, slv[11])

    # 5) Reddish-Russet Copper Samovar on Left Counter (x=8..18, y=18..30)
    # Pedestal foot
    cv.rect(10, 28, 16, 30, aka[4])
    cv.hline(10, 16, 30, ter[0])
    # Plump russet-copper urn body (x=9..17, y=20..28)
    for y in range(20, 28):
        bulge = 1 if 22 <= y <= 25 else 0
        xl = 9 - bulge
        xr = 17 + bulge
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.dot(x, y, ter[0] if x == xr else aka[2])
            else:
                rel = (x - xl) / max(1, xr - xl)
                if rel < 0.28:
                    cv.dot(x, y, ter[9])
                elif rel < 0.45:
                    cv.dot(x, y, ter[11] if 21 <= y <= 25 else ter[10])
                elif rel < 0.75:
                    cv.dot(x, y, aka[5])
                else:
                    cv.dot(x, y, aka[3])
    # Silver-pewter crown ring, pressure dial & front tea spigot
    cv.hline(9, 17, 19, slv[11])
    cv.hline(10, 16, 18, ter[8])
    cv.dot(11, 18, cwh[5])
    # Round white pressure gauge dial at center-top (x=12..14, y=21..23)
    cv.rect(12, 21, 14, 23, slv[10])
    cv.dot(13, 22, cwh[5])
    # Silver spigot tap on right side of urn + curly white steam wisps!
    cv.hline(18, 20, 25, slv[11])
    cv.dot(19, 24, cwh[5])
    cv.dot(20, 26, pew[8])
    for sx, sy, sc in [(16, 17, ivo[11]), (17, 16, cwh[5]), (18, 15, ivo[10]), (20, 22, ivo[11]), (21, 21, ivo[9])]:
        cv.dot(sx, sy, sc)

    # 6) Porcelain Teacups on Center Counter (x=19..25, y=26..30)
    for cx in (19, 23):
        cv.hline(cx, cx + 2, 29, cwh[3])      # saucer
        cv.rect(cx, 27, cx + 1, 28, cwh[5])   # cup body
        cv.dot(cx + 2, 27, P["cobalt_enamel"][7])  # blue willow accent
        cv.dot(cx, 26, ivo[9])                # wisp of hot tea steam

    # 7) Beveled Glass & Silver-Pewter Warming Cabinet Filled with Russet-Baked Pies (x=26..40, y=19..30)
    # 3/4 Glass & pewter top plane (y=19..21)
    cv.poly([(27, 19), (39, 19), (40, 21), (26, 21)], gls[4])
    cv.hline(27, 39, 19, slv[10])
    cv.hline(26, 40, 21, slv[12])
    cv.line(29, 20, 32, 19, gls[6])

    # Cabinet interior & 2 pewter shelves (x=26..40, y=22..30)
    cv.rect(26, 22, 40, 29, wal[2])
    cv.hline(27, 39, 25, pew[8])
    cv.hline(26, 40, 30, pew[7])
    cv.vline(26, 21, 30, slv[11])
    cv.vline(33, 21, 30, pew[8])  # central pewter mullion
    cv.vline(40, 21, 30, pew[4])

    # 6 Plump Russet-Crusted Meat Pies in pewter tins (3 on upper shelf, 3 on lower shelf)
    pie_slots = [(27, 23), (30, 23), (35, 23), (27, 27), (30, 27), (35, 27)]
    for px, py in pie_slots:
        cv.hline(px, px + 2, py + 1, pew[8])               # pie tin rim
        cv.hline(px, px + 2, py, tek[9])                   # russet-brown baked crust
        cv.dot(px + 1, py, P["oiled_leather"][11])         # crimped crust crown

    # Crisp diagonal glass highlights across front panes
    cv.line(27, 24, 29, 22, gls[6])
    cv.line(35, 28, 38, 25, gls[5])

    # 8) Wrought-Iron Spoked Market Cart Wheels & Iron Prop Leg (y=37..46)
    # Iron prop leg at rear-right
    cv.vline(40, 39, 44, soot[2])
    cv.hline(39, 41, 44, soot[0])

    # Two prominent foreground wrought-iron spoked wheels (cx=14, cy=41, r=5 and cx=32, cy=41, r=5)
    for wcx in (14, 32):
        r = 5
        # Wrought-iron & steel spokes first
        for step in range(-r + 1, r):
            cv.dot(wcx + step, 41, stl[5] if step < 0 else stl[3])
            cv.dot(wcx, 41 + step, stl[5] if step < 0 else stl[3])
        for d in range(-3, 4):
            cv.dot(wcx + d, 41 + d, pew[6])
            cv.dot(wcx + d, 41 - d, pew[7])
        # Iron tire & forged steel felloe ring
        for y in range(41 - r, 41 + r + 1):
            for x in range(wcx - r, wcx + r + 1):
                dist = math.hypot(x - wcx, y - 41)
                if 4.3 <= dist <= 5.4:
                    cv.dot(x, y, soot[5] if (x < wcx and y < 41) else soot[0])
                elif 3.4 <= dist < 4.3:
                    cv.dot(x, y, pew[9] if (x <= wcx and y <= 41) else soot[2])
        # Gleaming silver-steel axle hub
        cv.rect(wcx - 1, 40, wcx + 1, 42, pew[8])
        cv.dot(wcx - 1, 40, slv[12])
        cv.dot(wcx, 41, ter[9])

    return cv


# =============================================================================
# 3. sp-ogv2-v3-stall-antiquarian-books.png (48x48, 3x3 tiles)
# =============================================================================
def gen_stall_antiquarian_books() -> Canvas:
    cv = Canvas(48, 48)
    nav = P["royal_navy_cloth"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    cwh = P["coolwhite"]
    ivo = P["portland_ivory"]
    vrd = P["verdigris_mint"]
    cop = P["burnished_copper"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    par = P["parchment_linen"]
    crm = P["crimson_enamel"]
    emr = P["glazed_emerald"]
    cob = P["cobalt_enamel"]
    cya = P["aether_cyan"]
    lth = P["oiled_leather"]
    vel = P["burgundy_velvet"]

    # 1) 2-Step Ground Contact Shadow (y=42..47)
    cv.ellipse(24.0, 45.0, 21.5, 2.5, P["pavement"][0])
    cv.ellipse(23.5, 44.8, 16.5, 1.7, P["asphalt"][0])

    # 2) Royal-Navy Cloth & Silver-Trimmed 3/4 Sloped Canopy (y=1..18, ~35% top plane!)
    # Walnut & silver ridge beam + miniature astrolabe crest (x=8..39, y=1..3)
    cv.hline(8, 39, 3, wal[5])
    cv.hline(9, 38, 2, slv[10])
    cv.dot(8, 2, slv[12])
    cv.dot(39, 2, slv[8])
    # Silver & copper astrolabe ring finial at ridge center (x=22..25, y=0..2)
    cv.rect(22, 0, 25, 2, slv[11])
    cv.dot(23, 1, nav[4])
    cv.dot(24, 1, cwh[5])

    # Sloped Royal-Navy Cloth Roof with Silver-Braid Seam Ribs (y=4..15)
    n_gores = 6
    for dy in range(12):
        y = 4 + dy
        t = dy / 11.0
        xl = int(round(8.0 - 5.0 * t))
        xr = int(round(39.0 + 5.0 * t))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.dot(x, y, nav[0])
                continue
            u = (x - xl) / span
            g_pos = u * n_gores
            g_idx = min(n_gores - 1, int(g_pos))
            g_frac = g_pos - g_idx

            # Silver-braid seam ribs between royal-navy cloth gores
            if g_idx > 0 and g_frac < 0.11:
                cv.dot(x, y, cwh[4] if dy < 6 else slv[9])
                continue
            light = (1.0 - t * 0.40) * (1.0 - u * 0.38)
            if g_frac < 0.22:
                c = nav[3]
            elif light > 0.62:
                c = nav[8] if g_frac < 0.6 else nav[7]
            elif light > 0.40:
                c = nav[6] if g_frac < 0.6 else nav[5]
            else:
                c = nav[4] if g_frac < 0.6 else nav[3]
            cv.dot(x, y, c)

    # Silver-trimmed scalloped lambrequin valance (x=3..44, y=15..18)
    cv.hline(3, 44, 15, slv[10])
    cv.hline(3, 22, 15, cwh[4])
    l_span = 44 - 3
    for i in range(n_gores):
        sx0 = 3 + int(round(i * l_span / n_gores))
        sx1 = 3 + int(round((i + 1) * l_span / n_gores)) - 1
        if i == n_gores - 1:
            sx1 = 44
        sh = 1 if i >= 3 else 0
        cv.hline(sx0, sx1, 16, nav[5 - sh])
        cv.hline(sx0 + 1, sx1 - 1, 17, nav[3 - sh])
        cv.hline(sx0 + 1, sx1 - 1, 18, vrd[8 - sh])  # verdigris/silver tassel fringe
        cv.dot(sx0, 17, nav[0])
        cv.dot(sx1, 17, nav[0])
        cv.dot((sx0 + sx1) // 2, 17, slv[12 - sh])

    # 3) Carved Walnut-Burl Bookstall Frame & Back Bookcase (x=5..41, y=19..44)
    cv.rect(7, 19, 39, 34, wal[1])
    cv.hline(7, 39, 19, nav[0])

    # Turned walnut-burl corner posts (x=5..6 and x=39..40)
    for px, hi, sh in [(5, wal[7], wal[2]), (39, wal[5], wal[0])]:
        cv.vline(px, 18, 43, hi)
        cv.vline(px + 1, 18, 43, sh)
        cv.hline(px, px + 1, 21, slv[10])
        cv.hline(px, px + 1, 34, pew[8])

    # Upper Back Shelf Row of Leather-Bound Volumes (x=8..37, y=20..25)
    cv.hline(8, 37, 25, wal[6])
    upper_books = [
        (9, 2, 5, crm), (11, 2, 4, emr), (13, 3, 5, lth), (16, 2, 4, cob),
        (18, 2, 5, vel), (20, 2, 4, vrd), (22, 3, 5, emr), (25, 2, 4, crm),
        (27, 2, 5, cob), (29, 2, 4, lth), (31, 2, 5, P["plum_slate"]), (33, 3, 4, crm),
    ]
    for bx, bw, bh, bramp in upper_books:
        top_y = 25 - bh
        cv.hline(bx, bx + bw - 1, top_y, ivo[11])  # visible 3/4 page-block top!
        cv.rect(bx, top_y + 1, bx + bw - 1, 24, bramp[6])
        cv.vline(bx, top_y + 1, 24, bramp[8])
        if bx + bw - 1 > bx:
            cv.vline(bx + bw - 1, top_y + 1, 24, bramp[3])
        cv.dot(bx, top_y + 2, slv[12])  # silver-foil spine rib glint (zero text!)

    # 4) Slanted Carved Walnut-Burl Book-Trough (x=7..30, y=26..34) + Open Folio
    # Trough 3/4 walnut frame & slanted bed
    cv.poly([(7, 27), (30, 27), (31, 33), (6, 33)], wal[3])
    cv.hline(6, 31, 33, wal[7])
    cv.hline(6, 31, 34, wal[0])
    cv.vline(30, 27, 34, wal[5])  # trough divider wall

    # Packed colorful vertical & tilted leather-bound volumes in trough (x=8..29, y=26..32)
    trough_books = [
        (8, 2, 6, cob), (10, 2, 5, crm), (12, 2, 6, emr),
        (14, 2, 5, vel), (16, 2, 6, lth), (25, 2, 6, crm), (27, 2, 5, emr),
    ]
    for bx, bw, bh, bramp in trough_books:
        ty = 33 - bh
        cv.hline(bx, bx + bw - 1, ty, par[12])     # 3/4 white/cream top page edge
        cv.rect(bx, ty + 1, bx + bw - 1, 32, bramp[7])
        cv.vline(bx + bw - 1, ty + 1, 32, bramp[3])
        cv.dot(bx, ty + 2, slv[12])
        cv.dot(bx, ty + 4, pew[9])

    # Charming tilted leather tome leaning at x=28..30
    cv.line(28, 28, 29, 32, cob[8])
    cv.line(29, 28, 30, 32, cob[4])
    cv.dot(28, 27, par[12])

    # Open Illuminated Antiquarian Folio resting flat on front desk (x=18..24, y=28..33)
    cv.rect(18, 29, 24, 33, crm[4])                # crimson leather cover overhang
    cv.rect(18, 28, 20, 32, cwh[5])                # sunlit left linen page
    cv.rect(22, 28, 24, 32, ivo[10])               # shaded right linen page
    cv.vline(21, 28, 32, ivo[5])                   # center gutter crease
    cv.dot(19, 29, crm[8])                         # tiny rubricated initial block (zero text)
    cv.dot(19, 31, cob[7])
    cv.dot(23, 30, emr[9])                         # tiny emerald geometric diagram
    cv.vline(20, 32, 34, crm[8])                   # hanging crimson silk bookmark ribbon!

    # 5) Side Counter & Miniature Copper/Silver Celestial Globe / Orrery (x=31..40, y=22..34)
    cv.poly([(31, 31), (40, 31), (41, 33), (31, 33)], wal[7])
    cv.hline(31, 38, 31, tek[9])
    cv.hline(31, 41, 34, wal[0])

    # Celestial globe on turned silver/copper pedestal (center x=35, y=26)
    cv.hline(34, 37, 31, cop[8])
    cv.vline(35, 29, 31, slv[11])
    cv.vline(36, 29, 31, cop[5])
    # Cobalt & aether-cyan celestial sphere (x=33..37, y=24..28)
    cv.ellipse(35.0, 26.0, 2.3, 2.3, cob[6])
    cv.dot(34, 25, cya[9])
    cv.dot(35, 25, cya[11])
    cv.dot(36, 27, cob[3])
    # Curved forged-silver meridian ring & diagonal copper ecliptic band
    cv.line(33, 27, 37, 25, slv[12])
    cv.hline(34, 36, 23, slv[11])
    cv.vline(38, 24, 28, cop[9])
    cv.hline(34, 37, 29, cop[7])
    cv.dot(35, 22, cwh[5])  # finial star

    # 6) Lower Carved Walnut-Burl Wainscot & Stacked Atlas Folios (x=7..38, y=35..43)
    cv.rect(7, 35, 38, 42, wal[3])
    cv.hline(7, 38, 43, wal[0])
    # Left open cubby holding flat-stacked oversized atlases (x=9..18, y=36..41)
    cv.rect(9, 36, 18, 41, wal[1])
    cv.hline(10, 17, 38, emr[6])
    cv.hline(10, 17, 39, ivo[11])
    cv.hline(10, 17, 40, crm[6])
    cv.hline(10, 17, 41, ivo[9])
    # Right carved burl panel with silver keyhole escutcheon (x=21..36, y=36..41)
    cv.rect(21, 36, 36, 41, wal[5])
    cv.hline(22, 35, 36, wal[7])
    cv.hline(22, 35, 41, wal[1])
    cv.rect(28, 38, 29, 39, slv[11])

    # 7) Copper & Verdigris Umbrella Stand Bristling with Rolled Aether-Cyan Blueprints (x=37..45, y=31..45)
    # Rolled blueprints protruding at angles above rim (y=31..37)
    rolls = [
        (38, 32, 39, 37, cya[10], cya[5]),
        (40, 31, 41, 37, cya[11], cya[7]),
        (42, 33, 42, 37, cwh[5], ivo[8]),
        (43, 32, 44, 37, cya[9], cya[4]),
    ]
    for rx0, ry0, rx1, ry1, r_hi, r_sh in rolls:
        cv.line(rx0, ry0, rx1, ry1, r_hi)
        cv.line(rx0 + 1, ry0, rx1 + 1, ry1, r_sh)
        cv.dot(rx0, ry0, cya[1] if r_hi != cwh[5] else wal[2])  # hollow rolled scroll end!

    # Cylindrical burnished-copper & verdigris stand (x=38..44, y=37..45)
    for y in range(37, 46):
        for x in range(38, 45):
            if x == 38 or x == 44 or y == 45:
                cv.dot(x, y, cop[0] if x == 44 or y == 45 else cop[3])
            elif x == 39:
                cv.dot(x, y, cop[9])
            elif x == 40:
                cv.dot(x, y, cop[11])
            elif x <= 42:
                cv.dot(x, y, cop[7])
            else:
                cv.dot(x, y, vrd[5])
    cv.hline(38, 44, 37, slv[11])
    cv.hline(38, 44, 41, vrd[8])
    cv.dot(40, 41, cwh[5])

    return cv


def draw_octagonal_parasol(
    cv: Canvas,
    *,
    gore_a: list[Color],
    gore_b: list[Color],
    rib_color_hi: Color,
    rib_color_sh: Color,
    valance_trim: Color,
    finial_ramp: list[Color],
    striped_ribs: bool = False,
) -> None:
    """Sculpt a true 3/4 8-ribbed octagonal umbrella canopy (x=4..27, y=1..14)."""
    apex = (15.5, 5.0)
    # 8 vertices of a 3/4 foreshortened octagon (clockwise from front-right)
    verts: list[tuple[float, float]] = []
    for k in range(8):
        theta = (k + 0.5) * (math.pi / 4.0)
        vx = 15.5 + 11.4 * math.cos(theta)
        vy = 8.0 + 4.9 * math.sin(theta)
        verts.append((vx, vy))

    # Top-left lighting level for each of the 8 gores
    gore_light = [
        -1,  # k=0 (22.5..67.5): front-right (shaded)
        0,   # k=1 (67.5..112.5): front-center (mid-lit)
        1,   # k=2 (112.5..157.5): front-left (sunlit)
        2,   # k=3 (157.5..202.5): left-back (brightest sunlit!)
        2,   # k=4 (202.5..247.5): back-left (brightest sunlit!)
        1,   # k=5 (247.5..292.5): back-center (mid-lit)
        0,   # k=6 (292.5..337.5): back-right (mid-shaded)
        -2,  # k=7 (337.5..22.5): right-side (deepest shade)
    ]

    for k in range(8):
        v1 = verts[k]
        v2 = verts[(k + 1) % 8]
        ramp = gore_a if (k % 2 == 0) else gore_b
        lv = gore_light[k]
        base_idx = min(len(ramp) - 2, max(3, 7 + lv))
        cv.poly([apex, v1, v2], ramp[base_idx])
        # Subtle highlight near upper gore crown
        mid_v = ((v1[0] + v2[0]) * 0.5, (v1[1] + v2[1]) * 0.5)
        crown_pt = ((apex[0] + mid_v[0]) * 0.5, (apex[1] + mid_v[1]) * 0.5)
        cv.dot(int(round(crown_pt[0])), int(round(crown_pt[1])), ramp[min(len(ramp) - 1, base_idx + 2)])

    # Radiating 8 ribs + material-colored octagonal perimeter & scalloped front valance
    for k in range(8):
        vx, vy = int(round(verts[k][0])), int(round(verts[k][1]))
        nx, ny = int(round(verts[(k + 1) % 8][0])), int(round(verts[(k + 1) % 8][1]))
        rc = rib_color_hi if k in (2, 3, 4, 5) else rib_color_sh
        if striped_ribs or k in (0, 1, 2, 3, 7):
            cv.line(int(round(apex[0])), int(round(apex[1])), vx, vy, rc)

        # Back contour vs overhanging scalloped front valance (k=7, 0, 1, 2, 3)
        ramp = gore_a if (k % 2 == 0) else gore_b
        if k in (4, 5, 6):
            cv.line(vx, vy, nx, ny, ramp[2])
        else:
            cv.line(vx, vy, nx, ny, valance_trim)
            cv.line(vx, vy + 1, nx, ny + 1, ramp[0])
            mx, my = (vx + nx) // 2, (vy + ny) // 2
            cv.dot(mx, my + 1, valance_trim)
            cv.dot(mx, my + 2, ramp[0])
        # Gilded rib-tip bead on visible front/side vertices
        if vy >= 6:
            cv.dot(vx, vy + 1, rib_color_hi if vx < 18 else rib_color_sh)

    # Turned brass/copper spire finial at umbrella apex (x=14..17, y=1..5)
    cv.hline(14, 17, 5, finial_ramp[7])
    cv.rect(15, 2, 16, 4, finial_ramp[10])
    cv.dot(15, 1, finial_ramp[13 if len(finial_ramp) > 13 else 11])
    cv.dot(15, 3, finial_ramp[12 if len(finial_ramp) > 12 else 11])


# =============================================================================
# 4. sp-ogv2-v3-tea-terrace-crimson.png (32x32, 2x2 tiles)
# =============================================================================
def gen_tea_terrace_crimson() -> Canvas:
    cv = Canvas(32, 32)
    crm = P["crimson_enamel"]
    cwh = P["coolwhite"]
    ivo = P["portland_ivory"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    gun = P["gunmetal_blue"]
    wal = P["walnut_burl"]
    cob = P["cobalt_enamel"]

    # 1) Crisp 2-Step Elliptical Ground Contact Shadow (y=26..31)
    cv.ellipse(15.5, 28.5, 13.5, 2.4, P["pavement"][0])
    cv.ellipse(15.5, 28.5, 9.5, 1.6, P["asphalt"][0])

    # 2) Back Wrought-Iron Chair Scrolls & Table Pedestal (drawn before tabletop)
    # Central cast-iron & silver tripod pedestal under table (x=12..19, y=23..29)
    cv.vline(15, 14, 28, gun[4])
    cv.vline(16, 14, 28, gun[1])
    cv.line(15, 26, 12, 29, gun[5])
    cv.line(16, 26, 19, 29, gun[2])
    cv.hline(14, 17, 25, pew[8])
    cv.dot(15, 28, slv[11])

    # 3) 2 Delicate Scroll-Back Wrought-Iron Café Chairs (Left x=1..8, Right x=23..30)
    # Left chair (facing right-3/4, y=16..29)
    cv.vline(2, 16, 28, gun[6])
    cv.vline(1, 17, 22, gun[3])
    cv.hline(2, 4, 16, gun[8])
    cv.dot(3, 18, gun[7])   # delicate heart/scroll openwork backrest
    cv.dot(4, 19, gun[4])
    cv.vline(4, 17, 22, gun[5])
    # Plush crimson velvet round cushion (x=2..7, y=22..23)
    cv.hline(2, 7, 22, crm[8])
    cv.hline(2, 7, 23, crm[4])
    cv.dot(3, 22, crm[10])
    # Slender curved cabriole iron legs (y=24..29)
    cv.vline(2, 24, 28, gun[5])
    cv.vline(7, 24, 29, gun[4])
    cv.vline(5, 24, 27, gun[2])
    cv.hline(3, 6, 26, gun[3])

    # Right chair (facing left-3/4, y=16..29)
    cv.vline(29, 16, 28, gun[3])
    cv.vline(30, 17, 22, gun[1])
    cv.hline(27, 29, 16, gun[7])
    cv.dot(28, 18, gun[5])  # scroll openwork
    cv.dot(27, 19, gun[3])
    cv.vline(27, 17, 22, gun[5])
    # Plush crimson velvet round cushion (x=24..29, y=22..23)
    cv.hline(24, 29, 22, crm[7])
    cv.hline(24, 29, 23, crm[3])
    cv.dot(25, 22, crm[9])
    # Slender curved cabriole iron legs (y=24..29)
    cv.vline(24, 24, 29, gun[5])
    cv.vline(29, 24, 28, gun[2])
    cv.vline(26, 24, 27, gun[1])
    cv.hline(25, 28, 26, gun[3])

    # 4) Round Coolwhite Linen Lace-Draped Café Table (x=8..23, y=18..24)
    # Dark walnut table skirt peeking under scalloped lace
    cv.ellipse(15.5, 21.2, 7.2, 2.2, wal[2])
    # Visible 3/4 elliptical coolwhite linen lace tabletop (cx=15.5, cy=19.8, rx=7.4, ry=2.6)
    cv.ellipse(15.5, 19.8, 7.4, 2.6, cwh[3])
    cv.ellipse(14.8, 19.4, 5.6, 1.8, cwh[5])
    # Scalloped Victorian lace overhang points along front rim (y=22..24)
    for lx in (9, 12, 15, 18, 21):
        sh = 1 if lx >= 18 else 0
        cv.hline(lx, lx + 1, 22, cwh[4 - sh])
        cv.dot(lx, 23, cwh[3 - sh])
        cv.dot(lx + 1, 23, wal[1])  # filigree lace eyelet hole!
        cv.dot(lx, 24, ivo[5])

    # Central forged-silver umbrella pole rising from table center into parasol (x=15..16, y=13..19)
    cv.vline(15, 13, 19, slv[10])
    cv.vline(16, 13, 19, pew[5])

    # 5) Props on Tabletop: Porcelain Teapot (left) & Berry Cake Stand (right)
    # Porcelain teapot (x=10..13, y=16..19)
    cv.rect(11, 17, 13, 19, cwh[5])
    cv.vline(13, 17, 19, cwh[3])
    cv.dot(10, 18, cwh[4])          # curved spout
    cv.dot(12, 18, cob[7])          # blue floral motif
    cv.dot(12, 16, slv[12])         # silver lid knob

    # Tiered berry cake stand (x=18..21, y=16..20)
    cv.vline(19, 18, 20, pew[8])
    cv.hline(18, 21, 20, pew[6])
    cv.hline(18, 21, 18, cwh[4])    # silver/porcelain cake plate
    cv.hline(18, 20, 17, P["rose_petal"][9])  # rose-berry gateau slice
    cv.dot(18, 16, crm[9])          # bright red berry
    cv.dot(20, 16, cwh[5])

    # 6) True 3/4 8-Ribbed Octagonal Crimson & Coolwhite/Ivory Parasol Canopy (y=1..14)
    draw_octagonal_parasol(
        cv,
        gore_a=crm,
        gore_b=ivo,
        rib_color_hi=slv[11],
        rib_color_sh=crm[2],
        valance_trim=slv[10],
        finial_ramp=slv,
        striped_ribs=False,
    )

    return cv


# =============================================================================
# 5. sp-ogv2-v3-tea-terrace-emerald.png (32x32, 2x2 tiles)
# =============================================================================
def gen_tea_terrace_emerald() -> Canvas:
    cv = Canvas(32, 32)
    brg = P["british_racing_green"]
    emr = P["glazed_emerald"]
    vrd = P["verdigris_mint"]
    cop = P["burnished_copper"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    stl = P["steel"]
    cwh = P["coolwhite"]
    ivo = P["portland_ivory"]

    # 1) 2-Step Elliptical Ground Contact Shadow (y=26..31)
    cv.ellipse(15.5, 28.5, 13.5, 2.4, P["pavement"][0])
    cv.ellipse(15.5, 28.5, 9.5, 1.6, P["asphalt"][0])

    # 2) Turned Mahogany & Silver Tripod Pedestal (x=12..19, y=22..29)
    cv.vline(15, 22, 28, wal[6])
    cv.vline(16, 22, 28, wal[2])
    cv.line(15, 26, 12, 29, wal[5])
    cv.line(16, 26, 19, 29, wal[1])
    cv.hline(14, 17, 25, pew[8])
    cv.dot(12, 29, slv[10])
    cv.dot(19, 29, pew[6])

    # 3) 2 Wrought-Iron & Verdigris Lyre-Back Café Chairs (Left x=1..8, Right x=23..30)
    # Left chair (y=16..29)
    cv.vline(2, 16, 28, stl[4])
    cv.vline(1, 17, 22, stl[2])
    cv.hline(2, 4, 16, slv[11])       # gleaming silver crest rail!
    cv.vline(3, 17, 21, vrd[8])       # verdigris lyre splat
    cv.vline(4, 17, 22, stl[3])
    # Glazed-emerald upholstered round seat cushion (x=2..7, y=22..23)
    cv.hline(2, 7, 22, emr[9])
    cv.hline(2, 7, 23, brg[3])
    cv.dot(3, 22, vrd[10])
    # Wrought-iron legs with silver ferrules
    cv.vline(2, 24, 28, stl[4])
    cv.vline(7, 24, 29, stl[3])
    cv.vline(5, 24, 27, stl[1])
    cv.dot(2, 28, slv[10])
    cv.dot(7, 29, slv[9])

    # Right chair (y=16..29)
    cv.vline(29, 16, 28, stl[3])
    cv.vline(30, 17, 22, stl[1])
    cv.hline(27, 29, 16, slv[9])      # silver crest rail
    cv.vline(28, 17, 21, vrd[7])      # verdigris lyre splat
    cv.vline(27, 17, 22, stl[3])
    # Glazed-emerald upholstered round seat cushion (x=24..29, y=22..23)
    cv.hline(24, 29, 22, emr[8])
    cv.hline(24, 29, 23, brg[2])
    cv.dot(25, 22, vrd[9])
    # Wrought-iron legs with silver ferrules
    cv.vline(24, 24, 29, stl[4])
    cv.vline(29, 24, 28, stl[2])
    cv.vline(26, 24, 27, stl[1])
    cv.dot(24, 29, slv[9])
    cv.dot(29, 28, pew[7])

    # 4) Round Polished Walnut-Burl Tabletop with Coolwhite Linen Runner & Silver Rim (x=8..23, y=17..22)
    cv.ellipse(15.5, 20.6, 7.5, 2.5, pew[6])        # forged silver-pewter rim band
    cv.hline(9, 16, 22, slv[11])
    cv.ellipse(15.5, 19.6, 7.2, 2.4, wal[5])        # polished walnut top plane
    cv.ellipse(15.0, 19.4, 4.8, 1.5, cwh[4])        # crisp coolwhite tea-linen doily
    cv.hline(12, 16, 19, cwh[5])

    # Silver parasol pole behind samovar (x=15..16, y=13..16)
    cv.vline(15, 13, 16, slv[10])
    cv.vline(16, 13, 16, pew[5])

    # 5) Props on Tabletop: Steaming Burnished-Copper Tea Urn & Twin Porcelain Teacups
    # Miniature copper samovar urn at center (x=14..17, y=15..20)
    cv.hline(14, 17, 20, pew[8])
    cv.rect(14, 16, 17, 19, cop[6])
    cv.vline(14, 16, 19, cop[10])  # specular copper highlight
    cv.vline(17, 16, 19, cop[2])
    cv.hline(14, 17, 15, slv[11])  # silver lid crown
    cv.dot(13, 17, slv[10])        # left loop handle
    cv.dot(18, 17, pew[8])         # right loop handle
    # Curly steam dots rising from urn
    cv.dot(13, 14, ivo[11])
    cv.dot(14, 13, cwh[5])

    # Twin cobalt-trimmed porcelain teacups flanking the copper urn
    for cx in (10, 19):
        cv.hline(cx, cx + 2, 20, cwh[3])                  # porcelain saucer
        cv.hline(cx, cx + 1, 19, cwh[5])                  # porcelain cup
        cv.dot(cx + 2, 19, P["cobalt_enamel"][8])         # cobalt willow accent

    # 6) 8-Ribbed 3/4 Octagonal Parasol in Racing-Green, Glazed-Emerald & Verdigris Trim (y=1..14)
    draw_octagonal_parasol(
        cv,
        gore_a=brg,
        gore_b=emr,
        rib_color_hi=vrd[10],
        rib_color_sh=vrd[6],
        valance_trim=cwh[4],
        finial_ramp=cop,
        striped_ribs=True,
    )

    return cv


# =============================================================================
# 6. sp-ogv2-v3-pub-barrel-vignette.png (32x32, 2x2 tiles)
# =============================================================================
def gen_pub_barrel_vignette() -> Canvas:
    cv = Canvas(32, 32)
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    stl = P["steel"]
    slv = P["tarnished_silver"]
    cop = P["burnished_copper"]
    pew = P["pewter_zinc"]
    cwh = P["coolwhite"]
    ivo = P["portland_ivory"]
    cya = P["aether_cyan"]
    lth = P["oiled_leather"]
    vel = P["burgundy_velvet"]

    # 1) 2-Step Overlapping Ground Contact Shadows (Barrel + 2 Flanking Stools, y=25..31)
    cv.ellipse(15.5, 28.5, 9.0, 2.3, P["pavement"][0])
    cv.ellipse(5.0, 27.5, 4.8, 1.6, P["pavement"][0])
    cv.ellipse(26.0, 27.5, 4.8, 1.6, P["pavement"][0])
    cv.ellipse(15.5, 28.5, 6.8, 1.5, P["asphalt"][0])
    cv.ellipse(5.0, 27.5, 3.2, 1.0, P["asphalt"][0])
    cv.ellipse(26.0, 27.5, 3.2, 1.0, P["asphalt"][0])

    # 2) 2 Flanking Round Leather-Top Pub Stools (Left x=1..8, Right x=23..30, y=18..28)
    for sx_center, right_side in [(5, False), (26, True)]:
        sh = 1 if right_side else 0
        # Splayed turned walnut legs (left, center-front, right)
        cv.line(sx_center - 2, 21, sx_center - 3, 27, wal[6 - sh])
        cv.line(sx_center + 2, 21, sx_center + 3, 27, wal[2])
        cv.vline(sx_center, 21, 28, wal[4 - sh])
        # Circular wrought-iron / steel foot-ring stretcher at y=25
        cv.hline(sx_center - 2, sx_center + 2, 25, pew[7 - sh])
        cv.dot(sx_center - 1, 25, slv[11 - sh])
        # Plump 3/4 round leather-upholstered seat top (rx=3.8, ry=1.7 at y=19.5)
        cv.ellipse(float(sx_center), 20.2, 3.8, 1.5, vel[2])      # dark leather skirt + contour
        cv.ellipse(float(sx_center), 19.4, 3.6, 1.4, vel[6 - sh] if right_side else lth[8])
        cv.hline(sx_center - 2, sx_center, 19, vel[8] if right_side else lth[10])  # sunlit crown
        cv.dot(sx_center, 19, vel[4])                              # central tuft button!
        # Silver upholstery tacks around leather skirt
        for tx in (sx_center - 2, sx_center, sx_center + 2):
            cv.dot(tx, 21, slv[10 - sh])

    # 3) Plump Barrel-Shaded Standing Oak Cask Table (x=9..22, y=9..29)
    # Barrel stave bulge profile from y=12..28
    for y in range(12, 29):
        # Plump bilge bulge in middle rows (y=16..23 -> x=9..22, ends -> x=10..21)
        bulge = 1 if 16 <= y <= 23 else 0
        xl = 10 - bulge
        xr = 21 + bulge
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 28:
                cv.dot(x, y, wal[0] if (x == xr or y == 28) else wal[2])
                continue
            # Vertical oak stave joints & cylindrical barrel shading
            if x in (12, 15, 18):
                cv.dot(x, y, wal[2] if x < 16 else wal[1])
            elif x < 12:
                cv.dot(x, y, tek[7] if 15 <= y <= 22 else tek[6])
            elif x < 15:
                cv.dot(x, y, tek[9] if 15 <= y <= 21 else tek[8])
            elif x < 18:
                cv.dot(x, y, tek[6] if 15 <= y <= 21 else wal[6])
            else:
                cv.dot(x, y, wal[4] if x < 20 else wal[2])

    # Three curved 3/4 riveted wrought-iron / steel barrel hoops (dipping 1px in front center!)
    for hy, bulge in [(14, 0), (19, 1), (25, 0)]:
        xl = 10 - bulge
        xr = 21 + bulge
        for x in range(xl, xr + 1):
            dip = 1 if (xl + 3 <= x <= xr - 3) else 0
            yy = hy + dip
            if x == xl or x == xr:
                c = pew[2]
            elif x <= 12:
                c = pew[9]
            elif x <= 15:
                c = slv[11]
            elif x <= 18:
                c = pew[7]
            else:
                c = pew[4]
            cv.dot(x, yy, c)
            cv.dot(x, yy + 1, stl[2] if x > 15 else stl[3])
        # Rivet studs on hoop
        cv.dot(11, hy + 1, cwh[5])
        cv.dot(17, hy + 1, pew[10])

    # Burnished-copper bung-tap boss on front stave (x=15..16, y=22..23)
    cv.rect(15, 22, 16, 23, cop[7])
    cv.dot(15, 22, slv[11])

    # 4) Visible 3/4 Round Oak Barrel Tabletop (cx=15.5, cy=11.2, rx=6.2, ry=2.5)
    cv.ellipse(15.5, 11.5, 6.3, 2.5, wal[1])        # outer chine rim contour
    cv.ellipse(15.5, 11.2, 5.8, 2.2, wal[6])        # raised chine rim
    cv.ellipse(15.5, 11.2, 4.8, 1.7, tek[7])        # recessed oak barrel-head planks
    cv.hline(12, 16, 10, tek[9])                    # lantern reflection on tabletop!
    cv.hline(11, 19, 11, wal[4])                    # horizontal barrel-head plank seam

    # 5) Props on Tabletop: Cool Aether-Gas Lantern & 2 Foaming Pewter Steins (y=4..12)
    # Miniature cool glowing aether_cyan / copper table lantern at back-center (x=14..17, y=4..10)
    cv.hline(14, 17, 10, cop[4])                    # copper lantern base
    cv.rect(14, 6, 17, 9, cya[8])                   # etched cyan glass body
    cv.rect(15, 7, 16, 8, cya[10])
    cv.dot(15, 7, cwh[5])                           # incandescent gas mantle core!
    cv.hline(14, 17, 5, cop[8])                     # domed copper cap
    cv.hline(15, 16, 4, slv[11])                    # top ring handle

    # Left Foaming Pewter Tankard / Stein (x=9..13, y=6..12)
    cv.vline(9, 8, 10, pew[6])                      # D-handle on left
    cv.dot(10, 8, pew[8])
    cv.rect(10, 8, 13, 12, pew[6])                  # tapered pewter body
    cv.vline(11, 8, 11, pew[11])                    # crisp specular pewter glint
    cv.vline(13, 8, 11, cya[9])                     # cool lantern rim reflection!
    cv.hline(10, 13, 12, pew[1])                    # dark pewter base ring
    # Billowy coolwhite beer foam head + tiny foam drip
    cv.hline(10, 13, 7, cwh[4])
    cv.hline(11, 12, 6, cwh[5])
    cv.dot(10, 8, cwh[5])                           # foam drip over rim!

    # Right Foaming Pewter Tankard / Stein (x=18..22, y=7..12)
    cv.vline(22, 9, 11, pew[4])                     # D-handle on right
    cv.rect(18, 8, 21, 12, pew[5])                  # pewter body
    cv.vline(18, 8, 11, cya[9])                     # cool lantern glow on left edge!
    cv.vline(19, 8, 11, pew[10])                    # specular pewter highlight
    cv.vline(21, 8, 11, pew[2])
    cv.hline(18, 21, 12, pew[0])
    # Frothy coolwhite beer foam crown
    cv.hline(18, 21, 7, cwh[5])
    cv.hline(19, 20, 6, ivo[10])
    cv.dot(20, 8, cwh[5])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sp-ogv2-v3-stall-flower-pavilion.png", gen_stall_flower_pavilion),
        ("sp-ogv2-v3-stall-pie-samovar.png", gen_stall_pie_samovar),
        ("sp-ogv2-v3-stall-antiquarian-books.png", gen_stall_antiquarian_books),
        ("sp-ogv2-v3-tea-terrace-crimson.png", gen_tea_terrace_crimson),
        ("sp-ogv2-v3-tea-terrace-emerald.png", gen_tea_terrace_emerald),
        ("sp-ogv2-v3-pub-barrel-vignette.png", gen_pub_barrel_vignette),
    ]

    failed = False
    print(
        f"{'Sprite':<40} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6}  {'Status':<6}  {'SHA256'}"
    )
    print("-" * 150)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<40} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {status:<6}  {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
