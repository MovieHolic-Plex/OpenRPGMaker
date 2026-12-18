#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern / b16_trees_foliage.

Generates 6 Gold-standard 3/4 top-down RPG urban foliage & story-clue props:
  1. mc-ogv2-prop-tree-a.png    (32x48, 2x3) - Sidewalk urban deciduous zelkova/keyaki tree
  2. mc-ogv2-prop-conifer-a.png (32x48, 2x3) - Urban park evergreen Japanese cedar/cypress (variant A)
  3. mc-ogv2-prop-conifer-b.png (32x48, 2x3) - Ornamental blue-spruce / gold-tip park conifer (variant B)
  4. mc-ogv2-prop-shrub-a.png   (16x32, 1x2) - Tall trimmed park ornamental shrub w/ blossom buds
  5. mc-ogv2-prop-shrub-b.png   (16x32, 1x2) - Autumn/warm-toned multi-cluster park shrub
  6. mc-ogv2-prop-note.png      (16x16, 1x1) - Crumpled/folded handwritten memo note on sidewalk

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels). Follows `mc-c-city-tree-keyaki.png`
and `se-ogv2-hedge.png` multi-layered 2-5px leaf-cluster grammar.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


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


def render_ascii(
    w: int,
    h: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
    filename: str,
) -> Path:
    assert len(rows) == h, f"{filename}: expected {h} rows, got {len(rows)}"
    im = Image.new("RGBA", (w, h), CLEAR)
    px = im.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"{filename} row {y}: expected width {w}, got {len(row)} ({row!r})"
        for x, ch in enumerate(row):
            if ch == " ":
                continue
            assert ch in legend, f"{filename} ({x},{y}): unknown symbol {ch!r}"
            px[x, y] = legend[ch]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / filename
    im.save(out, format="PNG")
    return out


