#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b15_boxes_clutter.

Generates 6 Gold-standard 3/4 top-down RPG street/back-alley props for `modern-city`:
  1. mc-ogv2-prop-boxes-a.png (16x16, 1x1) - Stacked Japanese delivery cardboard boxes (variant A)
  2. mc-ogv2-prop-boxes-b.png (16x16, 1x1) - Open delivery carton + stacked small parcel box (variant B)
  3. mc-ogv2-prop-boxes-c.png (16x16, 1x1) - Blue/teal slatted plastic beer crate + cardboard box (variant C)
  4. mc-ogv2-prop-trash-a.png (16x16, 1x1) - Japanese street/park single hooded steel & dark-green trash bin
  5. mc-ogv2-prop-rubble.png  (32x16, 2x1) - Broken concrete & red-brick rubble heap with exposed rebar
  6. mc-ogv2-prop-ledger.png  (16x16, 1x1) - Open torn hardcover ledger lying flat in 3/4 view

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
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

    def paint_grid(self, grid: list[list[tuple[int, int, int, int]]]) -> None:
        assert len(grid) == self.h, f"Expected {self.h} rows, got {len(grid)}"
        for y, row in enumerate(grid):
            assert len(row) == self.w, f"Row {y}: expected {self.w} cols, got {len(row)}"
            for x, col in enumerate(row):
                if col is not CLEAR:
                    self.px[x, y] = col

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
# 1. mc-ogv2-prop-boxes-a.png (16x16, 1x1)
#    Stacked Japanese delivery corrugated cardboard boxes (variant A:
#    2 taped tan/kraft shipping boxes with crisp packing tape strip,
#    white shipping label sticker & folded flap crease, grounded shadow)
# =============================================================================
def gen_boxes_a() -> Path:
    c = Canvas(16, 16)
    cd, wd, cr = R["cedar"], R["wood"], R["cream"]
    st, yl = R["straw"], R["yellow"]
    wh, cw, rd, nv = R["white"], R["coolwhite"], R["red"], R["navy"]
    k0, k1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    W0, W1, W2, W3, W4 = wd[0], wd[1], wd[2], wd[3], wd[4]
    C2, C3, C4, C5, C6 = cd[2], cd[3], cd[4], cd[5], cd[6]
    CR5, CR6 = cr[5], cr[6]
    T3, T4, T5 = yl[3], yl[4], st[5]
    WH5, WH6, CW3 = wh[5], wh[6], cw[3]
    RD3, RD4, NV1, NV2 = rd[3], rd[4], nv[1], nv[2]

    grid = [
        # y=0: top breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: upper carton back top edge (x=4..10)
        [_,   _,   _,   _,   W2,  C2,  C2,  W3,  C2,  W2,  W1,  _,   _,   _,   _,   _],
        # y=2: upper carton 3/4 sunlit top plane + center packing tape + mini tag
        [_,   _,   _,   W2,  CR5, C6,  C5,  T5,  C5,  WH6, NV2, W1,  _,   _,   _,   _],
        # y=3: upper carton 3/4 top plane + flap seam crease under tape
        [_,   _,   _,   W2,  C6,  C5,  C4,  T4,  C5,  C4,  C3,  W1,  _,   _,   _,   _],
        # y=4: upper carton bright front-top bevel lip (4px top assembly on 8px box)
        [_,   _,   _,   W2,  CR6, CR5, C6,  CR6, C6,  C5,  C4,  W1,  _,   _,   _,   _],
        # y=5: upper carton front wall + folded tape tab; lower carton back edge peeks
        [_,   _,   W2,  W2,  C4,  C4,  C3,  T4,  C3,  C3,  C2,  W0,  W1,  _,   _,   _],
        # y=6: upper carton mid front wall + lower carton exposed 3/4 top shoulders
        [_,   W2,  C6,  W2,  C4,  C3,  C3,  T3,  C3,  C2,  W4,  W0,  C4,  W1,  _,   _],
        # y=7: upper carton lower front wall + lower carton top plane + cast shadow right
        [_,   W2,  CR5, W1,  C3,  C3,  W4,  C2,  C2,  W4,  W3,  W0,  C3,  W1,  _,   _],
        # y=8: upper carton base crease sitting on lower carton + lower top flap seam
        [_,   W2,  C5,  C6,  W1,  W1,  W1,  T5,  W1,  W1,  W1,  W2,  C3,  W1,  _,   _],
        # y=9: lower carton crisp sunlit front-top bevel + center packing tape overhang
        [_,   W2,  CR5, CR5, C6,  C6,  T5,  T4,  C5,  C5,  C5,  C4,  C3,  W0,  _,   _],
        # y=10: lower carton front face: courier label header (red/white) + tape tab
        [_,   W1,  RD4, RD3, WH6, WH5, T4,  T3,  C4,  C3,  C3,  C2,  W4,  W0,  k1,  _],
        # y=11: lower carton front face: white waybill sticker w/ barcode + kraft wall
        [_,   W1,  WH6, NV2, WH6, CW3, T3,  C4,  C3,  C3,  C2,  W4,  W3,  W0,  k0,  _],
        # y=12: lower carton front face: sticker bottom + corrugated shading
        [_,   W1,  WH5, WH5, NV1, WH5, C4,  C3,  C3,  C2,  W4,  W4,  W3,  W0,  k0,  _],
        # y=13: lower carton lower corrugated edge
        [_,   W1,  C3,  C3,  C3,  C3,  C2,  W2,  C2,  W4,  W3,  W3,  W2,  W0,  k0,  _],
        # y=14: lower carton bottom material-tinted outline + inner ground shadow
        [_,   _,   W1,  W1,  W1,  W1,  W1,  W0,  W0,  W0,  W0,  W0,  W0,  k0,  k1,  _],
        # y=15: grounded bottom-right contact shadow
        [_,   _,   k1,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k1,  _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-boxes-a.png")


# =============================================================================
# 2. mc-ogv2-prop-boxes-b.png (16x16, 1x1)
#    Open delivery carton + stacked small parcel box (variant B: warm kraft box
#    with slightly parted top flaps & side handling barcode markings, shadow)
# =============================================================================
def gen_boxes_b() -> Path:
    c = Canvas(16, 16)
    cd, wd, dw, cr, ch = R["cedar"], R["wood"], R["darkwood"], R["cream"], R["cha"]
    st, yl = R["straw"], R["yellow"]
    wh, cw, rd, nv, bl = R["white"], R["coolwhite"], R["red"], R["navy"], R["blue"]
    k0, k1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    W0, W1, W2, W3, W4 = wd[0], wd[1], wd[2], wd[3], wd[4]
    D0, D1 = dw[0], dw[1]
    C2, C3, C4, C5, C6 = cd[2], cd[3], cd[4], cd[5], cd[6]
    CH3, CH4, CH5, CH6 = ch[3], ch[4], ch[5], ch[6]
    CR5, CR6 = cr[5], cr[6]
    T4, T5 = yl[4], st[5]
    WH5, WH6, CW4 = wh[5], wh[6], cw[4]
    RD3, NV1, BL3 = rd[3], nv[1], bl[3]

    grid = [
        # y=0: top breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: stacked small parcel top-back edge (x=8..13) on right
        [_,   _,   _,   _,   _,   _,   _,   _,   W2,  C2,  C2,  W3,  C2,  W1,  _,   _],
        # y=2: small parcel sunlit 3/4 top face + tape + blue courier mark
        [_,   _,   _,   _,   _,   _,   _,   W2,  CR5, C6,  T5,  C5,  BL3, C4,  W1,  _],
        # y=3: open carton raised back flap (x=2..7) + small parcel front-top bevel
        [_,   _,   W2,  C3,  C3,  C2,  W2,  W2,  CR6, C6,  T4,  C5,  C5,  C4,  W1,  _],
        # y=4: open carton sunlit inner back flap + small parcel front face
        [_,   W2,  CR5, C6,  C6,  C5,  C4,  W1,  C4,  C4,  T4,  C3,  C3,  W4,  W0,  _],
        # y=5: parted left/right side flaps + dark open box interior w/ white packing paper
        [W2,  CR6, W1,  D1,  WH6, CW4, D0,  W1,  C4,  C3,  C3,  C3,  W4,  W3,  W0,  _],
        # y=6: deeper parted interior slot + small parcel base sitting on lower right carton
        [W2,  C5,  D0,  D1,  WH5, D0,  D0,  C4,  W1,  W1,  W1,  W1,  W1,  W1,  W0,  _],
        # y=7: slightly parted front flaps angled forward/down (gap at x=5) + right base top
        [_,   W2,  CR6, CR5, C6,  D1,  C6,  C5,  C4,  W2,  CH6, CH5, CH5, CH4, W1,  _],
        # y=8: front overhang edge of parted flaps + right base carton front bevel
        [_,   W1,  C5,  C5,  C4,  W1,  C5,  C4,  W2,  W1,  CH5, CH4, T4,  CH3, W0,  _],
        # y=9: crisp 1px under-flap shadow across open carton front + right parcel front
        [_,   W2,  W1,  W1,  W1,  W2,  W1,  W1,  W1,  W1,  CH4, CH3, T4,  CH3, W0,  k1],
        # y=10: open carton warm kraft front w/ red fragile/arrow + barcode label
        [_,   W1,  C4,  WH6, NV1, WH6, C4,  RD3, C3,  W1,  CH4, WH5, NV1, W3,  W0,  k0],
        # y=11: side handling barcode markings + kraft corrugated shading
        [_,   W1,  C4,  WH5, NV1, CW4, C3,  RD3, C3,  W1,  CH3, CH3, W4,  W3,  W0,  k0],
        # y=12: lower kraft body of open carton + right lower box bottom
        [_,   W1,  C3,  C3,  C3,  C3,  C2,  W4,  C2,  W0,  W2,  W2,  W1,  W1,  W0,  k0],
        # y=13: open carton lower rim + right box grounded shadow
        [_,   W1,  W4,  C2,  C2,  W4,  W3,  W3,  W2,  W0,  k0,  k0,  k0,  k0,  k1,  _],
        # y=14: open carton material-tinted bottom outline + inner contact shadow
        [_,   _,   W1,  W1,  W1,  W0,  W0,  W0,  W0,  k0,  k0,  k1,  _,   _,   _,   _],
        # y=15: grounded contact shadow under front carton
        [_,   _,   k1,  k0,  k0,  k0,  k0,  k0,  k0,  k1,  _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-boxes-b.png")


# =============================================================================
# 3. mc-ogv2-prop-boxes-c.png (16x16, 1x1)
#    Plastic beverage/milk crate & stacked cardboard box (variant C: classic
#    Japanese shop-back blue/teal slatted plastic beer crate topped with a
#    smaller taped shipping carton)
# =============================================================================
def gen_boxes_c() -> Path:
    c = Canvas(16, 16)
    cd, wd, cr = R["cedar"], R["wood"], R["cream"]
    st, yl, or_ = R["straw"], R["yellow"], R["orange"]
    bl, tl, gl, nv = R["blue"], R["teal"], R["glass"], R["navy"]
    wh, rd, fl = R["white"], R["red"], R["foliage"]
    k0, k1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    W0, W1, W2, W3, W4 = wd[0], wd[1], wd[2], wd[3], wd[4]
    C2, C3, C4, C5, C6 = cd[2], cd[3], cd[4], cd[5], cd[6]
    CR5, CR6 = cr[5], cr[6]
    T4, T5, Y4 = yl[4], st[5], yl[4]
    WH5, WH6, RD3 = wh[5], wh[6], rd[3]

    # Blue/teal commercial HDPE plastic beer crate palette
    B0, B1, B2, B3, B4, B5 = bl[0], bl[1], bl[2], bl[3], bl[4], bl[5]
    TL1, TL2, TL3, TL4 = tl[1], tl[2], tl[3], tl[4]
    GL4, GL5, NV0 = gl[4], gl[5], nv[0]
    BOT_G, BOT_A = fl[4], or_[4]  # glints of green & amber bottle caps in side cells

    grid = [
        # y=0: top breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: smaller stacked shipping carton back edge (x=4..10)
        [_,   _,   _,   _,   W2,  C2,  C2,  W3,  C2,  W2,  W1,  _,   _,   _,   _,   _],
        # y=2: carton 3/4 sunlit top plane + shipping sticker + packing tape
        [_,   _,   _,   W2,  CR5, WH6, C5,  T5,  C5,  C4,  C4,  W1,  _,   _,   _,   _],
        # y=3: carton 3/4 top plane + red label stripe + tape seam
        [_,   _,   _,   W2,  C6,  RD3, C5,  T4,  C5,  C4,  C3,  W1,  _,   _,   _,   _],
        # y=4: carton front-top sunlit bevel
        [_,   _,   _,   W2,  CR6, CR5, C6,  CR6, C5,  C5,  C4,  W1,  _,   _,   _,   _],
        # y=5: carton front face + crate back corner ears peeking at x=2, 12..13
        [_,   _,   B2,  W2,  C4,  C4,  C3,  T4,  C3,  C3,  C2,  W0,  TL2, B1,  _,   _],
        # y=6: carton mid front + exposed crate 3/4 top rim & bottle divider bays
        [_,   B2,  GL5, W2,  C4,  C3,  C3,  C3,  C2,  W4,  W3,  W0,  BOT_A, TL3, B0, _],
        # y=7: carton lower front + crate recessed bottle slots peeking left & right
        [_,   B2,  BOT_G, W1, C3, C3,  W4,  W2,  C2,  W4,  W3,  NV0, TL2, B3,  B0,  _],
        # y=8: carton bottom crease seated in crate + crate upper side walls
        [_,   B2,  TL4, B4,  W1,  W1,  W1,  W1,  W1,  W1,  W1,  B1,  TL3, B3,  B0,  _],
        # y=9: crisp sunlit molded HDPE plastic crate front-top rail
        [_,   B1,  GL5, B5,  B5,  GL4, TL4, TL4, B4,  B4,  TL3, B3,  B3,  B2,  B0,  _],
        # y=10: slatted plastic wall row 1: corner posts + dark handle/vent slots + center rib
        [_,   B1,  TL4, NV0, B0,  NV0, TL3, B3,  TL2, NV0, B0,  NV0, B3,  B2,  B0,  k1],
        # y=11: horizontal plastic mid-rail + crisp white/yellow brewery badge at center
        [_,   B1,  B4,  TL3, TL3, B3,  WH5, Y4,  TL3, B3,  TL2, B2,  B3,  B2,  B0,  k0],
        # y=12: slatted plastic wall row 2: dark recessed vertical bottle slots
        [_,   B1,  TL3, NV0, TL1, NV0, TL2, B2,  TL2, NV0, B1,  NV0, B2,  B1,  B0,  k0],
        # y=13: heavy molded bottom plastic base rail
        [_,   B0,  B3,  B3,  TL2, B3,  B2,  B2,  TL1, B2,  B2,  B1,  B2,  B1,  B0,  k0],
        # y=14: crate bottom outline (deep blue, zero black) + inner shadow
        [_,   _,   B1,  B1,  B1,  B1,  B0,  B0,  B0,  B0,  B0,  B0,  B0,  B0,  k0,  k1],
        # y=15: grounded contact shadow
        [_,   _,   k1,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k1,  _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-boxes-c.png")


# =============================================================================
# 4. mc-ogv2-prop-trash-a.png (16x16, 1x1)
#    Classic Japanese street/park single hooded trash bin (brushed steel &
#    dark-green body with domed swinging flap hood, crisp metallic specular &
#    bolted base shadow)
# =============================================================================
def gen_trash_a() -> Path:
    c = Canvas(16, 16)
    st, cw, kr = R["steel"], R["coolwhite"], R["kuro"]
    gr, md, fl = R["green"], R["midori"], R["foliage"]
    wh = R["white"]
    k0, k1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    CW5, WH6 = cw[5], wh[6]
    KR0, KR1 = kr[0], kr[1]
    G0, G1, G2, G3, G4 = gr[0], gr[1], gr[2], gr[3], gr[4]
    M0, M1, M2, M3, M4, M5 = md[0], md[1], md[2], md[3], md[4], md[5]
    F0 = fl[0]

    grid = [
        # y=0: top breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: domed brushed-steel hood crown (x=5..10)
        [_,   _,   _,   _,   _,   S2,  S4,  S5,  S4,  S3,  S1,  _,   _,   _,   _,   _],
        # y=2: 3/4 sunlit stainless dome top w/ crisp top-left metallic specular glint
        [_,   _,   _,   _,   S2,  WH6, CW5, S6,  S5,  S4,  S3,  S1,  _,   _,   _,   _],
        # y=3: upper steel dome brow curving into hood cheeks
        [_,   _,   _,   S1,  S5,  CW5, S6,  S5,  S5,  S4,  S3,  S2,  S0,  _,   _,   _],
        # y=4: steel hood cheeks + recessed disposal aperture + angled swinging push-flap
        [_,   _,   _,   S1,  S5,  KR0, S3,  S4,  S4,  S2,  KR0, S2,  S0,  _,   _,   _],
        # y=5: swinging metal flap lower bevel w/ green/white pitch-in dot
        [_,   _,   _,   S1,  S6,  KR1, S5,  G4,  CW5, S3,  KR0, S2,  S0,  _,   _,   _],
        # y=6: brushed-steel collar ring separating hood & painted drum
        [_,   _,   _,   S1,  S5,  S6,  S5,  S4,  S4,  S3,  S3,  S2,  S0,  _,   _,   _],
        # y=7: crisp 1px cast shadow under steel collar onto dark-green body
        [_,   _,   _,   G0,  M2,  G2,  M2,  M1,  M1,  G1,  M0,  F0,  M0,  _,   _,   _],
        # y=8: dark-green cylindrical body w/ left vertical specular highlight strip
        [_,   _,   _,   G0,  M3,  G3,  G2,  M3,  M2,  G1,  M1,  M1,  M0,  _,   _,   _],
        # y=9: dark-green body + crisp clean municipal trash/leaf emblem (x=7..8)
        [_,   _,   _,   G0,  M3,  M4,  G2,  CW5, M5,  G1,  M1,  M1,  M0,  _,   _,   _],
        # y=10: emblem lower half + rich cylindrical shading
        [_,   _,   _,   G0,  M3,  G3,  G2,  M5,  G3,  G1,  M1,  F0,  M0,  k0,  _,   _],
        # y=11: lower dark-green body w/ subtle rolled seam
        [_,   _,   _,   G0,  M2,  G3,  G2,  M2,  M2,  G1,  M1,  F0,  M0,  k0,  k1,  _],
        # y=12: drum lower skirt tucked into steel mounting flange
        [_,   _,   _,   G0,  M2,  G2,  M2,  M1,  G1,  M1,  F0,  F0,  M0,  k0,  k1,  _],
        # y=13: bolted heavy steel base flange w/ bright bolt heads at x=4 and x=11
        [_,   _,   S1,  S4,  CW5, S5,  S4,  S4,  S3,  S3,  S2,  S5,  S2,  S0,  k1,  _],
        # y=14: base bottom rim + inner ground shadow
        [_,   _,   _,   S1,  S1,  S1,  S1,  S0,  S0,  S0,  S0,  S0,  S0,  k0,  k1,  _],
        # y=15: grounded bolted base contact shadow
        [_,   _,   _,   k1,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k0,  k1,  _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-trash-a.png")


# =============================================================================
# 5. mc-ogv2-prop-rubble.png (32x16, 2x1)
#    Urban broken concrete & brick rubble heap (faceted angular concrete slabs
#    with exposed rebar rod stubs, crumbled red-brick chunks, dust/pebble
#    scatter & grounded shadow)
# =============================================================================
def gen_rubble() -> Path:
    c = Canvas(32, 16)
    cn, pv, stn = R["concrete"], R["pavement"], R["stone"]
    bk, cr = R["brick"], R["cream"]
    ch, rf, stl = R["cha"], R["rooftile"], R["steel"]

    # --- 1. Ground Contact Shadow across 2x1 footprint (x=2..30, y=12..15) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(4 <= x <= 28))
    for x in range(5, 29):
        c.shadow(x, 15, inner=(7 <= x <= 26))
    for y in range(10, 15):
        c.shadow(29, y, inner=(y >= 12))
        if y >= 11:
            c.shadow(30, y, inner=False)

    # --- 2. Deep Rubble Crevice Backing (prevents interior transparency holes) ---
    c.rect(4, 7, 27, 13, pv[0])
    c.rect(8, 5, 19, 8, pv[0])

    # --- 3. Exposed Rusty Rebar Rod Stubs (behind & between slabs) ---
    # Rebar A: bent oxidized rod jutting top-left from main slab (x=4..8, y=1..4)
    rebar_a = [
        (4, 1, stl[5]), (5, 1, ch[6]), (6, 1, ch[4]),
        (4, 2, ch[3]),  (5, 2, rf[4]), (6, 2, ch[2]),
        (6, 3, ch[5]),  (7, 3, ch[2]),
        (7, 4, ch[4]),  (8, 4, ch[1]),
    ]
    # Rebar B: curved rebar rod protruding upper-right (x=18..23, y=1..5)
    rebar_b = [
        (20, 1, ch[5]), (21, 1, rf[5]), (22, 1, stl[5]),
        (19, 2, ch[4]), (20, 2, ch[2]), (22, 2, ch[3]),
        (18, 3, ch[5]), (19, 3, ch[1]),
        (18, 4, ch[3]),
    ]
    for rx, ry, rcol in rebar_a + rebar_b:
        c.set(rx, ry, rcol)

    # --- 4. Slab 1: Large Tilted Main Concrete Slab (center-left, x=7..19, y=3..11) ---
    # 3/4 sunlit fractured concrete top face (y=3..7)
    slab1_top = [
        (3, 9, 16),
        (4, 8, 17),
        (5, 7, 18),
        (6, 7, 18),
        (7, 8, 17),
    ]
    for y, x0, x1 in slab1_top:
        for x in range(x0, x1 + 1):
            if y == 3:
                col = cn[2] if x < 14 else cn[1]
            elif x == x0:
                col = cn[3] if y < 6 else cn[5]
            elif x == x1:
                col = cn[1]
            elif y == 7:
                # Crisp sunlit front-top fracture lip
                col = cn[6] if x < 14 else cn[5]
            else:
                col = cn[6] if (x + y < 17) else (cn[5] if x < 15 else cn[4])
            c.set(x, y, col)

    # Hairline fracture crack across Slab 1 top plane
    c.set(12, 4, cn[2]); c.set(13, 5, cn[2]); c.set(14, 5, cn[6]); c.set(14, 6, cn[3])
    c.set(10, 5, stn[5])  # subtle aggregate fleck

    # Slab 1 jagged vertical broken cliff face (y=8..11, x=7..18)
    for y in range(8, 12):
        for x in range(7, 19):
            if x == 7:
                c.set(x, y, cn[1])
            elif x == 18:
                c.set(x, y, pv[0])
            elif y == 11:
                c.set(x, y, pv[1] if x < 13 else pv[0])
            else:
                # Faceted angular concrete break planes
                if x < 11:
                    col = cn[3] if y == 8 else cn[2]
                elif x < 15:
                    col = cn[2] if y <= 9 else pv[2]
                else:
                    col = pv[2] if y == 8 else pv[1]
                c.set(x, y, col)
    # Aggregate speckles on broken concrete face
    c.set(10, 9, stn[4]); c.set(13, 8, cn[4]); c.set(16, 9, cn[1])

    # --- 5. Slab 2: Right-Side Fractured Concrete Beam/Slab (x=18..28, y=5..13) ---
    slab2_top = [
        (5, 20, 26),
        (6, 19, 27),
        (7, 18, 28),
        (8, 19, 27),
    ]
    for y, x0, x1 in slab2_top:
        for x in range(x0, x1 + 1):
            if y == 5:
                col = cn[1]
            elif x == x0:
                col = cn[2] if y == 6 else cn[5]
            elif x == x1:
                col = cn[0]
            elif y == 8:
                col = cn[5] if x < 24 else cn[4]
            else:
                col = cn[6] if (x < 22 and y == 6) else (cn[5] if x < 25 else cn[4])
            c.set(x, y, col)
    # Fracture groove on right slab top
    c.set(23, 6, cn[2]); c.set(24, 7, cn[3])

    # Slab 2 jagged vertical front face (y=9..12, x=18..28)
    for y in range(9, 13):
        for x in range(18, 29):
            if y == 12 and x in (18, 28):
                continue
            if x == 18:
                c.set(x, y, pv[1])
            elif x == 28 or y == 12:
                c.set(x, y, cn[0] if x < 25 else pv[0])
            else:
                col = cn[3] if (x < 22 and y == 9) else (cn[2] if x < 25 else pv[1])
                c.set(x, y, col)
    c.set(21, 10, stn[4]); c.set(25, 10, cn[1])

    # --- 6. Slab 3: Front-Left Angular Curb Chunk (x=2..9, y=7..13) ---
    slab3_top = [
        (7, 3, 8),
        (8, 2, 9),
        (9, 3, 8),
    ]
    for y, x0, x1 in slab3_top:
        for x in range(x0, x1 + 1):
            if y == 7:
                col = cn[2] if x < 7 else cn[1]
            elif x == x0:
                col = cn[3]
            elif x == x1:
                col = cn[1]
            elif y == 9:
                col = cn[6] if x < 6 else cn[5]
            else:
                col = cn[6] if x < 6 else cn[4]
            c.set(x, y, col)

    # Slab 3 vertical broken face (y=10..13, x=2..9)
    for y in range(10, 14):
        for x in range(2, 10):
            if y == 13 and x in (2, 9):
                continue
            if x == 2:
                c.set(x, y, cn[1])
            elif x == 9 or y == 13:
                c.set(x, y, cn[0])
            else:
                c.set(x, y, cn[3] if (x < 6 and y <= 11) else (cn[2] if y <= 11 else pv[2]))
    c.set(5, 11, stn[4])

    # --- 7. Front & Side Rebar Stubs Poking from Broken Faces ---
    # Mid-front rebar stub (x=15..18, y=8..9)
    c.set(15, 8, pv[0]); c.set(16, 8, ch[5]); c.set(17, 8, rf[4]); c.set(18, 9, stl[5])
    # Far-right rebar stub (x=27..30, y=8..9)
    c.set(27, 8, pv[0]); c.set(28, 8, ch[5]); c.set(29, 8, rf[4]); c.set(30, 9, stl[5]); c.set(29, 9, ch[2])

    # --- 8. Crumbled Red-Brick Chunks + Pale Mortar Clinging ---
    # Cluster A (front-center masonry pocket, x=9..16, y=10..14): 2 angled red bricks
    # Brick A1 (x=9..12, y=10..13)
    c.set(9, 10, bk[2]);  c.set(10, 10, bk[6]); c.set(11, 10, cr[4]); c.set(12, 10, bk[4])  # top + mortar!
    c.set(9, 11, bk[4]);  c.set(10, 11, bk[5]); c.set(11, 11, bk[4]); c.set(12, 11, bk[2])  # bevel
    c.set(9, 12, bk[1]);  c.set(10, 12, bk[3]); c.set(11, 12, bk[2]); c.set(12, 12, bk[1])  # vertical face
    c.set(10, 13, bk[0]); c.set(11, 13, bk[0]); c.set(12, 13, bk[0])
    # Brick A2 (half-brick wedged right of A1, x=13..16, y=11..14)
    c.set(13, 11, bk[2]); c.set(14, 11, bk[6]); c.set(15, 11, bk[5]); c.set(16, 11, bk[2])
    c.set(13, 12, cr[3]); c.set(14, 12, bk[4]); c.set(15, 12, bk[3]); c.set(16, 12, bk[1])
    c.set(13, 13, bk[1]); c.set(14, 13, bk[2]); c.set(15, 13, bk[1]); c.set(16, 13, bk[0])
    c.set(14, 14, bk[0]); c.set(15, 14, bk[0])

    # Cluster B (right-front broken red brick, x=21..25, y=11..14)
    c.set(21, 11, bk[2]); c.set(22, 11, bk[6]); c.set(23, 11, bk[5]); c.set(24, 11, cr[4])
    c.set(21, 12, bk[3]); c.set(22, 12, bk[4]); c.set(23, 12, bk[3]); c.set(24, 12, bk[2]); c.set(25, 12, bk[1])
    c.set(21, 13, bk[0]); c.set(22, 13, bk[2]); c.set(23, 13, bk[1]); c.set(24, 13, bk[0]); c.set(25, 13, bk[0])

    # Cluster C (far-left crumbled brick corner, x=1..3, y=12..14)
    c.set(2, 12, bk[5]); c.set(3, 12, bk[3])
    c.set(1, 13, bk[2]); c.set(2, 13, bk[3]); c.set(3, 13, bk[1])
    c.set(2, 14, bk[0]); c.set(3, 14, R["ink"][0])

    # --- 9. Scatter Pebbles & Concrete Grit ---
    pebbles = [
        (6, 14, cn[4]), (7, 14, cn[2]),
        (17, 13, cn[5]), (18, 13, cn[2]), (19, 14, stn[3]),
        (26, 13, cn[4]), (27, 13, cn[2]), (28, 14, bk[3]),
    ]
    for px, py, pcol in pebbles:
        c.set(px, py, pcol)

    return c.save("mc-ogv2-prop-rubble.png")


# =============================================================================
# 6. mc-ogv2-prop-ledger.png (16x16, 1x1)
#    Story-clue prop: open torn hardcover ledger/notebook lying flat on the
#    ground in 3/4 view (dark-navy/leather binding, fluttering ruffled
#    white-cream pages with crisp ruled ink lines, red bookmark ribbon &
#    subtle drop shadow)
# =============================================================================
def gen_ledger() -> Path:
    c = Canvas(16, 16)
    nv, ch = R["navy"], R["cha"]
    wh, cr, kn, cw, st = R["white"], R["cream"], R["kinari"], R["coolwhite"], R["steel"]
    rd, mp = R["red"], R["maple"]
    k0, k1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # Dark-navy / leather binding
    N0, N1, N2, N3, N4 = nv[0], nv[1], nv[2], nv[3], nv[4]
    L1, L2 = ch[1], ch[2]  # leather spine accent
    # Ruffled cream-white paper + fore-edge page stack + crisp ruled ink lines
    P6, P5, CR6, CR5, CR4 = wh[6], wh[5], cr[6], cr[5], cr[4]
    KN2, KN3, CW2 = kn[2], kn[3], cw[2]
    INK_L = st[3]          # crisp ruled writing lines on lit pages
    INK_S = cw[1]          # shaded ruled ink line & center gutter crease
    # Crimson silk bookmark ribbon
    R2, R3, R4, M0, M1 = rd[2], rd[3], rd[4], mp[0], mp[1]

    grid = [
        # y=0..2: generous ground breathing room so prop sits flat in 3/4 perspective
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=3: arched 3/4 top edge of open ledger (left & right page crowns + spine dip at x=7)
        [_,   _,   N2,  N3,  P6,  CR6, N2,  L1,  N2,  CR6, P6,  N2,  N1,  _,   _,   _],
        # y=4: sunlit upper pages + dark-navy hardcover outer border
        [_,   N2,  P6,  P6,  CR6, P5,  CW2, N1,  P6,  P6,  CR6, P6,  N2,  N0,  _,   _],
        # y=5: crisp ruled ink lines across both pages + lifted right dog-ear highlight
        [_,   N2,  P6,  INK_L, INK_L, INK_S, CW2, L2, P5, INK_L, INK_L, P6,  N1,  N0,  _,   _],
        # y=6: mid pages w/ cream sheen + fluttering right page tear starting at x=11
        [_,   N1,  CR6, P6,  P5,  CR5, CW2, N1,  CR6, P6,  P6,  CR4, N2,  N0,  _,   _],
        # y=7: second ruled ink line on left + jagged torn right page exposing navy cover
        [_,   N1,  P5,  INK_L, INK_S, P5,  INK_S, L2, P5, INK_S, CR5, N3,  N1,  N0,  _,   _],
        # y=8: front-bottom page curve + fluttering ruffled page lip + exposed cover right
        [_,   N1,  CR5, P5,  CR5, CR4, KN2, R3,  CR5, KN3, N2,  N2,  N1,  N0,  _,   _],
        # y=9: 3/4 vertical page-block fore-edge thickness + red ribbon emerging at x=7
        [_,   N0,  CR4, KN3, CR4, KN2, L1,  R4,  KN3, KN2, N1,  N1,  N0,  k1,  _,   _],
        # y=10: thick 3/4 dark-navy hardcover front board edge + spine V-notch + ribbon
        [_,   _,   N2,  N2,  N1,  N1,  N0,  R4,  N1,  N1,  N0,  N0,  k0,  k1,  _,   _],
        # y=11: subtle ground drop shadow under ledger + red ribbon + torn loose scrap top
        [_,   _,   k1,  k0,  k0,  k0,  R3,  R2,  k0,  k0,  k1,  P6,  CR6, KN2, _,   _],
        # y=12: red bookmark ribbon tail on ground + fluttering torn page scrap w/ ink line
        [_,   _,   _,   _,   _,   R4,  R3,  M1,  _,   _,   P6,  INK_L, CR5, KN2, k1,  _],
        # y=13: forked crimson ribbon swallowtail tip + scrap lower edge + shadow
        [_,   _,   _,   _,   _,   R2,  k0,  M0,  _,   _,   _,   CR4, KN2, k0,  k1,  _],
        # y=14: subtle drop shadow under torn page scrap
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   k1,  k0,  k1,  _,   _],
        # y=15: bottom breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-ledger.png")


def main() -> None:
    outputs = [
        gen_boxes_a(),
        gen_boxes_b(),
        gen_boxes_c(),
        gen_trash_a(),
        gen_rubble(),
        gen_ledger(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
