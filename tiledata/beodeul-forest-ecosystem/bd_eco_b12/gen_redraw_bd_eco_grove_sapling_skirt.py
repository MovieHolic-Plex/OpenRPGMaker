#!/usr/bin/env python3
"""Standalone blank-slate 3/4 redraw for bd-eco-grove-sapling-skirt (64x48, 4x3 tiles).

Sculpts a graduated beodeul_city forest-edge ecotone cluster:
- Back-left medium-tall forked young broadleaf sapling (y=03..42)
- Mid-right smaller bushy sapling (y=12..44)
- Foreground chunky multi-lobed serrated holly shrub + bold 3-4px frond fern rosette (y=24..45)

100% locked to palette_oak_ecosystem_24.json.
Zero smooth ellipses/blobs/radial spheres, zero 1px noise dots, open top-left sel-out,
cylindrical 45-deg top-left bark shading with splayed 3/4 root toes, and 2px grounded shadows.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from PIL import Image

W, H = 64, 48

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "tiledata" / "beodeul-forest-ecosystem" / "palette_oak_ecosystem_24.json"
OUT_PATH = Path(__file__).resolve().parent / "pieces" / "bd-eco-grove-sapling-skirt.png"

# Locked 24-color Beodeul oak ecosystem palette tokens
G5 = "#94b353"  # sunlit olive-lime leaf cluster
G4 = "#587937"  # warm mid-olive upper leaf step / bevel lip
G3 = "#366324"  # rich forest mid-green core tuft
G2 = "#254d2c"  # cool deep forest-green lower/right plane
G1 = "#133120"  # dark crevice pocket & under-bough shade
G0 = "#071d1b"  # darkest forest ink (bottom-right overhang & 2px grounded contact shadow)

B3 = "#967042"  # sunlit left bark ridge & root crest
B2 = "#70502e"  # warm mid-brown furrowed bark core
B1 = "#4c3620"  # shaded right bark cylinder
B0 = "#2e2016"  # darkest bark right sel-out / crotch / canopy collar

S3 = "#b4c8b0"  # sunlit mossy slate stone top
S2 = "#929491"  # mid slate bevel
S1 = "#6f7c78"  # shaded slate front
S0 = "#2b3934"  # dark slate base


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class ClusterCanvas:
    """Deterministic stepped pixel-cluster canvas (zero smooth ellipses or radial distance fields)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return None

    def hspan(self, y: int, x0: int, x1: int, c: str) -> None:
        if not (0 <= y < self.h):
            return
        lo = max(0, min(x0, x1))
        hi = min(self.w - 1, max(x0, x1))
        for x in range(lo, hi + 1):
            self.grid[y][x] = c

    def paint_ascii(self, x0: int, y0: int, art: list[str], legend: dict[str, str]) -> None:
        """Stamp an explicit hand-sculpted jagged cluster template."""
        for dy, row in enumerate(art):
            y = y0 + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                x = x0 + dx
                if 0 <= x < self.w and ch in legend:
                    self.grid[y][x] = legend[ch]

    def clean_isolated_1px(self, passes: int = 4) -> None:
        """Eliminate any accidental 4-connected 1px singletons produced by layer overlaps."""
        ramp_group = {
            G5: "G", G4: "G", G3: "G", G2: "G", G1: "G", G0: "G",
            B3: "B", B2: "B", B1: "B", B0: "B",
            S3: "S", S2: "S", S1: "S", S0: "S",
        }
        for _ in range(passes):
            changes: list[tuple[int, int, str]] = []
            for y in range(self.h):
                for x in range(self.w):
                    c = self.grid[y][x]
                    if c is None:
                        continue
                    n4 = []
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        nc = self.get(nx, ny)
                        if nc is not None:
                            n4.append(nc)
                    if c in n4 or not n4:
                        continue
                    grp = ramp_group.get(c, "")
                    same_grp = [nc for nc in n4 if ramp_group.get(nc, "") == grp]
                    pool = same_grp if same_grp else n4
                    replacement = Counter(pool).most_common(1)[0][0]
                    changes.append((x, y, replacement))
            if not changes:
                break
            for x, y, rep in changes:
                self.grid[y][x] = rep

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.grid[y][x]
                if c is not None:
                    px[x, y] = hex_to_rgba(c)
        return im