# =============================================================================
# 1. mc-ogv2-prop-tree-a.png (32x48, 2x3)
#    Sidewalk urban deciduous zelkova/keyaki tree (`tree-sidewalk` gold grammar:
#    7 layered 2-5px scalloped leaf clusters, sunlit top-left crown without dark
#    ring, deep bough crevices, forked limbs + textured bark trunk seated in a
#    3/4 square granite curb & slotted cast-iron tree grate, 2-tier contact shadow)
# =============================================================================
def gen_tree_a() -> Path:
    fol, grn, lawn, moss = R["foliage"], R["green"], R["lawn"], R["moss"]
    cedar, earth, dw, wood, yel = R["cedar"], R["earth"], R["darkwood"], R["wood"], R["yellow"]
    conc, pav, steel, kuro, soil = R["concrete"], R["pavement"], R["steel"], R["kuro"], R["soil"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        # Keyaki-anchored 8-step multi-cluster canopy ramp
        "~": fol[6],     # #a4d468 crisp sunlit leaf-tip spark
        "^": grn[4],     # #68bc74 bright sunlit leaf cluster highlight
        "*": grn[3],     # #3c9858 sunlit leaf cluster body
        "=": lawn[2],    # #3d7b39 warm mid-green cluster
        "+": fol[3],     # #2f6a36 mid-shadow foliage & soft lit outer edge
        "%": fol[2],     # #204c2c lower-mid leaf pocket
        "@": fol[1],     # #163428 deep bough-separation crevice & shaded underside
        "#": moss[0],    # #232a1c shaded leaf-tinted silhouette (right/bottom only)
        # Forked limbs & textured zelkova bark trunk
        "1": cedar[5],   # #d2ac78 bright sunlit upper-left bark highlight
        "!": earth[2],   # #8d6b4f sunlit left bark ridge
        "I": earth[1],   # #7e5c44 mid-lit bark
        "i": dw[5],      # #744e3c mid-shaded bark
        "|": yel[0],     # #4a3020 shaded right bark & lenticel knots
        "w": wood[0],    # #1e1420 dark bark right/crease outline
        # Square 3/4 granite sidewalk curb & cast-iron slotted tree grate
        "G": conc[5],    # #cdc8ba sunlit granite curb bevel
        "g": conc[4],    # #b0aaa6 mid granite curb stone
        "c": pav[3],     # #767084 granite block seam & shaded curb top
        "C": pav[1],     # #403a56 front vertical granite curb riser
        "p": pav[0],     # #2a2640 granite curb bottom/right outline
        "M": steel[3],   # #646874 lit cast-iron grate bar
        "m": kuro[3],    # #414257 mid cast-iron grate rib
        "k": kuro[1],    # #201e30 grate vent slot recess
        "s": soil[1],    # #44282a dark earth collar around root flare
        # 2-tier opaque grounded shadow
        ":": ink[0],     # #1a1226 tight inner contact shadow
        ".": tarmac[0],  # #2a2838 outer dithered canopy/curb shadow
    }

    # 32x48 pixel grid (0..31 x 0..47)
    rows = [
        # 00..07: Asymmetrical upper apex cluster + rising upper-left & upper-right boughs
        "                                ",  # 00
        "              +++#              ",  # 01
        "            ++~^^*+#            ",  # 02
        "           +^^^*==**+#          ",  # 03
        "           +*^=*==+*=%#         ",  # 04
        "      +++# +^*==+++*=%@#        ",  # 05
        "    ++~^^*#+==++%@@@%+@@+++#    ",  # 06
        "   +^^^^**=+@+%@@+++@@+*^^*+#   ",  # 07
        # 08..16: Upper boughs separated by @ crevices from the lush center-front crown cluster
        "  +^^*^^*==*@@%+~^^^**++^^**=#  ",  # 08
        "  +^*==***+=%@+^^^^^^**=*==*=%# ",  # 09
        "  +**=+==++%@@+^^*^^**==++**=%@#",  # 10
        "  #*=++**+%@@+*^^*==***==+%+=%@#",  # 11
        "   +==+*+%@++^^^^*==++**=+%@@%# ",  # 12
        "  ++**++@@++^^~^^**===+*=+%@@@# ",  # 13
        " +~^^*++@++^*^^**==++**==+%@@#  ",  # 14
        "+^^^^**=+@+*^*==+***==+%@++@@+# ",  # 15
        "+^^**==*=+%+*==++**=+%%@@+*^*=%#",  # 16
        # 17..26: Protruding mid-left & mid-right boughs + center-lower scalloped foliage pockets
        "+^*==***=+%%===+*==+%%@@+*^**=%#",  # 17
        "+**=+==*++%@@+==++%%@@@++**==%@#",  # 18
        "#*==+**+=%@@@++^**++@@@+==+=%@@#",  # 19
        " +*=++*=+%@@+*^^^*==+%@+=+%%@@@#",  # 20
        " #==+*=+%@@++^^**==+=+@++%@@@@# ",  # 21
        "  +*==+%@@@+*^*==+**=+@+%@@@@@# ",  # 22
        "  #+=+%%@@#+*==++*==+%@@+%@@@@# ",  # 23
        "   #+%%@@@# #===+==+%%@@@%@@@#  ",  # 24
        "    ##@@@@# +*==+=+%%@@@@%@@##  ",  # 25
        "      ###   #+==+%%@@@@@#@@##   ",  # 26
        # 27..32: Notched bottom leaf lobes overhanging forked supporting limbs
        "             #+%%@@@@@## ###    ",  # 27
        "            #w!|####@|#w        ",  # 28
        "             w1I|##wI|w         ",  # 29
        "              w!IiiI|w          ",  # 30
        "              #1!II||w          ",  # 31
        "              #!III||w          ",  # 32
        # 33..37: Textured keyaki bark trunk (sunlit left, knot lenticels, shaded right)
        "              #!I|I||w          ",  # 33
        "              #1!II||w          ",  # 34
        "              #!II|i|w          ",  # 35
        "              #!III||w          ",  # 36
        "      GGggcggc#!III||wcggc      ",  # 37
        # 38..45: 3/4 Square granite sidewalk curb + slotted cast-iron grate + flaring roots
        "     GGmkmkmkm#!III||wmkmkc.    ",  # 38
        "    .GgmMmMmMms1!II||wsMmMcp:.  ",  # 39
        "   ..Gcmkmkmkss!!III|wsmkmcp:.. ",  # 40
        "  . .GgmMmMmss!I!IiI||wsmMcp:... ", # 41 -> wait check length!
    ]
    # Let's define rows 37..47 cleanly with exact 32-char widths:
    rows = rows[:37] + [
        "      GGggcggc#!III||wcggc      ",  # 37 (32)
        "     GGmkmkmkm#!III||wmkmkc.    ",  # 38 (32)
        "    .GgmMmMmMms1!II||wsMmMcp:.  ",  # 39 (32)
        "   ..Gcmkmkmkss!!III|wsmkmcp:.. ",  # 40 (32)
        "  . .GgmMmMmss!I!IiI||wsmMcp:...",  # 41 (32)
        "   ..Gcmkmkmkssw!IIw||wsmkcp:.. ",  # 42 (32)
        "    .GGggggcggcggggcggcggccp:.  ",  # 43 (32) sunlit front granite curb bevel
        "     pCCCCCCCCcCCCCCCcCCCCpp:.. ",  # 44 (32) shaded vertical granite curb riser
        "     .pppppppppppppppppppppp:.  ",  # 45 (32) dark granite curb base seam
        "      .:::::::::::::::::::::..  ",  # 46 (32) inner ground contact shadow
        "        . ... .......... ...    ",  # 47 (32) outer dithered canopy shadow
    ]
    return render_ascii(32, 48, rows, legend, "mc-ogv2-prop-tree-a.png")


