#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel-art generator for:
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b05
(이사·택배·배달·집수리 생활 현장 10종)

All opaque pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and zero #000000.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
ROOT_DIR = BATCH_DIR.parents[3]
PALETTE_PATH = ROOT_DIR / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def border_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        cut_corners: bool = False,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        for x in range(x0, x1 + 1):
            if cut_corners and (x == x0 or x == x1):
                continue
            self.set(x, y0, outline)
            self.set(x, y1, outline)
        for y in range(y0, y1 + 1):
            if cut_corners and (y == y0 or y == y1):
                continue
            self.set(x0, y, outline)
            self.set(x1, y, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, dark: tuple[int, int, int, int] | None = None) -> None:
        c_main = dark or R["kuro"][0]
        c_soft = R["asphalt"][0]
        for y in range(y0, y1 + 1):
            inset = 2 if (y == y0 or y == y1) else (1 if (y == y0 + 1 or y == y1 - 1) and (y1 - y0 >= 3) else 0)
            for x in range(x0 + inset, x1 - inset + 1):
                col = c_soft if (x == x0 + inset or x == x1 - inset or y == y1) else c_main
                if self.get(x, y) == TRANSPARENT:
                    self.set(x, y, col)

    def box34(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_h: int,
        ramp: list[tuple[int, int, int, int]],
        hi_idx: int = 5,
        top_idx: int = 4,
        front_idx: int = 3,
        shade_idx: int = 2,
        eave_idx: int = 1,
        out_idx: int = 0,
    ) -> int:
        """
        Strict Form-Class A 3/4 orthographic box:
        - Vertical left/right walls (zero trapezoid, zero side face)
        - Parallel rectangular top face of height `top_h`
        - Bright 1px front top lip + 1px eave shadow + lit/shaded vertical front face
        Returns y_lip (the front edge y coordinate).
        """
        c_out = ramp[min(out_idx, len(ramp) - 1)]
        c_eave = ramp[min(eave_idx, len(ramp) - 1)]
        c_shade = ramp[min(shade_idx, len(ramp) - 1)]
        c_front = ramp[min(front_idx, len(ramp) - 1)]
        c_top = ramp[min(top_idx, len(ramp) - 1)]
        c_hi = ramp[min(hi_idx, len(ramp) - 1)]

        y_lip = y0 + top_h
        self.rect(x0, y0, x1, y1, c_out)
        # Top plane interior
        for y in range(y0 + 1, y_lip):
            for x in range(x0 + 1, x1):
                if y == y0 + 1 and x < x1 - 2:
                    self.set(x, y, c_hi)
                elif x > x1 - 3:
                    self.set(x, y, c_front)
                else:
                    self.set(x, y, c_top)
        # 1px crisp front lip
        self.hline(x0 + 1, x1 - 1, y_lip, c_hi)
        self.set(x1 - 1, y_lip, c_top)
        # 1px eave shadow right below lip
        if y_lip + 1 < y1:
            self.hline(x0 + 1, x1 - 1, y_lip + 1, c_eave)
        # Front vertical face
        for y in range(y_lip + 2, y1):
            for x in range(x0 + 1, x1):
                if x == x0 + 1:
                    self.set(x, y, c_top)
                elif x >= x1 - 2 or y == y1 - 1:
                    self.set(x, y, c_shade)
                else:
                    self.set(x, y, c_front)
        return y_lip

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c20-moving-boxes-lg (3x2 = 48x32, Form-Class A)
#    Authentic Korean moving-day stack of royal-blue plastic moving crates,
#    taped kraft cardboard cartons, bubble wrap roll, and blue dolly.
# ---------------------------------------------------------------------------
def gen_moving_boxes_lg() -> Path:
    cv = Canvas(48, 32)
    cv.ground_shadow(3, 27, 46, 30)

    # Steel push handle of Korean moving dolly (구르마 손잡이) on left
    st = R["steel"]
    cv.vline(2, 7, 25, st[1])
    cv.vline(3, 6, 25, st[5])
    cv.vline(4, 7, 25, st[2])
    cv.hline(3, 6, 6, st[5])
    cv.hline(3, 6, 7, st[3])
    cv.hline(3, 5, 15, st[3])

    # Both caster wheels clearly visible under dolly platform!
    ku = R["kuro"]
    for wx in (6, 24):
        cv.rect(wx, 27, wx + 3, 30, ku[0])
        cv.rect(wx + 1, 27, wx + 2, 29, ku[3])
        cv.set(wx + 1, 28, st[5])

    # Blue plastic dolly platform deck (x=3..35, y=24..27)
    bl = R["blue"]
    nv = R["navy"]
    cv.rect(3, 24, 35, 27, nv[0])
    cv.hline(4, 34, 24, bl[4])
    cv.hline(4, 34, 25, bl[5])  # front lip of dolly
    cv.hline(4, 34, 26, bl[2])
    for rx in range(6, 33, 4):
        cv.set(rx, 26, bl[1])  # ribbed dolly bumper slots

    # --- Left stack on dolly: 2 stacked royal-blue Korean plastic moving crates (이삿짐 바구니) ---
    # Lower blue crate front visible (x=5..19, y=16..24)
    cv.rect(5, 16, 19, 24, nv[0])
    for y in range(17, 24):
        for x in range(6, 19):
            c = bl[3] if x < 17 else bl[2]
            if x in (8, 11, 14, 17):
                c = bl[1]  # molded vertical crate ribs
            cv.set(x, y, c)
    cv.hline(6, 18, 17, bl[1])
    cv.hline(10, 14, 19, nv[0])
    cv.hline(10, 14, 20, bl[4])

    # Upper blue plastic crate (x=5..19, y=4..17) with 6px deep 3/4 interlocking flap lid!
    y_lip1 = cv.box34(5, 4, 19, 17, top_h=6, ramp=bl, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(6, 18, 7, bl[2])  # butterfly lid interlocking seam
    cv.set(11, 6, bl[5])
    cv.set(12, 8, bl[5])
    cv.set(10, 7, bl[3])
    cv.set(14, 7, bl[3])
    for rx in (8, 16):
        cv.vline(rx, y_lip1 + 2, 16, bl[2])
    cv.hline(10, 14, 12, nv[0])
    cv.rect(7, 13, 11, 15, R["white"][6])
    cv.set(8, 14, R["red"][3])
    cv.set(10, 14, ku[2])

    # --- Right stack on dolly: Taped kraft cardboard moving carton (x=20..34, y=7..24) ---
    cd = R["cedar"]
    cr = R["cream"]
    cv.box34(20, 7, 34, 24, top_h=5, ramp=cd, hi_idx=6, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(21, 33, 9, cr[4])
    cv.hline(21, 33, 10, cr[5])
    cv.rect(26, 8, 28, 16, cr[4])
    cv.vline(27, 8, 15, cr[5])
    cv.rect(22, 16, 25, 20, R["white"][5])
    cv.set(23, 17, R["red"][3])
    cv.set(24, 17, R["red"][3])
    cv.set(23, 18, R["red"][4])
    cv.vline(23, 19, 19, R["red"][2])
    cv.hline(29, 32, 21, cd[1])
    cv.hline(29, 31, 17, ku[2])

    # --- Standing translucent sky-cyan Bubble Wrap Roll (뽁뽁이 롤) on right (x=37..45, y=4..28) ---
    gl = R["glass"]
    cw = R["coolwhite"]
    for y in range(7, 28):
        for x in range(37, 46):
            if x == 37 or x == 45:
                cv.set(x, y, gl[2])
            elif x == 38:
                cv.set(x, y, cw[5] if (y % 2 == 0) else gl[6])
            elif x in (39, 40):
                cv.set(x, y, gl[6] if ((x + y) % 2 == 0) else gl[5])
            elif x in (41, 42):
                cv.set(x, y, gl[5] if ((x + y) % 3 != 0) else cw[4])
            elif x == 43:
                cv.set(x, y, gl[4])
            else:
                cv.set(x, y, gl[3])
    cv.hline(38, 44, 28, gl[2])
    cv.hline(39, 43, 27, gl[4])
    # 5px elliptical spiral top cap (y=4..8)
    cv.hline(39, 43, 4, gl[3])
    cv.hline(38, 44, 5, cw[5])
    cv.hline(37, 45, 6, gl[6])
    cv.hline(38, 44, 7, cw[5])
    cv.hline(39, 43, 8, gl[3])
    cv.rect(40, 5, 42, 7, gl[4])
    cv.set(41, 6, cd[3])
    cv.set(39, 6, R["white"][6])
    cv.hline(38, 44, 15, R["white"][6])
    cv.hline(38, 44, 22, R["white"][5])

    # --- Foreground small taped parcel carton sitting beside dolly right corner (x=30..40, y=18..29) ---
    yl = R["yellow"]
    cv.box34(30, 18, 40, 29, top_h=4, ramp=cd, hi_idx=6, top_idx=5, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(31, 39, 20, yl[4])
    cv.rect(34, 20, 36, 25, yl[4])
    cv.set(35, 23, R["red"][3])
    cv.rect(31, 25, 33, 27, R["white"][6])

    return cv.save("mo2k-c20-moving-boxes-lg.png")


# ---------------------------------------------------------------------------
# 2. mo2k-c20-parcel-doorstep (2x2 = 32x32, Form-Class C)
#    Quintessential Korean apartment doorstep cluster of mint and purple
#    insulated dawn-delivery fresh bags and taped brown parcel boxes.
# ---------------------------------------------------------------------------
def gen_parcel_doorstep() -> Path:
    cv = Canvas(32, 32)
    cv.ground_shadow(2, 26, 29, 30)

    ku = R["kuro"]
    st = R["steel"]

    # --- Back-left: Plum-Purple Dawn-Delivery Insulated Eco Bag (보라색 새벽배송 보냉백, x=2..16, y=4..26) ---
    purp = [
        R["ink"][0],       # 0 deepest outline (#1a1226)
        R["ink"][1],       # 1 eave/dark (#2b203f)
        R["rooftile"][1],  # 2 rich plum shade (#562945)
        R["pink"][1],      # 3 mid plum (#6a3050)
        R["pink"][2],      # 4 vivid orchid-plum top (#984c6a)
        R["pink"][3],      # 5 bright lavender-rose lip (#c47088)
    ]
    # Arching webbing carry handle above purple bag with crisp highlight
    cv.hline(7, 11, 4, ku[3])
    cv.hline(7, 11, 5, ku[1])
    cv.vline(6, 5, 7, ku[2])
    cv.vline(12, 5, 7, ku[1])

    cv.box34(2, 7, 16, 26, top_h=5, ramp=purp, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(4, 14, 9, purp[3])
    cv.hline(3, 15, 12, st[5])  # silver wrap-around zipper track
    cv.set(5, 12, st[6])        # zipper pull tab
    cv.vline(5, 13, 25, ku[1])
    cv.vline(13, 13, 25, ku[1])
    # Clear sleeve barcode waybill card
    cv.rect(7, 15, 11, 20, R["white"][6])
    cv.hline(8, 10, 16, purp[2])
    cv.hline(8, 10, 18, ku[2])

    # --- Back-right: Mint-Teal Dawn-Delivery Fresh Bag (민트 프레시백, x=15..29, y=6..27) ---
    tl = R["teal"]
    cv.hline(20, 24, 6, ku[3])
    cv.hline(20, 24, 7, ku[1])
    cv.vline(19, 7, 9, ku[2])
    cv.vline(25, 7, 9, ku[1])

    cv.box34(15, 9, 29, 27, top_h=5, ramp=tl, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(17, 27, 11, tl[3])
    cv.hline(16, 28, 14, st[5])
    cv.hline(16, 28, 15, tl[1])
    cv.vline(18, 15, 26, ku[1])
    cv.vline(26, 15, 26, ku[1])
    # Crisp white cold-chain invoice label + tiny green leaf icon
    cv.rect(20, 17, 24, 22, R["white"][6])
    cv.set(21, 18, R["green"][3])
    cv.set(22, 18, R["green"][4])
    cv.hline(21, 23, 20, ku[3])
    cv.set(24, 24, R["glass"][6])

    # --- Foreground Center-Left: Taped Kraft Parcel Box + Small Courier Mini-Box ---
    cd = R["cedar"]
    cr = R["cream"]
    cv.box34(6, 16, 20, 29, top_h=4, ramp=cd, hi_idx=6, top_idx=5, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(7, 19, 18, cr[5])
    cv.rect(12, 17, 14, 23, cr[4])
    cv.vline(13, 17, 22, cr[5])
    # Express blue-topped courier waybill sticker
    cv.rect(15, 17, 18, 19, R["white"][6])
    cv.hline(15, 18, 17, R["blue"][3])
    cv.hline(8, 10, 24, R["red"][3])
    cv.set(10, 23, R["red"][4])
    cv.hline(8, 10, 26, ku[2])

    # Small flat mailer parcel stacked on right front (x=21..28, y=22..29)
    cv.box34(21, 22, 28, 29, top_h=3, ramp=cd, hi_idx=6, top_idx=5, front_idx=4, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(22, 27, 23, R["teal"][4])
    cv.rect(24, 26, 26, 27, R["white"][6])

    return cv.save("mo2k-c20-parcel-doorstep.png")


# ---------------------------------------------------------------------------
# 3. mo2k-c20-ladder-car-basket (3x2 = 48x32, Form-Class A)
#    Steel Korean moving-lift aluminum carrier platform loaded with a padded
#    wrapped dresser, quilted moving blankets, and taped cartons.
# ---------------------------------------------------------------------------
def gen_ladder_car_basket() -> Path:
    cv = Canvas(48, 32)
    cv.ground_shadow(2, 28, 46, 31)

    st = R["steel"]
    ku = R["kuro"]
    nv = R["navy"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]

    # Bottom steel carrier subframe, side lift-rail brackets, & guide rollers (사다리차 운반카 하부 레일)
    cv.rect(5, 27, 42, 29, ku[1])
    for rx in (7, 16, 31, 39):
        cv.rect(rx, 28, rx + 2, 30, ku[0])
        cv.set(rx + 1, 29, st[4])
    # Outer side steel carriage brackets & cable hooks (x=2..3 and x=44..45)
    cv.rect(2, 18, 3, 26, ku[1])
    cv.vline(2, 19, 25, st[4])
    cv.rect(44, 18, 45, 26, ku[1])
    cv.vline(45, 19, 25, st[3])

    # Back upper aluminum safety bar visible behind cargo (x=4..43, y=10..13)
    cv.rect(4, 10, 43, 13, st[1])
    cv.hline(5, 42, 11, st[4])
    cv.hline(5, 42, 12, st[2])

    # --- Cargo Item 1 (Left, x=6..22, y=3..22): Tall Dresser Wrapped in Quilted Navy Moving Pad ---
    cv.box34(6, 3, 22, 22, top_h=6, ramp=nv, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    for y in range(4, 9):
        for x in range(7, 22):
            if (x + y) % 4 == 0:
                cv.set(x, y, nv[3])
    for y in range(11, 21):
        for x in range(7, 22):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                cv.set(x, y, nv[2])
            elif (x + y) % 4 == 2 and x < 19:
                cv.set(x, y, nv[4])
    # Peek of warm wooden dresser drawer edge & brass knob at bottom gap of blanket
    cv.rect(11, 18, 17, 21, R["floorwood"][2])
    cv.hline(11, 17, 19, R["floorwood"][4])
    cv.set(14, 20, yl[4])

    # --- Cargo Item 2 (Center, x=22..34, y=6..22): Stacked Taped Moving Cartons ---
    cv.box34(22, 6, 34, 22, top_h=5, ramp=cd, hi_idx=6, top_idx=5, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(23, 33, 16, cd[0])
    cv.hline(23, 33, 17, cd[4])
    cv.hline(23, 33, 8, R["cream"][5])
    cv.rect(27, 7, 29, 14, R["cream"][4])
    cv.rect(24, 12, 26, 14, R["white"][6])
    cv.set(25, 13, R["red"][3])

    # --- Cargo Item 3 (Right, x=34..42, y=8..22): Folded Olive-Green & Blue Quilted Moving Blankets ---
    md = R["midori"]
    cv.box34(34, 8, 42, 22, top_h=5, ramp=md, hi_idx=6, top_idx=5, front_idx=4, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(35, 41, 16, md[1])
    cv.hline(35, 41, 17, R["blue"][4])
    cv.rect(35, 18, 41, 21, R["blue"][3])
    cv.hline(35, 41, 19, R["blue"][2])

    # --- Bright Orange Ratchet Tie-Down Straps (주황색 깔깔이 바) binding the whole load! ---
    cv.vline(13, 3, 21, og[4])
    cv.vline(14, 3, 21, og[3])
    cv.set(13, 9, og[5])
    cv.rect(13, 14, 14, 16, st[5])  # steel ratchet buckle
    cv.hline(6, 42, 14, og[4])
    cv.hline(6, 42, 15, og[2])
    cv.rect(28, 14, 29, 15, st[5])

    # --- Front & Side Extruded Aluminum Carrier Basket Gate (사다리차 알루미늄 난간/바스켓, y=19..28) ---
    cv.rect(3, 11, 5, 28, st[0])
    cv.hline(4, 4, 12, st[6])  # corner post top cap
    cv.vline(4, 13, 27, st[5])
    cv.rect(42, 11, 44, 28, st[0])
    cv.hline(43, 43, 12, st[6])
    cv.vline(43, 13, 27, st[4])

    # Front corrugated aluminum sidewall gate with 2px 3/4 top rail thickness (y=19..28)
    cv.rect(4, 19, 43, 28, st[0])
    cv.hline(5, 42, 19, st[5])
    cv.hline(5, 42, 20, st[6])  # gleaming front arris of top rail
    cv.hline(5, 42, 21, st[2])
    cv.hline(5, 42, 22, st[4])
    cv.hline(5, 42, 23, st[5])  # middle extruded rib
    cv.hline(5, 42, 24, st[3])
    cv.hline(5, 42, 25, st[2])
    for gx in (15, 24, 33):
        cv.vline(gx, 20, 25, st[5])
        cv.vline(gx + 1, 20, 25, st[1])
    # Yellow/dark safety hazard chevron bar along bottom rim (y=26..27)
    for x in range(5, 43):
        is_yel = ((x // 2) % 2 == 0)
        cv.set(x, 26, yl[4] if is_yel else ku[1])
        cv.set(x, 27, yl[3] if is_yel else ku[0])

    return cv.save("mo2k-c20-ladder-car-basket.png")


# ---------------------------------------------------------------------------
# 4. mo2k-c20-paint-reno-kit (2x2 = 32x32, Form-Class C)
#    DIY home-renovation drop-cloth cluster: open pastel-blue & cream paint cans,
#    paint tray with roller, wooden stepladder, and masking tape.
# ---------------------------------------------------------------------------
def gen_paint_reno_kit() -> Path:
    cv = Canvas(32, 32)

    kn = R["kinari"]
    cr = R["cream"]
    ku = R["kuro"]
    fw = R["floorwood"]
    wd = R["wood"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]

    # --- Base: Wrinkled Canvas Drop Cloth (보양 천, x=2..29, y=15..29) ---
    cv.ground_shadow(3, 27, 29, 30)
    cloth_rows = [
        (15, 6, 26),
        (16, 4, 28),
        (17, 3, 29),
        (18, 2, 29),
        (19, 2, 30),
        (20, 2, 30),
        (21, 3, 30),
        (22, 2, 29),
        (23, 2, 29),
        (24, 3, 30),
        (25, 3, 29),
        (26, 4, 28),
        (27, 5, 27),
        (28, 7, 25),
    ]
    for y, x0, x1 in cloth_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28 or (y == 15):
                cv.set(x, y, kn[0])
            elif y == 27:
                cv.set(x, y, kn[2])
            else:
                fold = ((x * 3 + y * 2) % 7 == 0)
                hi = ((x + y) % 5 == 0) and y < 25
                cv.set(x, y, kn[3] if fold else (kn[5] if hi else kn[4]))
    for sx, sy, sc in [(8, 20, gl[5]), (9, 21, gl[6]), (27, 25, cr[6]), (11, 26, gl[5])]:
        cv.set(sx, sy, sc)

    # --- Back-left: Compact Wooden A-Frame Stepladder (목재 접이식 사다리, x=3..14, y=2..22) ---
    for y in range(5, 19):
        bx_l = 6 + (y - 5) // 6
        bx_r = 12 + (y - 5) // 5
        cv.set(bx_l, y, wd[1])
        cv.set(bx_l + 1, y, wd[2])
        cv.set(bx_r, y, wd[1])
        cv.set(bx_r + 1, y, wd[2])
    cv.hline(7, 13, 12, wd[2])

    # Top wooden platform cap (3px 3/4 top face at y=2..4)
    cv.rect(4, 2, 13, 5, wd[0])
    cv.hline(5, 12, 2, fw[5])
    cv.hline(5, 12, 3, fw[4])
    cv.hline(5, 12, 4, fw[2])
    cv.set(13, 4, st[4])

    # Front wooden ladder rails descending (x=3..5 and x=10..12, y=5..22)
    for y in range(5, 23):
        lx = 4 - (y - 5) // 10
        rx = 11 - (y - 5) // 12
        cv.set(lx - 1, y, wd[0])
        cv.set(lx, y, fw[4])
        cv.set(lx + 1, y, fw[2])
        cv.set(rx, y, fw[4])
        cv.set(rx + 1, y, fw[2])
        cv.set(rx + 2, y, wd[0])

    for sy in (8, 13, 18):
        cv.hline(4, 11, sy, fw[5])
        cv.hline(4, 11, sy + 1, wd[2])
    # Pink wiping rag draped over middle step
    pk = R["pink"]
    cv.rect(5, 13, 7, 16, pk[3])
    cv.vline(5, 13, 15, pk[5])
    cv.set(7, 16, pk[1])

    # --- Back-Right: Smaller Open Cream Paint Can (크림색 페인트통, x=23..29, y=10..19) ---
    for y in range(13, 19):
        for x in range(23, 30):
            if x in (23, 29):
                cv.set(x, y, st[0])
            elif x == 24:
                cv.set(x, y, st[5])
            elif x in (25, 26, 27):
                cv.set(x, y, R["yellow"][4] if 15 <= y <= 17 else st[3])
            else:
                cv.set(x, y, st[2])
    cv.hline(24, 28, 19, st[0])
    # 4px elliptical open top filled with warm cream paint (y=10..13)
    cv.hline(24, 28, 10, st[2])
    cv.hline(23, 29, 11, st[5])
    cv.hline(24, 28, 11, cr[5])
    cv.hline(24, 28, 12, cr[6])
    cv.hline(24, 28, 13, st[5])
    cv.vline(26, 13, 15, cr[6])  # cream paint drip

    # --- Center-Right: Larger Open Pastel-Blue Paint Can (하늘색 페인트통, x=15..23, y=7..19) ---
    for y in range(10, 19):
        for x in range(15, 24):
            if x in (15, 23):
                cv.set(x, y, st[0])
            elif x == 16:
                cv.set(x, y, st[5])
            elif 17 <= x <= 21 and 13 <= y <= 17:
                # Distinct royal-blue & white paint brand label band!
                cv.set(x, y, bl[3] if y in (13, 14) else R["white"][5])
            elif x == 22:
                cv.set(x, y, st[2])
            else:
                cv.set(x, y, st[3])
    cv.hline(16, 22, 19, st[0])  # crisp dark base rim separating can from tray below!
    # 4px elliptical open top filled with glossy pastel sky-blue paint (y=7..10)
    cv.hline(17, 21, 7, st[2])
    cv.hline(16, 22, 8, st[5])
    cv.hline(17, 21, 8, gl[5])
    cv.hline(16, 22, 9, gl[6])
    cv.set(15, 9, st[4])
    cv.set(23, 9, st[1])
    cv.hline(16, 22, 10, st[5])
    cv.set(18, 8, R["white"][6])  # wet paint shine
    cv.vline(19, 10, 13, gl[6])   # pastel-blue paint drip over rim!

    # --- Foreground Center-Right: Plastic Paint Roller Tray + Roller (x=12..29, y=21..27) ---
    cv.rect(12, 21, 24, 27, ku[0])
    cv.hline(13, 23, 21, ku[4])  # top tray rim
    cv.rect(13, 22, 23, 26, ku[2])
    # Pool of pastel-blue paint in left well of tray
    cv.rect(14, 22, 18, 25, gl[5])
    cv.hline(14, 17, 22, gl[6])
    # Fluffy white/blue paint roller cylinder resting across right half of tray + red handle
    cv.rect(18, 22, 23, 24, R["white"][6])
    cv.hline(18, 20, 24, gl[6])
    cv.hline(18, 23, 22, R["white"][5])
    cv.hline(23, 24, 23, st[5])  # chrome roller arm
    cv.hline(25, 29, 23, R["red"][4])
    cv.hline(25, 29, 24, R["red"][2])

    # --- Foreground Left: Mint/Green Masking Tape Roll (마스킹 테이프, x=4..10, y=22..27) ---
    tl = R["teal"]
    cv.rect(5, 22, 9, 27, tl[1])
    cv.set(4, 24, tl[1])
    cv.set(4, 25, tl[1])
    cv.set(10, 24, tl[1])
    cv.set(10, 25, tl[1])
    cv.rect(5, 23, 9, 25, tl[4])
    cv.hline(6, 8, 22, tl[5])
    cv.hline(5, 9, 26, tl[2])
    cv.rect(6, 23, 8, 24, R["cedar"][4])
    cv.set(7, 24, kn[3])

    return cv.save("mo2k-c20-paint-reno-kit.png")


# ---------------------------------------------------------------------------
# 5. mo2k-c20-laundry-drying-r (3x2 = 48x32, Form-Class C)
#    Sunlit Korean balcony/rooftop stainless folding laundry drying rack
#    draped with crisp white sheets, pastel shirts, and colorful clothespins.
# ---------------------------------------------------------------------------
def gen_laundry_drying_r() -> Path:
    cv = Canvas(48, 32)
    st = R["steel"]
    bl = R["blue"]
    ku = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]

    cv.ground_shadow(7, 27, 40, 30)

    # --- Back Stainless Frame & Rear X-Legs (darker steel[1..3], offset higher y=25) ---
    cv.hline(12, 35, 25, st[2])
    cv.line(13, 25, 24, 12, st[2])
    cv.line(34, 25, 23, 12, st[2])
    cv.line(4, 5, 13, 8, st[3])
    cv.hline(13, 34, 8, st[3])
    cv.line(34, 8, 43, 5, st[3])
    cv.line(6, 7, 13, 10, st[4])
    cv.hline(13, 34, 10, st[4])
    cv.line(34, 10, 41, 7, st[4])

    # --- Front X-Legs (brighter steel[4..6], grounded lower at y=28 with blue plastic feet) ---
    cv.hline(11, 36, 28, st[4])
    cv.hline(11, 36, 29, ku[1])
    for fx, fy in [(10, 28), (36, 28), (11, 25), (35, 25)]:
        cv.rect(fx, fy, fx + 1, fy + 1, bl[3])
    cv.line(12, 28, 25, 13, st[5])
    cv.line(13, 28, 26, 13, st[2])
    cv.line(35, 28, 22, 13, st[5])
    cv.line(34, 28, 21, 13, st[2])
    cv.rect(23, 19, 24, 20, bl[4])
    cv.hline(17, 30, 22, st[4])
    cv.hline(18, 29, 23, st[2])

    # --- Draped Laundry Item 1 (Left gull-wing, x=5..11, y=6..21): Yellow Hand Towel & Striped Socks ---
    cv.rect(5, 6, 8, 19, yl[2])
    cv.rect(5, 6, 7, 9, yl[5])
    cv.rect(5, 10, 7, 18, yl[4])
    cv.hline(5, 7, 17, wh[6])
    cv.set(6, 5, rd[4])
    cv.rect(9, 8, 11, 15, wh[5])
    cv.hline(9, 11, 8, pk[4])
    cv.hline(9, 11, 11, pk[3])
    cv.rect(10, 14, 12, 16, pk[4])
    cv.set(10, 7, bl[4])

    # --- Draped Laundry Item 2 (Center-Left, x=14..23, y=8..26): Crisp Sunlit White Bedsheet ---
    # Soft cool-white fabric border + 4px deep 3/4 sunlit top fold + breezy wave hem
    cv.rect(14, 8, 23, 25, cw[2])
    cv.vline(23, 9, 25, cw[1])
    cv.rect(15, 8, 22, 11, wh[6])
    cv.hline(15, 22, 10, cw[4])  # sag between rear & front drying wires
    cv.hline(15, 22, 11, wh[6])  # sunlit front wire fold!
    for y in range(12, 25):
        for x in range(15, 23):
            if x in (15, 16, 19, 20):
                c = wh[6] if y < 23 else wh[5]
            elif x in (18, 22):
                c = cw[3]
            else:
                c = wh[5]
            cv.set(x, y, c)
    # Gentle breezy scalloped bottom hem (y=25..26)
    for x in (15, 16, 19, 20, 21):
        cv.set(x, 25, cw[4])
        cv.set(x, 26, cw[1])
    for x in (17, 18, 22):
        cv.set(x, 25, cw[1])
    # Mint clothespins clipping top corners
    cv.set(15, 10, tl[5])
    cv.set(15, 11, tl[4])
    cv.set(22, 10, tl[5])
    cv.set(22, 11, tl[4])

    # --- Draped Laundry Item 3 (Center-Right, x=25..34, y=8..23): Pastel Blue Shirt & Pink Tee ---
    # Sky-blue button shirt with visible left/right short sleeves & collar V-neck!
    cv.rect(25, 8, 29, 23, gl[3])
    cv.rect(25, 8, 28, 11, gl[6])   # 3/4 top shoulder fold
    cv.rect(25, 12, 28, 22, gl[5])
    cv.set(27, 11, wh[6])           # crisp shirt collar V
    cv.vline(27, 12, 22, wh[6])     # button placket
    cv.rect(24, 11, 24, 15, gl[5])  # hanging left sleeve!
    cv.set(24, 15, gl[3])
    cv.set(26, 9, yl[4])            # yellow clothespin

    # Soft pastel-pink T-shirt with short right sleeve & stripe graphic (x=30..34, y=9..22)
    cv.rect(30, 9, 34, 21, pk[2])
    cv.rect(30, 9, 33, 11, pk[5])
    cv.rect(30, 12, 33, 20, pk[4])
    cv.rect(34, 12, 35, 15, pk[3])  # right T-shirt sleeve!
    cv.hline(30, 33, 15, wh[6])
    cv.set(32, 9, rd[4])            # red clothespin

    # --- Draped Laundry Item 4 (Right gull-wing, x=36..42, y=6..20): Mint Checkered Towel ---
    cv.rect(36, 6, 41, 20, tl[2])
    cv.rect(37, 6, 40, 9, tl[5])
    for y in range(10, 20):
        for x in range(37, 41):
            cv.set(x, y, wh[6] if ((x + y) % 2 == 0 and y % 3 == 0) else tl[4])
    cv.set(39, 5, yl[4])

    # --- Front Gull-Wing Stainless Rack Tubes & Blue Plastic Hinges ---
    cv.line(3, 7, 13, 12, st[6])
    cv.line(3, 8, 13, 13, st[2])
    cv.line(3, 5, 3, 7, st[5])
    cv.line(34, 12, 44, 7, st[6])
    cv.line(34, 13, 44, 8, st[2])
    cv.line(44, 5, 44, 7, st[5])
    for hx in (12, 13, 24, 34, 35):
        if hx in (13, 34):
            cv.rect(hx, 11, hx + 1, 13, bl[4])
            cv.set(hx, 11, bl[5])
        else:
            cv.set(hx, 12, st[6])
            cv.set(hx, 13, st[2])

    # Cute light-blue plastic clothespin basket hooked on right-front joint (x=35..39, y=14..18)
    cv.rect(35, 14, 39, 18, bl[1])
    cv.rect(36, 15, 38, 17, bl[4])
    cv.set(36, 14, rd[4])
    cv.set(38, 14, yl[4])

    return cv.save("mo2k-c20-laundry-drying-r.png")


# ---------------------------------------------------------------------------
# 6. mo2k-c20-kimchi-jars-onggi (3x2 = 48x32, Form-Class C)
#    Nostalgic Korean rooftop/courtyard stone terrace holding three glossy
#    chestnut-brown glazed earthenware onggi kimchi & soy-sauce crocks with
#    elliptical lids.
# ---------------------------------------------------------------------------
def draw_onggi(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    rx_lid: int,
    rx_belly: int,
    rx_base: int,
    lid_h: int,
    has_orchid: bool = False,
    has_geumjul: bool = False,
) -> None:
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    cr = R["cream"]

    y_neck = y_top + lid_h
    body_h = max(1, y_bot - y_neck)

    for y in range(y_neck, y_bot + 1):
        t = (y - y_neck) / body_h
        bulge = math.sin(math.pi * (0.12 + 0.78 * t))
        rx = int(round(rx_base + (rx_belly - rx_base) * bulge))
        if y == y_bot:
            rx = max(2, rx_base - 1)
        x0, x1 = cx - rx, cx + rx
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / span
            if x == x0 or x == x1 or y == y_bot:
                c = dw[1]
            elif y == y_neck:
                c = dw[2]
            elif 0.16 <= u <= 0.28 and 0.18 <= t <= 0.55:
                c = cr[5] if (0.20 <= u <= 0.24 and 0.24 <= t <= 0.38) else fw[4]
            elif u < 0.16:
                c = ch[3]
            elif u < 0.48:
                c = fw[2] if t < 0.65 else wd[3]
            elif u < 0.74:
                c = wd[2] if t < 0.75 else dw[3]
            else:
                c = dw[2]
            cv.set(x, y, c)

    if has_orchid:
        by = y_neck + int(body_h * 0.36)
        for dx in range(-rx_belly + 3, rx_belly - 2):
            wy = by + (1 if (dx % 4 in (1, 2)) else 0)
            c_band = cr[4] if dx < 0 else R["cedar"][4]
            cv.set(cx + dx, wy, c_band)

    if has_geumjul:
        gy = y_neck + 2
        for dx in range(-rx_belly + 2, rx_belly - 1):
            cv.set(cx + dx, gy, R["straw"][4] if (dx % 2 == 0) else R["straw"][3])
        cv.set(cx - 2, gy + 1, R["red"][4])
        cv.set(cx - 2, gy + 2, R["red"][3])
        cv.set(cx + 2, gy + 1, R["red"][3])
        cv.set(cx, gy + 1, R["kuro"][0])

    for dy in range(lid_h):
        v = (dy + 0.5) / lid_h
        erx = int(round(rx_lid * math.sqrt(max(0.18, 1.0 - ((2 * v - 1.0) ** 2) * 0.72))))
        y = y_top + dy
        x0, x1 = cx - erx, cx + erx
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (dy == 0):
                c = dw[1]
            elif dy == lid_h - 1:
                c = ch[4] if x < cx + 2 else wd[2]
            else:
                u = (x - x0) / max(1, x1 - x0)
                if 0.18 <= u <= 0.38 and dy <= lid_h // 2:
                    c = fw[5]
                elif u < 0.55:
                    c = ch[4]
                elif u < 0.8:
                    c = wd[3]
                else:
                    c = dw[3]
            cv.set(x, y, c)

    ky = y_top + max(0, lid_h // 2 - 2)
    cv.rect(cx - 1, ky, cx + 1, ky + 1, dw[2])
    cv.set(cx - 1, ky, fw[5])
    cv.set(cx, ky, ch[4])
    cv.set(cx, ky + 1, wd[3])


def gen_kimchi_jars_onggi() -> Path:
    cv = Canvas(48, 32)
    st = R["stone"]
    ms = R["moss"]

    cv.ground_shadow(2, 28, 46, 31)

    # --- Stone Jangdokdae Terrace Pedestal (장독대 석축 단, x=2..45, y=16..29) ---
    cv.rect(2, 16, 45, 29, st[0])
    for y in range(17, 22):
        for x in range(3, 45):
            c = st[5] if (y == 17 and x < 41) else st[4]
            if (x in (15, 28, 39) and y >= 18):
                c = st[3]
            cv.set(x, y, c)
    cv.hline(3, 44, 22, st[6])
    cv.hline(3, 44, 23, st[1])
    for y in range(24, 29):
        for x in range(3, 45):
            c = st[3] if x < 38 else st[2]
            if y == 26:
                c = st[2]
            if (y < 26 and x in (11, 22, 34)) or (y >= 26 and x in (7, 17, 29, 40)):
                c = st[1]
            if y == 24 and x not in (11, 22, 34):
                c = st[4]
            cv.set(x, y, c)
    for mx, my, mc in [(6, 28, ms[2]), (7, 28, ms[3]), (8, 27, ms[3]), (39, 28, ms[2]), (40, 28, ms[3])]:
        cv.set(mx, my, mc)

    cv.ellipse_fill(34.5, 20.0, 6.2, 1.6, st[1])
    cv.ellipse_fill(20.5, 20.5, 7.2, 1.8, st[1])
    cv.ellipse_fill(9.0, 21.2, 4.5, 1.4, st[1])

    draw_onggi(cv, cx=34, y_top=5, y_bot=20, rx_lid=6, rx_belly=6, rx_base=4, lid_h=5, has_geumjul=True)
    draw_onggi(cv, cx=20, y_top=2, y_bot=21, rx_lid=7, rx_belly=7, rx_base=5, lid_h=6, has_orchid=True)
    draw_onggi(cv, cx=9, y_top=10, y_bot=21, rx_lid=4, rx_belly=5, rx_base=3, lid_h=4, has_orchid=True)

    return cv.save("mo2k-c20-kimchi-jars-onggi.png")


# ---------------------------------------------------------------------------
# 7. mo2k-c20-mattress-bulky-w (3x2 = 48x32, Form-Class A)
#    Realistic neighborhood curb bulky-waste pickup cluster: leaning quilted
#    mattress and broken desk chair tagged with official pink/yellow disposal stickers.
# ---------------------------------------------------------------------------
def gen_mattress_bulky_w() -> Path:
    cv = Canvas(48, 32)
    cv.ground_shadow(2, 27, 46, 30)

    kn = R["kinari"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["stone"]
    ku = R["kuro"]
    yl = R["yellow"]
    pk = R["pink"]
    nv = R["navy"]

    # --- Left-to-Center (x=3..29, y=4..29): Thick Quilted Pillow-Top Spring Mattress Block ---
    matt_ramp = [
        cw[0],  # 0 piped grey-blue seam outline (#5c6480)
        cw[1],  # 1 under-piping eave shadow (#8088a0)
        kn[2],  # 2 lower/right warm scuff shade (#b8a49e)
        kn[4],  # 3 warm ivory mattress body (#ecd6c6)
        kn[5],  # 4 sunlit cream-white top gusset (#f6ead8)
        wh[6],  # 5 crisp bright piping highlight (#fcfaf4)
    ]
    cv.box34(3, 4, 29, 29, top_h=6, ramp=matt_ramp, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    # Softly rounded pillow-top corners (1px cut at outer 4 corners)
    for cx_cut, cy_cut in [(3, 4), (29, 4), (3, 29), (29, 29)]:
        cv.set(cx_cut, cy_cut, TRANSPARENT)
    for cx_in, cy_in in [(4, 5), (28, 5), (4, 28), (28, 28)]:
        cv.set(cx_in, cy_in, cw[0])

    # Quilted pillow-top gusset tufts & fabric carry handles on the 6px 3/4 top face
    for tx in range(7, 26, 5):
        cv.set(tx, 7, kn[3])
        cv.set(tx + 1, 7, wh[6])
    cv.hline(8, 11, 9, cw[2])   # side-gusset handle loop 1
    cv.hline(21, 24, 9, cw[2])  # side-gusset handle loop 2

    # Diamond-tufted quilted mattress stitching across front face (y=12..27)
    for y in range(12, 28):
        for x in range(5, 28):
            if (x + y) % 6 == 0 and (x - y) % 6 == 0:
                cv.set(x, y, cw[2])
                cv.set(x + 1 if x < 27 else x, y, wh[6])
            elif (x + y) % 6 == 0 or (x - y) % 6 == 0:
                cv.set(x, y, kn[3])
    # Realistic curb wear: fabric corner guards & bottom dust smudge + tying twine
    cv.rect(4, 26, 6, 28, cw[2])
    cv.rect(26, 26, 28, 28, cw[2])
    cv.rect(22, 25, 25, 27, st[4])
    cv.vline(8, 4, 28, R["cream"][3])

    # *** Official Korean Municipal Bulky-Waste Sticker #1 (대형폐기물 스티커) ***
    cv.rect(13, 14, 21, 20, cw[1])
    cv.rect(14, 15, 20, 19, wh[6])
    cv.hline(14, 20, 15, yl[4])
    cv.hline(14, 17, 16, yl[5])
    cv.hline(18, 20, 16, pk[4])
    cv.hline(15, 19, 18, ku[2])
    cv.set(19, 18, R["red"][3])

    # --- Right Side (x=30..45, y=8..29): Broken Swivel Office Desk Chair ---
    # 5-star caster base on ground (x=31..43, y=26..29) + snapped leg & loose caster wheel!
    cv.line(31, 28, 36, 26, ku[3])
    cv.line(41, 28, 37, 26, ku[2])
    cv.vline(36, 23, 27, ku[1])
    cv.vline(37, 23, 27, R["steel"][4])
    for wx in (31, 36, 40):
        cv.rect(wx, 28, wx + 1, 29, ku[0])
        cv.set(wx, 28, ku[3])
    # Snapped-off caster leg lying beside chair (x=42..45, y=28..29)
    cv.hline(42, 44, 28, ku[4])
    cv.rect(44, 28, 45, 29, ku[0])

    # Crooked/tilted dark-navy mesh backrest (x=32..43, y=8..17)
    for y in range(8, 17):
        lean = (y - 8) // 5
        x0 = 32 + lean
        x1 = 42 + (1 if y >= 11 else 0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 8:
                cv.set(x, y, nv[0])
            elif y in (9, 10):
                cv.set(x, y, ku[5] if y == 9 else nv[3])
            else:
                cv.set(x, y, nv[2] if ((x + y) % 2 == 0) else nv[1])
    cv.line(37, 16, 38, 19, ku[1])

    # 3/4 padded seat cushion (x=31..43, y=18..23)
    cv.box34(31, 18, 43, 23, top_h=3, ramp=ku, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    # Crooked drooping left T-armrest (x=30..31, y=16..21) + broken right armrest stub
    cv.vline(30, 17, 21, ku[2])
    cv.line(29, 17, 32, 16, ku[4])
    cv.set(43, 20, R["steel"][4])
    # Torn upholstery patch revealing yellow sponge foam on seat!
    cv.rect(39, 19, 41, 20, R["cream"][4])
    cv.set(40, 19, yl[4])

    # *** Official Pink/Yellow Bulky-Waste Sticker #2 on chair backrest ***
    cv.rect(34, 11, 39, 14, wh[6])
    cv.hline(34, 39, 11, pk[4])
    cv.hline(34, 37, 12, yl[4])
    cv.set(38, 13, R["red"][3])
    cv.hline(35, 37, 13, ku[2])

    return cv.save("mo2k-c20-mattress-bulky-w.png")


# ---------------------------------------------------------------------------
# 8. mo2k-c20-carpet-roll-move (2x2 = 32x32, Form-Class C)
#    Moving-in apartment vignette of a rolled patterned wool rug,
#    bubble-wrapped floor mirror, and taped lamp shade box.
# ---------------------------------------------------------------------------
def gen_carpet_roll_move() -> Path:
    cv = Canvas(32, 32)
    cv.ground_shadow(2, 27, 30, 30)

    fw = R["floorwood"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    br = R["brick"]
    nv = R["navy"]
    cr = R["cream"]
    cd = R["cedar"]
    yl = R["yellow"]

    # --- Back-Right (x=11..25, y=4..27): Bubble-Wrapped Full-Length Floor Mirror ---
    # Oak wooden mirror frame with 3px 3/4 top thickness (y=4..6)
    cv.rect(11, 4, 25, 27, fw[0])
    cv.hline(12, 24, 4, fw[5])
    cv.hline(12, 24, 5, fw[4])
    cv.hline(12, 24, 6, fw[2])
    for y in range(7, 27):
        cv.set(12, y, fw[4])
        cv.set(24, y, fw[2])
    cv.hline(12, 24, 26, fw[3])

    # Clean glossy mirror glass interior (y=7..25, x=13..23)
    for y in range(7, 26):
        for x in range(13, 24):
            d = x + y
            if d in (24, 25):
                c = wh[6]
            elif d in (26, 30):
                c = cw[5]
            elif x < 19:
                c = gl[5]
            else:
                c = gl[4]
            cv.set(x, y, c)

    # Smooth translucent bubble-wrap protective hood covering upper 2/3 of mirror (y=4..19)
    # Soft pale-cyan wrap border + subtle spaced bubble glints (clean, zero checkerboard noise!)
    cv.vline(11, 5, 19, gl[3])
    cv.vline(25, 5, 19, gl[2])
    cv.hline(12, 24, 4, cw[5])
    cv.hline(12, 24, 19, gl[6])
    for by in (7, 12, 15):
        for bx in (14, 18, 22):
            cv.set(bx, by, cw[5])
            cv.set(bx + 1, by, gl[6])
    # Two crisp tan/yellow packing tape straps wrapping horizontally around mirror (y=9..10, y=16)
    cv.hline(11, 25, 9, cr[5])
    cv.hline(11, 25, 10, yl[3])
    cv.hline(11, 25, 16, cr[5])

    # --- Left (x=3..10, y=2..29): Tall Rolled Patterned Wool Rug (말아놓은 패턴 러그) ---
    for fx in (4, 6, 8, 9):
        cv.set(fx, 2, cr[6])
        cv.set(fx, 29, cr[5])
    # Smooth cylindrical rug body (x=3..10, y=5..28) with terracotta, cream, and navy bands
    for y in range(5, 29):
        for x in range(3, 11):
            if x in (3, 10) or y == 28:
                c = br[0]
            else:
                band = (y // 4) % 3
                if band == 0:
                    c = br[5] if x <= 5 else (br[4] if x <= 7 else br[2])
                elif band == 1:
                    motif = (x in (5, 7)) and (y % 4 in (1, 2))
                    if motif:
                        c = nv[3] if x <= 6 else nv[2]
                    else:
                        c = cr[6] if x <= 5 else (cr[5] if x <= 7 else cr[3])
                else:
                    c = nv[4] if x <= 5 else (nv[3] if x <= 7 else nv[1])
            cv.set(x, y, c)
    # Two white tying straps knotted around the rolled rug (y=12, y=22)
    for ty in (12, 22):
        cv.hline(3, 10, ty, wh[5])
        cv.set(5, ty, wh[6])
        cv.set(6, ty + 1, wh[6])
    # 4px elliptical spiral cross-section top cap (y=3..6)
    cv.hline(4, 9, 3, br[1])
    cv.hline(3, 10, 4, cr[6])
    cv.hline(3, 10, 5, cr[5])
    cv.hline(4, 9, 6, br[2])
    cv.hline(5, 8, 4, br[4])
    cv.set(6, 4, nv[2])
    cv.set(7, 5, br[3])
    cv.set(5, 5, cr[6])

    # --- Front-Right (x=15..29, y=12..29): Taped Lamp Shade Box + Pleated Table Lamp Shade ---
    cv.box34(15, 18, 29, 29, top_h=4, ramp=cd, hi_idx=6, top_idx=5, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    cv.hline(16, 28, 20, cr[5])
    cv.rect(21, 19, 23, 24, cr[4])
    cv.rect(17, 23, 20, 27, wh[5])
    cv.hline(18, 19, 24, R["ink"][2])
    cv.set(18, 25, R["ink"][2])
    cv.hline(18, 19, 26, R["red"][3])

    # Pleated cream fabric lamp shade + brass finial cushioned on top of carton (x=18..26, y=12..19)
    cv.hline(18, 26, 19, cw[5])
    for y in range(13, 19):
        spread = (y - 13) // 2
        x0, x1 = 19 - spread, 25 + spread
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 18:
                cv.set(x, y, cr[1])
            else:
                pleat = (x % 2 == 0)
                cv.set(x, y, (cr[6] if pleat else cr[5]) if x < 23 else (cr[4] if pleat else cr[3]))
    cv.hline(20, 24, 12, cr[2])
    cv.hline(19, 25, 13, cr[6])
    cv.hline(20, 24, 13, cr[3])
    cv.set(22, 12, yl[4])
    cv.hline(20, 24, 14, cr[6])

    return cv.save("mo2k-c20-carpet-roll-move.png")


# ---------------------------------------------------------------------------
# 9. mo2k-c20-winter-snow-shov (2x2 = 32x32, Form-Class A)
#    Snowy-day neighborhood readiness cluster: wide red snow shovel,
#    white bags of de-icing calcium chloride, and yellow municipal grit bin.
# ---------------------------------------------------------------------------
def gen_winter_snow_shov() -> Path:
    cv = Canvas(32, 32)
    cv.ground_shadow(2, 27, 30, 30)

    yl = R["yellow"]
    og = R["orange"]
    ku = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    bl = R["blue"]
    st = R["steel"]

    # --- Back-Left to Center (x=2..23, y=5..26): Yellow Korean Municipal Grit Bin (제설함) ---
    bin_ramp = [
        yl[0],  # 0 dark amber-brown outline (#4a3020)
        og[1],  # 1 rich eave shadow (#783420)
        yl[2],  # 2 shaded gold-yellow (#aa8024)
        yl[3],  # 3 vivid municipal yellow front (#d4ac38)
        yl[4],  # 4 bright sunlit lid top (#ecd060)
        yl[5],  # 5 pale yellow specular lip (#f8eca0)
    ]
    cv.box34(2, 5, 23, 26, top_h=7, ramp=bin_ramp, hi_idx=5, top_idx=4, front_idx=3, shade_idx=2, eave_idx=1, out_idx=0)
    for rx in (7, 12, 17):
        cv.vline(rx, 6, 11, yl[5])
        cv.vline(rx + 1, 6, 11, yl[3])
    # Fresh white snow drift resting naturally on upper-left of the yellow lid!
    snow_pts = [
        (3, 5), (4, 5), (5, 5), (6, 5), (7, 5), (8, 5), (9, 5),
        (3, 6), (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6),
        (3, 7), (4, 7), (5, 7), (6, 7), (7, 7),
        (3, 8), (4, 8), (5, 8),
    ]
    for sx, sy in snow_pts:
        cv.set(sx, sy, wh[6] if sy <= 6 else cw[4])
    # Dark hasp latch clasp
    cv.rect(12, 12, 13, 13, ku[1])
    cv.set(12, 12, st[5])

    # Crisp Royal-Blue Korean Municipal "제설함" Sign Plate on yellow front (x=6..19, y=14..18)
    # High-contrast royal-blue plaque with white pixel Hangul blocks + 1px yellow chest margin above white sacks!
    cv.rect(6, 14, 19, 18, bl[1])
    cv.rect(7, 15, 18, 17, bl[3])
    for gx in (8, 12, 16):
        cv.rect(gx, 15, gx + 1, 16, wh[6])
    cv.hline(7, 18, 17, rd[4])  # municipal red accent stripe

    # Forklift base cutouts at bottom of yellow grit bin
    cv.rect(17, 25, 20, 26, ku[1])

    # --- Front-Left (x=3..15, y=20..29): Stacked 25kg White Sacks of Calcium Chloride (염화칼슘 포대) ---
    # Lower sack (x=3..15, y=25..29)
    cv.rect(3, 25, 15, 29, cw[0])
    cv.rect(4, 26, 14, 28, cw[4])
    cv.hline(4, 13, 26, wh[6])
    cv.hline(6, 12, 27, bl[3])

    # Upper plump 25kg sack (x=3..15, y=20..25) with 3px rounded 3/4 pillow top (y=20..22)
    cv.border_rect(3, 20, 15, 25, outline=cw[0], fill=cw[4], cut_corners=True)
    cv.rect(4, 21, 13, 22, wh[6])
    cv.hline(5, 13, 23, cw[3])
    cv.hline(6, 11, 22, bl[3])
    cv.set(12, 22, rd[3])

    # --- Right Side (x=19..30, y=3..29): Wide Red Plastic Snow Pusher Shovel (빨간 제설삽) ---
    cv.rect(23, 3, 27, 7, rd[0])
    cv.hline(24, 26, 3, rd[4])
    cv.set(25, 5, TRANSPARENT)
    cv.set(24, 5, TRANSPARENT)
    cv.vline(24, 7, 18, R["cedar"][5])
    cv.vline(25, 7, 18, R["cedar"][2])

    # Wide curved bright-red ribbed snow pusher scoop blade (x=19..30, y=17..29)
    cv.rect(19, 17, 30, 29, rd[0])
    cv.hline(20, 29, 17, rd[5])
    cv.hline(20, 29, 18, rd[4])
    for y in range(19, 28):
        for x in range(20, 30):
            c = rd[3] if x < 28 else rd[2]
            if x in (22, 25, 27):
                c = rd[4] if y < 25 else rd[2]
            if x == 20:
                c = rd[4]
            cv.set(x, y, c)
    cv.rect(24, 18, 25, 22, rd[1])
    cv.vline(24, 18, 21, rd[4])
    # Galvanized steel wear-strip scraping edge along bottom
    cv.hline(20, 29, 28, st[6])
    cv.hline(20, 29, 29, st[2])
    # Clump of fresh white snow clinging to bottom-right of shovel blade!
    cv.rect(27, 26, 29, 27, wh[6])
    cv.set(26, 27, cw[4])

    return cv.save("mo2k-c20-winter-snow-shov.png")


# ---------------------------------------------------------------------------
# 10. mo2k-c20-umbrella-dry-ent (2x2 = 32x32, Form-Class C)
#     Rainy-day doorway rack brimming with clear vinyl, navy, and yellow
#     umbrellas beside a dark absorbent rain doormat.
# ---------------------------------------------------------------------------
def gen_umbrella_dry_ent() -> Path:
    cv = Canvas(32, 32)
    cv.ground_shadow(3, 26, 30, 30)

    ku = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    yl = R["yellow"]
    pk = R["pink"]
    fw = R["floorwood"]
    ap = R["asphalt"]
    pv = R["pavement"]

    # --- Right & Foreground (x=14..30, y=18..29): Dark Absorbent Ribbed Rain Doormat (현관 빗물 흡수 매트) ---
    # Rubber-trimmed charcoal-slate ribbed microfiber doormat with crisp contrast & wet shoe-prints!
    cv.rect(14, 18, 30, 29, ku[0])
    cv.hline(15, 29, 18, ku[3])      # subtle rubber top bevel edge
    cv.rect(15, 19, 29, 28, ap[1])   # dark rubber outer border
    for y in range(20, 28):
        for x in range(16, 29):
            rib = (y % 2 == 0)
            c = pv[3] if rib else pv[2]
            if x == 16 or y == 20:
                c = pv[4]
            cv.set(x, y, c)
    # Two distinct dark wet shoe-print damp patches + rainwater droplet glints!
    for sx, sy in [
        (18, 22), (19, 22), (18, 23), (19, 23), (18, 25), (19, 25),
        (23, 23), (24, 23), (23, 24), (24, 24), (23, 26), (24, 26),
    ]:
        cv.set(sx, sy, ap[0])
    cv.set(20, 24, gl[6])
    cv.set(26, 22, gl[5])

    # --- Left-Back (x=3..17, y=3..27): Metal Umbrella Stand Rack Brimming with Umbrellas ---
    cv.hline(4, 16, 12, ku[2])
    cv.rect(4, 13, 16, 25, ku[0])

    # 1) Clear Vinyl Convenience-Store Umbrella (투명 비닐우산, x=5..8, y=3..24)
    cv.hline(5, 7, 3, wh[6])
    cv.set(4, 4, wh[5])
    cv.set(4, 5, cw[4])
    cv.vline(7, 4, 7, wh[6])
    cv.vline(6, 7, 8, st[5])
    for y in range(8, 25):
        cv.set(5, y, cw[5] if y % 2 == 0 else gl[6])
        cv.set(6, y, wh[6] if y % 3 == 0 else gl[6])
        cv.set(7, y, gl[5])
        cv.set(8, y, gl[3])
    cv.hline(5, 8, 16, wh[6])

    # 2) Classic Deep Navy Umbrella with Wooden J-Handle (남색 장우산, x=9..12, y=5..24)
    cv.hline(9, 11, 5, fw[4])
    cv.set(8, 6, fw[5])
    cv.set(8, 7, fw[3])
    cv.vline(11, 6, 9, fw[4])
    for y in range(9, 25):
        cv.set(9, y, nv[4])
        cv.set(10, y, nv[3])
        cv.set(11, y, nv[2])
        cv.set(12, y, nv[1])
    cv.hline(9, 12, 17, nv[5])
    cv.set(10, 17, st[6])

    # 3) Sunny Yellow Umbrella Leaning Slightly Right (노란 우산, x=13..17, y=4..24)
    cv.hline(14, 16, 4, ku[3])
    cv.set(17, 5, ku[4])
    cv.set(17, 6, ku[2])
    cv.vline(14, 5, 8, ku[3])
    for y in range(8, 25):
        ox = 1 if y < 14 else 0
        cv.set(12 + ox, y, yl[5])
        cv.set(13 + ox, y, yl[4])
        cv.set(14 + ox, y, yl[3])
        cv.set(15 + ox, y, yl[2])
    cv.hline(12, 15, 16, yl[5])

    # 4) Compact Folded Pink 3-Section Umbrella tucked in front-left compartment (x=5..7, y=10..24)
    cv.rect(6, 10, 7, 11, ku[4])
    for y in range(12, 24):
        cv.set(5, y, pk[5])
        cv.set(6, y, pk[4])
        cv.set(7, y, pk[3])

    # --- Front 3/4 Metal Umbrella Rack Frame & Wet Drip Tray ---
    cv.vline(3, 13, 27, ku[0])
    cv.vline(4, 13, 26, st[4])
    cv.vline(16, 13, 26, st[3])
    cv.vline(17, 13, 27, ku[0])
    cv.set(10, 13, st[3])
    cv.set(10, 14, st[3])
    cv.hline(4, 16, 15, st[6])
    cv.hline(4, 16, 16, ku[1])
    cv.hline(4, 16, 20, st[5])
    cv.hline(4, 16, 21, ku[2])
    # Molded bottom rainwater drip pan base with pooled water glint
    cv.rect(3, 24, 17, 27, ku[0])
    cv.hline(4, 16, 24, gl[5])
    cv.set(7, 24, gl[6])
    cv.set(13, 24, gl[6])
    cv.hline(4, 16, 25, st[5])
    cv.hline(4, 16, 26, ku[2])

    return cv.save("mo2k-c20-umbrella-dry-ent.png")


# ---------------------------------------------------------------------------
# Labeled 4x Nearest-Neighbor QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c20-moving-boxes-lg", "3x2", "Class A", gen_moving_boxes_lg),
    ("mo2k-c20-parcel-doorstep", "2x2", "Class C", gen_parcel_doorstep),
    ("mo2k-c20-ladder-car-basket", "3x2", "Class A", gen_ladder_car_basket),
    ("mo2k-c20-paint-reno-kit", "2x2", "Class C", gen_paint_reno_kit),
    ("mo2k-c20-laundry-drying-r", "3x2", "Class C", gen_laundry_drying_r),
    ("mo2k-c20-kimchi-jars-onggi", "3x2", "Class C", gen_kimchi_jars_onggi),
    ("mo2k-c20-mattress-bulky-w", "3x2", "Class A", gen_mattress_bulky_w),
    ("mo2k-c20-carpet-roll-move", "2x2", "Class C", gen_carpet_roll_move),
    ("mo2k-c20-winter-snow-shov", "2x2", "Class A", gen_winter_snow_shov),
    ("mo2k-c20-umbrella-dry-ent", "2x2", "Class C", gen_umbrella_dry_ent),
]


def build_preview_4x(saved_paths: list[tuple[str, str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 286
    cell_h = 208
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c20_b05 (Moving, Delivery, Renovation & Household 10) | 4x Nearest-Neighbor QA",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (stem, grid_s, fclass, p) in enumerate(saved_paths):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(40, 40, 56, 255), outline=(88, 92, 112, 255), width=1)

        spr = Image.open(p).convert("RGBA")
        w4, h4 = spr.width * 4, spr.height * 4
        spr4 = spr.resize((w4, h4), resample=Image.Resampling.NEAREST)

        # Clean left/center placement of 4x sprite with zero overlap against 1x inset
        sx0 = cx0 + 14 + (192 - w4) // 2
        sy0 = cy0 + 26 + (128 - h4) // 2
        for ty in range(0, h4, 16):
            for tx in range(0, w4, 16):
                chk = (54, 54, 72, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (46, 46, 62, 255)
                draw.rectangle(
                    [sx0 + tx, sy0 + ty, min(sx0 + w4 - 1, sx0 + tx + 15), min(sy0 + h4 - 1, sy0 + ty + 15)],
                    fill=chk,
                )
        draw.rectangle([sx0 - 1, sy0 - 1, sx0 + w4, sy0 + h4], outline=(110, 116, 138, 255), width=1)
        sheet.alpha_composite(spr4, (sx0, sy0))

        # 1x actual-scale preview inset neatly in its own right column
        ix0 = cx1 - 56 + (48 - spr.width) // 2
        iy0 = sy0 + (h4 - spr.height) // 2
        draw.rectangle([ix0 - 2, iy0 - 2, ix0 + spr.width + 1, iy0 + spr.height + 1], fill=(52, 52, 70, 255))
        sheet.alpha_composite(spr, (ix0, iy0))
        draw.text((ix0 + 2, iy0 - 14), "1x", fill=(168, 174, 192, 255), font=font)

        short_name = stem.replace("mo2k-c20-", "")
        draw.text((cx0 + 8, cy0 + 6), f"{idx + 1}. {short_name}", fill=(248, 236, 160, 255), font=font)
        draw.text(
            (cx0 + 8, cy1 - 22),
            f"{grid_s} ({spr.width}x{spr.height}px) | {fclass}",
            fill=(184, 200, 216, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    saved: list[tuple[str, str, str, Path]] = []
    for stem, grid_s, fclass, fn in ITEMS:
        out_p = fn()
        saved.append((stem, grid_s, fclass, out_p))
        print(f"Generated: {out_p.name}")
    prev = build_preview_4x(saved)
    print(f"Generated 4x QA sheet: {prev}")


if __name__ == "__main__":
    main()