LEG = {
    "5": G5,  # sunlit chartreuse-olive leaf cluster
    "4": G4,  # warm mid-olive leaf step
    "3": G3,  # rich forest mid-green core
    "2": G2,  # deep cool green lower/right facet
    "1": G1,  # dark crevice pocket & lower shade
    "0": G0,  # darkest overhang & 2px grounded contact shadow
    "L": B3,  # sunlit left bark ridge
    "M": B2,  # mid-brown furrowed bark
    "D": B1,  # shaded right bark
    "K": B0,  # darkest bark sel-out / crotch
    "A": S3,  # lit mossy slate stone
    "B": S2,  # mid slate stone
    "C": S1,  # shaded slate stone
    "E": S0,  # dark slate stone base
}


def draw_forest_floor_moss_skirt(cv: ClusterCanvas) -> None:
    """Continuous mossy forest-edge ground mat under the saplings & skirt (zero trapped holes)."""
    # Back-left sapling root moss mat (x=13..26, y=37..42)
    cv.paint_ascii(13, 37, [
        "..4554433322..",
        ".455433322211.",
        "4454332221111.",
        "3332211111110.",
        ".000000000000.",
        "..0000000000..",
    ], LEG)

    # Mid-right sapling mossy root mat + 3/4 bevelled mossy slate stone (x=42..60, y=37..44)
    cv.paint_ascii(42, 37, [
        "............AAAA...",  # y=37 top lit face of mossy root-stone
        "...4554332.AAAABB..",  # y=38
        "..455433222AABBBCC.",  # y=39 continuous moss under root cleft (zero pinhole!)
        ".44332221123CCCCEE4",  # y=40
        "2332211111232EEEE33",  # y=41 dark slate base seated in moss
        "1111111111111111121",  # y=42 seamless moss-shadow bridge to holly skirt
        "000000000000000000.",  # y=43 2px grounded contact shadow
        ".0000000000000000..",  # y=44
    ], LEG)


def draw_back_left_sapling_trunk(cv: ClusterCanvas) -> None:
    """Cylindrical 45-deg top-left bark-shaded forked trunk + splayed 3/4 root toes (y=19..42)."""
    cv.paint_ascii(12, 19, [
        ".KKKKKKKKKKKKKKK.",  # y=19 solid under-canopy collar (zero pinhole gaps!)
        ".KMMMDKKKKKMMMDK.",  # y=20
        "..LMMMDKKKMMMDK..",  # y=21 forked young limbs emerging from canopy shadow
        "..LLMMMDKMMMDK...",  # y=22 fork junction
        "...LLMMMDMMDK....",  # y=23 fork crotch with diagonal bark shading
        "....LLMMKMDK.....",  # y=24 shaded inner fork crease
        "....LLLMMMDK.....",  # y=25 sunlit left bark ridge L, mid M, shaded right D/K
        ".....LLMMMDK.....",  # y=26
        ".....LLMDDDK.....",  # y=27 organic diagonal bark furrow
        ".....LLMMMDK.....",  # y=28
        ".....LLMMMDK.....",  # y=29
        ".....LLMDDDK.....",  # y=30 subtle diagonal furrow step
        ".....LLMMMDK.....",  # y=31
        "....LLLMMMDK.....",  # y=32 lower trunk flare begins
        "....LLLMMMDKK....",  # y=33
        "....LLMMMDMDK....",  # y=34
        "...LLLMMDMMMDK...",  # y=35 3/4 root collar dividing into splayed toes
        "..LLLMMDKLMMMDK..",  # y=36 dark bark shadow K in root cleft (zero pinhole!)
        ".LLLMMK11LLMMMDK.",  # y=37 moss shadow between splayed toes
        ".LLMMK111LLMM1MDK",  # y=38
        "LLMMK....LLMK..MK",  # y=39 splayed root toe tips gripping moss
        "0000.....000...00",  # y=40 grounded contact shadow row 1
        ".........000.....",  # y=41 grounded contact shadow row 2
    ], LEG)
    cv.hspan(42, 16, 23, G0)  # back-left sapling reaches exact y=42