# =============================================================================
# 2. mc-ogv2-prop-conifer-a.png (32x48, 2x3)
#    Urban park evergreen Japanese cedar / cypress (`sugi` / `hinoki`, Variant A):
#    Asymmetrical 5-tier overlapping sculpted 3D pine-bough pads with vertical
#    2-3px needle tufts, cool-emerald/deep-pine crevices, peeking inner cedar trunk,
#    fibrous root flare in mossy stone-edged mulch bed & 2-tier contact shadow.
# =============================================================================
def gen_conifer_a() -> Path:
    fol, grn, teal, moss = R["foliage"], R["green"], R["teal"], R["moss"]
    cedar, wood, earth, soil, stone = R["cedar"], R["wood"], R["earth"], R["soil"], R["stone"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        "~": teal[5],    # #a4dcc0 crisp cool-mint needle tip spark
        "^": grn[4],     # #68bc74 bright sunlit emerald needle tuft
        "T": teal[4],    # #6cbca0 cool sea-pine sunlit highlight
        "*": grn[3],     # #3c9858 sunlit emerald bough body
        "=": grn[2],     # #247048 rich mid-emerald pine needles
        "+": teal[2],    # #20706c cool blue-emerald mid-shadow tuft
        "%": grn[1],     # #164838 shaded pine bough needles
        "@": grn[0],     # #0e2a2c deep pine bough-underside crevice
        "#": fol[0],     # #0e2024 darkest pine-tinted shaded edge
        # Fibrous Japanese cedar (`sugi`) trunk & mossy stone-edged park bed
        "1": cedar[5],   # #d2ac78 bright sunlit cedar bark fiber
        "!": cedar[4],   # #b88e5c sunlit cedar bark
        "I": cedar[3],   # #9a7048 mid reddish-brown cedar bark
        "i": wood[3],    # #633f2e shaded bark furrow
        "|": wood[1],    # #33202a deep shaded right bark
        "w": wood[0],    # #1e1420 bark outer shadow outline
        "m": moss[3],    # #768644 sunlit root-collar moss
        "n": moss[1],    # #3a4526 shaded root-collar moss
        "e": earth[1],   # #7e5c44 warm park mulch
        "s": soil[1],    # #44282a dark damp mulch
        "G": stone[5],   # #c4b8ac sunlit chiseled park border stone
        "g": stone[3],   # #928484 mid park border stone
        "c": stone[1],   # #4a3a52 shaded park border stone
        ":": ink[0],     # #1a1226 tight inner contact shadow
        ".": tarmac[0],  # #2a2838 outer cast evergreen shadow
    }

    rows = [
        # 00..07: Organic tufted leader spire (asymmetrical shoots, never a geometric cone)
        "                                ",  # 00
        "               =#               ",  # 01
        "              ~^*#              ",  # 02
        "             =^^*=#             ",  # 03
        "            =^*=*+%#            ",  # 04
        "            +*==+%@#            ",  # 05
        "          =+#@@%I@++=#          ",  # 06 tiny inner bark peek under leader!
        "         =T^^*+@@+*^T=#         ",  # 07
        # 08..14: Tier 1 — two staggered overlapping bough pads (higher left, lower right)
        "        =^^**==%@#^*=*+#        ",  # 08
        "        +*==*+%@@+*==+%@#       ",  # 09
        "        #%==+%@@@#==++%@#       ",  # 10
        "       =+###@@@i|@+*+%%@#       ",  # 11
        "     =T^^**=+@@I|@+#@@@@#       ",  # 12 cedar trunk glimpse in deep bough gap!
        "    =^^^**==+%@i|+~^^*+#        ",  # 13
        "    +*^*=*+==%@@@+^^**=*=#      ",  # 14
        # 15..21: Tier 2 — three sculpted 3D bough pads with vertical needle-tuft notches
        "   =**==++*+%@@@+*^*==*+%@#     ",  # 15
        "   #%=+%@+~^^*+@+**==++%@@#     ",  # 16
        "    #%@@+^^^^**=+==++%%@@@#     ",  # 17
        "   =+@@@+*^**==*=+%%@#@@@@#     ",  # 18
        "  =T^^*+#%*==+*+%%@@#+^*=%#     ",  # 19
        " =^^^**==+#%+%%@@@@#+^**=+%@#   ",  # 20
        " +*^*==*+=+#@@@@@@#+**==++%@@#  ",  # 21
        # 22..29: Tier 3 — broad multi-pad boughs with deep under-bough pockets
        "=**==+*++%@@+~^^*++*==++*+%@@@# ",  # 22
        "#%==+%@@%@@+^^^^**===+**+%%@@@# ",  # 23
        " #%%@@@@@@+*^^**==*==++%%@@@@#  ",  # 24
        "  ##@#@@@#+*^*==+**==+%%@#@@@#  ",  # 25
        "  =T^^*+# #*==++*==+%%@@# ##@#  ",  # 26
        " =^^^**==+#%++%%@@%%@@@#+^T*+#  ",  # 27
        "+^^**==*+=%@#@@@@@@@@@#+^^**=%# ",  # 28
        "+*^*==+**+%@@+~T^^*++@+*^*==+%@#",  # 29
        # 30..37: Tier 4 — 4 lush billowing lower evergreen lobes w/ wavy scalloped hemline
        "=**==++*+%%@+^^^^**==++*==++%@@#",  # 30
        "#%=++%@@%@@+*^^**==**==++*+%%@@#",  # 31
        " #%%@@@@@@++*^*==+**==+%%@%%@@@#",  # 32
        " +^*=%@@@@#=*==++*==+%%@@@@@@@@#",  # 33
        " #*==+%@@# #%=++*++%%@@@@#@@@@# ",  # 34
        "  #%=+%@#   #%%@@%%@@@@@# #@@## ",  # 35
        "   ##@@#     ##@#I||#@@#   ###  ",  # 36
        "               #!II||w          ",  # 37
        # 38..47: Fibrous `sugi` cedar trunk, mossy root flare & stone-edged park mulch ring
        "              #!1!Ii||w         ",  # 38
        "             .#!I!II||w.        ",  # 39
        "         GGg..#!IIiI||w.gc.     ",  # 40
        "       .Geesm#!1!IIi||wnsc:.    ",  # 41
        "      ..Gsesm!I!IwIi||wnsc:..   ",  # 42
        "      . .cGGggsswwsswwggcc:...  ",  # 43
        "       ..:ccccGGggggggccc::...  ",  # 44
        "        ..:::::::::::::::....   ",  # 45
        "          ... ........... ..    ",  # 46
        "                                ",  # 47
    ]
    return render_ascii(32, 48, rows, legend, "mc-ogv2-prop-conifer-a.png")


