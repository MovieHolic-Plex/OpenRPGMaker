#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Batch c03_b06:
원룸 수납·리빙박스·행거·파티션 10종 (Modern Objects 2,000).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Binary alpha (0 or 255), zero pure black (#000000), strict 3/4 orthographic view.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if c is None else c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-storage-trolley-3t (1x2 = 16x32, Form Class C)
# Rolling butter-yellow 3-tier metal utility trolley filled with skincare, snacks, and notebooks
# ---------------------------------------------------------------------------
def draw_storage_trolley_3t() -> Path:
    c = Canvas(1, 2)
    yel = R["yellow"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    pav = R["pavement"]
    pnk = R["pink"]
    wht = R["white"]
    org = R["orange"]
    mid = R["midori"]
    red = R["red"]
    tel = R["teal"]
    nav = R["navy"]
    brk = R["brick"]

    # Ground contact shadow (opaque dark pavement tone, bottom-right bias)
    c.hline(3, 14, 30, pav[1])
    c.hline(4, 13, 29, pav[2])

    # Back caster wheels (higher, darker)
    c.rect(3, 27, 4, 28, kur[1])
    c.rect(11, 27, 12, 28, kur[1])

    # Arched U-handles on left & right sides (top-to-bottom tubular frame)
    # Left arch & pole
    c.set(3, 2, yel[1])
    c.set(2, 3, yel[1])
    c.set(3, 3, yel[5])
    c.set(4, 3, yel[1])
    c.vline(2, 4, 27, yel[1])
    c.vline(3, 4, 27, yel[4])
    # Right arch & pole
    c.set(12, 2, yel[1])
    c.set(11, 3, yel[1])
    c.set(12, 3, yel[4])
    c.set(13, 3, yel[0])
    c.vline(12, 4, 27, yel[3])
    c.vline(13, 4, 27, yel[0])

    def draw_basket(y_top: int, items_fn) -> None:
        # Back rim of metal tray (3/4 open top depth)
        c.hline(3, 12, y_top, yel[1])
        c.hline(3, 12, y_top + 1, yel[2])
        # Interior dark tray bed
        c.rect(3, y_top + 2, 12, y_top + 3, yel[1])
        # Populate items sitting inside tray
        items_fn(y_top)
        # Front butter-yellow curved basket wall (4px tall)
        c.hline(2, 13, y_top + 3, yel[1])
        c.set(2, y_top + 3, yel[1])
        c.hline(3, 11, y_top + 3, crm[5])  # crisp front rim catchlight
        c.set(12, y_top + 3, yel[4])
        # Basket body rows
        c.hline(3, 12, y_top + 4, yel[4])
        c.set(3, y_top + 4, yel[5])
        c.set(12, y_top + 4, yel[3])
        # Subtle perforated mesh slots on front wall
        c.hline(3, 12, y_top + 5, yel[3])
        for mx in (5, 7, 9, 11):
            c.set(mx, y_top + 5, yel[1])
        c.hline(3, 12, y_top + 6, yel[2])
        c.hline(3, 12, y_top + 7, yel[0])
        # Rounded side outlines of basket
        c.vline(2, y_top + 4, y_top + 6, yel[1])
        c.vline(13, y_top + 4, y_top + 6, yel[0])

    def top_items(yt: int) -> None:
        # Skincare: white/pink pump lotion bottle, amber serum, green cream jar
        # Pump bottle (x=4..6)
        c.set(5, yt - 2, wht[4])
        c.hline(5, 6, yt - 3, wht[5])
        c.rect(4, yt - 1, 6, yt + 2, pnk[4])
        c.vline(4, yt - 1, yt + 2, pnk[5])
        c.hline(4, 6, yt, wht[6])  # label
        c.vline(6, yt - 1, yt + 2, pnk[2])
        # Amber serum dropper (x=7..8)
        c.set(7, yt - 2, kur[2])
        c.set(8, yt - 2, wht[5])
        c.rect(7, yt - 1, 8, yt + 2, org[3])
        c.set(7, yt, org[5])
        # Sage cream jar (x=9..11)
        c.hline(9, 11, yt, wht[6])
        c.rect(9, yt + 1, 11, yt + 2, mid[4])
        c.set(11, yt + 1, mid[2])

    def mid_items(yt: int) -> None:
        # Snacks: red potato chip bag + yellow label, teal biscuit tin
        c.hline(4, 7, yt - 1, red[4])
        c.rect(4, yt, 7, yt + 2, red[3])
        c.set(5, yt + 1, yel[5])
        c.set(6, yt + 1, wht[6])
        c.vline(7, yt, yt + 2, red[1])
        # Teal cookie canister (x=8..11)
        c.hline(8, 11, yt - 1, crm[5])
        c.rect(8, yt, 11, yt + 2, tel[3])
        c.vline(8, yt, yt + 2, tel[4])
        c.vline(11, yt, yt + 2, tel[1])

    def bot_items(yt: int) -> None:
        # Notebooks & binders upright/tilted
        c.rect(4, yt - 1, 5, yt + 2, nav[3])
        c.vline(4, yt - 1, yt + 2, nav[4])
        c.rect(6, yt, 7, yt + 2, crm[5])
        c.vline(7, yt, yt + 2, crm[3])
        c.rect(8, yt - 1, 9, yt + 2, brk[4])
        c.set(8, yt, wht[5])
        c.rect(10, yt, 11, yt + 2, mid[3])

    draw_basket(4, top_items)
    draw_basket(12, mid_items)
    draw_basket(20, bot_items)

    # Front caster wheels (lower, brighter swivel forks + rubber wheel)
    c.set(3, 28, stl[4])
    c.rect(3, 29, 4, 30, kur[2])
    c.set(3, 29, kur[4])
    c.set(12, 28, stl[3])
    c.rect(11, 29, 12, 30, kur[1])
    c.set(11, 29, kur[3])

    return c.save("mo2k-c03-storage-trolley-3t")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-storage-ottoman-bx (1x1 = 16x16, Form Class A)
# Square quilted warm-grey linen storage cube ottoman with cushioned hinged lid
# ---------------------------------------------------------------------------
def draw_storage_ottoman_bx() -> Path:
    c = Canvas(1, 1)
    stn = R["stone"]
    kin = R["kinari"]
    pav = R["pavement"]
    wd = R["wood"]

    # Bottom-right contact shadow
    c.hline(3, 14, 15, pav[0])
    c.set(14, 14, pav[0])
    c.set(14, 13, pav[1])

    # Cushioned hinged lid (Class A: 5px rectangular top face y=2..6 + 1px front lip y=7)
    # Outer dark outline of lid
    c.hline(2, 13, 1, stn[0])
    c.vline(1, 2, 7, stn[0])
    c.vline(14, 2, 7, stn[0])

    # Main top cushion face (y=2..6, x=2..13)
    c.rect(2, 2, 13, 6, stn[5])
    c.hline(2, 12, 2, kin[4])  # top-left warm linen catchlight
    c.vline(2, 2, 6, kin[4])
    c.vline(13, 2, 6, stn[4])

    # Soft quilted linen tufting (plump pillowed quadrants + subtle recessed linen tufts)
    c.hline(3, 12, 4, stn[4])
    c.vline(7, 2, 6, stn[4])
    for tx, ty in ((5, 3), (10, 3), (5, 5), (10, 5)):
        c.set(tx, ty, stn[3])
        c.set(tx - 1, ty, kin[5])

    # 1px plump front cushion edge (y=7)
    c.hline(2, 13, 7, kin[4])
    c.hline(3, 10, 7, kin[5])
    c.set(13, 7, stn[3])

    # 1px overhanging lid underside / eave shadow (y=8)
    c.hline(2, 13, 8, stn[1])
    c.set(1, 8, stn[0])
    c.set(14, 8, stn[0])

    # Vertical front linen cube body (x=2..13, y=9..14) — strictly vertical sides!
    c.vline(2, 9, 14, stn[0])
    c.vline(13, 9, 14, stn[0])
    c.hline(2, 13, 14, stn[0])

    c.rect(3, 9, 12, 13, stn[4])
    # Subtle woven linen texture & top-left lighting gradient across front face
    c.vline(3, 9, 13, stn[5])
    c.vline(12, 9, 13, stn[2])
    c.vline(11, 9, 13, stn[3])
    for y in range(9, 14):
        for x in range(4, 11):
            if (x + y) % 2 == 0:
                c.set(x, y, stn[4] if y < 12 else stn[3])
            else:
                c.set(x, y, kin[2] if y < 12 else stn[3])
    # Re-apply under-lid soft shadow at y=9
    c.hline(3, 12, 9, stn[2])
    # Small leather pull loop tab tucked under front lid center (x=7..8, y=8..10)
    c.rect(7, 8, 8, 9, wd[3])
    c.set(7, 9, wd[5])
    c.set(8, 10, stn[1])

    # Tiny dark corner glides at y=14
    c.set(3, 14, stn[0])
    c.set(12, 14, stn[0])

    return c.save("mo2k-c03-storage-ottoman-bx")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-storage-bins-wood (2x2 = 32x32, Form Class A)
# Angled birch organizer rack holding 6 colorful cream, sage, and terracotta tilted storage bins
# ---------------------------------------------------------------------------
def draw_storage_bins_wood() -> Path:
    c = Canvas(2, 2)
    ced = R["cedar"]
    wd = R["wood"]
    crm = R["cream"]
    mid = R["midori"]
    brk = R["brick"]
    pav = R["pavement"]
    stl = R["steel"]
    yel = R["yellow"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow
    c.hline(3, 30, 30, pav[0])
    c.hline(4, 30, 29, pav[1])
    c.vline(30, 26, 29, pav[1])

    # Strict 3/4 orthographic Class A Birch Wood Frame (x=2..29, y=3..29)
    # 5px parallel rectangular birch top board (y=3..7)
    c.hline(2, 29, 2, wd[1])
    c.rect(3, 3, 28, 7, ced[5])
    c.hline(3, 28, 3, ced[6])  # back-top light edge
    c.vline(3, 3, 7, ced[6])
    # Subtle birch wood grain streaks on top face
    for gx in (7, 8, 15, 16, 22, 23):
        c.set(gx, 5, ced[4])
    for gx in (11, 12, 19):
        c.set(gx, 6, ced[6])
    # Cute mini toy block resting inside far-left of top shelf (keeps y=2 top outline unbroken!)
    c.rect(5, 3, 7, 5, blu[4])
    c.hline(5, 7, 3, blu[5])
    c.set(7, 5, blu[2])
    c.rect(8, 4, 9, 6, yel[4])
    c.set(8, 4, yel[5])

    # 1px crisp front birch edge (y=8) + 1px eave shadow (y=9)
    c.hline(3, 28, 8, crm[5])
    c.hline(5, 26, 9, wd[1])

    # Vertical left & right birch side uprights (strictly vertical! x=2..4 and x=27..29)
    c.vline(2, 3, 29, wd[1])
    c.rect(3, 8, 4, 29, ced[5])
    c.vline(4, 9, 28, ced[3])  # inner thickness bevel
    c.hline(2, 4, 29, wd[0])

    c.vline(29, 3, 29, wd[0])
    c.rect(27, 8, 28, 29, ced[4])
    c.vline(27, 9, 28, ced[2])
    c.vline(28, 8, 28, ced[3])
    c.hline(27, 29, 29, wd[0])

    # Dark back/interior cavity behind bins
    c.rect(5, 10, 26, 27, wd[1])
    # Bottom birch cross-rail at y=27..28
    c.hline(5, 26, 27, ced[4])
    c.hline(5, 26, 28, wd[1])
    # Horizontal metal support rods across tiers
    c.hline(5, 26, 17, stl[3])
    c.hline(5, 26, 25, stl[3])

    def draw_tilted_bin(x0: int, x1: int, y0: int, ramp, toy_kind: str) -> None:
        # ramp indices: [1]=outline/deep, [2]=dark, [3]=mid, [4]=lit, [5]=bright, [6 or 5]=spec
        hi = ramp[min(6, len(ramp) - 1)]
        lit = ramp[min(5, len(ramp) - 1)]
        mid_c = ramp[min(4, len(ramp) - 1)]
        shd = ramp[min(3, len(ramp) - 1)]
        drk = ramp[min(2, len(ramp) - 1)]
        out = ramp[1]

        # Back rim of tilted bin (y0)
        c.hline(x0 + 1, x1 - 1, y0, lit)
        # Open tilted mouth interior (y0+1 .. y0+2)
        c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, drk)
        c.vline(x0, y0 + 1, y0 + 6, out)
        c.vline(x1, y0 + 1, y0 + 6, out)

        # Peek-a-boo toys/misc inside the tilted bin mouth!
        if toy_kind == "blocks":
            c.rect(x0 + 2, y0 + 1, x0 + 3, y0 + 2, blu[4])
            c.set(x0 + 2, y0 + 1, blu[5])
            c.rect(x0 + 4, y0 + 1, x0 + 5, y0 + 2, yel[4])
        elif toy_kind == "plush":
            c.rect(x0 + 2, y0, x0 + 4, y0 + 2, ced[4])
            c.set(x0 + 2, y0, ced[5])
            c.set(x0 + 4, y0, ced[5])
            c.set(x0 + 3, y0 + 1, wht[6])
        elif toy_kind == "yarn":
            c.rect(x0 + 2, y0 + 1, x0 + 3, y0 + 2, wht[5])
            c.rect(x0 + 4, y0 + 1, x0 + 5, y0 + 2, yel[5])
        elif toy_kind == "books":
            c.vline(x0 + 2, y0 + 1, y0 + 2, wht[6])
            c.vline(x0 + 3, y0 + 1, y0 + 2, blu[4])
            c.vline(x0 + 5, y0 + 1, y0 + 2, yel[4])
        elif toy_kind == "ball":
            c.rect(x0 + 3, y0 + 1, x0 + 4, y0 + 2, R["red"][4])
            c.set(x0 + 3, y0 + 1, wht[6])
        elif toy_kind == "towels":
            c.hline(x0 + 2, x1 - 2, y0 + 1, wht[5])
            c.hline(x0 + 2, x1 - 2, y0 + 2, R["teal"][4])

        # Front scooped rim (y0+3) with dipped finger-scoop cutout in middle
        c.hline(x0 + 1, x1 - 1, y0 + 3, hi)
        mid_x = (x0 + x1) // 2
        c.set(mid_x, y0 + 3, drk)
        if (x1 - x0) >= 6:
            c.set(mid_x - 1, y0 + 3, drk)
            c.set(mid_x - 1, y0 + 4, hi)
        c.set(mid_x, y0 + 4, hi)

        # Tilted bin front belly (y0+4 .. y0+6)
        c.hline(x0 + 1, x1 - 1, y0 + 4, lit)
        c.set(mid_x, y0 + 4, hi)
        if (x1 - x0) >= 6:
            c.set(mid_x - 1, y0 + 4, hi)
        c.hline(x0 + 1, x1 - 1, y0 + 5, mid_c)
        c.set(x0 + 1, y0 + 5, lit)
        c.set(x1 - 1, y0 + 5, shd)
        c.hline(x0 + 1, x1 - 1, y0 + 6, shd)
        c.hline(x0 + 1, x1 - 1, y0 + 7, out)

    # Row 1 (y=10..17): Cream, Sage, Terracotta
    draw_tilted_bin(5, 11, 10, crm, "blocks")
    draw_tilted_bin(12, 19, 10, mid, "plush")
    draw_tilted_bin(20, 26, 10, brk, "yarn")

    # Row 2 (y=19..26): Sage, Terracotta, Cream
    draw_tilted_bin(5, 11, 19, mid, "books")
    draw_tilted_bin(12, 19, 19, brk, "towels")
    draw_tilted_bin(20, 26, 19, crm, "ball")

    return c.save("mo2k-c03-storage-bins-wood")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-closet-drawer-pl (2x3 = 32x48, Form Class A)
# Clean matte-white 5-tier plastic/wood-top bedroom clothing drawer tower with recessed pulls
# ---------------------------------------------------------------------------
def draw_closet_drawer_pl() -> Path:
    c = Canvas(2, 3)
    wht = R["white"]
    cw = R["coolwhite"]
    ced = R["cedar"]
    wd = R["wood"]
    pav = R["pavement"]
    tel = R["teal"]
    crm = R["cream"]

    # Ground contact shadow (bottom-right bias)
    c.hline(4, 29, 46, pav[0])
    c.hline(5, 29, 45, pav[1])
    c.vline(29, 40, 45, pav[1])

    # Strict 3/4 orthographic Class A 5-drawer chest (x=3..28, vertical sides!)
    # Wooden top slab (y=3..9): 6px parallel rectangular top face (y=3..8) + 1px front edge (y=9)
    c.hline(3, 28, 2, wd[1])
    c.vline(2, 3, 9, wd[1])
    c.vline(29, 3, 9, wd[0])
    c.rect(3, 3, 28, 8, ced[5])
    c.hline(3, 28, 3, ced[6])
    c.vline(3, 3, 8, ced[6])
    c.vline(28, 3, 8, ced[4])
    # Subtle natural oak plank grain lines
    c.hline(6, 14, 5, ced[4])
    c.hline(18, 25, 6, ced[4])
    c.hline(9, 19, 7, ced[6])
    # Small neat reed-diffuser bottle on right corner of wood top (keeps 80% top slab open)
    c.rect(22, 4, 24, 6, tel[4])
    c.set(22, 4, wht[6])
    c.set(24, 5, tel[2])
    c.set(22, 2, wd[3])
    c.set(24, 2, wd[3])
    c.set(23, 3, wd[2])

    # 1px crisp front wooden edge (y=9)
    c.hline(3, 28, 9, ced[6])
    c.set(28, 9, ced[3])

    # 1px under-top eave shadow on white frame (y=10)
    c.hline(3, 28, 10, cw[1])
    c.set(3, 10, cw[0])
    c.set(28, 10, cw[0])

    # Matte-white vertical outer frame walls (x=3..28, y=11..44) — strictly vertical!
    c.vline(3, 11, 44, cw[0])
    c.vline(28, 11, 44, cw[0])
    # Left & right vertical cabinet frame stiles (x=4, x=27)
    c.vline(4, 11, 43, wht[5])
    c.vline(27, 11, 43, cw[3])
    c.hline(3, 28, 44, cw[0])

    # 5 stacked clothing drawers: each 6px tall + 1px dark horizontal divider
    # y ranges: 11..16, 18..23, 25..30, 32..37, 39..43
    drawer_spans = [
        (11, 16),
        (18, 23),
        (25, 30),
        (32, 37),
        (39, 43),
    ]
    for idx, (dy0, dy1) in enumerate(drawer_spans):
        # Vertical inner gap shadow on left & right of drawer face
        c.vline(5, dy0, dy1, cw[2])
        c.vline(26, dy0, dy1, cw[1])

        # Main matte-white drawer front panel (x=6..25)
        c.rect(6, dy0, 25, dy1, wht[5])
        # Top edge catchlight of drawer panel
        c.hline(6, 25, dy0, wht[6])
        # Left subtle light falloff -> right cool shade
        c.vline(6, dy0, dy1, wht[6])
        c.vline(24, dy0 + 1, dy1, wht[4])
        c.vline(25, dy0, dy1, cw[4])
        # Bottom bevel shade of drawer front
        c.hline(6, 25, dy1, cw[3])

        # Sleek modern recessed curved finger-pull pocket at top-center of each drawer (x=12..19)
        c.hline(12, 19, dy0, cw[1])
        c.hline(12, 19, dy0 + 1, cw[2])
        c.set(12, dy0 + 1, cw[1])
        c.set(19, dy0 + 1, cw[1])
        c.hline(13, 18, dy0 + 2, wht[6])  # crisp lower lip highlight of recessed pull

        # Horizontal divider groove below drawer (except last)
        if idx < 4:
            c.hline(4, 27, dy1 + 1, cw[1])
            c.set(4, dy1 + 1, cw[2])
            c.set(27, dy1 + 1, cw[0])

    # Short sturdy matte-white corner feet (y=45..46)
    c.rect(4, 45, 6, 46, cw[2])
    c.set(4, 45, wht[4])
    c.rect(25, 45, 27, 46, cw[1])

    return c.save("mo2k-c03-closet-drawer-pl")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-suitcase-set (2x2 = 32x32, Form Class A)
# Ribbed champagne-silver large hard-shell rolling suitcase beside a navy carry-on covered in travel stickers
# ---------------------------------------------------------------------------
def draw_suitcase_set() -> Path:
    c = Canvas(2, 2)
    crm = R["cream"]
    stn = R["stone"]
    stl = R["steel"]
    kur = R["kuro"]
    nav = R["navy"]
    pav = R["pavement"]
    red = R["red"]
    yel = R["yellow"]
    tel = R["teal"]
    pnk = R["pink"]
    wht = R["white"]

    # Cohesive floor contact shadow beneath both rolling suitcases
    c.hline(3, 30, 30, pav[0])
    c.hline(2, 29, 29, pav[1])

    # --- LEFT: Large Ribbed Champagne-Silver Hard-Shell Rolling Suitcase (x=2..15, y=5..29) ---
    # Retracted/low telescoping T-handle (x=6..11, y=2..4)
    c.hline(6, 11, 2, kur[2])
    c.hline(7, 10, 2, kur[4])
    c.vline(7, 3, 4, stl[4])
    c.vline(10, 3, 4, stl[3])

    # Class A 5px parallel rectangular top face (y=5..9, x=2..15) — unified champagne top plane!
    c.hline(3, 14, 4, stn[1])
    c.vline(2, 5, 27, stn[1])
    c.vline(15, 5, 27, kur[1])
    c.rect(3, 5, 14, 9, crm[5])
    c.hline(3, 13, 5, crm[6])
    c.vline(3, 5, 9, crm[6])
    c.vline(14, 5, 9, crm[4])
    # Subtle warm-metallic zipper seam across top face (y=7) + flush top carry handle
    c.hline(4, 13, 7, crm[3])
    c.hline(7, 10, 6, stn[3])
    # Neat metallic corner guards on top corners (1-2px, preserving full 5px top read)
    c.set(3, 5, stl[4])
    c.set(14, 5, stl[2])
    c.set(3, 9, stl[4])
    c.set(14, 9, stl[2])

    # 1px crisp front champagne bevel edge (y=10) + 1px rim shadow (y=11)
    c.hline(3, 14, 10, crm[6])
    c.set(14, 10, crm[4])
    c.hline(3, 14, 11, stn[3])

    # Vertical ribbed champagne-silver front shell (x=3..14, y=12..26) — strictly vertical walls!
    for y in range(12, 27):
        for x in range(3, 15):
            # Rimowa-style vertical ribbed grooves + left specular metallic sheen
            if x in (4, 5):
                base = crm[6]
            elif x in (7, 9, 11):
                base = stn[4]  # recessed vertical rib groove
            elif x >= 13:
                base = stn[4]
            else:
                base = crm[5]
            c.set(x, y, base)
    # Subtle horizontal belt rib molding across middle (y=18..19)
    c.hline(3, 14, 18, crm[6])
    c.hline(3, 14, 19, stn[3])
    # Bottom black corner guards & bottom edge (y=26..27)
    c.rect(2, 26, 3, 27, kur[2])
    c.rect(14, 26, 15, 27, kur[1])
    c.hline(3, 14, 27, stn[1])
    # 4 spinner caster wheels (y=28..29)
    c.rect(3, 28, 4, 29, kur[2])
    c.set(3, 28, stl[4])
    c.rect(13, 28, 14, 29, kur[1])
    c.set(13, 28, stl[3])

    # --- RIGHT: Navy Hard Carry-On Covered in Travel Stickers (x=17..29, y=9..29) ---
    # Extended telescoping silver/black carry-on handle (x=20..25, y=4..8)
    c.hline(20, 25, 4, kur[1])
    c.hline(21, 24, 4, kur[3])
    c.vline(21, 5, 8, stl[5])
    c.vline(24, 5, 8, stl[3])

    # Class A 5px parallel rectangular top face (y=9..13, x=17..29) — unified navy top plane!
    c.hline(18, 28, 8, nav[0])
    c.vline(17, 9, 27, nav[0])
    c.vline(29, 9, 27, nav[0])
    c.rect(18, 9, 28, 13, nav[4])
    c.hline(18, 27, 9, nav[5])
    c.vline(18, 9, 13, nav[5])
    # Subtle mid-navy zipper seam across top (y=11) + small top handle
    c.hline(19, 27, 11, nav[2])
    c.hline(22, 24, 10, nav[1])

    # 1px crisp front rim highlight (y=14) + 1px bevel groove (y=15)
    c.hline(18, 28, 14, nav[5])
    c.set(28, 14, nav[3])
    c.hline(18, 28, 15, nav[2])

    # Vertical front navy shell (x=18..28, y=16..26) — strictly vertical sides!
    c.rect(18, 16, 28, 26, nav[3])
    c.vline(18, 16, 26, nav[4])
    c.vline(19, 16, 26, nav[4])
    c.vline(28, 16, 26, nav[1])
    c.hline(18, 28, 27, nav[0])

    # Colorful travel stickers pasted on the navy carry-on front!
    # 1) Round red/white airline sticker (x=19..21, y=17..19)
    c.rect(19, 17, 21, 19, wht[6])
    c.set(20, 18, red[3])
    c.set(20, 17, red[4])
    # 2) Tilted yellow airport barcode/destination sticker (x=24..27, y=17..18)
    c.rect(24, 17, 27, 18, yel[5])
    c.set(25, 17, kur[2])
    c.set(26, 18, yel[3])
    # 3) Teal/mint mountain badge sticker (x=20..22, y=22..24)
    c.rect(20, 22, 22, 24, tel[4])
    c.set(21, 22, wht[6])
    c.set(22, 24, tel[2])
    # 4) Pink stamp sticker (x=25..26, y=21..22)
    c.rect(25, 21, 26, 22, pnk[4])
    c.set(25, 21, pnk[5])
    # 5) Tiny orange luggage tag hanging near top-left corner (x=17, y=13..15)
    c.vline(17, 14, 15, R["orange"][4])

    # Carry-on spinner caster wheels (y=28..29)
    c.rect(18, 28, 19, 29, kur[2])
    c.set(18, 28, stl[4])
    c.rect(27, 28, 28, 29, kur[1])
    c.set(27, 28, stl[3])

    return c.save("mo2k-c03-suitcase-set")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-backpack-chair (1x2 = 16x32, Form Class C)
# Structured olive-green canvas laptop backpack resting beside a small rack holding baseball caps
# ---------------------------------------------------------------------------
def draw_backpack_chair() -> Path:
    c = Canvas(1, 2)
    mos = R["moss"]
    wd = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    nav = R["navy"]
    brk = R["brick"]
    yel = R["yellow"]
    wht = R["white"]
    stl = R["steel"]
    pav = R["pavement"]

    # Ground contact shadow beneath both backpack and cap rack base
    c.hline(2, 14, 30, pav[0])
    c.hline(2, 14, 29, pav[1])

    # --- RIGHT-BACK: Slim Wooden/Black Pole Cap Stand Holding 2 Baseball Caps (x=9..15, y=1..28) ---
    # Circular weighted wooden base on floor (x=9..14, y=26..28)
    c.hline(10, 14, 26, ced[4])
    c.hline(9, 14, 27, ced[3])
    c.hline(9, 14, 28, wd[1])
    # Slim vertical stand pole (x=11..12, y=3..26)
    c.vline(11, 3, 26, kur[3])
    c.vline(12, 3, 26, kur[1])
    # Side pegs
    c.set(10, 8, ced[4])
    c.set(13, 13, ced[4])

    # Cap 1 (Top: Classic Navy Baseball Cap with curved left visor, y=1..6, x=6..14)
    c.hline(9, 13, 1, nav[1])
    c.rect(9, 2, 13, 4, nav[4])
    c.hline(9, 12, 2, nav[5])
    c.set(11, 1, nav[5])  # top crown button
    c.set(10, 3, wht[6])  # crisp front embroidered cap logo
    c.vline(14, 2, 4, nav[1])
    # Curved navy bill/visor projecting left-forward (x=6..11, y=4..5)
    c.hline(6, 11, 4, nav[3])
    c.hline(6, 9, 5, nav[1])
    c.set(7, 4, nav[5])

    # Cap 2 (Mid: Warm Terracotta/Coral Baseball Cap on lower peg, y=7..12, x=8..15)
    c.hline(10, 13, 7, brk[1])
    c.rect(10, 8, 14, 10, brk[4])
    c.hline(10, 13, 8, brk[5])
    c.set(12, 9, yel[5])  # tiny patch logo
    # Curved visor projecting right-forward (x=11..15, y=10..11)
    c.hline(11, 15, 10, brk[3])
    c.hline(12, 15, 11, brk[1])

    # --- LEFT-FOREGROUND: Structured Olive-Green Canvas Laptop Backpack (x=1..11, y=12..29) ---
    # Brown leather top grab-handle loop (x=4..7, y=11..12)
    c.hline(5, 6, 11, wd[3])
    c.set(4, 12, wd[2])
    c.set(7, 12, wd[2])

    # 3/4 Top Dome / Laptop Compartment Lid (y=13..16, x=2..9)
    c.hline(3, 8, 12, mos[0])
    c.rect(2, 13, 9, 16, mos[4])
    c.hline(3, 8, 13, mos[5])
    c.vline(2, 14, 16, mos[5])
    c.vline(1, 14, 28, mos[0])
    c.vline(10, 15, 28, mos[0])
    # Brass zipper track curving across upper arch (y=16) with single side zipper pull
    c.hline(2, 9, 16, mos[1])
    c.set(8, 16, yel[4])
    # Padded left shoulder strap peeking slightly at side (x=1, y=17..23)
    c.vline(1, 17, 23, kur[2])
    c.vline(1, 14, 16, mos[0])
    c.vline(1, 24, 28, mos[0])

    # Structured upper front canvas face (x=2..9, y=17..20)
    c.rect(2, 17, 9, 20, mos[3])
    c.vline(2, 17, 20, mos[4])
    c.vline(9, 17, 20, mos[2])
    # Iconic tan leather diamond lash-tab ("pig snout") at (5..6, 18..19)
    c.rect(5, 18, 6, 19, ced[4])
    c.set(5, 18, ced[5])
    c.set(6, 19, wd[3])

    # Protruding 3/4 front zippered pouch pocket (x=2..9, y=21..27)
    # 2px 3/4 pocket top shelf + brass zipper
    c.hline(2, 9, 21, mos[5])
    c.hline(2, 9, 22, mos[1])
    c.set(6, 22, yel[4])  # zipper pull
    c.rect(2, 23, 9, 26, mos[3])
    c.vline(2, 23, 26, mos[4])
    c.hline(3, 8, 23, mos[4])
    c.vline(9, 23, 26, mos[1])

    # Tan suede/leather bottom reinforcement boot (y=27..28, x=2..9)
    c.hline(2, 9, 27, wd[4])
    c.hline(2, 9, 28, wd[2])
    c.hline(2, 9, 29, wd[0])

    # Side mesh bottle pocket on right side of backpack (x=10..11, y=20..27) with silver tumbler
    c.vline(10, 18, 20, stl[5])
    c.vline(11, 18, 20, stl[3])
    c.hline(10, 11, 17, kur[2])  # tumbler lid
    c.rect(10, 21, 11, 27, mos[1])
    c.vline(10, 21, 26, mos[2])
    c.vline(12, 21, 27, mos[0])

    return c.save("mo2k-c03-backpack-chair")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-shoe-rack-4tier (2x2 = 32x32, Form Class C)
# Slim black-metal and bamboo 4-tier shoe rack neatly displaying colorful sneakers, loafers, and boots
# ---------------------------------------------------------------------------
def draw_shoe_rack_4tier() -> Path:
    c = Canvas(2, 2)
    kur = R["kuro"]
    ced = R["cedar"]
    wd = R["wood"]
    pav = R["pavement"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    mid = R["midori"]
    pnk = R["pink"]
    nav = R["navy"]

    # Ground contact shadow (open underneath center, stronger under legs + bottom shelf shadow)
    c.hline(3, 30, 30, pav[1])
    c.hline(4, 29, 29, pav[2])

    # Back black-steel vertical posts (inset & higher for authentic Class C 3/4 frame offset: x=4, x=27)
    c.vline(4, 3, 27, kur[1])
    c.vline(27, 3, 27, kur[1])
    # 3/4 top side connecting bars between back post (y=3) and front post (y=5)
    c.set(3, 4, kur[3])
    c.set(4, 3, kur[2])
    c.set(28, 4, kur[2])
    c.set(27, 3, kur[1])

    def draw_bamboo_shelf(y_shelf: int) -> None:
        # 3px 3/4 slatted bamboo shelf surface (y_shelf .. y_shelf+1) + 1px front bamboo edge (y_shelf+2)
        c.hline(4, 27, y_shelf, ced[3])
        c.hline(4, 27, y_shelf + 1, ced[5])
        c.hline(3, 28, y_shelf + 2, ced[6])
        c.set(28, y_shelf + 2, ced[3])
        # 1px dark support rail shadow under front edge
        c.hline(4, 27, y_shelf + 3, wd[1])

    def draw_shoe_pair(x0: int, y_sole: int, upper_hi, upper_mid, upper_drk, sole_c, tall: bool = False) -> None:
        # Draws a cute 3/4 pair of miniature shoes (each shoe 3px wide, 1px gap or cozy side-by-side: x0..x0+2 and x0+3..x0+5)
        for s in (0, 3):
            sx = x0 + s
            if tall:
                # Ankle / Chelsea boot (5px tall)
                c.rect(sx, y_sole - 4, sx + 2, y_sole - 2, upper_mid)
                c.vline(sx, y_sole - 4, y_sole - 2, upper_hi)
                c.vline(sx + 2, y_sole - 4, y_sole - 1, upper_drk)
                c.hline(sx, sx + 2, y_sole - 1, upper_hi)  # toe vamp catchlight
                c.set(sx + 2, y_sole - 1, upper_mid)
                c.hline(sx, sx + 2, y_sole, sole_c)
            else:
                # Sneaker / loafer (3-4px tall with tongue/laces & crisp 1px sole)
                c.set(sx + 1, y_sole - 3, upper_drk)  # collar opening
                c.set(sx, y_sole - 3, upper_mid)
                c.rect(sx, y_sole - 2, sx + 2, y_sole - 1, upper_mid)
                c.set(sx, y_sole - 2, upper_hi)
                c.set(sx + 1, y_sole - 2, wht[6] if sole_c == wht[6] else upper_hi)  # laces / vamp strap
                c.set(sx + 2, y_sole - 2, upper_drk)
                c.set(sx + 1, y_sole - 1, upper_hi)  # toe cap
                c.hline(sx, sx + 2, y_sole, sole_c)

    # Draw 4 shelves from top to bottom (leaving open dark/transparent gaps between shelves!)
    # Tier 1: y=5..8
    draw_bamboo_shelf(5)
    # Pair 1: Red & white sneakers (x=5..10), Pair 2: Sky-blue canvas sneakers (x=13..18), Pair 3: Navy slip-ons (x=21..26)
    draw_shoe_pair(5, 6, red[4], red[3], red[1], wht[6])
    draw_shoe_pair(13, 6, blu[5], blu[4], blu[2], wht[6])
    draw_shoe_pair(21, 6, wht[6], wht[5], R["coolwhite"][2], R["cream"][4])

    # Tier 2: y=11..14
    draw_bamboo_shelf(11)
    # Pair 1: Classic brown leather loafers, Pair 2: Mustard running sneakers, Pair 3: Dusty-pink sneakers
    draw_shoe_pair(5, 12, ced[5], wd[4], wd[2], wd[1])
    draw_shoe_pair(13, 12, yel[5], yel[4], yel[2], wht[6])
    draw_shoe_pair(21, 12, pnk[5], pnk[4], pnk[2], wht[6])

    # Tier 3: y=17..20
    draw_bamboo_shelf(17)
    # Pair 1: Sage-green retro runners, Pair 2: Navy/white low-tops, Pair 3: Dark walnut oxfords
    draw_shoe_pair(5, 18, mid[5], mid[4], mid[2], wht[6])
    draw_shoe_pair(13, 18, nav[5], nav[3], nav[1], wht[6])
    draw_shoe_pair(21, 18, wd[5], wd[3], wd[1], kur[1])

    # Tier 4 (Bottom shelf, slightly taller headroom for boots!): y=24..27
    draw_bamboo_shelf(24)
    # Pair 1: Tan suede Chelsea boots, Pair 2: Matte-black Dr. Martens boots, Pair 3: Cream canvas high-tops
    draw_shoe_pair(5, 25, ced[5], ced[4], wd[2], wd[1], tall=True)
    draw_shoe_pair(13, 25, kur[4], kur[2], kur[0], kur[1], tall=True)
    draw_shoe_pair(21, 25, R["cream"][6], R["cream"][4], R["cream"][2], R["brick"][2], tall=True)

    # Front black-steel tubular frame posts (drawn last so front posts overlap shelf corners cleanly! x=2..3, x=28..29)
    c.vline(2, 5, 29, kur[0])
    c.vline(3, 5, 29, kur[3])
    c.set(3, 5, kur[4])  # top rounded cap catchlight
    c.vline(28, 5, 29, kur[2])
    c.vline(29, 5, 29, kur[0])
    c.set(28, 5, kur[3])

    return c.save("mo2k-c03-shoe-rack-4tier")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-door-hanger-rack (1x2 = 16x32, Form Class C)
# Slim white over-door hook organizer holding a hoodie, canvas eco-bag, and knitted beanie
# ---------------------------------------------------------------------------
def draw_door_hanger_rack() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    ced = R["cedar"]
    wd = R["wood"]
    blu = R["blue"]
    til = R["tile"]
    crm = R["cream"]
    kin = R["kinari"]
    fol = R["foliage"]
    org = R["orange"]
    yel = R["yellow"]

    # Over-door twin Z-hook brackets at top (3/4 top return depth at y=1..2, vertical drop y=2..5)
    for bx in (3, 11):
        # Back lip hooking over door top edge
        c.hline(bx, bx + 1, 1, cw[2])
        c.hline(bx, bx + 1, 2, wht[6])  # top flat face of Z-bracket
        c.vline(bx, 3, 5, wht[5])
        c.vline(bx + 1, 3, 5, cw[2])
        c.vline(bx - 1, 2, 5, cw[0])
        c.vline(bx + 2, 2, 5, cw[0])

    # Horizontal matte-white hook rail (x=1..14, y=5..7)
    c.hline(1, 14, 4, cw[0])
    c.hline(2, 13, 5, wht[6])
    c.hline(2, 13, 6, cw[4])
    c.hline(1, 14, 7, cw[0])
    c.vline(1, 5, 6, cw[0])
    c.vline(14, 5, 6, cw[0])

    # 3 natural wood-tipped pegs along the rail (x=4, 8, 12)
    for hx in (4, 8, 12):
        c.set(hx, 6, ced[5])
        c.set(hx, 7, wd[3])

    # --- LEFT/CENTER HOOK (x=4): Soft Heather-Blue Zip Hoodie (x=1..9, y=7..26) ---
    # Hood draped naturally around top peg (x=3..6, y=7..10)
    c.rect(3, 7, 6, 10, blu[4])
    c.hline(3, 6, 7, blu[5])
    c.set(4, 8, til[3])  # soft inner hood fold
    c.set(5, 9, til[2])
    c.vline(2, 9, 11, til[1])
    c.vline(7, 9, 11, til[1])
    # White hoodie drawstrings hanging down chest (x=4, x=6, y=11..14)
    c.vline(4, 11, 14, wht[6])
    c.vline(6, 11, 13, wht[5])

    # Hoodie torso & draped sleeves (x=2..8, y=11..25)
    c.vline(1, 12, 24, til[0])
    c.rect(2, 11, 8, 24, blu[4])
    # Left lit sleeve fold (x=2..3)
    c.vline(2, 11, 24, blu[5])
    c.vline(3, 12, 23, til[4])
    # Center zipper seam (x=5)
    c.vline(5, 11, 24, til[2])
    # Kangaroo pocket detail (x=3..7, y=19..22)
    c.hline(3, 7, 19, blu[5])
    c.vline(3, 20, 22, til[2])
    c.vline(7, 20, 22, til[2])
    # Right sleeve shaded fold (x=7..8)
    c.vline(8, 12, 24, til[2])
    # Ribbed bottom hem & cuffs (y=24..25)
    c.hline(2, 8, 24, til[3])
    c.hline(2, 8, 25, til[1])

    # --- CENTER/RIGHT HOOK (x=8): Cream Canvas Eco-Bag Tote hanging lower (x=7..14, y=8..29) ---
    # Twin canvas shoulder straps looping from peg x=8..9 down to bag body y=16
    c.vline(8, 8, 15, crm[4])
    c.vline(9, 8, 10, crm[2])
    c.vline(10, 11, 15, crm[3])
    # Tote bag rectangular canvas body (x=7..14, y=16..28)
    c.hline(7, 14, 15, kin[0])
    c.vline(6, 16, 28, kin[0])
    c.vline(14, 16, 28, kin[0])
    c.hline(7, 13, 29, kin[0])
    c.rect(7, 16, 13, 28, crm[5])
    c.hline(7, 13, 16, crm[6])
    c.vline(7, 16, 28, crm[6])
    c.vline(13, 16, 28, kin[3])
    c.hline(7, 13, 28, kin[2])
    # Cute minimalist botanical green leaf graphic printed on the eco-bag center!
    c.rect(9, 20, 11, 23, fol[4])
    c.set(10, 19, fol[5])
    c.set(9, 20, fol[5])
    c.set(10, 24, fol[2])  # stem
    c.hline(9, 11, 26, kin[2])  # tiny typography line under leaf

    # --- RIGHT HOOK (x=12): Chunky Ribbed Terracotta-Mustard Knitted Beanie (x=10..15, y=6..13) ---
    # Cute yarn pom-pom at crown (x=12..13, y=6)
    c.rect(12, 5, 13, 6, org[5])
    # Beanie dome (x=10..14, y=7..10)
    c.vline(9, 8, 12, org[0])
    c.vline(15, 8, 12, org[0])
    c.rect(10, 7, 14, 10, org[4])
    c.vline(10, 7, 10, org[5])
    c.vline(12, 7, 10, org[3])  # knit rib
    c.vline(14, 7, 10, org[2])
    # Folded chunky ribbed cuff at bottom of beanie (x=10..14, y=11..12)
    c.hline(10, 14, 11, yel[4])
    c.set(11, 11, org[3])
    c.set(13, 11, org[3])
    c.hline(10, 14, 12, org[2])
    c.hline(10, 14, 13, org[0])

    return c.save("mo2k-c03-door-hanger-rack")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-room-divider-shelf (3x3 = 48x48, Form Class A)
# Open-back asymmetrical oak room-divider bookshelf displaying books, plants, and woven boxes
# ---------------------------------------------------------------------------
def draw_room_divider_shelf() -> Path:
    c = Canvas(3, 3)
    ced = R["cedar"]
    wd = R["wood"]
    flw = R["floorwood"]
    strw = R["straw"]
    pav = R["pavement"]
    fol = R["foliage"]
    brk = R["brick"]
    red = R["red"]
    nav = R["navy"]
    tel = R["teal"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    cw = R["coolwhite"]
    mid = R["midori"]
    stn = R["stone"]
    blu = R["blue"]

    # Ground contact shadow (opaque dark pavement tone at y=46..47)
    c.hline(3, 46, 47, pav[0])
    c.hline(4, 46, 46, pav[1])
    c.vline(46, 41, 46, pav[1])

    # --- Strict 3/4 Orthographic Class A Outer Oak Frame (x=2..45, y=4..46) ---
    # 6px parallel rectangular warm-oak top slab (y=4..9) + 1px front bevel (y=10) + 1px thickness/shadow (y=11)
    c.hline(2, 45, 3, wd[1])
    c.vline(1, 4, 11, wd[1])
    c.vline(46, 4, 11, wd[0])
    c.rect(2, 4, 45, 9, ced[5])
    c.hline(2, 45, 4, ced[6])  # top-back warm highlight
    c.vline(2, 4, 9, ced[6])
    c.vline(45, 4, 9, ced[4])
    # Subtle long oak plank grain lines across the 6px flat top slab
    c.hline(6, 19, 6, ced[4])
    c.hline(23, 34, 5, ced[4])
    c.hline(12, 29, 8, flw[4])
    c.hline(14, 26, 7, ced[6])
    # 1px crisp front bevel edge (y=10) + 1px oak slab underside shadow (y=11)
    c.hline(2, 45, 10, ced[6])
    c.set(45, 10, ced[3])
    c.hline(2, 45, 11, wd[2])
    c.hline(4, 43, 12, wd[0])

    # Vertical outer oak pillars (strictly vertical! x=2..4 and x=43..45, y=11..45)
    c.vline(1, 11, 45, wd[1])
    c.rect(2, 11, 3, 45, ced[5])
    c.vline(2, 11, 44, ced[6])
    c.vline(4, 12, 44, wd[2])  # inner thickness return

    c.vline(46, 11, 45, wd[0])
    c.rect(44, 11, 45, 45, ced[4])
    c.vline(43, 12, 44, wd[2])
    c.vline(45, 11, 44, ced[3])

    # --- Horizontal Open-Back Oak Shelves (each has 2px 3/4 visible top floor + 1px front edge + 1px underside) ---
    # Shelf 1: y=21..24, Shelf 2: y=32..35, Base Plinth: y=42..45
    for sy in (21, 32):
        c.hline(5, 42, sy, ced[4])      # back of 3/4 shelf surface
        c.hline(5, 42, sy + 1, ced[5])  # front of 3/4 shelf surface
        c.hline(4, 43, sy + 2, ced[6])  # crisp 1px front plank edge
        c.hline(4, 43, sy + 3, wd[1])   # underside eave shadow

    # Base plinth shelf (y=42..45) + short block feet
    c.hline(5, 42, 42, ced[4])
    c.hline(5, 42, 43, ced[5])
    c.hline(2, 45, 44, ced[5])
    c.hline(2, 45, 45, wd[2])
    c.hline(2, 45, 46, wd[0])

    # --- Asymmetrical Vertical Oak Dividers (staggered architectural grid!) ---
    def draw_vdivider(vx: int, vy0: int, vy1: int) -> None:
        c.vline(vx, vy0, vy1, ced[5])
        c.vline(vx + 1, vy0, vy1, wd[2])

    # Tier 1 dividers (y=13..22): x=18..19, x=33..34
    draw_vdivider(18, 13, 22)
    draw_vdivider(33, 13, 22)
    # Tier 2 dividers (y=25..33): x=13..14, x=29..30
    draw_vdivider(13, 25, 33)
    draw_vdivider(29, 25, 33)
    # Tier 3 dividers (y=36..43): x=19..20, x=34..35
    draw_vdivider(19, 36, 43)
    draw_vdivider(34, 36, 43)

    # --- Top Accent Decor (leaves x=11..35 wide 6px oak top completely open & crisp!) ---
    # Right corner: Lush trailing pothos plant in terracotta pot (x=37..42, y=1..14)
    c.rect(38, 4, 41, 7, brk[4])
    c.vline(38, 4, 7, brk[5])
    c.vline(41, 4, 7, brk[2])
    c.hline(37, 42, 3, brk[5])
    # Clustered pothos leaves + trailing vine cascading over right edge
    for lx, ly, lc in (
        (37, 2, fol[4]), (38, 1, fol[5]), (39, 1, fol[6]), (40, 2, fol[4]), (41, 1, fol[5]), (42, 2, fol[3]),
        (36, 3, fol[5]), (39, 2, fol[3]), (43, 3, fol[4]), (43, 5, fol[5]), (44, 6, fol[3]),
        (43, 8, fol[5]), (42, 9, fol[4]), (43, 11, fol[4]), (42, 12, fol[5]), (43, 14, fol[3]),
    ):
        c.set(lx, ly, lc)
    # Left corner: Tiny low ceramic dish/coaster (x=6..9, y=5..7)
    c.hline(6, 9, 6, wht[6])
    c.hline(6, 9, 7, cw[3])

    # --- Helper for upright book clusters (leaving open-back alpha=0 above/beside!) ---
    def draw_books(x_start: int, y_floor: int, specs: list[tuple[int, int, list, int | None]]) -> None:
        cx = x_start
        for bw, bh, ramp, band_y in specs:
            top_y = y_floor - bh + 1
            # 1px 3/4 book top edge (white pages + spine cover corner)
            c.hline(cx, cx + bw - 1, top_y, crm[5])
            c.set(cx, top_y, ramp[min(4, len(ramp) - 1)])
            # Vertical spine
            for bx in range(cx, cx + bw):
                tone = ramp[min(4, len(ramp) - 1)] if bx == cx else ramp[min(2, len(ramp) - 1)]
                c.vline(bx, top_y + 1, y_floor, tone)
            if band_y is not None and top_y + band_y < y_floor:
                c.hline(cx, cx + bw - 1, top_y + band_y, yel[5])
            cx += bw

    # --- Helper for woven rattan / seagrass storage boxes ---
    def draw_woven_box(x0: int, x1: int, y0: int, y1: int, linen: bool = False) -> None:
        if linen:
            # Warm-grey / kinari linen cube bin with wood/leather pull handle
            c.hline(x0, x1, y0, stn[5])      # 3/4 box rim
            c.hline(x0 + 1, x1 - 1, y0 + 1, stn[2])
            for y in range(y0 + 1, y1 + 1):
                for x in range(x0, x1 + 1):
                    if x == x0:
                        c.set(x, y, stn[5])
                    elif x == x1:
                        c.set(x, y, stn[2])
                    else:
                        c.set(x, y, stn[4] if (x + y) % 2 == 0 else stn[3])
            mx = (x0 + x1) // 2
            c.hline(mx - 1, mx + 1, y0 + 2, wd[3])
        else:
            # Woven rattan basket with tactile basketweave checkerboard & dark cutout grip
            c.hline(x0, x1, y0, strw[5])
            for y in range(y0 + 1, y1 + 1):
                for x in range(x0, x1 + 1):
                    if x == x0:
                        c.set(x, y, strw[4])
                    elif x == x1:
                        c.set(x, y, strw[1])
                    else:
                        c.set(x, y, strw[3] if (x + y) % 2 == 0 else strw[2])
            mx = (x0 + x1) // 2
            c.hline(mx - 1, mx + 1, y0 + 2, wd[1])  # dark cutout handle slot

    # === TIER 1 CUBBIES (floor at y=21, open-back window y=13..20) ===
    # Left cubby (x=5..17): Color-sorted upright books + brass L-bookend (x=14..17 stays open-back!)
    draw_books(6, 21, [
        (2, 8, nav, 2),
        (2, 7, red, 3),
        (1, 8, crm, None),
        (2, 6, tel, 2),
        (2, 7, yel, None),
    ])
    c.vline(15, 18, 21, yel[3])  # brass bookend
    c.hline(15, 16, 21, yel[4])

    # Center cubby (x=20..32): Sculptural white ceramic vase + small framed art card (airy open-back gallery feel!)
    c.rect(22, 17, 25, 21, wht[5])
    c.vline(22, 17, 21, wht[6])
    c.vline(25, 17, 21, cw[3])
    c.hline(23, 24, 15, wht[6])
    c.hline(23, 24, 16, cw[4])
    c.set(23, 13, fol[4])
    c.set(24, 14, fol[5])
    # Mini framed postcard leaning right (x=27..31, y=16..21)
    c.rect(27, 16, 31, 21, ced[4])
    c.rect(28, 17, 30, 20, wht[6])
    c.rect(28, 18, 30, 19, blu[4])

    # Right cubby (x=35..42): Neat woven rattan basket (y=15..21)
    draw_woven_box(35, 42, 15, 21, linen=False)

    # === TIER 2 CUBBIES (floor at y=32, open-back window y=25..31) ===
    # Left narrow cubby (x=5..12): Potted snake plant / succulent in white pot (open-back around leaves!)
    c.rect(7, 29, 10, 32, wht[5])
    c.vline(7, 29, 32, wht[6])
    c.vline(10, 29, 32, cw[3])
    c.vline(8, 25, 28, fol[4])
    c.vline(9, 26, 28, fol[5])
    c.set(7, 27, fol[3])
    c.set(10, 27, mid[4])

    # Center wide cubby (x=15..28): Horizontal magazine stack + upright books (open-back air above!)
    # Horizontal stack on left (x=16..21, y=29..32)
    c.hline(16, 21, 29, crm[6])
    c.hline(16, 21, 30, brk[4])
    c.hline(16, 21, 31, wht[5])
    c.hline(16, 21, 32, nav[3])
    # Upright books beside stack (x=22..27)
    draw_books(22, 32, [
        (2, 7, mid, 2),
        (2, 8, blu, 3),
        (2, 6, brk, None),
    ])

    # Right wide cubby (x=31..42): Warm-grey linen storage box (x=32..41, y=26..32)
    draw_woven_box(32, 41, 26, 32, linen=True)

    # === TIER 3 CUBBIES (floor at y=42, y=36..42) ===
    # Left wide cubby (x=5..18): Two matching woven seagrass baskets side by side!
    draw_woven_box(5, 11, 37, 42, linen=False)
    draw_woven_box(12, 18, 37, 42, linen=False)

    # Center cubby (x=21..33): Tall art books / vinyl binders + open-back corner
    draw_books(22, 42, [
        (2, 7, nav, 2),
        (2, 7, R["maple"], None),
        (2, 6, crm, 2),
        (2, 7, tel, 3),
        (2, 6, yel, None),
    ])

    # Right cubby (x=36..42): Warm-grey linen cube organizer bin
    draw_woven_box(36, 42, 37, 42, linen=True)

    return c.save("mo2k-c03-room-divider-shelf")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-safe-box-home (1x1 = 16x16, Form Class A)
# Heavy matte-charcoal home digital keypad safe box with glowing green lock LED and steel handle
# ---------------------------------------------------------------------------
def draw_safe_box_home() -> Path:
    c = Canvas(1, 1)
    kur = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    pav = R["pavement"]

    # Ground contact shadow (bottom-right bias)
    c.hline(2, 14, 15, pav[0])
    c.set(15, 14, pav[0])
    c.set(15, 13, pav[1])

    # Strict 3/4 Orthographic Class A Heavy Steel Safe Box (x=1..14, y=2..14, vertical walls!)
    # Outer dark charcoal steel silhouette
    c.hline(2, 13, 1, kur[0])
    c.vline(1, 2, 14, kur[0])
    c.vline(14, 2, 14, kur[0])
    c.hline(1, 14, 14, kur[0])

    # 5px parallel rectangular brushed-charcoal top face (y=2..6, x=2..13)
    c.rect(2, 2, 13, 6, kur[3])
    c.hline(2, 12, 2, kur[4])  # top-left light edge
    c.vline(2, 2, 6, kur[4])
    c.vline(13, 2, 6, kur[2])
    # Subtle metallic sheen streak on top face
    c.hline(4, 9, 4, kur[4])

    # 1px crisp front steel bevel rim (y=7)
    c.hline(2, 13, 7, kur[5])
    c.set(13, 7, kur[3])

    # Recessed front safe door cavity & thick armored outer bezel (y=8..13, x=2..13)
    c.hline(2, 13, 8, kur[1])  # top recessed door seam shadow
    c.vline(2, 8, 13, kur[3])  # left thick outer safe wall
    c.vline(13, 8, 13, kur[1])  # right thick outer safe wall

    # Inner recessed heavy steel door panel (x=3..12, y=9..13)
    c.rect(3, 9, 12, 13, kur[2])
    c.vline(3, 9, 13, kur[1])  # door gap seam on left
    c.hline(4, 11, 13, kur[1])

    # External heavy steel hinge barrels on right door edge (x=12..13, y=9 and y=12)
    c.set(12, 9, stl[4])
    c.set(12, 12, stl[4])

    # Brushed chrome 3-spoke / T-turn handle on left of door (x=4..6, y=10..12)
    c.set(5, 10, stl[5])
    c.hline(4, 6, 11, stl[6])
    c.set(5, 12, stl[4])
    c.set(6, 12, kur[0])  # crisp handle drop shadow

    # Digital electronic keypad module on right-center of door (x=8..11, y=9..12)
    c.rect(8, 9, 11, 12, kur[0])
    # Glowing green lock status LED + dark LCD bar at top of keypad!
    c.set(8, 9, grn[5])
    c.set(9, 9, grn[3])
    c.hline(10, 11, 9, R["glass"][2])
    # Subtle brushed-silver numeric keypad button matrix
    for kx in (8, 9, 10):
        c.set(kx, 11, stl[4] if kx != 9 else kur[2])
    c.set(8, 10, stl[3])
    c.set(10, 10, stl[3])
    c.set(9, 12, stl[3])

    return c.save("mo2k-c03-safe-box-home")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x contact sheet with dark slate background and tile grid outlines."""
    scale = 4
    pad = 16
    cols = 5
    cell_w = 48 * scale + 24
    cell_h = 48 * scale + 28
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (42, 40, 56, 255))

    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cx = pad + (idx % cols) * cell_w + (cell_w - up.width) // 2
        cy = pad + (idx // cols) * cell_h + (cell_h - up.height) // 2
        # Subtle checkerboard behind sprite bounding box to verify clean binary transparency
        bg = Image.new("RGBA", up.size, (58, 56, 72, 255))
        bpx = bg.load()
        for y in range(up.height):
            for x in range(up.width):
                if ((x // 8) + (y // 8)) % 2 == 1:
                    bpx[x, y] = (68, 66, 84, 255)
        sheet.alpha_composite(bg, (cx, cy))
        sheet.alpha_composite(up, (cx, cy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        draw_storage_trolley_3t,
        draw_storage_ottoman_bx,
        draw_storage_bins_wood,
        draw_closet_drawer_pl,
        draw_suitcase_set,
        draw_backpack_chair,
        draw_shoe_rack_4tier,
        draw_door_hanger_rack,
        draw_room_divider_shelf,
        draw_safe_box_home,
    ]
    paths = [fn() for fn in generators]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Wrote 4x preview -> {preview}")


if __name__ == "__main__":
    main()
