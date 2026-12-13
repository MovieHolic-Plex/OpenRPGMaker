import os
import sys
from PIL import Image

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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgba[:3] for ramp in P.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def stamp_rows(img, start_y, rows, legend):
    w, _ = img.size
    for dy, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {dy} width {len(row)} != {w}")
        y = start_y + dy
        for x, ch in enumerate(row):
            if ch != ".":
                put(img, x, y, legend[ch])


def draw_heron_preening_statue():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    C = P["concrete"]
    W = P["white"]
    M = P["moss"]
    S = P["stone"]
    A = P["asphalt"]

    # Ground contact shadow (opaque dark shades only)
    hline(img, 6, 25, 46, A[0])
    put(img, 5, 46, C[0])
    put(img, 26, 46, C[0])
    put(img, 3, 45, C[0])
    put(img, 28, 45, C[0])

    # Square plinth in 3/4 top-down perspective: visible top plane (y=32..37)
    hline(img, 6, 25, 32, C[0])

    put(img, 6, 33, C[0])
    hline(img, 7, 17, 33, C[6])
    hline(img, 18, 24, 33, C[5])
    put(img, 25, 33, C[0])

    put(img, 5, 34, C[0])
    hline(img, 6, 17, 34, C[6])
    hline(img, 18, 25, 34, C[5])
    put(img, 26, 34, C[0])

    put(img, 5, 35, C[0])
    hline(img, 6, 16, 35, C[6])
    hline(img, 17, 25, 35, C[5])
    put(img, 26, 35, C[0])

    put(img, 4, 36, C[0])
    hline(img, 5, 16, 36, C[5])
    hline(img, 17, 26, 36, C[4])
    put(img, 27, 36, C[0])

    put(img, 4, 37, C[0])
    hline(img, 5, 18, 37, C[6])
    hline(img, 19, 26, 37, C[5])
    put(img, 27, 37, C[0])

    # Subtle stone joint detail on top plane
    put(img, 17, 35, C[4])
    put(img, 17, 36, C[4])

    # Plinth front face (y=38..45) with overhanging cornice, recessed panel, and base moulding
    put(img, 4, 38, C[0])
    hline(img, 5, 16, 38, C[4])
    hline(img, 17, 26, 38, C[3])
    put(img, 27, 38, C[0])

    put(img, 5, 39, C[0])
    hline(img, 6, 25, 39, C[1])
    put(img, 26, 39, C[0])

    put(img, 5, 40, C[0])
    put(img, 6, 40, C[4])
    put(img, 7, 40, C[1])
    hline(img, 8, 23, 40, C[2])
    put(img, 24, 40, C[3])
    put(img, 25, 40, C[2])
    put(img, 26, 40, C[0])

    put(img, 5, 41, C[0])
    put(img, 6, 41, C[4])
    put(img, 7, 41, C[1])
    hline(img, 8, 15, 41, C[3])
    put(img, 16, 41, C[2])
    hline(img, 17, 23, 41, C[2])
    put(img, 24, 41, C[3])
    put(img, 25, 41, C[1])
    put(img, 26, 41, C[0])

    put(img, 5, 42, C[0])
    put(img, 6, 42, C[3])
    put(img, 7, 42, C[2])
    hline(img, 8, 15, 42, C[4])
    hline(img, 16, 23, 42, C[3])
    put(img, 24, 42, C[2])
    put(img, 25, 42, C[1])
    put(img, 26, 42, C[0])

    put(img, 4, 43, C[0])
    hline(img, 5, 17, 43, C[5])
    hline(img, 18, 26, 43, C[4])
    put(img, 27, 43, C[0])

    put(img, 4, 44, C[0])
    hline(img, 5, 15, 44, C[3])
    hline(img, 16, 26, 44, C[2])
    put(img, 27, 44, C[0])

    hline(img, 4, 27, 45, C[0])

    # Carved upper pedestal foot-pad where heron toes rest
    hline(img, 11, 22, 32, C[0])
    put(img, 10, 33, C[0])
    hline(img, 11, 17, 33, W[4])
    hline(img, 18, 22, 33, C[5])
    put(img, 23, 33, C[0])

    put(img, 10, 34, C[0])
    hline(img, 11, 17, 34, C[4])
    hline(img, 18, 22, 34, C[3])
    put(img, 23, 34, C[0])
    hline(img, 11, 22, 35, C[3])

    # Moss edging along corners and cornice of the square plinth
    moss_legend = {
        "m": M[0],
        "1": M[1],
        "2": M[2],
        "3": M[3],
        "4": M[4],
        "5": M[5],
    }
    moss_rows = [
        ".....................mmmm.......",  # y=32
        ".....................m443m......",  # y=33
        ".....m44m.............m22m......",  # y=34
        ".....m533m......................",  # y=35
        "....m55442m..........m44433m....",  # y=36
        "....m44433m........m5553332m....",  # y=37
        "....m3322m.........m3322221m....",  # y=38
        ".....m22m...........mm2221m.....",  # y=39
        "......mm..............m11m......",  # y=40
        ".......................mm.......",  # y=41
        "................................",  # y=42
        "......mm........................",  # y=43
        ".....m432m......................",  # y=44
        ".....mmmmm......................",  # y=45
    ]
    stamp_rows(img, 32, moss_rows, moss_legend)

    # White limestone standing heron preening its raised wing:
    # solid bird head with crest plume, small 1px dot eye at (16, 9), beak tucked
    # down into raised wing feathers, and dark-rimmed open arch inside neck curve.
    heron_legend = {
        "O": W[0],
        "D": C[0],
        "s": C[1],
        "1": W[1],
        "2": W[2],
        "3": W[3],
        "4": W[4],
        "5": W[5],
        "6": W[6],
        "b": S[5],
        "B": S[3],
    }
    heron_rows = [
        "........OOOOO...................",  # y=03
        ".......O66654O..................",  # y=04
        "......O6665554O..OOO............",  # y=05
        ".....O6653DDD55OO45O............",  # y=06
        ".....O664D...D6654O.............",  # y=07
        ".....O663D...D66654O...OOO......",  # y=08
        ".....O653D...D56D54OO.O665O.....",  # y=09
        ".....O653D...D555432OOO6654O....",  # y=10
        ".....O653D...DDbB3256666553O....",  # y=11
        ".....O653D....DbB26665542543O...",  # y=12
        ".....O654D.....Db25655425542O...",  # y=13
        ".....O6643D....D26654325543O....",  # y=14
        "......O6654D..Ds56543255432O....",  # y=15
        "......O66654DDs46654255432O.....",  # y=16
        ".......O665543466542554321O.....",  # y=17
        ".......O66655456542554321O......",  # y=18
        "........O665555542554322O.......",  # y=19
        "........O5655544324432123O......",  # y=20
        ".........O5554433222112432O.....",  # y=21
        "..........O4544333322234321O....",  # y=22
        "...........OO44333221O24321O....",  # y=23
        "............O53OOOO32OOO3212O...",  # y=24
        "............O53O..O32O..OO21O...",  # y=25
        "............O53O..O32O....OOO...",  # y=26
        "............O53O..O31O..........",  # y=27
        "............O54O..O42O..........",  # y=28
        "............O53O..O31O..........",  # y=29
        "............O53O..O31O..........",  # y=30
        "............O53O..O31O..........",  # y=31
        "...........O554O..O432O.........",  # y=32
        "...........OOOOO..OOOOO.........",  # y=33
    ]
    stamp_rows(img, 3, heron_rows, heron_legend)

    return img