def draw_back_left_sapling_crown(cv: ClusterCanvas) -> None:
    """Medium-tall forked broadleaf sapling crown (x=03..36, y=03..22).

    Staggered 3D overlapping boughs (matching bd-eco-grove-duo-overlap) so boughs interlock
    diagonally with zero horizontal pancake banding!
    """
    # 1. Upper-Right Forked Bough (x=20..36, y=06..16)
    cv.paint_ascii(20, 6, [
        "....4455544......",  # y=06 serrated top-right leaf steps
        "..45555555543....",  # y=07 chunky sunlit cap
        ".55555544554332..",  # y=08
        "555544433443322..",  # y=09 blocky 2-4px leaf steps
        "4443333333322212.",  # y=10 jutting right tooth
        "33332233322211221",  # y=11
        "33222222221112211",  # y=12
        "22211122111111110",  # y=13
        ".111111111111100.",  # y=14
    ], LEG)

    # 2. Lower-Right Forked Bough (x=19..36, y=13..22)
    cv.paint_ascii(19, 13, [
        "..11112211111.....",  # y=13 deep G1 overlap crevice under upper-right bough
        ".11455554233321...",  # y=14 sunlit shoulder tuft + mid-green right lobe
        ".455555544333322..",  # y=15 chunky 3px sunlit G5 cluster
        "45554454334332211.",  # y=16
        "443333333332221221",  # y=17 serrated outer-right leaf step
        "333322332221112210",  # y=18
        "332222222111111100",  # y=19
        "22211221111111100.",  # y=20
        ".11111111100000...",  # y=21 crisp bottom-right overhang
        "..000000000.......",  # y=22
    ], LEG)

    # 3. Lower-Left Overhanging Bough (x=03..18, y=14..22)
    cv.paint_ascii(3, 14, [
        "..44555544311...",  # y=14 open sunlit top-left sel-out
        ".5555555543321..",  # y=15
        "555554455433221.",  # y=16 serrated left edge in pure G5/G4
        "554443344332211.",  # y=17 blocky sawtooth transition
        ".4433333322211..",  # y=18 serrated left notch
        "44333222221110..",  # y=19 second lower-left leaf tooth
        "33322211111100..",  # y=20
        ".222111100000...",  # y=21
        "..00000000......",  # y=22 crisp 1px dark under-lip
    ], LEG)

    # 4. Mid-Center Diagonal Bridging Bough + Slender L-Twig Peek (x=13..27, y=10..20)
    cv.paint_ascii(13, 10, [
        "...45555544...",  # y=10 staggered higher to break any horizontal line!
        ".45555555543..",  # y=11 chunky sunlit leaf cluster
        "5555544554332.",  # y=12
        "55544433433221",  # y=13
        "44433333322211",  # y=14
        ".3332233MMM211",  # y=15 slender angled bark branch peek (L-shape, not 2x2 square)
        ".33222322M1111",  # y=16
        "..222112211110",  # y=17
        "..111111111000",  # y=18
        "...000000000..",  # y=19 arch over forked trunk
    ], LEG)

    # 5. Mid-Left Interlocking Sunlit Bough (x=04..17, y=07..16)
    # Bridges vertically across y=07..16 on the left just like bd-eco-grove-duo-overlap!
    cv.paint_ascii(4, 7, [
        "...4455554...",  # y=07 open top-left sel-out
        ".4555555554..",  # y=08 bold sunlit G5 top face
        "555555545543.",  # y=09
        "5555544554332",  # y=10 generous 4px sunlit plateau
        "5554433443321",  # y=11 jagged sawtooth drop into G4/G3
        "4443333332211",  # y=12
        ".433322221111",  # y=13 interlocks smoothly over lower-left bough
        "..3322111111.",  # y=14 diagonal G1 crevice (not flat horizontal!)
        "...1111......",  # y=15
    ], LEG)

    # 6. Top Apex Crown Cluster (x=11..27, y=03..11) - exact y=03 peak!
    cv.paint_ascii(11, 3, [
        ".....4555554....",  # y=03 jagged apex terrace (open sel-out)
        "..445555555544..",  # y=04
        ".55555554455543.",  # y=05 generous sunlit G5 crown cap with 2px G4 dimple
        "5555555445543332",  # y=06
        "5554444554433221",  # y=07 jagged 2-4px sawtooth teeth
        ".443333333222211",  # y=08
        "..33322222111110",  # y=09
        "...22111..11110.",  # y=10 broken diagonal G1 under-apex pocket!
    ], LEG)


