import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(h) for h in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, color)


def apply_grid(img, rows, cmap):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put(img, x, y, cmap[ch])


def draw_fiddlehead_harp():
    """
    16x32 px. Thick fiddlehead curls over a triangular plumwood soundbox on a broad foot,
    with three pale strings crossing the open center and a dark sound hole low on the front.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    f = P["foliage"]     # 0..6 emerald/fern ramp for thick fiddlehead
    p = P["brick"]       # 0..6 warm plumwood ramp (#2e1830, #4a2236, #6b2c2b, #893437, #a8503e, #c47452)
    r = P["rooftile"]    # 0..6 deeper plum/mahogany accents (#2b203f, #562945, #7a3440)
    s = P["cream"]       # pale gut strings (#cdbd92, #e4d6a8, #faf3dc)
    sh = P["ink"]        # opaque contact shadow & deep sound hole interior

    cmap = {
        # Contact shadow
        "z": sh[0], "Z": sh[1],
        # Fiddlehead fern (top plane visible, thick coiled spiral)
        "0": f[0], "1": f[1], "2": f[2], "3": f[3], "4": f[4], "5": f[5], "6": f[6],
        # Plumwood soundbox & broad foot (3/4 top-down: visible top bevels + front/side depth)
        "a": p[0], "b": r[1], "c": p[2], "d": p[3], "e": p[4], "g": p[5], "h": p[6],
        # Pale strings
        "s": s[3], "S": s[5], "W": s[6],
        # Tuning pegs
        "k": P["cedar"][5],
    }

    rows = [
        "....0000000.....",  # 0  top arch outline of thick fiddlehead
        "..00456665400...",  # 1  broad lit top plane of fiddlehead arch
        ".0456655443320..",  # 2  thick top plane curving right into spiral
        ".05643210003420.",  # 3  outer arch + inner spiral gap start
        "0465310456503420",  # 4  coiled fiddlehead head (top plane of inner coil)
        "0564204665310320",  # 5  spiral center eye lit top-left
        "0553204501420310",  # 6  tight inner fern curl
        "0543103422310210",  # 7  underside of spiral head
        "054320012210010.",  # 8  fiddlehead neck + curl shadow
        "054310k0000k....",  # 9  fern stem transitioning + tuning pegs under arch
        "054310.W.S.s....",  # 10 three pale strings crossing open center (x=7, 9, 11)
        "054210.W.S.s....",  # 11 strings in open center
        "044210.W.S.s....",  # 12
        "043210.W.S.s.aa.",  # 13 strings + top tip of triangular plumwood soundbox
        ".04310.W.S.saeha",  # 14 top bevel of angled soundboard
        ".03310.W.S.aegha",  # 15 widening triangular soundbox (top plane 'hg' + front/side)
        ".03210.W.Saehdca",  # 16 string W,S open; string s meets soundboard top plane
        "..a310.W.aehddba",  # 17 plumwood collar joins fern pillar; string S meets board
        "..ae10.Waehddcba",  # 18 string W meets soundboard top plane
        "..aega.aehddccba",  # 19 pillar base meets triangular soundbox
        "..aedehaehdccbba",  # 20 upper soundbox union (visible 3/4 top ledge 'egh')
        "..aeddccddccbbba",  # 21 wide triangular plumwood body front face
        "..aeddc00dccbbba",  # 22 dark sound hole top rim low on front
        "..aeddc0z0ccbbba",  # 23 dark sound hole center with lower-right rim highlight
        "..aeddcc0egcbbba",  # 24 sound hole lit bottom-right wooden lip
        "..aedddccccbbbba",  # 25 lower soundbox front volume
        "..abddddccbbbbba",  # 26 lower soundbox shading
        ".aehgggeddcbbbba",  # 27 broad foot 3/4 top plane ('hggge' clearly visible step)
        "aehggggedddcbbbba"[0:16],  # placeholder guarded below
        "aedddddccccbbbba",  # 29 broad foot thick front face
        "zaabbbbbbbbbbbaZ",  # 30 foot bottom outline + contact shadow corners
        ".zzzzzzzzzzzzzz.",  # 31 soft opaque contact shadow
    ]
    # Fix row 28 to exact 16 chars
    rows[28] = "aehgggedddccbbba"

    apply_grid(img, rows, cmap)
    return img


def draw_puffball_powder_puff():
    """
    32x16 px. One squat ivory puffball rises from a pleated lilac base,
    with a star-shaped opening in its fluffy crown and peach spore dust coating the front folds.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    iv = P["cream"]      # 0..6 ivory puffball body (#5e4f5c .. #faf3dc)
    wh = P["white"]      # 0..6 bright fluffy crown highlights & lilac-grey shadows
    li = P["kawara"]     # 0..7 muted lilac-slate / periwinkle base accents
    pk = P["pink"]       # 0..5 plum-lilac pleated base (#3c1c38, #6a3050, #984c6a, #c47088)
    nv = P["navy"]       # 0..5 cool lilac-violet pleat tones (#3a468c, #5a68a8, #8690c4)
    sp = P["aka"]        # 0..7 warm peach spore dust (#c87850, #e0a070, #f0cc9c)
    or_ = P["orange"]    # 0..5 golden-peach spore glow (#e8a448, #f6cc7c)
    sh = P["ink"]        # 0..2 contact shadow & deep star pore interior

    cmap = {
        # Contact shadow
        "z": sh[0], "Z": sh[1],
        # Ivory puffball (outline iv[0], shaded right/bottom, bright top-left fluffy crown)
        "0": iv[0],
        "1": iv[2],
        "2": iv[3],
        "3": iv[4],
        "4": iv[5],
        "5": iv[6],
        "W": wh[6],
        # Star-shaped opening in crown (dark spore cavity + warm inner rim)
        "x": sh[0],
        "s": pk[0],
        "d": sp[4],
        # Peach spore dust coating crown lip & front pleats
        "p": sp[5],
        "P": sp[6],
        "Q": sp[7],
        "G": or_[5],
        # Pleated lilac base (dark plum-lilac outline, alternating violet/lilac vertical/radial folds)
        "L": pk[0],
        "m": sh[2],
        "n": nv[3],
        "v": nv[4],
        "V": nv[5],
        "u": wh[1],
        "U": wh[2],
    }

    rows = [
        ".........00000000000000.........",  # 0  fluffy squat crown top outline
        "......000455WWWW5555443000......",  # 1  broad 3/4 top plane of ivory puffball
        "....00455WW555x55x5554443200....",  # 2  top plane + upper 2 points of star opening
        "...045WW5554dxssdxs4554443320...",  # 3  star opening rays expanding on top plane
        "..045WW5544sxxxxxxxss444433210..",  # 4  wide horizontal arms of 5-point star pore
        "..05WW55544dxPxxxxQxd444332210..",  # 5  star center + lower rays + puffing peach spores
        ".045W5554443dPQQGGQPd3333222110.",  # 6  lower star tip spilling peach spore dust forward
        ".045554443332pPQQQPp22332221110.",  # 7  squat puffball front swell with spore dusting
        ".03444333222pPQQGQQPp2222111110.",  # 8  front belly of squat ivory puffball
        "..023322211pPPQppQPPp111111100..",  # 9  tucked lower rim of puffball resting in base
        "..LVUvv000pPPQpLLpQPPp000vnmmL..",  # 10 pleated lilac base upper collar curving around puffball
        ".LVUvvLmVpPQpLvUULpQPpVnLmvnmmL.",  # 11 deep vertical lilac pleats + peach spore dust on front folds
        ".LVUvLmmVpPpLvUUvLpPpVnmLmvnmmL.",  # 12 pleated folds alternating lit ridges & shadowed creases
        "..LVvLmmVpPLvUvvLpPVnmmLmmvnmL..",  # 13 lower pleated lilac base with dusted front folds
        "..zLLLLLLLpLLLLLLpLLLLLLLLLLLz..",  # 14 base bottom outline + spore specks + shadow
        "....zzzzzzzzzzzzzzzzzzzzzzzz....",  # 15 soft opaque contact shadow
    ]

    apply_grid(img, rows, cmap)
    return img