# =============================================================================
# 3. mc-ogv2-prop-conifer-b.png (32x48, 2x3)
#    Urban ornamental blue-spruce / gold-tip park conifer (Variant B):
#    Plumper whorled-fan botanical cultivar with upward-cupped feathery boughs,
#    warm-olive/gold-tip highlights contrasting against cool blue-spruce/slate
#    crevices, seated in a low 3/4 curved red-brick park planter ring + shadow.
# =============================================================================
def gen_conifer_b() -> Path:
    straw, moss, mid, teal = R["straw"], R["moss"], R["midori"], R["teal"]
    wood, brk, soil = R["wood"], R["brick"], R["soil"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        # Warm-olive/gold-tip highlights -> cool blue-spruce/slate-teal shadows
        "~": straw[5],   # #e4dca4 crisp golden new-growth bud spark
        "^": moss[5],    # #bcc884 warm yellow-olive sunlit plume tip
        "*": moss[4],    # #98a85e warm olive-gold sunlit bough crown
        "=": mid[5],     # #7ea67e soft sage/blue-green transition
        "T": teal[3],    # #3c9888 cool blue-spruce mid-lit needles
        "+": mid[4],     # #588868 rich spruce midtone
        "%": mid[3],     # #3d6a5a cool slate-green shaded plume
        "&": mid[2],     # #2a4e48 deep blue-spruce bough pocket
        "@": mid[1],     # #1c3638 deep blue-pine shadow crevice
        "#": mid[0],     # #12222c dark slate-pine outer shaded edge
        # Dark ornamental conifer trunk & low 3/4 red-brick park ring
        "!": wood[5],    # #9b6f44 sunlit bark ridge
        "I": wood[4],    # #7e5536 mid bark
        "i": wood[2],    # #4a2e2c shaded bark
        "|": wood[1],    # #33202a dark right bark
        "w": wood[0],    # #1e1420 bark shadow outline
        "B": brk[5],     # #c47452 sunlit terracotta/brick curb top
        "b": brk[4],     # #a8503e mid brick curb
        "r": brk[2],     # #6b2c2b shaded vertical brick face
        "R": brk[0],     # #2e1830 dark brick mortar/base outline
        "e": soil[2],    # #604034 warm soil mulch
        "s": soil[1],    # #44282a dark mulch recess
        ":": ink[0],     # #1a1226 tight inner contact shadow
        ".": tarmac[0],  # #2a2838 outer cast shadow
    }

    rows = [
        # 00..08: Twin-plume feathery ornamental crown w/ warm gold tips
        "                                ",  # 00
        "                                ",  # 01
        "             +~^#               ",  # 02
        "            +^^*=+#  +#         ",  # 03
        "           +*^*=T+%#+^*#        ",  # 04
        "           +=T+%%&@@^*=%#       ",  # 05
        "       +~# #%&@@@@@+*T+%@#      ",  # 06
        "      +^^*+#@@@@~^^*+=%%@#      ",  # 07
        "     +^^**=T+@+^^^^**+&&@#      ",  # 08
        # 09..16: Whorled upturned feathery bough fans (Tier 1 & Tier 2)
        "     +*^*=T+%@+*^^*=T+%@@#  +#  ",  # 09
        "     #+=T+%%@@#+=T++%&@@@# +^*# ",  # 10
        "    +~#%&@@@@@##%&@@@@@@@#+^*=%#",  # 11
        "   +^^*+#@@@~^^*+#@@+*^^*+=T+%@#",  # 12
        "   +^^*=T+@+^^^^**++^^**=T+%%@@#",  # 13
        "   +*^*=T+%+*^^*=T+=*^*=T++%&@@#",  # 14
        "   #+=T+%%@#+*T++%&++=T++%&&@@@#",  # 15
        "  +~##%&@@@##%&@@@@@#%&&@@@@@@# ",  # 16
        # 17..26: Plump sweeping mid-tiers with warm-olive vs cool blue-spruce contrast
        " +^^*+#@@@@~^^*+#@@@@#^*=T+%@#  ",  # 17
        " +^^**=T+@+^^^^**++~^*=T++%&@@# ",  # 18
        " +*^*=T+%@+*^^*=T+=^^*=T+%&&@@# ",  # 19
        " #+=T++%@@#*=T++%&+*^*=T+%&@@@# ",  # 20
        "+~##%&&@@@##%&@@@@#+=T++%&&@@@# ",  # 21
        "+^^*+#@@@@~^^*+#@@@##%&&@@@@@#  ",  # 22
        "+^^**=T+@+^^^^**++~^^*+#@@@@@#  ",  # 23
        "+*^*=T+%@+*^^*=T+=^^^*=T+%+*=#  ",  # 24
        "#+=T++%@@#*=T++%&+*^^*=T+%%=%@# ",  # 25
        " #%&&@@@@##%&@@@@#+=T++%&&&%@@# ",  # 26
        # 27..36: Lush lower feathery fan boughs with upturned outer plumes
        " +~^*+#@@@~^^*+#@@##%&&@@@@@@@# ",  # 27
        "+^^^**=T++^^^^**++~^^*+#@@@@@#  ",  # 28
        "+*^^*=T+%+*^^*=T+=^^^*=T++%@@#  ",  # 29
        "#+*=T++%@#*=T++%&+*^^*=T+%%@@#  ",  # 30
        " #+%&&@@@##%&@@@@#+=T++%&&@@@#  ",  # 31
        "  ##@@@@@#+*^*=T+%##%&&@@@@@#   ",  # 32
        "    ##### #+=T++%@# #@#@@@@##   ",  # 33
        "           #+%&&@@#  ##@@@##    ",  # 34
        "            ##@@@#     ###      ",  # 35
        "             #!Ii|w             ",  # 36
        # 37..47: Dark trunk seated in low 3/4 curved red-brick park ring + grounded shadow
        "             #!Ii|w             ",  # 37
        "         BBbb#!Ii|wbbr          ",  # 38
        "       .Bbees#!Ii|wssbr.        ",  # 39
        "      .Bbeees!IIi||wssbr:.      ",  # 40
        "     ..Bbeesw!Iiw||wssbr:..     ",  # 41
        "     . .rBBbbbbbbbbbbbrR:...    ",  # 42
        "      ..:RrrrrrrrrrrrrRR:...    ",  # 43
        "       ..:RRRRRRRRRRRRR::..     ",  # 44
        "        ..::::::::::::::..      ",  # 45
        "          .. ......... ..       ",  # 46
        "                                ",  # 47
    ]
    return render_ascii(32, 48, rows, legend, "mc-ogv2-prop-conifer-b.png")


