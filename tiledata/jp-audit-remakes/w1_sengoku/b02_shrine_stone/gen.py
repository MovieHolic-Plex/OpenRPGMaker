#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku/b02_shrine_stone.

Generates 6 Gold-standard 3/4 top-down RPG shrine & stone objects for `sengoku-edo`:
  1. se-ogv2-komainu.png       (16x32, 1x2) - Carved granite shrine guardian lion-dog (facing RIGHT, A-gyo)
  2. se-ogv2-komainu-l.png     (16x32, 1x2) - Paired granite komainu (facing LEFT, Un-gyo, top-left re-shaded)
  3. se-ogv2-jizo.png          (16x32, 1x2) - Weathered moss-touched Jizo statue with vermilion bib
  4. se-ogv2-lantern-stone.png (16x32, 1x2) - Traditional Kasuga stone shrine lantern (ishidoro)
  5. se-ogv2-lantern-snow.png  (32x32, 2x2) - Wide-brimmed Yukimi-doro snow-viewing stone lantern
  6. se-ogv2-offering-box.png  (32x16, 2x1) - Wooden shrine offering box (saisenbako) with slatted grate & ironwork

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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def paint_grid(self, x0: int, y0: int, grid: list[list[tuple[int, int, int, int]]]) -> None:
        for dy, row in enumerate(grid):
            for dx, col in enumerate(row):
                if col is not CLEAR:
                    self.set(x0 + dx, y0 + dy, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def draw_komainu_plinth(c: Canvas) -> None:
    """Shared 3/4 carved two-tier granite shrine pedestal (y=20..30, x=1..14) with top-left light."""
    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    ms = R["moss"]

    # Ground contact shadow (bottom-right, opaque ink)
    for x in range(2, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 31, inner=False)
    for y in range(25, 31):
        c.shadow(14, y, inner=(y >= 28))
        if y >= 27:
            c.shadow(15, y, inner=False)

    # Upper pedestal top plane (y=20..22, x=2..13) in 3/4 view
    c.hline(3, 12, 20, pv[2])
    c.set(3, 20, st[4])
    for x in range(2, 14):
        if x == 2:
            c.set(x, 21, st[4])
            c.set(x, 22, st[5])
        elif x == 13:
            c.set(x, 21, pv[1])
            c.set(x, 22, pv[2])
        else:
            c.set(x, 21, cc[5] if x < 8 else st[4])
            c.set(x, 22, cc[6] if x < 9 else st[5])

    # Molded cornice lip & recessed carved panel (kouzama, y=23..26, x=2..13)
    c.hline(2, 13, 23, pv[1])
    c.set(2, 23, st[3])
    c.set(3, 23, st[4])
    c.set(13, 23, pv[0])

    for y in range(24, 27):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, st[3] if y < 26 else st[2])
            elif x == 13:
                c.set(x, y, pv[0])
            elif x in (3, 12):
                c.set(x, y, st[4] if x == 3 else pv[2])
            elif y == 24:
                c.set(x, y, pv[1] if x > 5 else pv[2])
            elif y == 25:
                # Carved ornamental panel relief inside frame
                c.set(x, y, st[3] if x in (5, 6, 9, 10) else pv[2])
            else:
                c.set(x, y, pv[1])

    # Wider stepped granite foundation block (dodai, y=27..29, x=1..14)
    for x in range(1, 15):
        if x == 1:
            c.set(x, 27, st[4])
            c.set(x, 28, st[2])
            c.set(x, 29, pv[1])
        elif x == 14:
            c.set(x, 27, pv[1])
            c.set(x, 28, pv[0])
            c.set(x, 29, pv[0])
        else:
            # Sunlit 3/4 step ledge at y=27
            c.set(x, 27, cc[5] if x < 8 else (st[4] if x < 12 else pv[3]))
            # Dressed ashlar granite blocks with vertical joint at x=8
            if x == 8:
                c.set(x, 28, pv[1])
                c.set(x, 29, pv[0])
            else:
                c.set(x, 28, st[3] if x < 8 else pv[2])
                c.set(x, 29, pv[1] if x < 9 else pv[0])
    c.hline(2, 13, 30, pv[0])