def draw_four_leaf_clover():
    """
    16x16 px. Four large heart-shaped leaves spread flat from one short rooted stem,
    with a pale mint chevron on each emerald lobe and the front leaf curling up at its tip.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    g = P["green"]       # 0..5 rich emerald ramp (#0e2a2c .. #a0dca0)
    t = P["teal"]        # 0..5 cool emerald-mint accents (#a4dcc0)
    f = P["foliage"]     # 0..6 warm leaf & stem shades
    s = P["soil"]        # 0..5 rooted stem tip (#2a1a24, #604034, #9c7a5a)
    sh = P["ink"]        # 0..2 contact shadow

    cmap = {
        # Contact shadow
        "z": sh[0],
        # Emerald leaf ramp
        "0": g[0],   # darkest emerald outline (#0e2a2c)
        "1": g[1],   # deep emerald shadow / underside (#164838)
        "2": g[2],   # mid-dark emerald (#247048)
        "3": g[3],   # core emerald (#3c9858)
        "4": g[4],   # bright lit emerald (#68bc74)
        # Pale mint chevrons & upturned curl highlight
        "m": g[5],   # pale mint (#a0dca0)
        "M": t[5],   # bright cool mint (#a4dcc0)
        # Stem & rootlets
        "r": s[0],   # dark root outline
        "R": s[2],   # mid root wood
        "w": s[4],   # pale rootlet highlight
        "f": f[2],   # stem green
    }

    # 3/4 top-down layout:
    # - Back leaf (top, y=0..5): foreshortened wide heart spreading back
    # - Left leaf (x=0..6, y=3..10) & Right leaf (x=9..15, y=3..10): wide heart-shaped lobes
    # - Front leaf (x=4..11, y=7..14): heart leaf spreading forward with curled-up lower tip (y=12..14)
    # - Short rooted stem emerging on lower-right under leaves (x=11..15, y=11..15)
    rows = [
        ".....00.00......",  # 0  back heart leaf notched top edge
        "....0440430.....",  # 1  back leaf upper lobes (lit top-left)
        ".00.04m3m30.00..",  # 2  back leaf pale mint chevron + side leaves top tips
        "0440.03m20.0330.",  # 3  back chevron point + left/right heart lobes widening
        "0434000200033220",  # 4  four leaves meeting toward center hub
        "03m432010233m220",  # 5  left & right chevrons upper arms + center stem dimple
        ".04m4310133m320.",  # 6  center hub + left/right mint V-chevrons pointing inward/outward
        "043m4203023m3220",  # 7  lower lobes of left/right hearts + front leaf start
        "0334304430232210",  # 8  notched outer edges of side hearts + front leaf swelling
        ".02204433200110.",  # 9  side leaves bottom thickness + front heart widening
        "..z044m3m220f0z.",  # 10 front leaf pale mint chevron arms + short stem start
        "...0433m3220fr0.",  # 11 front leaf chevron vertex + stem curving down
        "...023443210rRr.",  # 12 front leaf concave fold before upturned tip + rooted base
        "....01mMMm10wRr.",  # 13 curled-up front leaf tip catching bright top light + pale rootlets
        "....z001100zrwz.",  # 14 thick underside of curled front tip + rootlet toes
        ".....zzzzzz.zz..",  # 15 soft opaque contact shadow under front curl and roots
    ]

    apply_grid(img, rows, cmap)
    return img


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fiddlehead-harp", (16, 32), draw_fiddlehead_harp()),
        ("fa-puffball-powder-puff", (32, 16), draw_puffball_powder_puff()),
        ("fa-four-leaf-clover", (16, 16), draw_four_leaf_clover()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()