# =============================================================================
# 4. mc-ogv2-prop-shrub-a.png (16x32, 1x2)
#    Tall trimmed urban park ornamental shrub (Variant A):
#    3-tier sculpted upright park bush (`satsuki` / camellia topiary shrub)
#    filling the blocked 1x2 footprint (`y=2..30`), layered 2-4px irregular leaf
#    clusters, dainty 2px pink blossom buds, gnarled woody stems & contact shadow.
# =============================================================================
def gen_shrub_a() -> Path:
    fol, grn, lawn, moss = R["foliage"], R["green"], R["lawn"], R["moss"]
    pnk, red, cream = R["pink"], R["red"], R["cream"]
    cedar, wood, dw, soil = R["cedar"], R["wood"], R["darkwood"], R["soil"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        "~": fol[6],     # #a4d468 sunlit top-left leaf spark
        "^": grn[4],     # #68bc74 bright sunlit leaf tuft
        "*": grn[3],     # #3c9858 sunlit leaf cluster
        "=": lawn[2],    # #3d7b39 warm mid-green cluster
        "+": fol[3],     # #2f6a36 mid-shadow foliage & soft lit outer edge
        "%": fol[2],     # #204c2c lower-mid leaf pocket
        "@": fol[1],     # #163428 deep leaf crevice
        "#": moss[0],    # #232a1c shaded dark leaf outline
        # Subtle 2px camellia / azalea blossom buds nestled in leaf pockets
        "P": pnk[5],     # #f4c8cc sunlit blossom petal tip
        "p": pnk[3],     # #c47088 mid rose blossom bud
        "r": red[3],     # #b84434 warm crimson calyx accent
        "c": cream[5],   # #f2e8c4 pale blossom bud highlight
        # Gnarled woody shrub stems & mossy earth base
        "!": cedar[4],   # #b88e5c sunlit left stem bark
        "I": wood[4],    # #7e5536 mid woody stem
        "i": wood[2],    # #4a2e2c shaded woody stem
        "w": dw[0],      # #140c14 deep under-skirt stem recess
        "s": soil[1],    # #44282a dark earth collar
        "n": moss[1],    # #3a4526 mossy base tuft
        ":": ink[0],     # #1a1226 inner contact shadow
        ".": tarmac[0],  # #2a2838 outer cast shadow
    }

    rows = [
        # 00..10: Upper sculpted ornamental crown w/ 2 dainty blossom buds
        "                ",  # 00
        "                ",  # 01
        "     +++#       ",  # 02
        "   ++~^^*++#    ",  # 03
        "  +^^^*==^*+#   ",  # 04
        "  +*^Pp=**+=%#  ",  # 05 bud #1 (P,p) nestled in upper-left cluster
        "  +===++*+P=%#  ",  # 06
        "  #+*+%@@%p%@#  ",  # 07 bud #2 (P,p) on right cluster
        "   #%%@@@@@@#   ",  # 08 deep shadow collar under upper tier
        "  ++~^^*++^*+#  ",  # 09
        # 10..18: Full middle sculpted foliage tier (4 overlapping 3-4px leaf clusters)
        " +^^^^**=*^*=%# ",  # 10
        " +*^^*==+==*=%@#",  # 11
        " +*=cP+*++*+%%@#",  # 12 bud #3 (c,P)
        " #*+pr+%@+Pp%@@#",  # 13 bud #4 (P,p)
        "  +==+%%@@%r@@@#",  # 14
        "  #%+@@@@#@@@@# ",  # 15
        " ++~^^*++~^*+#  ",  # 16
        "+^^^^**=+^^*=%# ",  # 17
        "+*^^*==*=**==%@#",  # 18
        # 19..25: Lush lower spreading leaf skirt w/ scalloped bottom overhang
        "+**==+*+===+%%@#",  # 19
        "+=Pp+*+%@+cP%@@#",  # 20 buds #5 & #6
        "#*+r+%%@@+pr@@@#",  # 21
        " +==+%@@@+%@@@@#",  # 22
        " #+%%@@@@#@@@@#. ", # 23 -> check length!
    ]
    rows = rows[:23] + [
        " #+%%@@@@#@@@@#.",  # 23 (16)
        "  ##@#@@###@@#..",  # 24 (16)
        "   w!iw!IwwIw:..",  # 25 (16) 3 gnarled woody stems emerging under leaf skirt
        "   w!iwIiw!iw:..",  # 26 (16)
        "  .nsiwniwsis:..",  # 27 (16) mossy dark earth root collar
        "  ..::::::::::..",  # 28 (16) tight inner contact shadow
        "   ...:::::::.. ",  # 29 (16)
        "     ........   ",  # 30 (16) outer cast shadow
        "                ",  # 31 (16)
    ]
    return render_ascii(16, 32, rows, legend, "mc-ogv2-prop-shrub-a.png")