# =============================================================================
# 1. se-ogv2-komainu.png (16x32, 1x2) - Carved Granite Komainu Facing RIGHT
# =============================================================================
def gen_komainu_right() -> Path:
    c = Canvas(16, 32)
    draw_komainu_plinth(c)

    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    ms = R["moss"]
    wh = R["white"]
    rd = R["red"]
    ink = R["ink"]

    # Palette shorthands for granite carving (top-left lit, cool crevices, zero pure black)
    O0 = pv[0]   # #2a2640 deepest granite outline / shadow
    O1 = st[1]   # #4a3a52 dark carved groove
    S2 = pv[2]   # #5a546c cool shaded stone
    S3 = st[3]   # #928484 mid warm granite
    S4 = cc[4]   # #b0aaa6 lit mid-stone
    S5 = cc[5]   # #cdc8ba bright sunlit granite
    S6 = cc[6]   # #e6e2d0 specular granite crest
    M2 = ms[2]   # #566432 dark moss
    M3 = ms[3]   # #768644 mid moss fleck
    M4 = ms[4]   # #98a85e sunlit moss fleck
    EY = ink[0]  # #1a1226 fierce carved eye socket
    FG = wh[6]   # #fcfaf4 sharp stone fang / eyeball glint
    MO = rd[1]   # #641a30 deep roaring mouth cavity
    _ = CLEAR

    # Sculpted 16w x 21h (y=2..22) A-gyo Komainu seated proudly facing RIGHT:
    # - Left (x=1..4, y=8..17): upright flame-curled tail (o)
    # - Mid-left (x=4..8, y=13..21): muscular seated haunches & hind paw
    # - Neck/shoulders (x=5..11, y=3..13): spiraled stone mane curls (tategami)
    # - Head/snout (x=7..14, y=2..10): upturned ear, fierce brow, roaring A-gyo jaws facing RIGHT
    # - Chest/forelegs (x=8..12, y=11..21): puffed chest & straight braced front legs on plinth
    statue: list[list[tuple[int, int, int, int]]] = [
        # x: 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        # y=2: upturned stone ear & top mane curl crest
        [_,  _,  _,  _,  _,  _,  _,  O1, S6, S5, O1, _,  _,  _,  _,  _],
        # y=3: crown curls & heavy brow ridge
        [_,  _,  _,  _,  _,  _,  O1, S6, S5, S6, S5, S4, O1, _,  _,  _],
        # y=4: spiral mane nape + fierce bulging forehead facing right
        [_,  _,  _,  _,  _,  O1, S5, S6, O1, S5, S6, S6, S4, O1, _,  _],
        # y=5: lush mane curl + deep-set eye under brow + upper snout bridge
        [_,  _,  _,  _,  _,  O1, S6, S4, S5, S4, EY, S5, S6, S5, O0, _],
        # y=6: back mane curls + cheek curl + broad square lion snout & nose tip
        [_,  _,  _,  _,  O1, S5, M4, O1, S5, S4, S5, S4, S5, S4, S2, _],
        # y=7: tail tip (x=2) + shoulder mane + open roaring A-gyo mouth & white fang!
        [_,  _,  O1, _,  O1, S4, S5, S6, O1, S4, S3, O0, MO, FG, O0, _],
        # y=8: flame tail curl + mossy mane curls + roaring jaw cavity
        [_,  O1, S6, O1, _,  O1, M3, S4, S5, O1, S3, MO, MO, O1, _,  _],
        # y=9: curled stone tail + mane spiral + stout lower jaw & chin beard curl
        [_,  O1, S6, S5, O1, O1, S5, S3, S4, S5, S4, S5, S4, O0, _,  _],
        # y=10: inner tail spiral + shoulder curl + broad proud lion chest
        [_,  O1, S5, S3, O1, S5, S6, O1, S3, S5, S6, S4, O0, _,  _,  _],
        # y=11: lower tail curl + arched back with moss + puffed chest medallion/bell-collar
        [_,  _,  O1, S5, S2, S4, M4, S4, S3, S5, S6, S5, S2, _,  _,  _],
        # y=12: tail base joining haunch + muscular back + chest curl & upper foreleg
        [_,  _,  O1, S4, S3, M3, S5, S4, O1, S4, S5, S4, O0, _,  _,  _],
        # y=13: upper muscular haunch spiral + tucked rib/belly + straight braced forelegs
        [_,  _,  _,  O1, S6, S5, S4, S3, S2, S5, S4, S2, O0, _,  _,  _],
        # y=14: rounded granite haunch thigh + belly shadow + twin forelegs (left lit, right behind)
        [_,  _,  _,  O1, S6, S5, O1, S4, S2, S5, S3, O1, O0, _,  _,  _],
        # y=15: folded hind leg joint + deep underbelly arch + straight front legs
        [_,  _,  _,  O1, S5, S4, S5, S3, O0, S5, S3, S2, O0, _,  _,  _],
        # y=16: lower haunch & hock + 1px daylight/shadow gap + foreleg shafts
        [_,  _,  _,  O1, S5, S3, S4, S2, O0, S5, S4, S2, O0, _,  _,  _],
        # y=17: hind shin & moss touch + pedestal shadow + sturdy foreleg ankles
        [_,  _,  _,  _,  O1, M3, S4, S3, O1, S5, S3, S2, O0, _,  _,  _],
        # y=18: planted hind paw + contact shadow on plinth + planted front lion paws
        [_,  _,  _,  _,  O1, S5, S6, S4, O0, S5, S6, S4, O0, _,  _,  _],
        # y=19: clawed granite toes gripping the sunlit pedestal top
        [_,  _,  _,  _,  O0, S4, S5, S5, O0, S4, S5, S5, S2, _,  _,  _],
        # y=20: crisp dark contact shadow directly beneath paws on plinth top
        [_,  _,  _,  _,  _,  O0, O1, O0, _,  O0, O1, O0, O0, _,  _,  _],
    ]
    c.paint_grid(0, 2, statue)

    # Extra plinth moss accent on damp lower-left corner
    c.set(2, 26, M2)
    c.set(2, 27, M4)
    c.set(3, 27, M3)
    c.set(2, 28, M3)

    return c.save("se-ogv2-komainu.png")


# =============================================================================
# 2. se-ogv2-komainu-l.png (16x32, 1x2) - Paired Komainu Facing LEFT (Re-shaded!)
# =============================================================================
def gen_komainu_left() -> Path:
    c = Canvas(16, 32)
    draw_komainu_plinth(c)

    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    ms = R["moss"]
    ink = R["ink"]

    # Re-shaded strictly for TOP-LEFT light:
    # - Snout, brow, chest, and front paws on LEFT (x=1..7) catch full top-left sun (S6, S5)!
    # - Haunches and curled flame tail on RIGHT (x=10..14) have lit upper-left rims & cool shaded right edges (S2, O0)!
    # - Un-gyo paired expression: resolute closed mouth + small sacred horn (tsuno) on crown!
    O0 = pv[0]
    O1 = st[1]
    S2 = pv[2]
    S3 = st[3]
    S4 = cc[4]
    S5 = cc[5]
    S6 = cc[6]
    M2 = ms[2]
    M3 = ms[3]
    M4 = ms[4]
    EY = ink[0]
    _ = CLEAR

    statue_l: list[list[tuple[int, int, int, int]]] = [
        # x: 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        # y=2: sacred Un-gyo crown horn & upturned ear catching bright top-left light
        [_,  _,  _,  _,  _,  O1, S6, S5, O1, _,  _,  _,  _,  _,  _,  _],
        # y=3: sunlit forehead brow & mane crown curls
        [_,  _,  _,  O1, S6, S6, S5, S6, S4, O1, _,  _,  _,  _,  _,  _],
        # y=4: bulging sunlit brow facing left + spiral mane curls on right
        [_,  _,  O1, S6, S6, S5, S4, O1, S5, S4, O1, _,  _,  _,  _,  _],
        # y=5: bright upper snout bridge (x=1..3) + fierce eye + mane curls
        [_,  O1, S6, S6, S5, EY, S4, S5, S4, S3, O0, _,  _,  _,  _,  _],
        # y=6: broad square snout facing left + cheek curl + mossy nape mane
        [_,  S5, S6, S5, S4, S5, S4, O1, M4, S3, S2, O0, _,  _,  _,  _],
        # y=7: resolute closed Un-gyo mouth seam + jaw curl + shoulder mane + tail tip (x=13)
        [_,  O1, S4, O1, O1, S4, S3, O1, S5, S4, S2, _,  _,  O1, _,  _],
        # y=8: sunlit chin/jaw + spiraled mane curls + upright flame tail curl (lit left, shaded right)
        [_,  _,  O1, S6, S5, S4, O1, S5, S4, M3, O0, _,  O1, S5, O0, _],
        # y=9: proud lower jaw beard + thick mane + curled stone tail
        [_,  _,  O1, S5, S6, S4, S5, S3, S4, O1, O0, O1, S6, S4, O0, _],
        # y=10: sunlit broad lion chest on left + shoulder spiral + tail curl
        [_,  _,  _,  O1, S6, S6, S4, O1, S5, S3, O1, S5, S4, S2, O0, _],
        # y=11: bright puffed chest + mossy back arch + shaded tail curve
        [_,  _,  _,  S5, S6, S5, S4, S3, M4, S4, S2, S4, S3, O0, _,  _],
        # y=12: upper sunlit forelegs + tucked rib + tail joining right haunch
        [_,  _,  _,  O1, S6, S5, S3, O1, S4, S3, M2, S3, S2, O0, _,  _],
        # y=13: straight braced forelegs (bright left edge!) + muscular right haunch
        [_,  _,  _,  O1, S6, S5, S3, S2, S4, S5, S4, S3, O0, _,  _,  _],
        # y=14: twin forelegs + belly shadow + rounded haunch thigh (lit upper-left, shaded right)
        [_,  _,  _,  O1, S6, S4, S3, S2, S4, O1, S4, S2, O0, _,  _,  _],
        # y=15: straight front legs + deep underbelly arch + folded hind leg joint
        [_,  _,  _,  O1, S6, S5, S2, O0, S3, S5, S3, S2, O0, _,  _,  _],
        # y=16: foreleg shafts + underbelly shadow + lower haunch & hock
        [_,  _,  _,  O1, S6, S4, S3, O0, S3, S4, S3, S2, O0, _,  _,  _],
        # y=17: sturdy foreleg ankles + plinth shadow + hind shin with moss
        [_,  _,  _,  O1, S5, S4, S2, O1, S3, S4, M2, O0, _,  _,  _,  _],
        # y=18: sunlit front paws on left + planted hind paw on right
        [_,  _,  _,  O1, S6, S6, S4, O0, S4, S5, S3, O0, _,  _,  _,  _],
        # y=19: clawed granite toes resting on sunlit plinth top
        [_,  _,  _,  S5, S6, S5, S3, O0, S5, S5, S3, O0, _,  _,  _,  _],
        # y=20: crisp contact shadow beneath paws on plinth
        [_,  _,  _,  O1, O0, O1, O0, _,  O0, O1, O0, _,  _,  _,  _,  _],
    ]
    c.paint_grid(0, 2, statue_l)

    # Matching plinth moss fleck (shifted subtly so the pair looks hand-carved, not cloned)
    c.set(11, 27, M3)
    c.set(12, 27, M2)
    c.set(3, 27, M4)
    c.set(2, 28, M3)

    return c.save("se-ogv2-komainu-l.png")


