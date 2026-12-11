#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for modern_campus-b07 (finale).

Items:
  1. mc-tree-pine.png      (32x48, 2x3) - Korean Red Pine (소나무)
  2. mc-tree-zelkova.png   (32x48, 2x3) - Campus Zelkova (느티나무)
  3. mc-tree-zelkova-l.png (48x64, 3x4) - Monumental Wide-Canopy Zelkova (큰 느티나무)

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, binary alpha, zero #000000).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b07_out"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_rgba(c) for c in v] for k, v in data["ramps"].items()}


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def stamp_rows(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    """Stamp hand-authored ASCII pixel rows onto img at (ox, oy); '.' or ' ' is transparent."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in (".", " "):
                continue
            px(img, ox + dx, oy + dy, cmap[ch])


def draw_notched_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner: tuple[int, int, int, int],
    outer: tuple[int, int, int, int],
) -> None:
    """2-tier opaque ground contact shadow with organic pixel-notched perimeter."""
    w, h = img.size
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < w and 0 <= y < h):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            tooth = ((x * 3 + y * 5) % 4 == 0) * 0.10 - ((x + y * 2) % 3 == 0) * 0.06
            if d2 <= 0.65 + tooth * 0.4:
                px(img, x, y, inner)
            elif d2 <= 1.0 + tooth:
                px(img, x, y, outer)


# ---------------------------------------------------------------------------
# 1. mc-tree-pine (32x48, 2x3) — Korean Red Pine (소나무 / 조경 적송)
# ---------------------------------------------------------------------------
def build_pine(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Ground contact shadow shifted slightly down-right (upper-left sunlight)
    ink0, ink1 = R["ink"][0], R["ink"][1]
    draw_notched_shadow(img, cx=16.5, cy=43.0, rx=10.6, ry=3.1, inner=ink0, outer=ink1)

    # Campus courtyard mossy landscape stone nestled beside lower-left pine root (x=6..12, y=38..43)
    st = R["stone"]
    ms = R["moss"]
    rock_map = {
        "o": st[0],
        "d": st[1],
        "m": st[2],
        "l": st[3],
        "h": st[4],
        "g": ms[2],
        "G": ms[3],
    }
    stamp_rows(
        img,
        6,
        38,
        [
            "..ohlm.",
            ".ohhlmo",
            "oGhlmdo",
            "ogmmddo",
            ".ooddo.",
        ],
        rock_map,
    )

    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    so = R["soil"]
    fo = R["foliage"]
    mi = R["midori"]

    # Back-interior shaded pine needle mass behind upper trunk fork (x=8..18, y=10..16)
    # Gives 3D canopy volume behind the red branches while preserving open sky gaps on the sides
    back_pine_map = {
        "o": fo[0],
        "d": fo[1],
        "s": fo[2],
        "m": fo[3],
    }
    stamp_rows(
        img,
        8,
        10,
        [
            "..ooooooo..",
            ".odssssddo.",
            "odssmmssddo",
            "odssssddddo",
            ".odddddddo.",
            "..ooooooo..",
        ],
        back_pine_map,
    )

    # Sinuous Korean Red Pine trunk (곡간 적송):
    # Dark fissured grey-brown plates at base -> smooth transition -> warm red-bark upper boughs
    bark_map = {
        "0": dw[1],  # deep bark outline
        "1": dw[2],  # dark lower fissure
        "2": wd[2],  # mid-dark grey-brown plate
        "3": wd[3],  # lit grey-brown plate
        "4": so[2],  # warm transition bark
        "r": ch[1],  # red-pine shadow outline
        "R": ch[2],  # red-pine shaded bark
        "c": ch[3],  # red-pine mid terracotta
        "C": ch[4],  # red-pine sunlit bark
        "H": ch[5],  # red-pine bright upper-left highlight
    }

    trunk_rows = [
        # x=5..26 (width 22), oy=14
        "........rCCr..........",  # y=14 upper trunk into crown
        "........rCCRr.........",  # y=15
        "....rCCr.rCCRr..rCCr..",  # y=16 upper bough arms
        ".....rCCr.rCRr.rHCRr..",  # y=17
        "......rCCrrCRrrCCRr...",  # y=18 main upper fork
        ".......rrCCRCCCCRr....",  # y=19
        ".........rHCCCCRr.....",  # y=20 graceful lean right
        "..........rHCCRr......",  # y=21
        "..........rHCCRr.rCr..",  # y=22 lower-right bough arm
        ".........rHCCCRrrCRr..",  # y=23
        "........rHCCRrrrCRr...",  # y=24 sweeping back toward center
        ".......rHCCRr..rrr....",  # y=25
        ".......rCC4Rr.........",  # y=26 smooth S-bend transition
        ".......04c420.........",  # y=27
        ".......034210.........",  # y=28 scaly plate transition under welcoming pad
        ".......033210.........",  # y=29
        ".......032410.........",  # y=30
        "........033210........",  # y=31
        "........032210........",  # y=32
        "........033210........",  # y=33
        "........023210........",  # y=34
        "........033210........",  # y=35
        "........0321210.......",  # y=36 scaly lower trunk
        "........0332210.......",  # y=37
        ".......03321210.......",  # y=38 root flare begins
        ".......032212210......",  # y=39
        "......03321012110.....",  # y=40
        ".....032110.012110....",  # y=41 gnarled surface roots
        "....032100..0121010...",  # y=42
        "....0010....0100.00...",  # y=43
    ]
    stamp_rows(img, 5, 14, trunk_rows, bark_map)

    pine_map = {
        "o": fo[0],  # #0c2027 deep needle outline
        "d": fo[1],  # #0c3431 under-pad shadow
        "s": fo[2],  # #094d3f deep pine needle mass
        "m": fo[3],  # #0c6b52 rich mid evergreen
        "M": mi[3],  # #3d6a5a muted pine midtone
        "l": fo[4],  # #278e67 lit pine needle tuft
        "L": mi[4],  # #588868 sage-lit needle accent
        "h": fo[5],  # #4abb81 upper-left sun needle cluster
        "H": fo[6],  # #88d7a2 crisp top-left needle tip glint
        "B": ch[3],  # subtle pine cone tucked under pad
    }

    def stamp_pad(ox: int, oy: int, rows: list[str]) -> None:
        stamp_rows(img, ox, oy, rows, pine_map)

    # Pad 1 (Upper-Right Tiered Cloud Pad): x=16..30, y=10..18
    stamp_pad(
        16,
        10,
        [
            "....ooo..ooo...",
            "..oolhloohlmoo.",
            ".olhhllmlhllsso",
            "olhlmlmllMlmsso",
            "ollmsmmlmsmssdo",
            "omlsmsmsmssdddo",
            "osssdsdsdsdddoo",
            ".odod.ododBdo..",
            "..o....o..o....",
        ],
    )

    # Pad 2 (Mid-Left Sweeping Bough Pad): x=1..15, y=12..20
    stamp_pad(
        1,
        12,
        [
            "....ooo.ooo....",
            "..ooHhhohlloo..",
            ".oHhhhlmhlmlso.",
            "ohhlmlmllmlmsoo",
            "ohlmsmmlmsmssdo",
            "omlsmsmsmssdddo",
            "oodsdsdsdsddoo.",
            "..o.od.odo.o...",
        ],
    )

    # Pad 3 (Lower-Right Counter-Balance Pad): x=18..31, y=19..26
    stamp_pad(
        18,
        19,
        [
            "...ooo..ooo...",
            ".oolhloohlloo.",
            "olhhlmlmhlmsso",
            "ollmsmmlmsmddo",
            "omsmsmsmssdddo",
            ".oddddsddddoo.",
            "..o..o.o..o...",
        ],
    )

    # Pad 4 (Crown Apex Cloud Pad — wide 3/4 top needle carpet with vertical needle fans): x=6..24, y=2..13
    stamp_pad(
        6,
        2,
        [
            "......ooo.ooo......",
            "...oooHhhoHllooo...",
            "..oHHhhlhlhhlmloo..",
            ".oHhhhllhmlhlllmso.",
            "oHhhhlmlhllmLmlmsso",
            "ohhlmlmllmlmlmmmsso",
            "ohlmsmsmlmlmsmmssdo",
            "omlsmsmmmsmsmssdddo",
            "osmsdssdsdsdsdsdddo",
            ".odddododBdoddddoo.",
            "..oo..o..o..o..oo..",
        ],
    )

    # Pad 5 (Foreground Welcoming Pad '맞이가지' — projects toward viewer in 3/4): x=5..20, y=20..28
    stamp_pad(
        5,
        20,
        [
            "....ooo..ooo....",
            "..ooHhhoohlloo..",
            ".oHhhhlmhlllmso.",
            "ohhlmlmllmlmmsoo",
            "ollmsmmlmsmmssdo",
            "omsmsmsmsmssdddo",
            ".oddddsdsddddoo.",
            "..o.oo.o.oo.o...",
        ],
    )

    # Deep canopy cast shadow onto trunk directly beneath foreground Pad 5
    px(img, 12, 28, dw[1])
    px(img, 13, 28, dw[1])
    px(img, 14, 28, dw[2])
    px(img, 12, 29, dw[1])
    px(img, 13, 29, wd[2])

    return img


# ---------------------------------------------------------------------------
# 2. mc-tree-zelkova (32x48, 2x3) — Campus Zelkova (느티나무, 활엽 교목)
# ---------------------------------------------------------------------------
def build_zelkova_2x3(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ink0, ink1 = R["ink"][0], R["ink"][1]
    draw_notched_shadow(img, cx=16.5, cy=43.0, rx=10.4, ry=3.0, inner=ink0, outer=ink1)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    gr = R["green"]
    fo = R["foliage"]

    # Zelkova upright trunk + Y-scaffold branches + flared buttress roots (y=24..43)
    bark_map = {
        "0": dw[1],  # deep bark outline
        "1": dw[2],  # dark right-side shadow bark
        "2": wd[2],  # shaded grey-brown bark
        "3": wd[3],  # mid grey-brown bark
        "4": wd[4],  # lit left-center zelkova bark
        "5": cd[4],  # upper-left bark plate highlight
        "m": ms[2],  # root moss
        "M": ms[3],
    }
    stamp_rows(
        img,
        8,
        24,
        [
            ".010........010.",  # y=24 Y-branches inside dark canopy hollow
            "..0210....0120..",  # y=25
            "...0210..0120...",  # y=26
            "....02100120....",  # y=27 branch fork union
            ".....022120.....",  # y=28 shaded neck under overhang
            ".....032210.....",  # y=29
            ".....043210.....",  # y=30 dappled light starts
            ".....054310.....",  # y=31
            ".....043210.....",  # y=32 lenticel bark texture
            ".....054320.....",  # y=33
            ".....044210.....",  # y=34
            ".....053310.....",  # y=35
            ".....044320.....",  # y=36
            ".....054310.....",  # y=37
            "....0543210.....",  # y=38 root flare begins
            "....04432210....",  # y=39
            "...054321210....",  # y=40
            "..04m32101210...",  # y=41 buttress root toes + moss accent
            ".04M2100.01210..",  # y=42
            ".00100....0100..",  # y=43
        ],
        bark_map,
    )

    # Lush 2x3 Zelkova canopy (x=1..30, y=2..29):
    # - Organic undulating outer silhouette (indents between upper shoulders & lower wide boughs — zero straight walls!)
    # - Interior lobes separated by soft leaf-pocket valleys ('1', '2', 'f'), NOT harsh dark crack lines!
    # - Drooping outer left/right bough tips framing the arched dark under-canopy trunk hollow!
    leaf_map = {
        "o": gr[0],  # #0e2a2c outer leaf-notched silhouette & deepest trunk-vault recess ONLY
        "d": fo[1],  # #0c3431 dark 3/4 south underside overhang
        "1": gr[1],  # #164838 shaded inter-lobe valley / lower leaf pocket
        "2": gr[2],  # #247048 mid-dark leaf tuck
        "f": fo[3],  # #0c6b52 cool emerald leaf variation
        "3": gr[3],  # #3c9858 lush mid-green broadleaf cluster
        "F": fo[4],  # #278e67 cool jade mid-bright cluster
        "4": gr[4],  # #68bc74 sunlit upper-left leaf cluster
        "5": gr[5],  # #a0dca0 bright NW sun-tip highlight
    }

    canopy_rows = [
        # x=1..30 (30px wide), oy=2..29 (28px tall)
        "..........oooo..ooo...........",  # y=02 high apex crown tufts
        "........oo5544oo433oo.........",  # y=03
        ".......o5554434443322o........",  # y=04 sunlit 3/4 top of apex dome
        "......o554433F4333F221o.......",  # y=05
        "....oo54433223322232112oo.....",  # y=06 apex tucks into NW & NE shoulders
        "..oo554433211221112113432oo...",  # y=07 upper shoulders flare out
        ".o5554434321255421124443321o..",  # y=08 central 3/4 dome ('554') rises in front!
        ".o554433F322555443124433F221o.",  # y=09
        "o5443343321254443332333223211o",  # y=10 upper shoulder peak width
        ".o44333221155443F43222211221o.",  # y=11 natural inward notch on left & right!
        "..o332211225443333321111112o..",  # y=12 waist indent separates upper & lower boughs!
        ".o54321124344332333221233221o.",  # y=13 lower-left & lower-right boughs billow out
        "o5544325544333221222114433321o",  # y=14 widest lush mid-lower spread (30px)
        "o544334443322211f12112443F221o",  # y=15
        "o4433F33322124433211133322211o",  # y=16 foreground central leaf pocket ('4433')
        "o433322322114433F322123221211o",  # y=17
        ".o33221221124333232112221111o.",  # y=18 subtle leaf-tuft step
        "o432211111d1332222111121111ddo",  # y=19 lower outer leaf tuft kick-out
        "o322111dd1113221f211d1111dd1do",  # y=20 3/4 south underside overhang begins
        ".o21111ddddd2211111ddddd1dddo.",  # y=21
        ".o2111dddddd111dd11dddddd1ddo.",  # y=22
        "..o11dddddoo11dddddooodddddo..",  # y=23 arched central hollow over Y-branches!
        "..oo1dddoo..ooddddoo..odddoo..",  # y=24 outer left & right boughs droop lower!
        "....oooo......oooo.....oooo...",  # y=25
    ]
    stamp_rows(img, 1, 2, canopy_rows, leaf_map)

    return img


# ---------------------------------------------------------------------------
# 3. mc-tree-zelkova-l (48x64, 3x4) — Monumental Wide-Canopy Zelkova (큰 느티나무)
# ---------------------------------------------------------------------------
def build_zelkova_3x4(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 64), (0, 0, 0, 0))

    # Wide monumental shade footprint on campus courtyard
    ink0, ink1 = R["ink"][0], R["ink"][1]
    draw_notched_shadow(img, cx=24.8, cy=57.2, rx=17.0, ry=4.0, inner=ink0, outer=ink1)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    gr = R["green"]
    fo = R["foliage"]
    mi = R["midori"]

    # Monumental old-growth trunk: 3 diverging primary limbs tucking deep into an arched leafy vault,
    # furrowed bark ridges, an aged bark knot hollow ('옹이'), and wide moss-flecked buttress roots
    bark_map = {
        "0": dw[0],  # deepest bark crevice / knot hollow (#120d14, non-black!)
        "1": dw[1],  # dark bark outline
        "2": dw[2],  # deep right-side trunk shadow
        "3": wd[2],  # shaded furrowed bark
        "4": wd[3],  # mid grey-brown zelkova bark
        "5": wd[4],  # lit left-side bark ridge
        "6": cd[4],  # bright NW bark plate highlight
        "7": cd[5],  # aged silver-tan bark glint
        "m": ms[1],  # shaded root moss
        "M": ms[2],  # mid root moss
        "G": ms[3],  # lit moss tuft on buttress root
    }

    trunk_rows = [
        # x=12..36 (25px wide), oy=35..58 (24px tall)
        "..121.....1221......121..",  # y=35 limbs disappearing high inside arched dark canopy vault
        "...1221...1221.....1221..",  # y=36
        "...1321...13221...1231...",  # y=37
        "....1321..13221..1231....",  # y=38
        ".....1321.13321.1321.....",  # y=39
        ".....132111432111321.....",  # y=40 3-limb crown union under deep canopy shade
        "......1332343322321......",  # y=41
        ".......14334433221.......",  # y=42 canopy cast shadow edge
        "........1544343221.......",  # y=43 dappled sunlight hits old-growth trunk
        "........1654334221.......",  # y=44
        "........1654343221.......",  # y=45
        "........1654103321.......",  # y=46 aged bark knot hollow ('10')
        "........1765413321.......",  # y=47
        "........1655434221.......",  # y=48 furrowed vertical bark plates
        "........1654343221.......",  # y=49
        ".......16654433221.......",  # y=50 trunk broadening into buttresses
        ".......176543432221......",  # y=51
        "......1665443233221......",  # y=52
        "......165M4332232221.....",  # y=53 moss-flecked root buttresses
        ".....165GM43212321221....",  # y=54
        "....1654Gm321122112211...",  # y=55 wide gnarled surface roots
        "...1654211321.121.12211..",  # y=56
        "..154311.121..111..11211.",  # y=57
        "..1111....11........111..",  # y=58
    ]
    stamp_rows(img, 12, 35, trunk_rows, bark_map)

    # Unified hand-sculpted 48x64 wide-canopy Zelkova crown (x=1..46, y=2..40):
    # - Modeled after mc-c-city-tree-keyaki gold standard:
    #   * Crisp outer leaf-tufted outline ('o' = gr[0]) ONLY on the true outer perimeter & deepest trunk vault!
    #   * ZERO dark internal outline rings ("grape-bun" artifact eliminated) and ZERO sky pinholes!
    #   * 8 bold, asymmetric billowing foliage plumes separated by soft shaded leaf-valleys ('1', '2', 'D')
    #     and packed with 2-4px serrated leaf clusters ('5'/'6' NW sun tips -> '4' sun clusters -> '3'/'F' lush mid -> '2'/'f' tucks -> '1'/'D'/'d' underside vault).
    #   * Outer West & East shade limbs droop down to y=38..39 while central canopy arches at y=35..36 over the 3-limb fork!
    leaf_map = {
        "o": gr[0],  # #0e2a2c crisp dark outer leaf-notched outline
        "d": fo[0],  # #0c2027 deepest recessed under-canopy vault
        "D": fo[1],  # #0c3431 dark south overhang skirt
        "1": gr[1],  # #164838 deep shaded inter-lobe valley / lower leaf cluster
        "2": gr[2],  # #247048 mid-dark leaf valley tuck
        "f": fo[3],  # #0c6b52 cool deep emerald leaf cluster
        "3": gr[3],  # #3c9858 lush zelkova mid-green
        "F": fo[4],  # #278e67 cool jade mid-bright leaf variation
        "4": gr[4],  # #68bc74 sunlit upper-left leaf cluster
        "5": gr[5],  # #a0dca0 bright sun-drenched crown tip
        "6": mi[6],  # #a8c49a warm sun-kissed apex highlight glint
    }

    # Each row is exactly 46 chars wide (x=1..46), oy=2..40 (39 rows: y=2..40)
    crown_rows = [
        "..................oooo.oooo...................",  # y=02 proud central apex crown (stands tall!)
        "................oo6554o5433oo.................",  # y=03
        "...............o6555444443322o................",  # y=04
        "..............o5554433F4333F21o...............",  # y=05
        ".............o55443443323322211o..............",  # y=06
        ".............o54433332212221112o..ooooo.......",  # y=07 NE shoulder lobe starts; deep V-notches!
        "......oooooo.o44332221111211112oo544332oo.....",  # y=08 NW shoulder lobe starts across crisp notch
        "....oo655443oo33221124543211244o5544343321o...",  # y=09
        "...o655544343222111255544332454354433F33221o..",  # y=10 central sun-dome rises between shoulders
        "..o5554433F3321112455443F4324432443332332211o.",  # y=11
        "..o554434433221244354433433233213332212221111o",  # y=12
        ".o544333332221255434433F33222211232211f121111o",  # y=13 scalloped leaf clusters (no diagonal stripes!)
        ".o4433F32322115544333322221123321211123322112o",  # y=14
        "..o433222211125443F3221121124543211124433221o.",  # y=15 inward waist notch on both left & right!
        "...o322111124343332221124432554432124443F321o.",  # y=16
        ".oo54321124554322112112554434433F322433323221o",  # y=17 lower West & East cantilevered boughs billow!
        "o55544322554433211244255443334332211332222211o",  # y=18
        "o55443F325443F322255434433F3233221123221f1211o",  # y=19 rounded 2-4px leaf pockets across mid-crown
        "o54433332443332212544333322212211f12432111121o",  # y=20
        "o443323213332221114433F3221111211113433212331o",  # y=21
        "o43322211232211f1133322221123321112433F213321o",  # y=22 foreground leaf pockets break up lower band!
        ".o3221111121111112222112112443321123332212321o",  # y=23
        "o432211232111233212211f1113433F2211322211221Do",  # y=24 lower-front hanging leaf bunches ('33', '433')
        "o43322244321244332111111D123332211f22211f121Do",  # y=25
        "o332212433212433F211D1111123222111122111111DDo",  # y=26
        "o322111332111332211DDD11D1122111D111111D11DDDo",  # y=27
        ".o221f12211D122211DDDD1DDD12211DDD1111DDD1DDdo",  # y=28 lush mid-dark clusters hang into shadow skirt!
        ".o21111211DDD1211DDDDDDDDD1111DDDDD11DDDDDDddo",  # y=29
        "..o211111DDDD111DDDDdDDDDDD11DDDDDDD11DDDDddo.",  # y=30
        "..o211D1DDDDDD1DDDDdddDDDDDDDDddDDDDDDDDddddo.",  # y=31
        "...o11DDDDDDDDDDDDdddddDDDdddddddDDDDddddddo..",  # y=32
        "...oo11DDDDddddddooddddddddddddooodddddddoo...",  # y=33 arched central vault frames the 3 thick limbs!
        ".....o1DDDDddddoo..ooddddddddoo...oddddddo....",  # y=34
        ".....ooDDDDddoo......oooooooo.....odddddo.....",  # y=35 outer West & East boughs droop past branch tips
        ".......oodddoo....................oodddoo.....",  # y=36
        ".........ooo........................oooo......",  # y=37
        "..............................................",  # y=38
    ]
    for idx, r in enumerate(crown_rows):
        assert len(r) == 46, f"Row {idx} len={len(r)} != 46"
    stamp_rows(img, 1, 2, crown_rows, leaf_map)

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps()

    sprites = {
        "mc-tree-pine.png": build_pine(R),
        "mc-tree-zelkova.png": build_zelkova_2x3(R),
        "mc-tree-zelkova-l.png": build_zelkova_3x4(R),
    }

    expected_sizes = {
        "mc-tree-pine.png": (32, 48),
        "mc-tree-zelkova.png": (32, 48),
        "mc-tree-zelkova-l.png": (48, 64),
    }

    for name, img in sprites.items():
        assert img.size == expected_sizes[name], f"{name}: got {img.size}, expected {expected_sizes[name]}"
        out_path = OUT_DIR / name
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
