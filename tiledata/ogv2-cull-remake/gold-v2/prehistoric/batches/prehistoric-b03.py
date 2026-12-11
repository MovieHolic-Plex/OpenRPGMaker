#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for prehistoric-b03 (10 items).

Every sprite is individually hand-crafted in 3/4 top-down orthographic perspective
using locked colors from harness/object-gen-v2/palettes/prehistoric.json only.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b03_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yy < y2p) or (y2p <= yy < y1p):
                    xs.append(x1 + (yy - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. ph-fossil-rock (32x32) — 화석 박힌 바위(암모나이트)
# ---------------------------------------------------------------------------
def build_fossil_rock(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    st = P["stone"]
    pv = P["pavement"]
    kuro = P["kuro"]
    cr = P["cream"]
    yl = P["yellow"]
    sw = P["straw"]
    sl = P["soil"]
    fol = P["foliage"]
    ms = P["moss"]

    # Grounded contact shadow (asymmetric outcrop footprint)
    c.disc(16.5, 27.5, 13.0, 2.8, kuro[0])
    c.disc(22.0, 26.8, 7.5, 2.4, kuro[0])

    # Rugged, angular split-limestone outcrop silhouette (distinct 2-lobe rock formation, not an egg!)
    outcrop_outline = [
        (7, 8), (12, 4), (19, 4), (24, 7), (28, 12),
        (29, 18), (28, 25), (23, 27), (14, 28), (7, 26),
        (3, 23), (2, 17), (4, 12)
    ]
    c.poly(outcrop_outline, st[0])

    # Left smaller step-ledge boulder (x=3..10, y=13..25)
    c.poly([(3, 17), (5, 13), (10, 13), (10, 25), (7, 25), (4, 23)], st[2])
    # 3/4 top facet of left step ledge
    c.poly([(5, 13), (10, 12), (11, 15), (6, 16), (4, 15)], st[4])
    c.hline(6, 9, 13, st[5])
    c.hline(5, 9, 16, st[1])  # ledge under-lip shadow

    # Main cleaved fossil rock face (x=9..27, y=5..27)
    c.poly([
        (8, 8), (12, 5), (19, 5), (23, 8), (27, 13),
        (28, 18), (27, 24), (22, 26), (14, 27), (9, 25), (9, 14)
    ], st[2])

    # Shaded east/right vertical rock facet (x=22..28)
    c.poly([(23, 8), (27, 13), (28, 18), (27, 24), (23, 26), (22, 16)], pv[1])
    c.poly([(23, 8), (26, 12), (24, 15), (21, 12)], st[3])

    # Broad 3/4 sunlit top plateau of main boulder (y=5..12, 7px deep flat top plane!)
    c.poly([(8, 8), (12, 5), (19, 5), (23, 8), (21, 12), (14, 12), (9, 11)], st[4])
    c.poly([(10, 7), (13, 5), (18, 5), (20, 8), (16, 10), (11, 9)], st[5])
    c.hline(13, 17, 6, st[6])
    c.hline(11, 15, 7, st[6])
    # Crisp front ridge highlight + 1px under-ledge shadow
    c.line(9, 11, 14, 12, st[5])
    c.line(14, 12, 21, 12, st[4])
    c.line(9, 12, 14, 13, st[1])
    c.line(14, 13, 21, 13, st[0])

    # Exposed warm sedimentary matrix cavity on the cleaved south rock face (x=10..23, y=14..26)
    c.poly([
        (11, 15), (15, 13), (20, 14), (23, 17),
        (23, 23), (19, 26), (14, 26), (11, 23), (10, 19)
    ], sl[1])
    c.disc(16.5, 20.0, 5.6, 5.2, sl[2])

    # Hand-pixelled 11x11 Coiled Ammonite Shell (top-left at x=11, y=15 -> x=21, y=25)
    # Every whorl, spiral suture groove, and curved chamber rib is placed pixel-exact!
    # Legend: '.'=matrix, 'D'=sl[0] dark groove/shadow, 's'=sw[2] shaded shell,
    #         'm'=yl[3] mid shell, 'b'=yl[4] bright rib, 'H'=cr[5] crest highlight
    ammonite_grid = [
        "...bHmHb...",
        "..HmsDsmH..",
        ".bmsDDDsHb.",
        "HmsD.bH.Dsb",
        "msD.HmDH.Dm",
        "HsD.bDDm.Ds",
        "msD..bsD.Dm",
        ".bsDDDDDsm.",
        ".HmsbbbmsD.",
        "..DsHmHsDD.",
        "...DDDDD...",
    ]
    pal_map = {
        "D": sl[0],
        "s": sw[2],
        "m": yl[3],
        "b": yl[4],
        "H": cr[5],
    }
    for dy, row in enumerate(ammonite_grid):
        for dx, ch in enumerate(row):
            if ch in pal_map:
                c.set(11 + dx, 15 + dy, pal_map[ch])
    # Refine spiral continuity: connect outer whorl (bottom-right aperture) smoothly into inner coil!
    # Outer whorl sweeps: bottom-right aperture (20,22)->top (16,15)->left (11,20)->bottom (16,23)->right-inner (19,19)->top-inner (16,18)->center (16,20)
    spiral_pixels = [
        # Outer suture groove tracing 1.75 clean turns inward (zero spokes!)
        (19, 22, sl[0]), (18, 22, sl[0]), (16, 22, sl[0]), (14, 21, sl[0]),
        (14, 19, sl[0]), (15, 17, sl[0]), (17, 17, sl[0]), (18, 18, sl[0]),
        (18, 20, sl[0]), (17, 20, sl[0]), (16, 20, sl[0]),
        # Inner coil bright shell whorl wrapping inside the suture
        (15, 18, cr[5]), (16, 18, yl[4]), (17, 18, cr[5]),
        (17, 19, yl[4]), (15, 19, yl[4]), (15, 20, yl[3]), (16, 21, yl[4]), (17, 21, sw[2]),
        # Wide flaring aperture mouth on lower-right of outer whorl
        (20, 21, yl[4]), (21, 20, cr[5]), (20, 22, sw[2]), (21, 21, sl[0]),
        # Subtle radial rib notches along outer coil (alternating bright rib / mid valley, never cutting dark spokes)
        (16, 15, yl[3]), (13, 16, yl[3]), (11, 19, yl[3]), (12, 22, sw[2]),
        (15, 23, yl[3]), (18, 23, sw[2]), (21, 18, yl[3]), (19, 16, yl[3]),
    ]
    for px, py, col in spiral_pixels:
        c.set(px, py, col)

    # Chiseled diagonal rock crack & secondary tiny shell imprint on right shoulder
    c.line(18, 7, 20, 10, st[3])
    c.line(25, 16, 26, 20, st[0])
    c.set(24, 11, sw[4])
    c.set(25, 11, sw[3])

    # Lush emerald moss pads tucked into boulder clefts & damp base
    for px, py, col in [
        (8, 11, fol[3]), (9, 10, fol[5]), (10, 11, fol[4]),
        (7, 24, fol[2]), (8, 24, fol[4]), (9, 25, fol[3]), (10, 26, fol[2]),
        (24, 24, fol[2]), (25, 23, fol[4]), (25, 24, ms[3]), (26, 24, fol[1]),
    ]:
        c.set(px, py, col)

    # Small broken limestone chips on ground
    c.hline(4, 5, 26, st[3])
    c.set(5, 27, st[1])
    c.set(28, 26, st[3])

    return c


# ---------------------------------------------------------------------------
# 2. ph-fur-bed (32x32) — 털 잠자리(고사리 단 위 털가죽 두 겹 + 가죽 베개)
# ---------------------------------------------------------------------------
def build_fur_bed(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    fol = P["foliage"]
    gr = P["green"]
    wd = P["wood"]
    dw = P["darkwood"]
    cha = P["cha"]
    cr = P["cream"]
    cd = P["cedar"]
    yl = P["yellow"]
    sw = P["straw"]

    # Ground contact shadow beneath wide fern-and-fur pallet
    c.poly([(4, 27), (29, 27), (30, 29), (5, 29)], kuro[0])
    c.hline(6, 28, 30, kuro[0])

    # 1) Thick bundled fern-frond mattress base (wide organic pallet x=2..29, y=8..28)
    c.poly([
        (5, 8), (26, 8), (29, 12), (30, 24),
        (27, 28), (5, 28), (2, 24), (3, 12)
    ], fol[0])

    # Sculpted pinnate fern fronds fanning out around left, right, and 5px front mattress wall!
    for y in range(22, 28):
        for x in range(4, 28):
            col = fol[1] if y >= 26 else (fol[2] if (x // 2 + y) % 2 == 0 else fol[3])
            c.set(x, y, col)

    # Distinct diagonal fern frond sprays around perimeter
    fern_sprays = [
        # Left fronds
        [(4, 12), (1, 10)], [(4, 16), (1, 15)], [(4, 20), (1, 21)], [(5, 24), (2, 26)],
        # Right fronds
        [(27, 12), (30, 10)], [(27, 16), (30, 15)], [(27, 20), (30, 21)], [(26, 24), (29, 26)],
        # Front overhanging fern blades
        [(7, 25), (6, 28)], [(12, 25), (11, 28)], [(17, 25), (17, 28)],
        [(22, 25), (23, 28)], [(25, 25), (26, 28)],
    ]
    for (x0, y0), (x1, y1) in fern_sprays:
        c.line(x0, y0, x1, y1, fol[4])
        c.set(x1, y1, gr[4] if y1 < 25 else fol[3])
        c.set(x1, min(30, y1 + 1), fol[1])

    # Tied straw/vine binding cord peeking at front corners of fern bundle
    c.line(5, 24, 7, 27, sw[3])
    c.line(26, 24, 24, 27, sw[2])

    # 2) First pelt layer: wide shaggy dark-brown bear/bison pelt with splayed leg flaps!
    bear_pelt = [
        (5, 9), (26, 9), (28, 13), (26, 18), (29, 23), (26, 25),
        (22, 23), (16, 25), (9, 23), (6, 25), (3, 23), (5, 18), (4, 13)
    ]
    c.poly(bear_pelt, dw[1])
    bear_fill = [
        (6, 10), (25, 10), (27, 13), (25, 18), (28, 22), (26, 24),
        (22, 22), (16, 24), (9, 22), (6, 24), (4, 22), (6, 18), (5, 13)
    ]
    c.poly(bear_fill, wd[2])
    # Shaggy dark bear fur highlights on left shoulder & splayed paws
    for px, py, col in [
        (5, 13, wd[4]), (6, 14, wd[4]), (5, 21, wd[4]), (5, 22, wd[3]),
        (26, 13, wd[3]), (27, 22, wd[3]), (15, 23, wd[3]), (16, 23, wd[3]),
    ]:
        c.set(px, py, col)

    # 3) Second pelt layer: asymmetrically draped golden-ochre spotted deer/sabretooth fur blanket!
    # Draped diagonally/organically with four natural leg corners so it NEVER looks like a jar!
    tan_pelt = [
        (7, 10), (24, 11), (26, 15), (24, 18), (25, 22),
        (21, 23), (17, 21), (12, 23), (8, 22), (9, 18), (6, 15)
    ]
    c.poly(tan_pelt, cha[3])
    tan_inner = [
        (8, 11), (23, 12), (25, 15), (23, 18), (24, 21),
        (21, 22), (17, 20), (12, 22), (9, 21), (10, 18), (7, 15)
    ]
    c.poly(tan_inner, cha[5])
    # Soft natural upper-left fur sheen (no harsh horizontal white bar!)
    c.poly([(8, 12), (18, 12), (19, 16), (14, 18), (8, 16)], cha[6])
    c.poly([(10, 13), (15, 13), (15, 15), (10, 15)], cha[7])
    # Pale cream belly-fur trim along scalloped edges
    for px, py in [(8, 15), (9, 20), (11, 21), (21, 21), (23, 20), (24, 15)]:
        c.set(px, py, cr[4])
    # Dappled prehistoric pelt spots
    for px, py, col in [
        (12, 14, cha[4]), (13, 15, cha[3]),
        (17, 14, cha[3]), (18, 15, cha[4]),
        (21, 15, cha[3]), (21, 16, cha[4]),
        (14, 18, cha[3]), (15, 18, cha[4]),
        (19, 18, cha[3]), (20, 19, cha[4]),
    ]:
        c.set(px, py, col)

    # 4) Plump stitched hide & fur pillow resting softly on head of bed (x=8..23, y=4..10)
    # Soft contact shadow cast onto fur blanket (1px warm dark brown, not a deep jar neck!)
    c.hline(9, 22, 11, wd[1])
    # Pillow body (rounded 3/4 bolster with cinched hide corners)
    c.poly([(9, 4), (22, 4), (24, 6), (24, 9), (22, 10), (9, 10), (7, 9), (7, 6)], wd[1])
    # 3/4 pillow top plane (y=5..7)
    c.hline(9, 22, 5, cd[6])
    c.hline(8, 23, 6, cd[5])
    c.hline(8, 23, 7, cd[5])
    c.hline(10, 19, 5, cr[5])
    # Pillow front face (y=8..9)
    c.hline(8, 23, 8, cd[4])
    c.hline(9, 22, 9, cd[2])
    # Coarse sinew lacing stitches along front seam of hide pillow
    for sx in [10, 13, 16, 19, 21]:
        c.set(sx, 7, cr[5])
        c.set(sx, 8, wd[2])

    return c


# ---------------------------------------------------------------------------
# 3. ph-hearth (32x32) — 화덕(큰 돌 테 + 숯불 + 뒤 테 위 작은 냄비)
# ---------------------------------------------------------------------------
def build_hearth(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    dw = P["darkwood"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    cha = P["cha"]
    aka = P["aka"]

    # Ground contact shadow beneath stone ring
    c.disc(16.5, 25.0, 13.5, 5.0, kuro[0])

    # Recessed central ash & charcoal pit
    c.disc(15.8, 18.8, 9.5, 5.5, dw[0])
    c.disc(15.8, 19.0, 8.2, 4.5, dw[1])

    def cobble(cx: int, cy: int, rx: int, ry: int, h_front: int) -> None:
        c.disc(cx, cy + h_front * 0.45, rx + 0.8, ry + h_front * 0.55, kuro[0])
        for dy in range(0, h_front + 1):
            c.disc(cx, cy + dy, rx, ry * 0.85, pv[1])
        c.disc(cx - 0.3, cy + max(1, h_front - 1), rx - 0.3, ry * 0.8, st[2])
        c.disc(cx, cy, rx, ry, st[4])
        c.disc(cx - rx * 0.25, cy - ry * 0.2, max(1.0, rx * 0.55), max(0.9, ry * 0.5), st[5])

    # Back semicircle of chunky hearth cobbles
    cobble(9, 13, 3, 2, 2)
    cobble(15, 11, 3, 2, 2)
    cobble(21, 12, 3, 2, 2)
    cobble(5, 16, 3, 2, 3)
    cobble(26, 16, 3, 2, 3)

    # Small primitive earthenware cooking pot perched on back-right hearth stones (cx=21, y=6..14)
    c.disc(21.0, 13.4, 4.4, 1.8, dw[0])
    c.disc(21.0, 10.5, 4.5, 3.5, dw[0])
    # Clay lug handles on left & right of pot
    c.set(16, 9, dw[0])
    c.set(16, 10, aka[4])
    c.set(26, 9, dw[0])
    c.set(26, 10, aka[2])
    # Pot belly shading
    c.disc(21.0, 10.5, 3.7, 2.8, aka[3])
    c.disc(20.1, 10.3, 2.5, 2.3, aka[4])
    c.set(19, 9, aka[5])
    c.set(19, 10, cha[6])
    # Primitive impressed cord-pattern around belly
    for px in [18, 20, 22, 24]:
        c.set(px, 11, aka[1])
    # 3/4 elliptical clay rim + bubbling golden stew inside
    c.disc(21.0, 7.2, 3.9, 2.1, dw[0])
    c.disc(21.0, 7.2, 3.2, 1.5, aka[5])
    c.disc(21.0, 7.3, 2.4, 1.0, og[3])
    c.hline(20, 22, 7, yl[4])
    c.set(21, 7, yl[5])
    c.set(19, 8, aka[6])  # front pot lip highlight!
    c.set(20, 8, aka[6])
    # Delicate disconnected steam wisps rising above stew (clearly steam, no handle arch!)
    c.set(20, 4, cr[5])
    c.set(19, 3, cr[4])
    c.set(22, 5, cr[4])
    c.set(23, 3, cr[5])

    # Charred wood billets & glowing coal bed inside hearth pit
    c.line(10, 19, 19, 16, dw[2])
    c.line(10, 20, 19, 17, dw[1])
    c.line(12, 16, 20, 20, dw[2])
    for px, py, col in [
        (10, 18, rd[2]), (11, 19, rd[3]), (12, 20, og[3]), (14, 20, og[4]),
        (15, 20, yl[4]), (16, 20, og[4]), (17, 19, rd[4]), (18, 20, rd[3]),
        (19, 19, og[3]), (20, 18, rd[3]), (12, 17, rd[3]), (17, 17, og[3]),
    ]:
        c.set(px, py, col)

    # Crackling hearth flames (cx=14.5, y=10..19)
    c.poly([
        (11, 17), (11, 15), (12, 13), (14, 10),
        (15, 12), (17, 11), (17, 14), (18, 17), (16, 19)
    ], rd[3])
    c.poly([
        (12, 17), (13, 14), (14, 11), (15, 13), (16, 13), (17, 16), (16, 18), (13, 18)
    ], og[4])
    c.poly([(13, 18), (14, 14), (15, 15), (16, 17), (15, 19)], yl[5])
    c.set(14, 17, cr[6])
    c.set(15, 17, cr[6])
    c.set(14, 16, yl[5])
    c.set(12, 10, og[4])
    c.set(15, 8, yl[5])

    # Foreground south arc of large hearth stones (strong 3/4 overlap & front height!)
    cobble(6, 20, 3, 2, 4)
    cobble(11, 22, 3, 2, 4)
    cobble(17, 23, 4, 2, 4)
    cobble(23, 21, 3, 2, 4)

    # Warm firelight rim bounce on inner north edges of front cobbles
    for px, py in [(7, 19), (11, 20), (12, 20), (16, 21), (17, 21), (18, 21), (22, 19)]:
        c.set(px, py, cha[5])
    for px, py in [(12, 21), (16, 22), (17, 22)]:
        c.set(px, py, cha[4])

    return c


# ---------------------------------------------------------------------------
# 4. ph-hide-frame (32x32) — 가죽 펴는 틀(낮은 통나무 틀 안 가죽)
# ---------------------------------------------------------------------------
def build_hide_frame(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    sw = P["straw"]
    cha = P["cha"]
    cr = P["cream"]
    yl = P["yellow"]
    st = P["stone"]

    # Class C / low horizontal 4-post log tanning rack in unmistakable 3/4 top-down depth!
    # Back short legs at y=10..15, horizontal log frame top plane spanning y=5..22,
    # front legs descending y=22..28 with OPEN floor space between legs + cast ground shadow ring!

    # Ground cast shadow on the floor directly beneath the elevated frame & four posts
    c.hline(4, 28, 28, kuro[0])
    c.hline(5, 8, 29, kuro[0])
    c.hline(24, 27, 29, kuro[0])
    c.hline(5, 27, 15, kuro[0])  # back leg shadow bar
    c.vline(6, 15, 28, kuro[0])
    c.vline(26, 15, 28, kuro[0])
    # Soft cast shadow patch of the stretched hide on the ground below (y=17..26, x=9..22),
    # leaving transparent air gap y=23..26 under the front crossbar so the legs read 100% elevated!
    c.poly([(10, 17), (22, 17), (23, 21), (9, 21)], kuro[0])

    # Back short notched log legs (north posts x=5 and x=26, y=9..15, darkened for depth offset!)
    for lx in [5, 26]:
        c.vline(lx - 1, 9, 15, dw[0])
        c.vline(lx, 9, 15, wd[2])
        c.vline(lx + 1, 9, 15, dw[1])
        c.hline(lx - 1, lx + 1, 15, dw[0])

    # North/Back horizontal log rail (y=5..8, x=2..29) — 3/4 top lit + front face
    c.hline(3, 28, 4, dw[1])
    c.hline(2, 29, 5, cd[6])  # top plane of north log
    c.hline(2, 29, 6, cd[5])
    c.hline(2, 29, 7, wd[3])  # front face of north log
    c.hline(3, 28, 8, dw[1])
    c.set(2, 6, cr[5])
    c.set(29, 6, cd[3])

    # West & East horizontal side log rails (strictly ortho vertical x=4..6 and x=25..27, y=4..23)
    for sx, is_left in [(5, True), (26, False)]:
        c.vline(sx - 2, 5, 22, dw[0])
        c.vline(sx - 1, 4, 22, cd[5] if is_left else wd[4])
        c.vline(sx, 4, 22, cd[6] if is_left else cd[5])  # top spine of side log
        c.vline(sx + 1, 5, 22, wd[3])
        c.vline(sx + 2, 5, 22, dw[0])

    # Taut sinew lacing cords stretching the rawhide across the open interior window (x=7..24, y=9..19)
    laces = [
        (10, 10, 8, 8), (16, 10, 16, 8), (21, 10, 23, 8),    # north laces
        (9, 12, 7, 11), (9, 16, 7, 16),                      # west laces
        (22, 12, 24, 11), (22, 16, 24, 16),                  # east laces
        (10, 18, 8, 19), (16, 18, 16, 19), (21, 18, 23, 19)  # south laces
    ]
    for x0, y0, x1, y1 in laces:
        c.line(x0, y0, x1, y1, sw[5])

    # Iconic stretched animal pelt suspended horizontally inside rack (x=8..23, y=9..18)
    # Distinct 4 corner leg tabs + neck tab + scalloped edges with open gaps around cords!
    hide_pts = [
        (14, 9), (17, 9), (19, 10), (22, 9), (23, 11),
        (21, 14), (23, 17), (21, 18), (18, 17), (16, 18),
        (13, 17), (10, 18), (8, 17), (10, 14), (8, 11),
        (9, 9), (12, 10)
    ]
    c.poly(hide_pts, cha[3])
    hide_top = [
        (14, 10), (17, 10), (21, 10), (20, 14), (21, 17),
        (16, 17), (10, 17), (11, 14), (10, 10)
    ]
    c.poly(hide_top, cha[6])
    # Scraped pale inner-rawhide center zone (horizontal plane catching full overhead sun!)
    c.poly([(12, 11), (19, 11), (19, 15), (16, 16), (12, 15)], cr[4])
    c.hline(13, 18, 12, cr[5])
    c.hline(12, 17, 13, cr[6])
    c.hline(13, 18, 14, yl[5])
    # Subtle tanning scrape marks & 1px front hide rim thickness
    c.set(15, 14, cha[6])
    c.set(17, 15, cha[5])
    for px in [10, 11, 15, 16, 20, 21]:
        c.set(px, 18, cha[2])

    # Foreground Front Legs (x=5 and x=26, y=22..28 — bright lit front posts with open gap between them!)
    for lx in [5, 26]:
        c.vline(lx - 2, 22, 27, dw[0])
        c.vline(lx - 1, 22, 28, cd[5])
        c.vline(lx, 22, 28, wd[4])
        c.vline(lx + 1, 22, 28, wd[2])
        c.vline(lx + 2, 22, 27, dw[0])
        c.hline(lx - 1, lx + 1, 28, dw[0])

    # Foreground South horizontal log crossbar (y=19..23, x=2..29) — 2px top + 2px front face!
    c.hline(3, 28, 19, dw[1])
    c.hline(2, 29, 20, cd[6])  # top plane of south crossbar
    c.hline(2, 29, 21, cd[5])
    c.hline(2, 29, 22, wd[3])  # front face of south crossbar
    c.hline(3, 28, 23, dw[0])
    c.set(2, 21, cr[5])
    c.set(29, 21, cd[3])

    # Thick crisscross vine/sinew corner bindings at all 4 notched log intersections
    for jx, jy in [(5, 6), (26, 6), (5, 21), (26, 21)]:
        for dx, dy in [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]:
            if abs(dx) == 1 and abs(dy) == 1:
                c.set(jx + dx, jy + dy, sw[4])
            elif dx + dy <= 0:
                c.set(jx + dx, jy + dy, sw[5])
            else:
                c.set(jx + dx, jy + dy, sw[3])

    # Handheld flint hide-scraper tool resting on the front-right log rail!
    c.hline(19, 21, 20, st[5])
    c.hline(19, 21, 21, st[3])
    c.set(18, 20, wd[4])  # bone/wood handle grip

    return c


# ---------------------------------------------------------------------------
# 5. ph-horsetail (16x32) — 속새 무리(마디 줄기)
# ---------------------------------------------------------------------------
def build_horsetail(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(16, 32)
    kuro = P["kuro"]
    fol = P["foliage"]
    gr = P["green"]
    ms = P["moss"]
    sl = P["soil"]
    sw = P["straw"]
    yl = P["yellow"]

    # Damp wetland mud & mossy root hummock at base (y=25..30, x=2..14)
    c.disc(8.2, 29.0, 6.4, 2.0, kuro[0])
    c.disc(7.8, 27.6, 5.6, 2.3, sl[1])
    c.disc(7.6, 27.0, 4.8, 1.9, fol[1])
    for px, py, col in [
        (3, 27, fol[3]), (4, 26, fol[4]), (5, 28, sl[2]), (7, 28, fol[2]),
        (9, 28, sl[2]), (11, 27, fol[3]), (12, 28, sl[1]), (13, 27, ms[3]),
    ]:
        c.set(px, py, col)

    def draw_stalk(x_base: int, y_top: int, y_bot: int, lean: int, bright: bool, has_cone: bool) -> None:
        for y in range(y_top, y_bot + 1):
            t = (y_bot - y) / max(1, (y_bot - y_top))
            sx = int(round(x_base + lean * t))
            is_node = ((y - y_top) % 5 == 3) and (y > y_top + 1) and (y < y_bot - 1)
            if is_node:
                # Jointed dark sheath ring (마디)
                c.set(sx, y, fol[0])
                c.set(sx + 1, y, fol[1])
                # Whorled needle-leaf collar sweeping out & slightly upward!
                c.set(sx - 1, y, fol[4] if bright else fol[3])
                c.set(sx - 2, y - 1, gr[4] if bright else fol[3])
                c.set(sx + 2, y, fol[3] if bright else fol[2])
                c.set(sx + 3, y - 1, fol[4] if bright else fol[2])
            else:
                c.set(sx, y, fol[5] if bright else fol[4])
                c.set(sx + 1, y, fol[3] if bright else fol[2])

        top_x = x_base + lean
        if has_cone:
            c.set(top_x, y_top - 3, sw[4])
            c.set(top_x, y_top - 2, yl[4])
            c.set(top_x + 1, y_top - 2, sw[2])
            c.set(top_x, y_top - 1, yl[3])
            c.set(top_x + 1, y_top - 1, sw[1])
        else:
            c.set(top_x, y_top - 1, gr[4] if bright else fol[4])

    # Back stalks (depth layering)
    draw_stalk(10, 8, 27, 1, bright=False, has_cone=True)
    draw_stalk(4, 10, 27, -1, bright=False, has_cone=True)

    # Tall central hero stalk
    draw_stalk(7, 5, 28, 0, bright=True, has_cone=True)

    # Mid-right shorter stalk
    draw_stalk(10, 15, 28, 1, bright=True, has_cone=False)

    # Young foreground horsetail shoot on lower-left (x=4..5, y=18..28)
    for y in range(20, 28):
        c.set(5, y, gr[4] if y % 4 != 1 else fol[1])
    c.set(4, 23, fol[5])
    c.set(6, 23, fol[3])
    c.set(5, 18, yl[4])
    c.set(5, 19, sw[3])

    # Lush base moss tufts overlapping stalk roots
    for px, py, col in [(3, 26, gr[3]), (6, 27, fol[4]), (8, 27, fol[3]), (12, 26, fol[4])]:
        c.set(px, py, col)

    return c


# ---------------------------------------------------------------------------
# 6. ph-jungle-tree (64x80) — 정글 나무(넓은 잎 덩이)
# ---------------------------------------------------------------------------
def build_jungle_tree(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(64, 80)
    kuro = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    fol = P["foliage"]
    gr = P["green"]
    ms = P["moss"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    st = P["stone"]

    # 1) Two-tier grounded contact shadow (y=72..78)
    c.disc(33.0, 75.2, 20.0, 3.6, kuro[0])
    c.disc(31.5, 74.2, 13.5, 2.8, dw[0])

    # 2) Buttressed ancient tropical trunk & flaring roots (y=36..76)
    roots = [
        [(28, 56), (21, 69), (15, 74), (21, 75), (29, 68)],
        [(29, 58), (25, 72), (24, 76), (29, 76), (32, 66)],
        [(33, 58), (35, 72), (34, 76), (39, 76), (36, 65)],
        [(35, 55), (42, 68), (48, 74), (43, 75), (35, 67)],
    ]
    for rpts in roots:
        c.poly(rpts, dw[0])

    trunk_pts = [
        (26, 36), (38, 36), (37, 50), (38, 63),
        (41, 72), (35, 75), (31, 73), (27, 75),
        (22, 72), (26, 63), (27, 50)
    ]
    c.poly(trunk_pts, dw[0])

    # Smooth bark cylinder shading with vertical bark ridges (zero speckle!)
    for y in range(38, 74):
        half_w = 5 if y < 58 else int(5 + (y - 58) * 0.45)
        cx = 32
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if c.get(x, y)[3] == 0:
                continue
            if dx <= -half_w + 1:
                col = dw[1]
            elif dx <= -2:
                col = wd[5] if (dx == -3 and y % 7 < 5) else wd[4]
            elif dx <= 1:
                col = wd[3] if dx <= 0 else wd[2]
            elif dx < half_w - 1:
                col = wd[1]
            else:
                col = dw[0]
            if y < 46:
                col = dw[1] if dx < 0 else dw[0]
            elif y < 49 and dx >= 0:
                col = dw[1]
            c.set(x, y, col)

    # Bark buttress highlights & root hollow
    c.line(26, 58, 18, 73, wd[4])
    c.line(27, 60, 20, 73, wd[3])
    c.line(29, 60, 26, 74, wd[4])
    c.line(34, 60, 36, 74, wd[2])
    c.line(36, 59, 44, 73, wd[1])
    c.poly([(30, 67), (33, 67), (34, 73), (29, 73)], dw[0])

    # Mossy boulders & base jungle ferns at root flare
    c.disc(17, 74, 2.4, 1.5, st[2])
    c.set(16, 73, st[4])
    c.disc(46, 74, 2.2, 1.4, st[1])
    c.set(45, 73, st[3])
    for fx, fy in [(21, 74), (22, 73), (20, 73), (40, 74), (41, 73), (42, 74), (31, 75)]:
        c.set(fx, fy, fol[3])
    c.set(21, 72, fol[5])
    c.set(41, 72, fol[4])

    # Wide spreading boughs glimpsed in canopy hollows
    c.poly([(28, 44), (14, 34), (17, 31), (30, 41)], dw[0])
    c.line(16, 33, 28, 42, wd[3])
    c.poly([(35, 44), (49, 34), (46, 31), (33, 41)], dw[0])
    c.line(35, 42, 47, 33, wd[1])

    # 3) Cohesive, chunky broad-leaved tropical foliage domes (matching ph-araucaria gold pixel craft!)
    # Instead of noisy 1px modulo dots, each broadleaf bough is built from overlapping
    # sculpted tropical leaf pads (5-8px wide curved leaf blades) layered back-to-front!
    def leaf_blade(x0: int, y0: int, x1: int, y1: int, w_px: int, c_top: tuple[int, int, int, int], c_mid: tuple[int, int, int, int], c_dark: tuple[int, int, int, int]) -> None:
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
        for i in range(steps + 1):
            t = i / steps
            # Broad leaf swells in the middle and tapers to a pointed tropical tip!
            r = max(0.8, w_px * math.sin(math.pi * (0.15 + 0.78 * t)))
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t + (t * t * 1.6)  # natural gravity droop
            c.disc(px, py + 0.8, r + 0.4, r * 0.85, c_dark)
        for i in range(steps + 1):
            t = i / steps
            r = max(0.7, w_px * math.sin(math.pi * (0.15 + 0.78 * t)))
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t + (t * t * 1.6)
            c.disc(px, py, r, r * 0.78, c_mid)
            if t < 0.72:
                c.disc(px - 0.3, py - 0.5, r * 0.65, r * 0.48, c_top)

    def paint_bough(cx: int, cy: int, rx: int, ry: int, tier: str) -> None:
        # Cohesive multi-tiered cluster core + fanning broad tropical leaf blades around perimeter!
        if tier == "back":
            c_out, c_sh, c_mid, c_hi, c_top = fol[0], fol[0], fol[1], fol[2], fol[3]
        elif tier == "mid":
            c_out, c_sh, c_mid, c_hi, c_top = fol[0], fol[1], fol[3], fol[4], fol[5]
        else:  # "sun"
            c_out, c_sh, c_mid, c_hi, c_top = fol[0], fol[2], fol[4], fol[5], fol[6]

        # Base dark silhouette mass
        c.disc(cx, cy + 1, rx + 1, ry + 1, c_out)
        c.disc(cx, cy, rx, ry, c_sh)
        # Smooth chunky upper-left lit dome layers
        c.disc(cx - rx * 0.10, cy - ry * 0.12, rx * 0.86, ry * 0.80, c_mid)
        c.disc(cx - rx * 0.20, cy - ry * 0.25, rx * 0.64, ry * 0.56, c_hi)
        if tier == "sun":
            c.disc(cx - rx * 0.26, cy - ry * 0.34, rx * 0.38, ry * 0.34, c_top)

        # Sculpt 7 broad drooping tropical leaves fanning out from this bough!
        fan_specs = [
            (-rx * 0.55, -ry * 0.25, -rx * 1.18, ry * 0.25, 2.3, c_hi, c_mid, c_out),
            (-rx * 0.35, ry * 0.15, -rx * 0.85, ry * 0.85, 2.4, c_hi, c_mid, c_out),
            (0.0, ry * 0.25, -1.0, ry * 1.05, 2.5, c_hi, c_mid, c_out),
            (rx * 0.38, ry * 0.15, rx * 0.85, ry * 0.82, 2.3, c_mid, c_sh, c_out),
            (rx * 0.55, -ry * 0.20, rx * 1.15, ry * 0.28, 2.2, c_mid, c_sh, c_out),
            (-rx * 0.30, -ry * 0.45, -rx * 0.78, -ry * 0.85, 2.0, c_top, c_hi, c_sh),
            (rx * 0.25, -ry * 0.45, rx * 0.72, -ry * 0.80, 1.9, c_hi, c_mid, c_sh),
        ]
        for x0, y0, x1, y1, bw, ct, cm, cd_col in fan_specs:
            leaf_blade(int(cx + x0), int(cy + y0), int(cx + x1), int(cy + y1), int(round(bw)), ct, cm, cd_col)

    # Layer 1: Wide lower-back jungle boughs (x=4..60, y=28..47)
    paint_bough(15, 36, 10, 6, "back")
    paint_bough(49, 37, 10, 6, "back")
    paint_bough(32, 40, 13, 6, "back")

    # Hanging prehistoric lianas / aerial vines draping from the lower boughs (y=41..57)
    vines = [
        (8, 41, 53), (14, 44, 55), (22, 46, 54),
        (42, 46, 56), (50, 44, 54), (55, 41, 50)
    ]
    for vx, vy0, vy1 in vines:
        for vy in range(vy0, vy1 + 1):
            sway = 1 if ((vy + vx) // 4) % 2 == 0 else 0
            c.set(vx + sway, vy, fol[1] if vy < vy0 + 3 else (ms[2] if vy % 2 == 0 else fol[2]))
            if vy % 4 == 2 and vy < vy1 - 1:
                c.set(vx + sway - 1, vy, fol[4])

    # Layer 2: Lush mid-canopy broad-leaved boughs (wide lateral spread x=3..60!)
    paint_bough(13, 29, 10, 6, "mid")
    paint_bough(50, 30, 10, 6, "mid")
    paint_bough(25, 34, 10, 6, "mid")
    paint_bough(39, 35, 10, 6, "mid")

    # Layer 3: Upper-mid sub-crowns
    paint_bough(18, 19, 10, 6, "sun")
    paint_bough(45, 20, 10, 6, "mid")
    paint_bough(33, 25, 11, 6, "mid")
    paint_bough(23, 25, 9, 5, "sun")

    # Layer 4: Sunlit emergent top crown dome (y=4..19)
    paint_bough(31, 12, 11, 6, "sun")
    paint_bough(25, 15, 8, 5, "sun")

    # Crisp dark leaf-vein clefts & sunlit leaf-edge accents on key foreground broadleaves
    leaf_accents = [
        (25, 8, fol[6]), (26, 8, fol[6]), (29, 7, fol[6]),
        (14, 17, fol[6]), (15, 17, fol[6]), (19, 23, fol[6]),
        (9, 27, fol[5]), (10, 27, fol[5]), (22, 32, fol[5]),
        # Deep under-tier shadow notches separating upper & lower canopy tiers!
        (20, 29, fol[0]), (21, 29, fol[1]), (29, 30, fol[0]), (30, 30, fol[0]),
        (37, 30, fol[0]), (38, 31, fol[0]), (44, 27, fol[0]),
    ]
    for px, py, col in leaf_accents:
        c.set(px, py, col)

    # Vivid epiphytic jungle bromeliad flower cluster perched in the main trunk fork (x=30..34, y=45..48)
    c.set(30, 47, gr[4])
    c.set(34, 47, fol[4])
    c.set(31, 46, og[4])
    c.set(32, 45, yl[5])
    c.set(32, 46, og[5])
    c.set(33, 46, rd[4])
    c.set(32, 47, rd[3])

    return c


# ---------------------------------------------------------------------------
# 7. ph-lamp (16x16) — 돌 등잔
# ---------------------------------------------------------------------------
def build_lamp(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(16, 16)
    kuro = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    sw = P["straw"]
    dw = P["darkwood"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    cha = P["cha"]
    aka = P["aka"]

    # Grounded contact shadow (y=13..14)
    c.hline(4, 13, 14, kuro[0])
    c.hline(3, 12, 13, kuro[0])

    # Sculpted prehistoric teardrop cave-stone grease lamp (rounded left bowl x=2..11, tapered wick spout x=11..14)
    # Outer dark silhouette (y=6..13)
    c.poly([
        (4, 6), (9, 6), (12, 7), (14, 8),
        (13, 10), (11, 12), (9, 13), (4, 13), (2, 11), (2, 8)
    ], st[0])

    # Chiseled stone front vertical wall (y=10..12, 3px tall rounded belly)
    c.hline(3, 11, 10, st[3])
    c.hline(3, 11, 11, st[2])
    c.hline(4, 9, 12, pv[1])
    c.set(12, 9, st[2])
    c.set(12, 10, st[1])
    # Red-ochre tribal dot inlay on stone belly
    c.set(5, 11, aka[4])
    c.set(7, 11, aka[4])
    c.set(9, 11, aka[3])

    # 3/4 elliptical hollowed stone rim (y=6..9, smooth continuous cobble rim into right spout!)
    c.hline(4, 10, 6, st[5])
    c.hline(3, 12, 7, st[4])
    c.hline(3, 13, 8, st[4])
    c.hline(4, 11, 9, st[5])  # crisp front rim bevel highlight!
    c.set(3, 7, st[5])
    c.set(3, 8, st[5])

    # Concave melted animal-fat reservoir inside bowl (x=4..10, y=7..8)
    c.hline(5, 9, 7, sw[2])
    c.hline(4, 10, 8, yl[3])
    c.set(8, 8, og[3])
    c.set(9, 8, og[4])

    # Charred moss wick in spout channel (x=10..11, y=8) + warm glowing teardrop flame (y=1..8, cx=11)
    c.set(10, 8, dw[1])
    # Flame silhouette & glowing core
    c.set(11, 1, rd[4])
    c.set(10, 2, og[3])
    c.set(11, 2, og[4])
    c.set(10, 3, og[4])
    c.set(12, 3, rd[3])
    c.set(10, 4, og[4])
    c.set(12, 4, og[3])
    c.set(10, 5, og[4])
    c.set(12, 5, og[3])
    c.set(10, 6, og[3])
    c.set(12, 6, rd[4])
    # Bright yellow-white core
    c.set(11, 3, yl[5])
    c.set(11, 4, yl[5])
    c.set(11, 5, cr[6])
    c.set(11, 6, cr[6])
    c.set(11, 7, yl[5])

    # Warm firelight bounce on stone spout & front rim
    c.set(12, 8, cha[6])
    c.set(9, 9, cha[6])
    c.set(10, 9, cha[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-log-seat (32x16) — 통나무 의자
# ---------------------------------------------------------------------------
def build_log_seat(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 16)
    kuro = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cha = P["cha"]
    cr = P["cream"]
    fol = P["foliage"]
    st = P["stone"]
    sw = P["straw"]

    # Ground contact shadow beneath felled log bench & wedged river stones
    c.hline(3, 29, 13, kuro[0])
    c.hline(5, 28, 14, kuro[0])

    # Two rounded river-stone chocks wedged beneath log (x=8, x=23)
    for cx in [8, 23]:
        c.disc(cx, 12.2, 2.6, 1.4, st[0])
        c.hline(cx - 1, cx + 1, 12, st[3])
        c.set(cx - 1, 12, st[5])

    # Horizontal log silhouette (x=2..29, y=3..12)
    c.poly([
        (4, 3), (27, 3), (29, 5), (29, 10), (27, 12),
        (4, 12), (2, 10), (2, 5)
    ], dw[0])

    # Adze-hewn flattened heartwood seating top plane (y=4..7, x=6..27 — 4px smooth top + 1px front bevel!)
    c.hline(5, 27, 4, cd[6])
    c.hline(6, 27, 5, cd[5])
    c.hline(6, 27, 6, cd[5])
    c.hline(6, 27, 7, cd[6])  # crisp front edge catch-light of planed seat!
    # Natural wood grain lines along planed top
    c.hline(8, 14, 5, cr[5])
    c.hline(15, 19, 6, cd[4])
    c.hline(10, 16, 4, cr[5])

    # Rounded rough bark front face (y=8..11, x=6..28) with horizontal bark ridges
    for x in range(6, 28):
        c.set(x, 8, wd[3] if (x // 3) % 2 == 0 else wd[4])
        c.set(x, 9, wd[2] if ((x + 1) // 3) % 2 == 0 else wd[3])
        c.set(x, 10, wd[1] if (x // 4) % 2 == 0 else wd[2])
        c.set(x, 11, dw[1])

    # Protruding lopped branch knot on front bark face (cx=14, cy=9..10)
    c.set(13, 9, dw[1])
    c.set(14, 9, cd[5])
    c.set(15, 9, wd[2])
    c.set(14, 10, cha[4])
    c.set(15, 10, dw[0])

    # Crisp 3/4 elliptical sawed/chopped cross-section end on left (x=2..6, y=4..11)
    # 1px dark bark outer rim + bright concentric growth rings!
    for py in range(5, 11):
        c.set(2, py, wd[2] if py < 8 else dw[1])
        c.set(6, py, wd[2])
    for py in range(5, 11):
        for px in range(3, 6):
            c.set(px, py, cd[5])
    c.hline(3, 5, 4, cd[6])
    c.hline(3, 5, 11, dw[1])
    # Concentric heartwood pith & ring accent
    c.set(4, 7, cha[4])
    c.set(4, 8, cha[3])
    c.set(3, 6, cr[5])
    c.set(4, 5, cr[5])
    c.set(5, 7, cr[5])

    # Right rounded log butt end
    c.vline(27, 4, 11, wd[3])
    c.vline(28, 5, 10, wd[2])

    # Lashed warm fur/rawhide sitting pad wrapped on right half of log bench (x=20..25)
    c.hline(20, 25, 4, cha[7])
    c.hline(20, 25, 5, cha[6])
    c.hline(20, 25, 6, cha[5])
    c.hline(20, 25, 7, cha[6])
    c.hline(20, 25, 8, cha[4])
    c.hline(20, 25, 9, cha[3])
    c.hline(21, 24, 10, cha[2])
    # Sinew binding cords at edges of hide pad
    c.vline(20, 4, 10, sw[4])
    c.vline(25, 4, 10, sw[3])

    # Lush forest moss patch hugging damp lower-left bark
    for px, py, col in [(9, 10, fol[4]), (10, 10, fol[5]), (9, 11, fol[2]), (10, 11, fol[3]), (11, 11, fol[2])]:
        c.set(px, py, col)

    return c


# ---------------------------------------------------------------------------
# 9. ph-longneck (96x48) — 긴 목 공룡 뼈대(땅에 누운 화석, 위에서 본 모습)
# ---------------------------------------------------------------------------
def build_longneck(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(96, 48)
    kuro = P["kuro"]
    cr = P["cream"]
    yl = P["yellow"]
    sw = P["straw"]
    sl = P["soil"]
    dw = P["darkwood"]
    fol = P["foliage"]
    st = P["stone"]

    # Clean transparent silhouette (no floating brown ovals behind neck or tail!)
    # Only a compact excavated matrix hollow directly inside/under the massive ribcage & pelvis
    c.disc(47.5, 25.5, 16.5, 8.8, sl[0])
    c.disc(47.5, 25.0, 14.5, 7.2, dw[0])

    # Helper for 3/4 cylindrical fossil bone segments:
    # crisp ground contact shadow + dark south face + warm buff bevel + sunlit ivory top!
    def bone_seg(x0: float, y0: float, x1: float, y1: float, r: float) -> None:
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            c.disc(x + 0.5, y + 1.8, r + 0.6, r * 0.85 + 0.5, kuro[0])
            c.disc(x, y + 0.9, r + 0.55, r * 0.85 + 0.45, dw[1])
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            c.disc(x, y + 0.55, r, r * 0.8, sw[2])
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            c.disc(x, y - 0.2, r * 0.88, r * 0.72, cr[4])
            c.disc(x - 0.25, y - 0.45, max(0.7, r * 0.55), max(0.6, r * 0.45), cr[6])

    # Sweeping S-curved Sauropod Vertebral Column (neck -> dorsal torso -> sacrum -> whip tail)
    spine_pts: list[tuple[float, float]] = [
        (13, 13), (8, 17), (8, 23), (12, 28), (18, 30), (25, 28), (30, 24),
        (35, 21), (40, 20), (45, 20), (50, 21), (55, 22), (60, 24),
        (65, 26), (70, 29), (75, 31), (80, 32), (85, 31), (89, 28), (92, 24)
    ]

    # Far-side (north) thoracic ribs arching away into matrix
    far_ribs = [
        (36, 20, 34, 12),
        (39, 19, 38, 10),
        (43, 19, 43, 9),
        (47, 19, 48, 9),
        (51, 20, 53, 11),
        (55, 21, 57, 13),
        (58, 22, 60, 16),
    ]
    for rx0, ry0, rx1, ry1 in far_ribs:
        midx = (rx0 + rx1) * 0.5 - 1.2
        midy = (ry0 + ry1) * 0.5 - 1.0
        bone_seg(rx0, ry0, midx, midy, 1.05)
        bone_seg(midx, midy, rx1, ry1, 0.85)

    # Recess dark thoracic chest hollow so near-side ribs arch above it with dramatic 3/4 depth
    c.poly([(35, 21), (58, 23), (56, 31), (34, 30)], dw[0])

    # Sprawled far-side forelimb & hindlimb
    bone_seg(33, 19, 28, 11, 1.25)
    bone_seg(28, 11, 24, 9, 0.95)
    bone_seg(61, 23, 65, 14, 1.35)
    bone_seg(65, 14, 69, 12, 1.05)

    # Articulated Vertebrae along full spine
    for idx in range(len(spine_pts) - 1):
        x0, y0 = spine_pts[idx]
        x1, y1 = spine_pts[idx + 1]
        if idx < 7:
            rad = 1.35 + idx * 0.08
        elif idx < 13:
            rad = 2.15
        else:
            rad = max(0.75, 2.0 - (idx - 13) * 0.22)

        mx = x0 + (x1 - x0) * 0.78
        my = y0 + (y1 - y0) * 0.78
        bone_seg(x0, y0, mx, my, rad)
        jx, jy = int(round(x1)), int(round(y1))
        c.set(jx, jy, sw[1])
        c.set(jx, jy + 1, dw[1])
        nx = int(round((x0 + mx) * 0.5))
        ny = int(round((y0 + my) * 0.5 - rad * 0.55))
        c.set(nx, ny, cr[6])
        if rad >= 1.5:
            c.set(nx, ny - 1, yl[4])

    # High-arching Foreground Thoracic Ribs
    near_ribs = [
        (36, 22, 33, 33),
        (40, 21, 38, 35),
        (44, 21, 43, 36),
        (48, 22, 48, 36),
        (52, 23, 53, 35),
        (56, 24, 57, 33),
        (59, 25, 60, 31),
    ]
    for rx0, ry0, rx1, ry1 in near_ribs:
        midx = (rx0 + rx1) * 0.5 - 1.5
        midy = (ry0 + ry1) * 0.5 + 0.5
        bone_seg(rx0, ry0, midx, midy, 1.25)
        bone_seg(midx, midy, rx1, ry1, 1.0)

    # Foreground Scapula + Heavy Forelimb + Toe Claws
    bone_seg(34, 23, 31, 29, 2.1)
    bone_seg(31, 30, 27, 37, 1.6)
    bone_seg(27, 37, 29, 42, 1.3)
    for claw_dx in [-3, -1, 2]:
        c.line(29, 42, 29 + claw_dx, 44, cr[5])
        c.set(29 + claw_dx, 45, kuro[0])

    # Foreground Pelvic Girdle (Ilium/Ischium) + Heavy Hindlimb + Claws
    bone_seg(60, 23, 65, 27, 2.45)
    bone_seg(62, 27, 66, 31, 1.75)
    bone_seg(63, 28, 60, 37, 1.8)
    bone_seg(60, 37, 63, 43, 1.4)
    for claw_dx in [-3, 0, 3]:
        c.line(63, 43, 63 + claw_dx, 45, cr[5])
        c.set(63 + claw_dx, 46, kuro[0])

    # Sculpted Brachiosaurus/Sauropod Skull at top-left neck apex (x=12..25, y=6..16)
    # Upper cranium + arched nasal crest + elongated upper snout
    cranium_pts = [
        (12, 12), (14, 7), (18, 7), (21, 9), (25, 11),
        (25, 13), (18, 13), (13, 14)
    ]
    c.poly([(x, y + 2) for x, y in cranium_pts], kuro[0])
    c.poly([(x, y + 1) for x, y in cranium_pts], dw[1])
    c.poly(cranium_pts, cr[4])
    # Lower mandible / jawbone separated by dark mouth cleft for crisp skull profile!
    c.hline(15, 24, 15, dw[1])
    c.hline(16, 24, 16, kuro[0])
    c.hline(15, 23, 14, sw[4])
    c.hline(17, 24, 13, dw[0])  # mouth gap
    # Peg-like sauropod teeth glints
    for tx in [19, 21, 23]:
        c.set(tx, 13, cr[6])
    # Sunlit nasal crest & snout bridge highlights
    c.hline(15, 18, 7, cr[6])
    c.hline(14, 19, 8, cr[6])
    c.hline(19, 24, 11, cr[5])
    # Dark eye orbit & nasal fenestra openings
    c.set(16, 9, dw[0])
    c.set(17, 9, dw[0])
    c.set(16, 10, dw[1])
    c.set(19, 10, dw[0])
    c.set(20, 10, dw[1])

    # Fine curled whip-tail tip (x=92..94, y=20..24)
    c.line(92, 24, 93, 21, cr[5])
    c.set(93, 22, sw[2])
    c.set(93, 23, kuro[0])

    # Ground-level limestone pebbles & tiny emerald moss tufts beside embedded bones ONLY (none floating!)
    c.disc(21, 33, 1.8, 1.2, st[2])
    c.set(20, 32, st[4])
    c.set(21, 34, kuro[0])
    c.disc(50, 38, 2.0, 1.2, st[2])
    c.set(49, 37, st[4])
    c.set(50, 39, kuro[0])
    c.disc(72, 34, 1.7, 1.1, st[2])
    c.set(71, 33, st[4])

    for px, py, col in [
        (19, 32, fol[4]), (19, 33, fol[2]),
        (46, 37, fol[3]), (47, 37, fol[5]), (47, 38, fol[2]),
        (74, 33, fol[4]), (75, 34, fol[2]),
    ]:
        c.set(px, py, col)

    return c


# ---------------------------------------------------------------------------
# 10. ph-mat-reed (32x16) — 갈대 자리
# ---------------------------------------------------------------------------
def build_mat_reed(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 16)
    kuro = P["kuro"]
    sw = P["straw"]
    yl = P["yellow"]
    cha = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    aka = P["aka"]

    # Ground contact shadow along south & right edge (strictly orthographic rectangular mat!)
    c.hline(4, 29, 14, kuro[0])
    c.vline(29, 4, 14, kuro[0])

    # North edge & rolled 3/4 south reed border (2px tactile front thickness y=12..13)
    c.hline(4, 28, 2, sw[1])
    for x in range(4, 29):
        c.set(x, 12, sw[3] if (x // 2) % 2 == 0 else sw[2])
        c.set(x, 13, dw[1])

    # Smooth tactile horizontal reed stalks (3px reed segments separated by subtle warp threads, low noise!)
    for y in range(3, 12):
        for x in range(4, 29):
            # Horizontal reed tube row shading + staggered 4px over-under plaiting notch
            stalk_notch = ((x + (y % 2) * 2) % 4 == 0)
            if stalk_notch:
                col = sw[3]
            elif y % 2 == 1:
                col = yl[4] if (x + y < 24) else sw[5]
            else:
                col = sw[4] if (x + y < 26) else yl[3]

            # Woven red-ochre tribal bands (x=9 and x=23) + central diamond totem motif (cx=16, cy=7)
            if x in (9, 23) and 3 < y < 11:
                col = aka[4] if y % 2 == 1 else aka[3]
            elif abs(x - 16) + abs(y - 7) == 2:
                col = aka[4] if y <= 7 else aka[3]
            elif abs(x - 16) + abs(y - 7) == 1:
                col = yl[5]
            elif x == 16 and y == 7:
                col = aka[2]

            c.set(x, y, col)

    # Braided north & south selvage cords (y=3 and y=11)
    for x in range(6, 27):
        c.set(x, 3, sw[5] if x % 2 == 0 else sw[4])
        c.set(x, 11, yl[4] if x % 2 == 0 else sw[3])

    # Left & Right twined bark binding cords (x=5 and x=27) clamping reed ends
    for bx in [5, 27]:
        for y in range(2, 13):
            c.set(bx, y, wd[3] if y % 2 == 0 else wd[2])
        c.set(bx, 13, dw[0])

    # Organic frayed reed stalk ends sticking out 1-3px on left (x=1..3) and right (x=29..30)
    left_frays = [
        (2, 3, sw[4]), (3, 3, yl[4]),
        (1, 5, sw[3]), (2, 5, yl[4]), (3, 5, sw[4]),
        (2, 7, sw[4]), (3, 7, yl[4]),
        (1, 9, sw[3]), (2, 9, yl[4]), (3, 9, sw[4]),
        (2, 11, sw[3]), (3, 11, sw[3]),
        (2, 12, dw[1]), (3, 12, dw[1]),
    ]
    right_frays = [
        (29, 3, yl[4]), (30, 3, sw[3]),
        (29, 5, sw[4]), (30, 5, yl[3]),
        (29, 7, yl[4]), (30, 7, sw[4]), (31, 7, sw[3]),
        (29, 9, sw[4]), (30, 9, sw[3]),
        (29, 11, yl[3]), (30, 11, sw[2]),
        (29, 12, dw[1]), (30, 12, kuro[0]),
    ]
    for px, py, col in left_frays + right_frays:
        c.set(px, py, col)

    return c


def main() -> None:
    P = load_palette()
    builders = [
        ("ph-fossil-rock", 32, 32, build_fossil_rock),
        ("ph-fur-bed", 32, 32, build_fur_bed),
        ("ph-hearth", 32, 32, build_hearth),
        ("ph-hide-frame", 32, 32, build_hide_frame),
        ("ph-horsetail", 16, 32, build_horsetail),
        ("ph-jungle-tree", 64, 80, build_jungle_tree),
        ("ph-lamp", 16, 16, build_lamp),
        ("ph-log-seat", 32, 16, build_log_seat),
        ("ph-longneck", 96, 48, build_longneck),
        ("ph-mat-reed", 32, 16, build_mat_reed),
    ]
    for name, w, h, fn in builders:
        canvas = fn(P)
        assert (canvas.w, canvas.h) == (w, h), f"Size mismatch for {name}: {(canvas.w, canvas.h)} != {(w, h)}"
        canvas.save(name)
        print(f"Wrote {name}.png ({w}x{h})")


if __name__ == "__main__":
    main()