# =============================================================================
# 3. se-ogv2-jizo.png (16x32, 1x2) - Moss-Touched Jizo Statue w/ Vermilion Bib
# =============================================================================
def gen_jizo() -> Path:
    c = Canvas(16, 32)
    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    fl = R["flagstone"]
    ms = R["moss"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]

    # Ground contact shadow (bottom-right, y=29..31, x=3..15)
    for x in range(3, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(4, 15):
        c.shadow(x, 31, inner=False)
    for y in range(26, 31):
        c.shadow(14, y, inner=(y >= 28))

    # Shorthands
    O0, O1 = pv[0], st[1]
    S2, S3, S4, S5, S6 = pv[2], st[3], cc[4], cc[5], cc[6]
    F2, F3, F4 = fl[2], fl[3], fl[4]
    M2, M3, M4, M5 = ms[2], ms[3], ms[4], ms[5]
    # Vermilion cloth bib ramp (zero pure black — dark maple/crimson outline)
    R0, R1, R2, R3, R4, R5 = mp[1], rd[1], rd[2], rd[3], rd[4], rd[5]
    tie = cr[6]
    _ = CLEAR

    # Full 16x29 (y=2..30) sculpted roadside O-Jizo-sama:
    # - y=2..11: Pointed boat-shaped stone halo (funagata-kouhai) encrusted with moss on upper-left,
    #            framing the smooth round shaven monk head with serene closed eyes!
    # - y=11..16: Vivid vermilion cloth bib (yodarekake) tied snug around neck with crisp cloth folds!
    # - y=15..22: Carved monk robe sleeves & clasped prayer hands + bronze shakujo staff head on right!
    # - y=23..26: Sculpted upward-curving lotus petal pedestal (rengeza)!
    # - y=27..30: Weathered moss-touched octagonal stone base with a tiny persimmon offering on left!
    grid: list[list[tuple[int, int, int, int]]] = [
        # x: 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        # y=2: pointed sacred halo apex with sunlit moss fleck
        [_,  _,  _,  _,  _,  _,  O1, M5, S5, O1, _,  _,  _,  _,  _,  _],
        # y=3: upper stone aureole rim
        [_,  _,  _,  _,  _,  O1, M4, S5, S4, S3, O0, _,  _,  _,  _,  _],
        # y=4: moss-draped halo arch above Jizo's crown
        [_,  _,  _,  _,  O1, M4, M3, S6, S6, S4, S2, O0, _,  _,  _,  _],
        # y=5: smooth sunlit shaven monk crown in 3D relief against recessed halo
        [_,  _,  _,  O1, M3, S6, S6, S6, S5, S4, O1, S2, O0, _,  _,  _],
        # y=6: round forehead catching top-left sun + halo edge
        [_,  _,  _,  O1, S4, S6, S6, S5, S5, S4, O1, S2, O0, _,  _,  _],
        # y=7: gentle serene closed eyes (O1) on calm stone face
        [_,  _,  _,  O1, S3, S5, O1, S5, S4, O1, S3, S2, O0, _,  _,  _],
        # y=8: soft peaceful cheeks & nose bridge + earlobes
        [_,  _,  _,  O1, S2, S5, S5, S6, S5, S4, S3, O1, O0, _,  _,  _],
        # y=9: gentle serene smile/chin + halo tapering behind shoulders
        [_,  _,  _,  _,  O1, S3, S5, S4, S4, S3, O1, O0, _,  _,  _,  _],
        # y=10: white neck tie cord + bright vermilion bib collar! (plus shakujo bronze ring at x=11..12)
        [_,  _,  _,  _,  R1, R4, tie, R5, R4, tie, R2, yl[4], yl[2], _, _, _],
        # y=11: vivid vermilion cloth bib spreading across shoulders + shakujo staff ring
        [_,  _,  _,  R1, R5, R5, R4, R4, R3, R3, R1, yl[5], yl[2], _, _, _],
        # y=12: bright sunlit vermilion yodarekake chest drape + staff shaft
        [_,  _,  _,  R1, R5, R4, R4, R3, R4, R2, R0, st[4], O0, _,  _,  _],
        # y=13: ruffled vermilion bib folds
        [_,  _,  _,  R0, R4, R4, R3, R2, R3, R2, R0, st[3], _,  _,  _,  _],
        # y=14: rounded lower hem of vermilion bib over clasped stone hands
        [_,  _,  _,  _,  R0, R3, R3, R2, R2, R0, S3, O1, _,  _,  _,  _],
        # y=15: gentle clasped stone prayer hands peeking beneath bib + draped robe sleeves
        [_,  _,  _,  _,  O1, S5, S4, S6, S5, S3, S2, O0, _,  _,  _,  _],
        # y=16: wide carved monk sleeves & vertical kesa robe folds
        [_,  _,  _,  _,  O1, S5, S4, O1, S4, S3, S2, O0, _,  _,  _,  _],
        # y=17: vertical stone drapery folds (top-left lit, right shaded)
        [_,  _,  _,  _,  O1, S5, S4, S3, S4, S2, S2, O0, _,  _,  _,  _],
        # y=18: weathered lower robe with tiny moss fleck on left hem
        [_,  _,  _,  _,  O1, M4, S4, S3, S2, S3, S2, O0, _,  _,  _,  _],
        # y=19: robe hem meeting lotus seat
        [_,  _,  _,  _,  O1, M3, S4, S3, S3, S2, O1, O0, _,  _,  _,  _],
        # y=20: robe base rim & bare stone feet tuck
        [_,  _,  _,  _,  _,  O1, S4, S5, S3, S2, O0, _,  _,  _,  _,  _],
        # y=21: 3/4 top rim of carved lotus pedestal (rengeza)
        [_,  _,  _,  O1, S5, S6, S4, S5, S4, S3, S2, O0, _,  _,  _,  _],
        # y=22: 4 sculpted upward lotus petals with crisp dark petal grooves!
        [_,  _,  O1, S5, S6, O1, S5, S4, O1, S4, S2, S2, O0, _,  _,  _],
        # y=23: plump lower curve of lotus petals
        [_,  _,  O1, S4, S5, S3, S4, S3, S2, S3, S2, O1, O0, _,  _,  _],
        # y=24: constricted waist beneath lotus seat (shikinasu)
        [_,  _,  _,  O1, O1, S3, S4, S3, S2, O1, O0, _,  _,  _,  _,  _],
        # y=25: broad sunlit 3/4 top deck of octagonal base stone + tiny orange persimmon offering!
        [_,  _,  O1, og[4], og[3], S5, S6, S5, S4, S4, M4, M3, O0, _,  _,  _],
        # y=26: front bevel of base stone with moss patches & offering shadow
        [_,  O1, F4, rd[3], F4, S5, S4, F4, F3, M4, M3, M2, F2, O0, _,  _],
        # y=27: weathered front vertical stone plinth face
        [_,  O1, M4, F3, F3, S3, F3, O1, F3, F2, M2, F2, pv[1], O0, _, _],
        # y=28: lower damp mossy foundation rim
        [_,  _,  O0, M3, F2, pv[1], F2, pv[1], pv[1], pv[1], pv[0], pv[0], O0, _, _, _],
    ]
    c.paint_grid(0, 2, grid)

    return c.save("se-ogv2-jizo.png")


# =============================================================================
# 4. se-ogv2-lantern-stone.png (16x32, 1x2) - Traditional Kasuga Stone Lantern
# =============================================================================
def gen_lantern_stone() -> Path:
    c = Canvas(16, 32)
    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    fl = R["flagstone"]
    ms = R["moss"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    # Ground contact shadow (bottom-right, y=29..31, x=3..15)
    for x in range(3, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(4, 15):
        c.shadow(x, 31, inner=False)
    for y in range(26, 31):
        c.shadow(14, y, inner=(y >= 28))

    O0, O1 = pv[0], st[1]
    S2, S3, S4, S5, S6 = pv[2], st[3], cc[4], cc[5], cc[6]
    M2, M3, M4 = ms[2], ms[3], ms[4]
    # Warm glowing firebox ramp
    G5, G4, G3, G2, G1 = yl[5], yl[4], og[4], og[3], rd[2]
    GL = cr[5]  # warm light spilled onto stone sill
    _ = CLEAR

    # 16x30 (y=1..30) Kasuga-doro architectural tiers:
    # - y=1..4: Sacred jewel finial (houju) & lotus base ring
    # - y=5..10: Curved hexagonal pagoda roof capstone (kasa) with upturned warabite eaves & moss
    # - y=11..16: Hexagonal firebox (hibukuro) with warm glowing lattice window
    # - y=17..19: Protruding hexagonal middle platform (chuudai) with carved lotus underside
    # - y=20..25: Cylindrical stone shaft (sao) with central raised nodal ring (fushi)
    # - y=26..30: Hexagonal lotus base (kiso) & mossy shrine foundation block
    grid: list[list[tuple[int, int, int, int]]] = [
        # x: 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        # y=1: pointed sacred houju finial tip
        [_,  _,  _,  _,  _,  _,  _,  S6, O1, _,  _,  _,  _,  _,  _,  _],
        # y=2: onion-shaped stone jewel finial
        [_,  _,  _,  _,  _,  _,  O1, S6, S4, O0, _,  _,  _,  _,  _,  _],
        # y=3: finial base lotus collar
        [_,  _,  _,  _,  _,  _,  O1, S5, S3, O0, _,  _,  _,  _,  _,  _],
        # y=4: upper hexagonal capstone crown
        [_,  _,  _,  _,  _,  O1, S6, S5, S4, S3, O0, _,  _,  _,  _,  _],
        # y=5: sloping hexagonal pagoda roof with sunlit left hip & moss touch
        [_,  _,  _,  _,  O1, S6, M4, S5, S4, S3, S2, O0, _,  _,  _,  _],
        # y=6: widening curved roof slopes & radial hip ribs
        [_,  _,  _,  O1, S6, M3, S5, S6, S4, S3, S2, S2, O0, _,  _,  _],
        # y=7: upturned corner warabite curls at x=2 and x=13!
        [_,  _,  S5, S6, S5, S4, S5, S5, S4, S3, S2, S2, S3, O0, _,  _],
        # y=8: broad 3/4 hexagonal eave brim catching top-left sun
        [_,  _,  O1, S6, S6, S5, S5, S6, S5, S4, S3, S2, O1, O0, _,  _],
        # y=9: thick carved eave fascia & dark under-roof shadow
        [_,  _,  _,  O0, O1, O1, S2, O1, O1, O0, O0, O0, _,  _,  _,  _],
        # y=10: hexagonal firebox upper stone lintel
        [_,  _,  _,  _,  O1, S5, S4, S4, S3, S2, O1, O0, _,  _,  _,  _],
        # y=11: firebox window top — warm amber glow behind carved lattice!
        [_,  _,  _,  _,  O1, S4, G3, G4, G3, G1, S2, O0, _,  _,  _,  _],
        # y=12: bright candle flame core inside hexagonal firebox window
        [_,  _,  _,  _,  O1, S5, G4, G5, G5, G3, S2, O0, _,  _,  _,  _],
        # y=13: glowing firebox core + subtle lattice cross-bar accent
        [_,  _,  _,  _,  O1, S4, G3, G5, G4, G2, S2, O0, _,  _,  _,  _],
        # y=14: lower warm glow spilling onto firebox sill
        [_,  _,  _,  _,  O1, S4, G2, G3, G3, G1, S2, O0, _,  _,  _,  _],
        # y=15: carved stone firebox base panel
        [_,  _,  _,  _,  O1, S5, GL, GL, S4, S3, S2, O0, _,  _,  _,  _],
        # y=16: protruding hexagonal middle tray (chuudai) top lip with warm light spill!
        [_,  _,  _,  O1, S6, S6, GL, GL, S5, S4, S3, S2, O0, _,  _,  _],
        # y=17: carved lotus-petal underside of chuudai platform
        [_,  _,  _,  O0, S4, O1, S4, S3, O1, S2, O1, O0, _,  _,  _,  _],
        # y=18: underside shadow collar above cylindrical shaft
        [_,  _,  _,  _,  _,  O0, O1, O1, O0, O0, _,  _,  _,  _,  _,  _],
        # y=19: upper cylindrical carved granite shaft (sao)
        [_,  _,  _,  _,  _,  O1, S5, S4, S3, S2, O0, _,  _,  _,  _,  _],
        # y=20: cylindrical shaft shading
        [_,  _,  _,  _,  _,  O1, S5, S4, S3, S2, O0, _,  _,  _,  _,  _],
        # y=21: classic raised central nodal ring (fushi) around shaft!
        [_,  _,  _,  _,  O1, S6, S6, S5, S4, S3, S2, O0, _,  _,  _,  _],
        # y=22: shadow directly beneath central shaft ring
        [_,  _,  _,  _,  _,  O1, S4, S3, S2, O1, O0, _,  _,  _,  _,  _],
        # y=23: lower cylindrical granite shaft
        [_,  _,  _,  _,  _,  O1, S5, S4, S3, S2, O0, _,  _,  _,  _,  _],
        # y=24: lower shaft with subtle moss fleck near damp base
        [_,  _,  _,  _,  _,  O1, M4, S4, S3, S2, O0, _,  _,  _,  _,  _],
        # y=25: inverted-lotus base ring (kaeribana) in 3/4 hexagonal view
        [_,  _,  _,  O1, S5, S6, S5, S5, S4, S3, S2, O0, _,  _,  _,  _],
        # y=26: carved lotus petal reliefs on upper hexagonal base (kiso)
        [_,  _,  O1, S5, S6, O1, S5, S4, O1, S3, S2, S2, O0, _,  _,  _],
        # y=27: broad hexagonal foundation plinth top lip
        [_,  _,  O1, M4, S5, S5, S6, S5, S4, S3, M3, S2, O1, O0, _,  _],
        # y=28: carved vertical plinth panels with weathered moss
        [_,  _,  O1, M3, M2, S4, S3, O1, S3, S2, M2, pv[1], pv[1], O0, _, _],
        # y=29: dark grounded stone base rim
        [_,  _,  _,  O0, O1, pv[1], pv[1], pv[1], pv[0], pv[0], pv[0], O0, _, _, _, _],
    ]
    c.paint_grid(0, 1, grid)

    return c.save("se-ogv2-lantern-stone.png")


# =============================================================================
# 5. se-ogv2-lantern-snow.png (32x32, 2x2) - Wide-Brimmed Yukimi-doro Lantern
# =============================================================================
def gen_lantern_snow() -> Path:
    c = Canvas(32, 32)
    st = R["stone"]
    pv = R["pavement"]
    cc = R["concrete"]
    fl = R["flagstone"]
    ms = R["moss"]
    fo = R["foliage"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    O0, O1 = pv[0], st[1]
    S2, S3, S4, S5, S6 = pv[2], st[3], cc[4], cc[5], cc[6]
    P3, P4 = pv[3], pv[4]
    M2, M3, M4, M5 = ms[2], ms[3], ms[4], ms[5]

    # --- 1. Ground Contact Shadows Under 4 Arched Legs & Lantern Belly ---
    # Back-left foot shadow (x=4..9, y=26..27)
    for x in range(4, 10):
        c.shadow(x, 26, inner=(x <= 8))
        c.shadow(x + 1, 27, inner=False)
    # Back-right foot shadow (x=23..29, y=26..27)
    for x in range(23, 29):
        c.shadow(x, 26, inner=(x <= 27))
        c.shadow(x + 1, 27, inner=False)
    # Central soft cast shadow directly beneath lantern chuudai (x=11..22, y=28..30)
    for x in range(11, 23):
        c.shadow(x, 29, inner=(13 <= x <= 20))
        if 12 <= x <= 21:
            c.shadow(x, 30, inner=False)
    # Front-left foot shadow (x=6..12, y=29..31)
    for x in range(6, 13):
        c.shadow(x, 30, inner=(x <= 11))
        if x >= 7:
            c.shadow(x, 31, inner=False)
    # Front-right foot shadow (x=20..28, y=29..31)
    for x in range(20, 28):
        c.shadow(x, 30, inner=(x <= 26))
        if x >= 21:
            c.shadow(x, 31, inner=False)

    # --- 2. Back Pair of Arched Stone Legs (y=21..26, tucked in 3/4 depth) ---
    # Back-left leg (x=4..9, y=21..26)
    back_left_leg = [
        (7, 21, O1), (8, 21, S3), (9, 21, O1),
        (6, 22, O1), (7, 22, S4), (8, 22, S3),
        (5, 23, O1), (6, 23, S4), (7, 23, S2), (8, 23, O0),
        (4, 24, O1), (5, 24, S5), (6, 24, S3), (7, 24, O1),
        (4, 25, S4), (5, 25, S5), (6, 25, S4), (7, 25, S2), (8, 25, O0),
        (4, 26, O0), (5, 26, O1), (6, 26, O1), (7, 26, O0),
    ]
    for lx, ly, lcol in back_left_leg:
        c.set(lx, ly, lcol)

    # Back-right leg (x=22..27, y=21..26, deeper right-side shade)
    back_right_leg = [
        (22, 21, O1), (23, 21, S2), (24, 21, O0),
        (23, 22, S3), (24, 22, S2), (25, 22, O0),
        (23, 23, O0), (24, 23, S3), (25, 23, S2), (26, 23, O0),
        (24, 24, O1), (25, 24, S3), (26, 24, S2), (27, 24, O0),
        (23, 25, O1), (24, 25, S4), (25, 25, S3), (26, 25, pv[1]), (27, 25, O0),
        (24, 26, O0), (25, 26, O0), (26, 26, O0), (27, 26, O0),
    ]
    for lx, ly, lcol in back_right_leg:
        c.set(lx, ly, lcol)

    # --- 3. Foreground Outward-Arching Yukimi Stone Legs (y=22..30) ---
    # Classic wide curved arch opening beneath chuudai (x=12..19 remains open air!)
    # Front-Left Arched Leg (x=6..12, y=22..30) — sunlit upper-left curve!
    front_left_leg = [
        (9, 22, O1), (10, 22, S5), (11, 22, S4), (12, 22, O1),
        (8, 23, O1), (9, 23, S6), (10, 23, S5), (11, 23, S3), (12, 23, O0),
        (7, 24, O1), (8, 24, S6), (9, 24, S5), (10, 24, S3), (11, 24, O0),
        (7, 25, S5), (8, 25, S6), (9, 25, S4), (10, 25, S2),
        (6, 26, O1), (7, 26, M4), (8, 26, S5), (9, 26, S3), (10, 26, O0),
        (6, 27, S5), (7, 27, M3), (8, 27, S4), (9, 27, S3), (10, 27, O1),
        # Broad flared lotus-pad stone foot (y=28..29, x=5..10)
        (5, 28, O1), (6, 28, S6), (7, 28, S6), (8, 28, S5), (9, 28, S4), (10, 28, S2), (11, 28, O0),
        (5, 29, O0), (6, 29, S4), (7, 29, S3), (8, 29, S3), (9, 29, pv[1]), (10, 29, O0),
        (6, 30, O0), (7, 30, O0), (8, 30, O0), (9, 30, O0),
    ]
    for lx, ly, lcol in front_left_leg:
        c.set(lx, ly, lcol)

    # Front-Right Arched Leg (x=19..26, y=22..30) — lit inner-left bevel, shaded outer-right!
    front_right_leg = [
        (19, 22, O1), (20, 22, S4), (21, 22, S3), (22, 22, O0),
        (19, 23, O0), (20, 23, S5), (21, 23, S4), (22, 23, S2), (23, 23, O0),
        (20, 24, O0), (21, 24, S5), (22, 24, S3), (23, 24, S2), (24, 24, O0),
        (21, 25, O1), (22, 25, S4), (23, 25, S3), (24, 25, pv[1]),
        (21, 26, O0), (22, 26, S4), (23, 26, S3), (24, 26, M2), (25, 26, O0),
        (21, 27, O1), (22, 27, S4), (23, 27, S3), (24, 27, pv[1]), (25, 27, O0),
        # Broad flared stone foot pad (y=28..29, x=20..26)
        (20, 28, O1), (21, 28, S5), (22, 28, S5), (23, 28, S4), (24, 28, S3), (25, 28, pv[1]), (26, 28, O0),
        (20, 29, O0), (21, 29, S3), (22, 29, S2), (23, 29, pv[1]), (24, 29, pv[1]), (25, 29, O0), (26, 29, O0),
        (21, 30, O0), (22, 30, O0), (23, 30, O0), (24, 30, O0), (25, 30, O0),
    ]
    for lx, ly, lcol in front_right_leg:
        c.set(lx, ly, lcol)

    # Central carved drop-finial & arch keystone under chuudai (x=14..17, y=23..25)
    c.hline(14, 17, 23, O0)
    c.set(14, 24, O1); c.set(15, 24, S3); c.set(16, 24, S2); c.set(17, 24, O0)
    c.set(15, 25, O1); c.set(16, 25, O0)

    # --- 4. Hexagonal Middle Platform (Chuudai, y=20..22, x=9..22) ---
    # Top rim (y=20) catches warm candlelight spill in center!
    for x in range(9, 23):
        if x == 9:
            c.set(x, 20, O1); c.set(x, 21, S4)
        elif x == 22:
            c.set(x, 20, O0); c.set(x, 21, O0)
        elif 13 <= x <= 18:
            c.set(x, 20, cr[5] if x in (14, 15, 16) else og[4])
            c.set(x, 21, S5 if x < 16 else S4)
        else:
            c.set(x, 20, S6 if x < 13 else S4)
            c.set(x, 21, S5 if x < 13 else S2)
    # Carved lotus-petal notches along y=22
    for x in range(10, 22):
        c.set(x, 22, O1 if x % 3 == 1 else (S3 if x < 16 else pv[1]))

    # --- 5. Hexagonal Firebox (Hibukuro, y=15..19, x=10..21) with Warm Candlelight ---
    # 3 visible hexagonal facets: left-angled (11..12), center-front (14..17), right-angled (19..20)
    # Stone corner mullions at x=10, 13, 18, 21
    for y in range(15, 20):
        c.set(10, y, S4 if y > 15 else O1)
        c.set(13, y, S5 if y > 15 else O1)
        c.set(18, y, S3 if y > 15 else O0)
        c.set(21, y, pv[1] if y > 15 else O0)

    # Under-roof cast shadow across y=15
    c.hline(10, 21, 15, O0)
    c.set(11, 15, rd[2]); c.set(15, 15, og[3]); c.set(16, 15, og[3]); c.set(19, 15, rd[1])

    # Left angled lattice window (x=11..12, y=16..19)
    for y, cols in [
        (16, (og[3], og[4])),
        (17, (og[4], yl[4])),
        (18, (og[3], og[4])),
        (19, (rd[2], og[3])),
    ]:
        c.set(11, y, cols[0]); c.set(12, y, cols[1])

    # Center front window (x=14..17, y=16..19) with bright candle flame & delicate lattice!
    center_win = [
        (16, [og[4], yl[4], yl[4], og[3]]),
        (17, [yl[4], yl[5], yl[5], og[4]]),
        (18, [og[4], yl[5], og[5], og[3]]),
        (19, [rd[3], og[4], og[4], rd[2]]),
    ]
    for y, cols in center_win:
        for dx, col in enumerate(cols):
            c.set(14 + dx, y, col)

    # Right angled lattice window (x=19..20, y=16..19)
    for y, cols in [
        (16, (og[3], rd[2])),
        (17, (og[4], og[3])),
        (18, (og[3], rd[2])),
        (19, (rd[2], rd[1])),
    ]:
        c.set(19, y, cols[0]); c.set(20, y, cols[1])

    # --- 6. Broad Hexagonal Curved Umbrella Roof Cap (Kasa, y=2..14, x=2..29 — 28px wide!) ---
    # Sculpted 3/4 hexagonal umbrella spanning x=2..29, y=4..14 (~38% height top plane!)
    # Hexagonal outer vertices:
    #   Back-left (9, 4) ---- Back-right (22, 4)
    #   Mid-left  (2, 9)                     Mid-right (29, 9)
    #   Front-left(9, 13) --- Front-right(22, 13)
    for y in range(4, 15):
        if y <= 9:
            t = (y - 4) / 5.0
            x_left = round(9 - 7 * t)
            x_right = round(22 + 7 * t)
        else:
            t = (y - 9) / 4.0
            x_left = round(2 + 7 * t)
            x_right = round(29 - 7 * t)

        for x in range(x_left, x_right + 1):
            if y == 14:
                # Shaded eave underside rim beneath front facets
                if 8 <= x <= 23:
                    c.set(x, y, O1 if x < 16 else O0)
                continue

            # Outer boundary contour (material-tinted granite, never pure black)
            is_left_edge = (x == x_left)
            is_right_edge = (x == x_right)
            is_top_edge = (y == 4 and 9 <= x <= 22)
            is_front_bevel = (y == 13 or (y in (10, 11, 12) and (x <= x_left + 1 or x >= x_right - 1)))

            if is_top_edge:
                c.set(x, y, O1 if x < 18 else O0)
                continue
            if is_left_edge:
                c.set(x, y, S4 if y < 10 else O1)
                continue
            if is_right_edge:
                c.set(x, y, O0)
                continue

            # Radial hip-ridge coordinates from center (15.5, 6.5) to the 6 hexagonal corners
            # Front-left rib: (14,7)->(9,13), Front-right rib: (17,7)->(22,13)
            # Mid-left rib: (13,6)->(3,9), Mid-right rib: (18,6)->(28,9)
            on_fl_rib = (y >= 7 and abs((x - 14) + (y - 7) * 0.85) < 0.65)
            on_fr_rib = (y >= 7 and abs((x - 17) - (y - 7) * 0.85) < 0.65)
            on_ml_rib = (6 <= y <= 9 and x < 14 and abs((y - 6) - (13 - x) * 0.3) < 0.55)
            on_mr_rib = (6 <= y <= 9 and x > 17 and abs((y - 6) - (x - 18) * 0.3) < 0.55)

            if is_front_bevel and y == 13:
                # Crisp sunlit front stone eave lip!
                c.set(x, y, S6 if x < 15 else (S5 if x < 20 else S3))
            elif on_fl_rib or on_ml_rib:
                c.set(x, y, S6)
            elif on_fr_rib:
                c.set(x, y, S5 if y < 11 else S4)
            elif on_mr_rib:
                c.set(x, y, P4)
            else:
                # Facet shading by 3/4 normal + subtle hand-chiseled granite grain
                grain = (x * 7 + y * 3) % 9
                if x < 11 and y <= 9:
                    # Top-left facet: brightest direct sun!
                    col = S6 if grain not in (0, 4) else S5
                elif x < 14 and y > 9:
                    # Front-left facet: sunlit granite
                    col = S5 if grain != 2 else S6
                elif 11 <= x <= 20 and y <= 7:
                    # Back-top slope
                    col = S5 if x < 16 else P4
                elif x <= 21 and y > 7 and not (x > 17 + (y - 7) * 0.85):
                    # Front-center facet: warm mid-lit granite
                    col = S5 if (y >= 11 and x < 17) else (S4 if grain != 1 else S3)
                elif y <= 9:
                    # Back-right slope: cool mid-shade
                    col = P4 if grain in (1, 5) else P3
                else:
                    # Front-right slope: deeper cool granite shade
                    col = P3 if x < 25 else S2
                c.set(x, y, col)

    # Upturned carved corner scroll tips (warabite) on the hexagonal eaves!
    # Left scroll tip (x=1..3, y=8..10)
    c.set(2, 8, S6); c.set(1, 9, S5); c.set(2, 9, S6); c.set(2, 10, O1)
    # Right scroll tip (x=28..30, y=8..10)
    c.set(29, 8, P4); c.set(30, 9, S2); c.set(29, 9, P3); c.set(29, 10, O0)
    # Front-left & front-right corner warabite accents (x=8..9, y=13 and x=22..23, y=13)
    c.set(8, 12, S6); c.set(8, 13, S6); c.set(23, 12, S4); c.set(23, 13, S3)

    # Lush weathered garden moss clusters on the broad stone umbrella!
    moss_pixels = [
        # Upper-left moss patch near finial & hip
        (9, 5, M4), (10, 5, M5), (11, 5, M4),
        (8, 6, M4), (9, 6, M5), (10, 6, M3), (11, 6, M2),
        (7, 7, M3), (8, 7, M4), (9, 7, M2),
        # Secondary damp moss touch on right-center slope
        (19, 8, M3), (20, 8, M4), (21, 8, M2),
        (20, 9, M3), (21, 9, M2), (22, 9, fo[1]),
        # Small moss fleck near front-left eave
        (6, 10, M4), (7, 10, M3),
    ]
    for mx, my, mcol in moss_pixels:
        c.set(mx, my, mcol)

    # --- 7. Low Flattened Sacred Jewel Finial (Houju + Ukebana, y=1..6, x=13..18) ---
    finial = [
        (15, 1, S6), (16, 1, O1),
        (14, 2, O1), (15, 2, S6), (16, 2, S4), (17, 2, O0),
        (14, 3, S5), (15, 3, S6), (16, 3, S4), (17, 3, S2),
        # Carved 6-petal lotus finial seat (ukebana, y=4..5, x=13..18)
        (13, 4, O1), (14, 4, S6), (15, 4, S5), (16, 4, S4), (17, 4, S2), (18, 4, O0),
        (13, 5, S4), (14, 5, O1), (15, 5, S4), (16, 5, O1), (17, 5, pv[1]), (18, 5, O0),
        # Cast shadow of finial onto umbrella crown (x=15..19, y=6)
        (16, 6, S3), (17, 6, S2), (18, 6, pv[1]),
    ]
    for fx, fy, fcol in finial:
        c.set(fx, fy, fcol)

    return c.save("se-ogv2-lantern-snow.png")


# =============================================================================
# 6. se-ogv2-offering-box.png (32x16, 2x1) - Shrine Offering Box (Saisenbako)
# =============================================================================
def gen_offering_box() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    kuro, steel = R["kuro"], R["steel"]
    yel, straw = R["yellow"], R["straw"]

    # --- 1. Ground Contact Shadow (bottom-right, y=13..15, x=2..31) ---
    for x in range(3, 31):
        c.shadow(x, 14, inner=(x <= 29))
    for x in range(4, 31):
        c.shadow(x, 15, inner=False)
    for y in range(8, 15):
        c.shadow(29, y, inner=(y >= 11))
        if y >= 10:
            c.shadow(30, y, inner=False)

    # --- 2. 3/4 Top Plane: Slanted Mitered Timber Frame & Coin-Drop Slatted Grate (y=1..6, x=2..28) ---
    # 6px out of 14px box height (~40% top face!)
    # Outer mitered keyaki frame
    c.hline(3, 27, 1, dw[1])          # top-back wood outline (no pure black!)
    c.hline(3, 27, 2, cedar[4])       # sunlit inner back lip
    c.set(3, 2, cedar[5]); c.set(27, 2, wood[3])

    # Side frame rails (flaring slightly by 1px at front lip for crisp 3/4 perspective)
    for y in range(2, 6):
        c.set(2, y, wood[2] if y < 4 else cedar[4])
        c.set(3, y, cedar[5] if y < 5 else cedar[6])
        c.set(27, y, wood[3] if y < 4 else wood[2])
        c.set(28, y, dw[1])

    # Recessed coin-drop slatted grate (x=4..26, y=2..5)
    # Deep dark coin box interior beneath slats
    c.rect(4, 2, 26, 5, dw[0])

    # 7 beveled front-to-back wooden coin slats + central iron-bound divider bar (x=15..16)
    # Each slat is 2px wide (sunlit left-top bevel + warm cedar slope) separated by 1px dark coin slots!
    slat_xs = [4, 7, 10, 13, 18, 21, 24]
    for sx in slat_xs:
        lit_boost = 1 if sx < 14 else 0
        # Back-to-front slanted slat shading (y=2 tucked under back rail -> y=5 bright front bevel)
        c.set(sx, 2, wood[3 + lit_boost])
        c.set(sx + 1, 2, wood[2 + lit_boost])
        c.set(sx, 3, cedar[4 + lit_boost])
        c.set(sx + 1, 3, wood[4])
        c.set(sx, 4, cedar[5 + lit_boost])
        c.set(sx + 1, 4, cedar[4])
        c.set(sx, 5, cedar[5 + lit_boost])
        c.set(sx + 1, 5, wood[4])

    # Central structural grate cross-stiffener & iron strap (x=15..16, y=2..5)
    for y in range(2, 6):
        c.set(15, y, kuro[4] if y in (3, 4) else kuro[2])
        c.set(16, y, kuro[1])
    c.set(15, 3, steel[5])  # metallic iron rivet glint on center strap

    # Glinting brass 5-yen offering coin resting on a slat slot (x=9, y=4)!
    c.set(9, 4, yel[5])
    c.set(9, 3, yel[3])

    # Front overhanging beveled timber rail (y=6, x=1..29)
    c.set(1, 6, kuro[2])
    for x in range(2, 29):
        if x in (2, 3, 27, 28):
            # Forged dark-iron corner wrap plates (kanagu) on front top corners!
            c.set(x, 6, kuro[3] if x in (2, 27) else kuro[1])
        elif x in (15, 16):
            c.set(x, 6, kuro[3] if x == 15 else kuro[1])
        else:
            c.set(x, 6, cedar[6] if x < 15 else (cedar[5] if x < 23 else cedar[4]))
    c.set(29, 6, kuro[0])

    # Forged-iron back corner brackets at top-left (x=2..4, y=1..2) & top-right (x=26..28, y=1..2)
    c.set(2, 1, kuro[2]); c.set(3, 1, kuro[3]); c.set(4, 1, kuro[2]); c.set(3, 2, steel[4])
    c.set(26, 1, kuro[2]); c.set(27, 1, kuro[1]); c.set(28, 1, kuro[0]); c.set(27, 2, kuro[3])
    # Front-corner rivet dots
    c.set(2, 5, steel[4]); c.set(27, 5, kuro[4])

    # --- 3. Shaded Front Vertical Timber Face, Iron Corner Brackets & Coin Crest (y=7..14, x=2..28) ---
    # Crisp overhang shadow under front lip (y=7)
    c.hline(2, 28, 7, dw[0])

    # Horizontal keyaki wood planks (y=8..13, x=2..28) with rich wood grain & plank seam at y=10
    for y in range(8, 14):
        for x in range(2, 29):
            if y == 10:
                # Subtle horizontal board joint seam
                c.set(x, y, wood[2] if x < 18 else dw[2])
            elif y == 8:
                c.set(x, y, cha[5] if x < 14 else (wood[4] if x < 22 else wood[3]))
            elif y == 13:
                c.set(x, y, dw[2] if x < 18 else dw[1])
            else:
                grain = (x * 3 + y * 5) % 7
                if x < 12:
                    col = cedar[3] if grain == 0 else (wood[4] if grain in (1, 2, 4) else cha[4])
                elif x < 21:
                    col = wood[4] if grain == 2 else (wood[3] if grain != 5 else cha[3])
                else:
                    col = wood[2] if grain != 3 else dw[3]
                c.set(x, y, col)

    # Heavy Forged Dark-Iron Corner Brackets & Studded Straps (x=2..4 and x=26..28, y=7..13)
    for y in range(7, 14):
        # Left iron corner post
        c.set(2, y, kuro[2] if y < 12 else kuro[1])
        c.set(3, y, kuro[3] if y in (8, 9, 12) else kuro[2])
        # Right iron corner post
        c.set(27, y, kuro[2] if y in (8, 12) else kuro[1])
        c.set(28, y, kuro[0])

    # Flared L-bracket horizontal tabs with bright iron rivets!
    for by in (8, 12):
        c.set(4, by, kuro[2]); c.set(5, by, kuro[1])
        c.set(3, by, steel[4])  # left rivet glint
        c.set(25, by, kuro[1]); c.set(26, by, kuro[2])
        c.set(27, by, kuro[4])  # right rivet glint

    # Vertical iron framing straps (x=8 and x=22) dividing front into 3 classic shrine bays
    for sx in (8, 22):
        for y in range(8, 14):
            c.set(sx, y, kuro[2] if sx == 8 else kuro[1])
        c.set(sx, 9, kuro[4] if sx == 8 else kuro[3])
        c.set(sx, 12, kuro[4] if sx == 8 else kuro[3])

    # --- 4. Central Gilded Shrine Coin Crest (`mon`, x=13..17, y=8..12 — 5x5 medallion) ---
    # Classic gilded Edo coin / shrine medallion with square central hole!
    crest = [
        # y=8
        (14, 8, yel[5]), (15, 8, yel[5]), (16, 8, yel[4]),
        # y=9
        (13, 9, yel[5]), (14, 9, yel[4]), (15, 9, dw[1]), (16, 9, yel[3]), (17, 9, yel[2]),
        # y=10 (square coin hole at (15,10)!)
        (13, 10, yel[5]), (14, 10, dw[1]), (15, 10, dw[0]), (16, 10, dw[1]), (17, 10, yel[2]),
        # y=11
        (13, 11, yel[4]), (14, 11, yel[3]), (15, 11, dw[1]), (16, 11, yel[3]), (17, 11, yel[1]),
        # y=12
        (14, 12, yel[3]), (15, 12, yel[2]), (16, 12, yel[1]),
    ]
    for cx, cy, ccol in crest:
        c.set(cx, cy, ccol)
    # Subtle drop shadow of raised crest onto keyaki plank
    c.set(17, 12, dw[1]); c.set(16, 13, dw[1]); c.set(15, 13, dw[1])

    # --- 5. Sturdy Wooden Foot Skids (Dodai, y=14, x=2..6 and x=24..28) ---
    # Left foot block
    c.set(2, 14, kuro[1]); c.set(3, 14, wood[3]); c.set(4, 14, wood[3]); c.set(5, 14, wood[2]); c.set(6, 14, dw[1])
    # Right foot block
    c.set(24, 14, dw[1]); c.set(25, 14, wood[2]); c.set(26, 14, wood[1]); c.set(27, 14, kuro[1]); c.set(28, 14, kuro[0])
    # Recessed shadow gap under center of offering box (y=14, x=7..23)
    for x in range(7, 24):
        c.set(x, 14, R["ink"][0])

    return c.save("se-ogv2-offering-box.png")


def main() -> None:
    outputs = [
        gen_komainu_right(),
        gen_komainu_left(),
        gen_jizo(),
        gen_lantern_stone(),
        gen_lantern_snow(),
        gen_offering_box(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