def draw_mid_right_sapling(cv: ClusterCanvas) -> None:
    """Smaller bushy sapling at mid-right (x=35..61, y=12..44) with zero pinhole gaps."""
    # 1. Short cylindrical forked stem & splayed 3/4 root toes (x=45..56, y=29..44)
    cv.paint_ascii(45, 29, [
        ".KKKKKKKKK..",  # y=29 solid under-canopy tuck
        ".KKMDKMMDK..",  # y=30 short forked stem collar
        "..LLMMMDK...",  # y=31
        "..LLMMMDK...",  # y=32 sunlit left ridge L, mid M, shaded right D/K
        "...LLMDDK...",  # y=33 diagonal bark grain furrow
        "...LLMMDK...",  # y=34
        "..LLLMMDK...",  # y=35 root flare widens
        "..LLMMMMDK..",  # y=36
        ".LLLMMDMMDK.",  # y=37 splayed 3/4 root toes
        "LLLMMK.LMMDK",  # y=38
        "LLMMK..LLMDK",  # y=39
        "LLMK...LLMKK",  # y=40
        "0000...00000",  # y=41
        ".......0000.",  # y=42
    ], LEG)
    cv.hspan(43, 45, 57, G0)
    cv.hspan(44, 47, 55, G0)  # reaches exact y=44

    # 2. Lower-Right Shaded Bushy Lobe (x=47..61, y=20..31)
    cv.paint_ascii(47, 20, [
        "..44554332.....",  # y=20
        ".45555433322...",  # y=21
        "4555433332211..",  # y=22
        "44333332222122.",  # y=23 serrated outer-right leaf cluster
        "333223332211221",  # y=24 reaches x=61
        "332222221111210",  # y=25
        "222112211122110",  # y=26 second serrated right tooth
        "221111111221100",  # y=27
        "11111111111100.",  # y=28
        ".110001111000..",  # y=29
        "..000000000....",  # y=30 crisp bottom overhang
    ], LEG)

    # 3. Upper-Right Bushy Lobe (x=45..59, y=15..23)
    cv.paint_ascii(45, 15, [
        "...4455544.....",  # y=15
        ".45555555433...",  # y=16 chunky sunlit top-left cluster
        "5555544543322..",  # y=17
        "55443334333221.",  # y=18 serrated right step
        "443332233221221",  # y=19
        "332221122111110",  # y=20
        ".2211111111110.",  # y=21 deep G1 overlap crevice
        "..1111111110...",  # y=22
    ], LEG)

    # 4. Left-Forward Sunlit Lobe (x=35..50, y=18..30)
    cv.paint_ascii(35, 18, [
        "...44555544.....",  # y=18 bright G5/G4 tufts popping against dark bough behind!
        ".455555555443...",  # y=19
        "55555544554332..",  # y=20 chunky 4px sunlit leaf cap, open left sel-out
        "555554455433321.",  # y=21
        "554443344332211.",  # y=22
        ".4433333322MMM1.",  # y=23 serrated notch + slender L-twig peek
        "4433322322111M1.",  # y=24
        "333222221111111.",  # y=25
        ".32221122111110.",  # y=26
        "..221111111100..",  # y=27
        "...1100011000...",  # y=28
        "....00000000....",  # y=29 clean overhang onto trunk
    ], LEG)

    # 5. Top Bushy Crest Cluster (x=39..54, y=12..20) - exact y=12 peak!
    cv.paint_ascii(39, 12, [
        "....4555554.....",  # y=12 mid-right sapling peak y=12
        "..45555555544...",  # y=13
        ".5555554455433..",  # y=14 chunky sunlit G5 cap
        "555544455433321.",  # y=15
        "444333333322211.",  # y=16
        ".33322222211110.",  # y=17
        "..221111111110..",  # y=18 solid G1 crevice bridging lower lobes
        "...1111..1111...",  # y=19
    ], LEG)