# =============================================================================
# 5. mc-ogv2-prop-shrub-b.png (16x32, 1x2)
#    Autumn / warm-toned urban park ornamental shrub (Variant B):
#    Dense multi-cluster organic bush (`dodan-tsutsuji` / autumn euonymus) with
#    twin asymmetrical upper plumes, warm amber/russet sunlit tips, golden-olive
#    mid-pockets, deep moss crevices, woody stems & 2 fallen autumn leaf specks.
# =============================================================================
def gen_shrub_b() -> Path:
    org, red, maple, moss = R["orange"], R["red"], R["maple"], R["moss"]
    cedar, wood, dw, soil = R["cedar"], R["wood"], R["darkwood"], R["soil"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        "~": org[5],     # #f6cc7c bright golden-amber sunlit tip spark
        "^": org[4],     # #e8a448 warm amber sunlit leaf cluster
        "*": org[3],     # #d07a2c rich autumn russet-orange cluster
        "R": red[4],     # #d86a44 warm crimson-coral autumn tuft
        "r": maple[4],   # #b44c3c deeper crimson-russet pocket
        "=": moss[4],    # #98a85e sunlit golden-olive transition leaf tuft
        "+": moss[3],    # #768644 warm olive-moss midtone
        "o": org[2],     # #a85420 shaded burnt-amber pocket
        "%": moss[2],    # #566432 shaded moss pocket
        "@": moss[1],    # #3a4526 deep moss crevice between clusters
        "&": maple[1],   # #4c1428 deep wine-russet lower crevice
        "#": moss[0],    # #232a1c dark moss-tinted outer shaded edge
        # Woody stems & base
        "!": cedar[4],   # #b88e5c sunlit stem bark
        "I": wood[4],    # #7e5536 mid stem bark
        "i": wood[2],    # #4a2e2c shaded stem bark
        "w": dw[0],      # #140c14 deep stem shadow recess
        "s": soil[1],    # #44282a dark earth collar
        ":": ink[0],     # #1a1226 inner contact shadow
        ".": tarmac[0],  # #2a2838 outer cast shadow
    }

    rows = [
        # 00..10: Asymmetrical twin-crowned autumn bush plumes (left higher, right staggered)
        "                ",  # 00
        "                ",  # 01
        "                ",  # 02
        "   +~^#         ",  # 03
        "  +^^^*+#  +#   ",  # 04
        " +*^R*==#+~^*#  ",  # 05
        " +*r*=+%@+^^R*# ",  # 06
        " #+=+%%@@+*^r=%#",  # 07
        "  #+@@@@~^^*+=@#",  # 08
        " +~^^*++^^^R*+@#",  # 09
        # 10..19: Dense interlocking mid-clusters (amber/russet tips -> olive -> deep moss @)
        "+^^^^R*=*^^r*=%#",  # 10
        "+*^R**=+=*o=+%%#",  # 11
        "+*r*=++%@@++%@@#",  # 12
        "#==++%@@@~^^*+# ",  # 13
        " #%%@@@@+^^^R*+#",  # 14
        "+~^^*+@+*^^r*=%#",  # 15
        "+^^^R*=+=*o*+%%#",  # 16
        "+*^R*==++===+%@#",  # 17
        "+*r*==+%@@++%@@#",  # 18
        "#+=++%@@@~^*+%@#",  # 19
        # 20..31: Billowy lower russet-moss mounds + gnarled stems + 2 tiny fallen leaves
        " #%+@@@@+^^R*=%#",  # 20
        " +^*=+@+*^r*=%%#",  # 21
        " #*o=+%%+=o++&@#",  # 22
        "  #%+%%@@%%&@@#.",  # 23
        "   ##@@##@#@@#..",  # 24
        "   w!Iww!iwIiw:.",  # 25 multi-stem woody base under deep moss skirt
        "   ws!iwsIwiw:..",  # 26
        "  ..ssiwsssw::..",  # 27
        "  .^:::::::::R..",  # 28 2 tiny fallen amber (^) & russet (R) leaves on shadow!
        "   ..::::::::.. ",  # 29
        "     ........   ",  # 30
        "                ",  # 31
    ]
    return render_ascii(16, 32, rows, legend, "mc-ogv2-prop-shrub-b.png")