def draw_pear_blossom_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    DW = P["darkwood"]
    WD = P["wood"]
    CR = P["cream"]
    WH = P["white"]
    MD = P["midori"]
    YL = P["yellow"]
    AS = P["asphalt"]

    # Ground contact shadow under dark wooden base pad
    hline(img, 4, 5, 30, DW[0])
    hline(img, 6, 25, 30, AS[0])
    hline(img, 26, 27, 30, DW[0])

    # Dark wooden base pad in 3/4 top-down view (top plane y=22..26, front face y=27..29)
    hline(img, 5, 26, 22, DW[0])

    put(img, 4, 23, DW[0])
    hline(img, 5, 15, 23, DW[4])
    hline(img, 16, 26, 23, DW[3])
    put(img, 27, 23, DW[0])

    put(img, 3, 24, DW[0])
    hline(img, 4, 8, 24, DW[4])
    hline(img, 9, 22, 24, DW[1])
    hline(img, 23, 27, 24, DW[3])
    put(img, 28, 24, DW[0])

    put(img, 3, 25, DW[0])
    hline(img, 4, 7, 25, WD[3])
    hline(img, 8, 11, 25, DW[1])
    hline(img, 12, 19, 25, DW[0])
    hline(img, 20, 23, 25, DW[1])
    hline(img, 24, 27, 25, DW[3])
    put(img, 28, 25, DW[0])

    put(img, 2, 26, DW[0])
    hline(img, 3, 16, 26, DW[5])
    hline(img, 17, 28, 26, DW[4])
    put(img, 29, 26, DW[0])

    put(img, 2, 27, DW[0])
    hline(img, 3, 14, 27, DW[3])
    hline(img, 15, 28, 27, DW[2])
    put(img, 29, 27, DW[0])
    put(img, 7, 27, DW[4])
    put(img, 8, 27, DW[4])
    put(img, 21, 27, DW[1])

    put(img, 2, 28, DW[0])
    hline(img, 3, 12, 28, DW[2])
    hline(img, 13, 28, 28, DW[1])
    put(img, 29, 28, DW[0])

    hline(img, 2, 29, 29, DW[0])

    # Small dark wooden hanging frame: left post (x=3..5), right post (x=26..28)
    vline(img, 3, 5, 25, DW[0])
    vline(img, 4, 6, 12, WD[4])
    vline(img, 4, 13, 19, DW[5])
    vline(img, 4, 20, 24, DW[4])
    put(img, 4, 25, DW[0])
    vline(img, 5, 5, 25, DW[0])

    vline(img, 26, 5, 25, DW[0])
    vline(img, 27, 6, 14, DW[3])
    vline(img, 27, 15, 24, DW[2])
    put(img, 27, 25, DW[0])
    vline(img, 28, 5, 25, DW[0])

    # Top wooden crossbar in 3/4 view (top plane y=2..3, front face y=4)
    hline(img, 2, 29, 1, DW[0])

    put(img, 2, 2, DW[0])
    hline(img, 3, 17, 2, WD[4])
    hline(img, 18, 28, 2, DW[5])
    put(img, 29, 2, DW[0])

    put(img, 2, 3, DW[0])
    hline(img, 3, 15, 3, WD[5])
    hline(img, 16, 28, 3, DW[4])
    put(img, 29, 3, DW[0])

    put(img, 2, 4, DW[0])
    hline(img, 3, 14, 4, DW[3])
    hline(img, 15, 28, 4, DW[2])
    put(img, 29, 4, DW[0])

    hline(img, 3, 28, 5, DW[0])

    # Plain patinated green-bronze arch loop hooking onto crossbar + cream/white
    # bronze flared-skirt bell with 5 broad scalloped petal lobes and engraved pear blossoms
    bell_legend = {
        "m": MD[0],
        "g": MD[3],
        "G": MD[5],
        "H": MD[6],
        "C": CR[0],
        "1": CR[1],
        "2": CR[2],
        "3": CR[3],
        "4": CR[4],
        "5": CR[5],
        "6": CR[6],
        "W": WH[6],
        "Y": YL[4],
    }
    bell_rows = [
        ".............mmmmmm.............",  # y=04
        "............mHHGGggm............",  # y=05
        "............mHm..mgm............",  # y=06
        "............mHm..mgm............",  # y=07
        "............mHm..mgm............",  # y=08
        "...........CmmmCCmmmC...........",  # y=09
        "..........CWW66555443C..........",  # y=10
        ".........CWWW666555432C.........",  # y=11
        ".........CW66555544332C.........",  # y=12
        ".........C5WWWW6655432C.........",  # y=13
        ".........C433344332621C.........",  # y=14
        ".........C652W25536361C.........",  # y=15
        "........C665WYW53263621C........",  # y=16
        "........C665W3W55432221C........",  # y=17
        ".......C66555445W4433211C.......",  # y=18
        ".......CW53W653654243213C.......",  # y=19
        "......CW63W65366524431321C......",  # y=20
        "......C65C665265524331C21C......",  # y=21
        ".......CC.C65C6543C32C.CC.......",  # y=22
        "...........CC.C54C.CC...........",  # y=23
        "...............CC...............",  # y=24
    ]
    stamp_rows(img, 4, bell_rows, bell_legend)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode {img.mode} != RGBA")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size {img.size} != {expected_size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            raise ValueError(f"{sprite_id}: pixel {idx} RGB {(r, g, b)} not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-heron-preening-statue", (32, 48), draw_heron_preening_statue()),
        ("fa-temple-pear-blossom-bell", (32, 32), draw_pear_blossom_bell()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()