def draw_foreground_holly_shrub(cv: ClusterCanvas) -> None:
    """Chunky multi-lobed serrated holly shrub in center foreground (x=22..45, y=24..45).

    Sculpted with organic jagged spiky holly leaf tufts (no aligned rectangular highlights,
    zero smooth domes, zero 1px dots, zero trapped holes!).
    """
    # Solid dark interior core first
    cv.paint_ascii(24, 30, [
        "..333333322222211..",
        ".33333322222211111.",
        ".33332222221111111.",
        "333222222111111111.",
        "332222211111111111.",
        "322221111111111111.",
        "222111111111111110.",
        "221111111111111100.",
        "111111111111111000.",
        "11111111111110000..",
        ".000000000000000...",
    ], LEG)

    # 1. Upper-Right Spiky Holly Lobe (x=34..45, y=28..36) - tucked partially under right sapling
    cv.paint_ascii(34, 28, [
        "..44554..44.",  # y=28 twin spiky holly tips (staggered diagonally)
        ".4554443443.",  # y=29 warm olive-to-forest jagged holly teeth
        "444333333221",  # y=30
        "333223322211",  # y=31
        "332222211221",  # y=32 spiky right tooth
        "221111111210",  # y=33
        ".1111111110.",  # y=34
    ], LEG)

    # 2. Lower-Right Grounded Spiky Holly Lobe (x=30..45, y=33..43)
    cv.paint_ascii(30, 33, [
        "..45554...44...",  # y=33 staggered leftward from upper-right lobe!
        ".455554434432..",  # y=34 diagonal jagged leaf tuft (never a square block!)
        "45544333333221.",  # y=35
        "443333233222221",  # y=36 spiky right holly tip at x=44
        "333222332211210",  # y=37
        "332222221111100",  # y=38
        "22211221112110.",  # y=39 lower spiky tooth
        "2211111111100..",  # y=40
        "1111001110000..",  # y=41
        "110000000000...",  # y=42
    ], LEG)

    # 3. Lower-Left Spiky Holly Lobe (x=21..33, y=31..43)
    cv.paint_ascii(21, 31, [
        "....455544..",  # y=31
        "..45555543..",  # y=32 spiky left holly tooth
        ".5555445432.",  # y=33 sunlit G5 jagged holly cluster
        "554443343221",  # y=34
        "..4433332211",  # y=35 sharp V-notch on left holly silhouette!
        ".45543222111",  # y=36 second spiky holly point jutting left
        "455433222111",  # y=37
        "44333221111.",  # y=38
        ".3322211110.",  # y=39
        "..221111000.",  # y=40
        "..11100000..",  # y=41
        "...000000...",  # y=42
    ], LEG)

    # 4. Top-Center Main Spiky Holly Crest Lobe (x=23..37, y=24..34) - peaks at y=24!
    cv.paint_ascii(23, 24, [
        "....45554.....",  # y=24 sharp holly crest peak at y=24
        "..45555554.45.",  # y=25 twin spiky holly tips!
        ".5555554554543",  # y=26 bold sunlit G5 top-left face (open sel-out)
        "55554444544332",  # y=27 jagged sawtooth step
        "54433333333221",  # y=28
        ".443322332211.",  # y=29 serrated step-in notch
        "..3322222111..",  # y=30
        "...22111111...",  # y=31 crisp G1 inter-lobe crevice
    ], LEG)

    # Solid 2px grounded base contact shadow beneath holly shrub (y=43..45)
    cv.hspan(43, 23, 43, G0)
    cv.hspan(44, 22, 44, G0)
    cv.hspan(45, 24, 42, G0)