# =============================================================================
# 6. mc-ogv2-prop-note.png (16x16, 1x1)
#    Story-clue prop: crumpled/folded handwritten white memo note lying on the
#    sidewalk in 3/4 view (overlapping under-sheet + yellow sticky tab, dog-eared
#    top-right corner, 3D paper-fold crease, blue header rule, crisp ink-scribble
#    word lines, subtle red stamp mark & tight floor drop shadow).
# =============================================================================
def gen_note() -> Path:
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    conc, steel, blue, red, yel = R["concrete"], R["steel"], R["blue"], R["red"], R["yellow"]
    ink, tarmac = R["ink"], R["tarmac"]

    legend = {
        # Crisp sunlit & crumpled 3D paper planes (material-tinted border, never #000000)
        "W": white[6],   # #fcfaf4 bright sunlit paper ridge & curled front lip
        "w": white[5],   # #f2eeea lit paper surface
        "p": white[4],   # #e4e0e2 mid-lit paper plane
        "c": cw[3],      # #c4cad6 3D diagonal crumple/fold valley crease
        "s": cw[2],      # #a4acbe shaded under-sheet / dog-ear cast shadow
        "d": cream[5],   # #f2e8c4 warm dog-eared folded corner flap
        "o": white[0],   # #6e6a84 material-tinted upper/left paper edge (reads on light & dark!)
        "O": conc[0],    # #3a3452 shaded lower/right paper edge thickness
        # Yellow sticky-note tab on upper overlapping corner
        "Y": yel[5],     # #f8eca0 sunlit yellow sticky note top
        "y": yel[4],     # #ecd060 mid yellow sticky note
        "u": yel[2],     # #aa8024 sticky note shaded edge
        # Ruled header, handwritten ink scribbles & subtle red hanko/stamp mark
        "B": blue[4],    # #6c98cc blue ruled header line
        "b": blue[3],    # #4470b0 darker blue header accent
        "i": steel[2],   # #484a58 crisp dark-ink scribble words
        "l": cw[1],      # #8088a0 lighter ink pen stroke
        "R": red[3],     # #b84434 red hanko/urgent seal stamp
        "r": red[4],     # #d86a44 lit edge of red stamp
        # Tight 3/4 sidewalk drop shadow under lifted crumpled edges
        ":": ink[0],     # #1a1226 tight 1px contact shadow under curled paper
        ".": tarmac[0],  # #2a2838 soft outer sidewalk shadow
    }

    rows = [
        "                ",  # 00
        "                ",  # 01
        "  ooooooYYyo    ",  # 02 tilted under-sheet top edge + yellow sticky tab
        " owwppcsYYyu    ",  # 03
        " owillcsuuuoo   ",  # 04 ink peek on under-sheet + foreground note top edge
        " owppooooWWddo  ",  # 05 foreground note starts; dog-eared flap (dd) at top-right!
        " owwpWWwBbbssdo ",  # 06 blue header rule (Bbb) + shadow (ss) under dog-ear flap!
        "  OOoWWwwwwcwpO.",  # 07 diagonal crumple crease (c) across sheet
        "   .oWwiiwlcwpO.",  # 08 handwritten scribble row 1 (ii, l)
        "    oWwwcwwpwpO.",  # 09 diagonal paper fold valley continues
        "    opwiilcwRrO:",  # 10 scribble row 2 (iil) + red stamp mark (Rr)!
        "    owpwwcwwrRO:",  # 11 2x2 red hanko seal + crumpled paper facet
        "    oWWWWWWWWWOO",  # 12 sunlit curled-up 3/4 front lip of crumpled note
        "    .OOOOOOOOO::",  # 13 shaded paper edge + tight 1px floor contact shadow
        "     .::::::::..",  # 14 tight drop shadow on sidewalk
        "                ",  # 15
    ]
    return render_ascii(16, 16, rows, legend, "mc-ogv2-prop-note.png")


def main() -> None:
    outputs = [
        gen_tree_a(),
        gen_conifer_a(),
        gen_conifer_b(),
        gen_shrub_a(),
        gen_shrub_b(),
        gen_note(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