def draw_foreground_fern_rosette(cv: ClusterCanvas) -> None:
    """Bold 3-4px wide-frond fern rosette at foreground-left (x=02..19, y=28..45).

    6 radiating, arching 3-4px thick serrated fern fronds fanning from a deep dark center crown,
    keeping the tall sapling's trunk (x=17..22) proudly visible behind it!
    """
    cv.paint_ascii(2, 28, [
        "..4554.......4554.",  # y=28 NW & NE bold arching frond tips
        ".455554.....455543",  # y=29 3-4px wide sunlit upper blades
        "..554554...4554332",  # y=30 serrated pinnae steps
        "...444554.45443221",  # y=31 converging toward rosette hub
        "....3345424433211.",  # y=32
        ".4554.343113321...",  # y=33 W frond arch rises
        "455554432101224554",  # y=34 bold 3-4px W & E fronds sweep outward
        "555455431000145555",  # y=35 deep dark center crown (10001) at rosette heart
        ".44334321101255443",  # y=36
        "..3322114541454332",  # y=37 SW & SE forward fronds emerge from crown
        "...455555432554321",  # y=38 bold 3-4px forward fronds cascading down
        "..4555543312455432",  # y=39 dark G1 crevice cleanly separates SW & SE fronds
        ".45554332111345432",  # y=40 solid dark moss fill between fronds
        ".55433221100134321",  # y=41 tapered serrated frond tips
        "..3322110000023210",  # y=42
        "..0000000000000000",  # y=43 2px grounded contact shadow row 1
        "...00000000000000.",  # y=44 2px grounded contact shadow row 2
        "....00000...0000..",  # y=45 frond contact shadow touches y=45
    ], LEG)


def verify_palette_lock(im: Image.Image) -> None:
    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {hex_to_rgba(c)[:3] for c in pal_data["colors"]}
    w, h = im.size
    assert (w, h) == (64, 48), f"Expected 64x48, got {w}x{h}"
    px = im.load()
    opaque = 0
    ys = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"Non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                ys.append(y)
                assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                assert (r, g, b) in allowed, f"Palette violation {(r,g,b)} at ({x},{y})"
    assert min(ys) == 3 and max(ys) == 45, f"Y bounds {min(ys)}..{max(ys)} expected 3..45"
    print(f"Generated {OUT_PATH.name}: {w}x{h}, opaque={opaque}, y_span={min(ys)}..{max(ys)}")


def main() -> None:
    cv = ClusterCanvas(W, H)
    draw_forest_floor_moss_skirt(cv)
    draw_back_left_sapling_trunk(cv)
    draw_back_left_sapling_crown(cv)
    draw_mid_right_sapling(cv)
    draw_foreground_holly_shrub(cv)
    draw_foreground_fern_rosette(cv)
    cv.clean_isolated_1px(passes=4)

    im = cv.to_image()
    verify_palette_lock(im)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT_PATH)


if __name__ == "__main__":
    main()
