import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PALETTE.values() for c in ramp}


def put_grid(img, ox, oy, grid, cmap):
    w, h = img.size
    px = img.load()
    for dy, row in enumerate(grid):
        y = oy + dy
        if y < 0 or y >= h:
            continue
        for dx, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            x = ox + dx
            if 0 <= x < w:
                px[x, y] = cmap[ch]


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_foxglove():
    """
    fa-garden-foxglove: 16x32 px.
    Tall arching green spike on the left (x=3..5), tapering at top into small buds,
    with three distinct tiers of drooping tubular bell flowers hanging down-right
    on one side, each bell curving diagonally downward with a rounded tube top,
    flared lighter petal lip, and dark plum spotted open mouth facing forward/down,
    over a low 3/4 rosette of textured green leaves and soft contact shadow.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    fol = PALETTE["foliage"]
    pnk = PALETTE["pink"]
    mp = PALETTE["maple"]
    soil = PALETTE["soil"]
    ink = PALETTE["ink"]
    crm = PALETTE["cream"]

    cmap = {
        # Contact shadow
        "s": soil[0],
        "S": soil[1],
        # Foliage / stem / calyxes / basal rosette
        "0": fol[0],  # #0e2024 darkest outline
        "1": fol[1],  # #163428 deep shadow
        "2": fol[2],  # #204c2c dark mid green
        "3": fol[3],  # #2f6a36 mid green
        "4": fol[4],  # #4b8c3c lit top green
        "5": fol[5],  # #73b83e bright highlight
        "6": fol[6],  # #a4d468 tip highlight
        # Rose / Pink flower bells & buds
        "p": pnk[0],  # #3c1c38 dark rose outline
        "q": pnk[1],  # #6a3050 deep rose underside/shade
        "r": pnk[2],  # #984c6a mid rose body
        "t": pnk[3],  # #c47088 upper lit rose tube
        "u": pnk[4],  # #e09aa8 bright pink top curve & flared rim
        "v": pnk[5],  # #f4c8cc pale pink lip highlight & speckles
        # Dark plum throats & interior spots
        "m": ink[0],  # #1a1226 deepest inner throat cavity
        "n": mp[0],   # #2c1024 dark plum mouth shadow
        "w": mp[1],   # #4c1428 rich plum throat rim
        "d": crm[5],  # #f2e8c4 tiny pale throat speckle inside lower lip
    }

    # 16x32 pixel grid carefully crafted for unmistakable drooping tubular bells on one side
    grid = [
        ".....040........",  # 0: spike tip
        "....054p0.......",  # 1: tiny apical green-pink bud
        "....04puq.......",  # 2: top pink bud tapering right
        "...0530qp0......",  # 3: stem + small unopened drooping bud
        "...0424ppup.....",  # 4: stem + second unopened pink bud
        "...0530ptuq.....",  # 5: bud drooping right
        "...04230qp......",  # 6: stem + calyx attachment for Tier 1 bell
        "...05345puup....",  # 7: Tier 1 top bell: calyx & arched upper tube
        "...0420ptuuup...",  # 8: Tier 1 bell: curved tubular body widening right
        "...0530prtuuup..",  # 9: Tier 1 bell: drooping bell flare
        "...0420pqrvnwvp.",  # 10: Tier 1 bell: flared pale rim + dark plum open mouth
        "...05340pqmmdvp.",  # 11: Tier 1 bell: deep open throat & speckled lower lip
        "...042345puuvp..",  # 12: Tier 2 calyx & upper arched tube (overlapping below T1)
        "...05304ptuuuup.",  # 13: Tier 2 bell: long drooping tubular body
        "...0420prtuuuuvp",  # 14: Tier 2 bell: full rounded tube & bright rim flare
        "...0530pqrtvnwvp",  # 15: Tier 2 bell: open plum mouth facing forward-right
        "...04200pqwmmdvp",  # 16: Tier 2 bell: deep plum throat + speckled lower lip
        "...053450pvuvp..",  # 17: Tier 3 calyx + lower lip rim of T2
        "...04234ptuuuup.",  # 18: Tier 3 bell (largest): arched tube hanging from stem
        "...0530prtuuuuup",  # 19: Tier 3 bell: wide curved bell tube
        "...0420pqrtvnwvp",  # 20: Tier 3 bell: open dark plum mouth + pale rim
        "..03530.pqwmmdvp",  # 21: Tier 3 bell: deep plum throat & lower lip speckle
        ".045420..pvuvqp.",  # 22: stem base + flared lower petal lip of Tier 3 bell
        "045643200..pp...",  # 23: upper-left rosette leaf emerging behind stem
        "034543245400....",  # 24: rosette top plane leaves spreading
        "01234323565430..",  # 25: broad 3/4 basal rosette leaves (top lit)
        ".04565423454320.",  # 26: front-left & front-right rosette leaves
        "0356543102454210",  # 27: wide low rosette cluster with central vein contrast
        "0234321012343210",  # 28: thick front leaf edges & shaded undersides
        ".01221000112210.",  # 29: dark leaf undersides meeting soil
        "..s00ssSSs000s..",  # 30: soft opaque contact shadow
        "....ssssssss....",  # 31: grounded shadow edge
    ]

    put_grid(img, 0, 0, grid, cmap)
    return img


def draw_rhubarb():
    """
    fa-garden-rhubarb: 32x32 px.
    Low wide 3/4 top-down rhubarb clump (no trunk!).
    A pale cream/pinkish harvested cut stub and dark earthy crown sit low in front-center
    (y=23..29). Five thick, curved crimson-red/pink stalks fan outward and upward from
    the ground crown into three primary broad, wavy/crinkled fan-like green leaves
    (plus two smaller back leaf lobes) held relatively flat in 3/4 perspective so both
    the wavy leaf top planes AND the bright crimson ribbed stalks underneath clearly show.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PALETTE["foliage"]
    grn = PALETTE["green"]
    moss = PALETTE["moss"]
    red = PALETTE["red"]
    mp = PALETTE["maple"]
    pnk = PALETTE["pink"]
    crm = PALETTE["cream"]
    kin = PALETTE["kinari"]
    soil = PALETTE["soil"]

    # 1. Ground contact shadow & low earthy crown mound (y=23..30)
    # Wide flat elliptical contact shadow under the low clump
    draw.ellipse([2, 24, 29, 30], fill=soil[0])
    draw.ellipse([5, 24, 26, 29], fill=soil[1])
    draw.ellipse([9, 23, 22, 28], fill=soil[2])

    # Helper to plot custom pixel lists cleanly
    px = img.load()

    def set_px(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = c

    def draw_leaf_poly(pts, fill_col, outline_col):
        draw.polygon(pts, fill=fill_col, outline=outline_col)

    # 2. Back-center/upper broad crinkled leaf (top plane visible, y=2..14, x=8..23)
    back_leaf = [
        (10, 12), (8, 8), (9, 5), (12, 3), (16, 2),
        (20, 3), (23, 5), (23, 9), (21, 12), (16, 14)
    ]
    draw_leaf_poly(back_leaf, fol[3], fol[0])
    # Crinkled wavy lobes & top-left lighting on back leaf
    draw.polygon([(10, 9), (10, 5), (13, 3), (16, 3), (18, 6), (15, 11)], fill=fol[4])
    draw.polygon([(11, 6), (13, 4), (16, 4), (15, 7)], fill=fol[5])
    # Shaded undulations (crinkles) on right half of back leaf
    draw.polygon([(17, 5), (21, 5), (22, 8), (19, 11)], fill=fol[2])
    draw.line([(12, 4), (10, 7)], fill=fol[5])
    draw.line([(19, 4), (21, 7)], fill=fol[3])
    # Wavy dark outline notches around margin for crinkled rhubarb leaf look
    for nx, ny in [(8, 6), (11, 2), (14, 2), (18, 2), (22, 4), (23, 7)]:
        set_px(nx, ny, fol[0])
    for hx, hy in [(10, 4), (15, 3), (12, 5)]:
        set_px(hx, hy, fol[6])

    # 3. Broad Left Fan Leaf (held flat in 3/4 view, x=1..13, y=8..21)
    left_leaf = [
        (11, 18), (6, 20), (2, 19), (1, 16), (1, 12),
        (3, 9), (7, 8), (11, 10), (13, 14)
    ]
    draw_leaf_poly(left_leaf, fol[3], fol[0])
    # Lit upper crinkled surface (top-left light)
    draw.polygon([(2, 15), (2, 12), (4, 9), (8, 9), (11, 12), (8, 16)], fill=fol[4])
    draw.polygon([(3, 13), (4, 10), (7, 10), (8, 13)], fill=fol[5])
    # Wavy leaf ruffles / folds along lower-front drooping rim
    draw.polygon([(2, 17), (5, 19), (9, 18), (11, 16), (6, 16)], fill=fol[2])
    draw.line([(2, 18), (5, 19), (8, 19)], fill=fol[1])
    # Crinkle highlights and deep pockets
    for hx, hy in [(3, 11), (5, 10), (4, 14), (6, 12)]:
        set_px(hx, hy, fol[6])
    for sx, sy in [(5, 15), (8, 14), (3, 16), (7, 17)]:
        set_px(sx, sy, fol[2])
    # Scalloped wavy outer edge pixels
    for ox, oy in [(1, 14), (2, 10), (5, 8), (9, 9), (1, 18), (4, 20), (8, 20)]:
        set_px(ox, oy, fol[0])

    # 4. Broad Right Fan Leaf (held flat in 3/4 view, x=18..30, y=8..22)
    right_leaf = [
        (19, 15), (20, 10), (24, 8), (28, 9), (30, 12),
        (30, 17), (28, 20), (24, 21), (20, 19)
    ]
    draw_leaf_poly(right_leaf, fol[2], fol[0])
    # Top plane lit from top-left, shaded toward bottom-right
    draw.polygon([(20, 14), (21, 10), (25, 9), (28, 11), (26, 15), (22, 16)], fill=fol[3])
    draw.polygon([(21, 12), (24, 9), (26, 11), (24, 13)], fill=fol[4])
    # Crinkled ridges & dark underside folds on right/bottom rim
    draw.polygon([(23, 17), (27, 16), (29, 18), (25, 20), (21, 19)], fill=fol[1])
    for hx, hy in [(22, 10), (24, 10), (22, 13), (26, 13)]:
        set_px(hx, hy, fol[5])
    for sx, sy in [(25, 14), (28, 14), (24, 18), (27, 19)]:
        set_px(sx, sy, fol[1])
    for ox, oy in [(22, 8), (26, 8), (30, 14), (29, 19), (26, 21), (22, 20)]:
        set_px(ox, oy, fol[0])

    # 5. Thick Crimson-Red & Pink Rhubarb Stalks fanning out from the low ground crown!
    # No trunk: 5 distinct thick stalks emerge directly from the ground crown (x=13..18, y=25..27)
    # and fan outward into the three big leaves (plus two secondary stalks visible in gaps),
    # with crisp dark crimson outlines (maple[0]) and bright pink-red ridges.

    # Back-left secondary stalk (peeking between left leaf and top leaf)
    back_l_stalk = [(14, 24), (13, 20), (11, 16), (10, 13)]
    for x, y in back_l_stalk:
        set_px(x - 1, y, mp[0])
        set_px(x, y, mp[3])
        set_px(x + 1, y, pnk[3])
        set_px(x + 2, y, mp[1])

    # Back-right secondary stalk (peeking between top leaf and right leaf)
    back_r_stalk = [(17, 24), (18, 20), (19, 16), (20, 13)]
    for x, y in back_r_stalk:
        set_px(x - 1, y, mp[0])
        set_px(x, y, mp[3])
        set_px(x + 1, y, mp[2])
        set_px(x + 2, y, mp[0])

    # Center-back main thick crimson stalk rising into the top fan leaf (y=24 down to y=9)
    for y in range(11, 25):
        # Slight curve from x=15..16
        cx = 15 if y < 18 else 16
        set_px(cx - 2, y, mp[0])       # dark crimson left outline
        set_px(cx - 1, y, pnk[4])      # bright pink-crimson lit left ridge
        set_px(cx, y, red[3])          # rich crimson center face
        set_px(cx + 1, y, mp[2])       # shaded crimson right side
        set_px(cx + 2, y, mp[0])       # dark crimson right outline
    # Stalk midrib tapering up into the top leaf blade (vein branching)
    set_px(15, 10, red[3])
    set_px(16, 10, mp[2])
    set_px(15, 9, pnk[3])
    set_px(15, 8, moss[4])
    set_px(16, 7, fol[5])
    set_px(14, 7, moss[4])
    set_px(17, 8, moss[3])

    # Front-Left thick crimson stalk fanning diagonally left from crown (14,26) -> left leaf (7,14)
    left_stalk_rows = [
        # (y, x_start_outline, pixels...)
        (25, 11, [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (24, 10, [mp[0], pnk[4], red[4], red[3], mp[1]]),
        (23, 9,  [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (22, 9,  [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (21, 8,  [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (20, 8,  [mp[0], pnk[4], red[3], mp[1], mp[0]]),
        (19, 7,  [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (18, 7,  [mp[0], pnk[3], red[3], mp[2], mp[0]]),
        (17, 6,  [mp[0], pnk[4], red[3], mp[1]]),
        (16, 6,  [mp[0], pnk[3], red[3], mp[0]]),
        (15, 5,  [fol[0], pnk[3], red[3], fol[1]]),
    ]
    for y, xs, cols in left_stalk_rows:
        for i, c in enumerate(cols):
            set_px(xs + i, y, c)
    # Pinkish-green main veins radiating onto left fan leaf
    for vx, vy, vc in [(5, 14, pnk[3]), (4, 13, moss[4]), (6, 13, moss[4]), (4, 12, fol[5]), (8, 15, moss[3])]:
        set_px(vx, vy, vc)

    # Front-Right thick crimson stalk fanning diagonally right from crown (18,26) -> right leaf (24,15)
    right_stalk_rows = [
        (25, 17, [mp[0], pnk[3], red[3], mp[2], mp[0]]),
        (24, 17, [mp[0], pnk[4], red[3], mp[2], mp[1], mp[0]]),
        (23, 18, [mp[0], pnk[3], red[3], mp[2], mp[1], mp[0]]),
        (22, 19, [mp[0], pnk[3], red[3], mp[2], mp[0]]),
        (21, 19, [mp[0], pnk[4], red[3], mp[2], mp[0]]),
        (20, 20, [mp[0], pnk[3], red[3], mp[2], mp[0]]),
        (19, 21, [mp[0], pnk[3], red[3], mp[1], mp[0]]),
        (18, 21, [mp[0], red[4], mp[3], mp[1], mp[0]]),
        (17, 22, [mp[0], red[3], mp[2], mp[0]]),
        (16, 22, [fol[0], red[3], mp[2], fol[0]]),
    ]
    for y, xs, cols in right_stalk_rows:
        for i, c in enumerate(cols):
            set_px(xs + i, y, c)
    # Pinkish-green veins radiating onto right fan leaf
    for vx, vy, vc in [(23, 15, red[3]), (24, 14, moss[3]), (25, 13, fol[4]), (26, 15, moss[3]), (23, 12, fol[4])]:
        set_px(vx, vy, vc)

    # 6. Small low front-side young leaf / curled shoot on far left & right base for grounded clump feel
    # Small low sprout leaf on left base (x=3..8, y=22..26)
    sprout_l = [
        ".04540",
        "045642",
        "024321",
        ".0110.",
    ]
    sprout_map = {
        "0": fol[0], "1": fol[1], "2": fol[2],
        "3": fol[3], "4": fol[4], "5": fol[5], "6": fol[6]
    }
    put_grid(img, 3, 22, sprout_l, sprout_map)
    # Tiny crimson petiole connecting left sprout to crown
    set_px(9, 25, red[3])
    set_px(10, 25, mp[2])
    set_px(9, 26, mp[0])

    # Small low sprout leaf on right base (x=23..28, y=22..26)
    sprout_r = [
        "04430.",
        "245420",
        "123210",
        ".0110.",
    ]
    put_grid(img, 23, 22, sprout_r, sprout_map)
    set_px(22, 25, mp[3])
    set_px(21, 25, mp[1])
    set_px(22, 26, mp[0])

    # 7. Rhubarb Crown & Pale Harvested Cut Stub in Front-Center (x=11..20, y=24..29)
    # Shows stalks converging into the crown and a prominent pale cream/pink cut stalk stub in front
    crown_cmap = {
        "m": mp[0],    # #2c1024 dark crimson outline
        "r": mp[2],    # #701c2c shaded crimson base
        "R": red[3],   # #b84434 bright red stalk base
        "p": pnk[3],   # #c47088 pink outer skin of cut stub
        "P": pnk[4],   # #e09aa8 lit pink rim
        "c": crm[4],   # #e4d6a8 pale cut flesh mid
        "C": crm[6],   # #faf3dc bright pale cut cross-section top
        "k": kin[2],   # #b8a49e shaded cut stub side
        "s": soil[0],  # #2a1a24 dark soil/crown shadow
        "S": soil[2],  # #604034 brown crown bract/sheath
        "b": soil[3],  # #7e5c44 papery crown scale highlight
    }
    crown_grid = [
        "..mRPmCCpm..",  # 24: bright pale top face of harvested cut stub (crescent/D-shape) in front of converging stalks
        ".mRrmCCCcpm.",  # 25: pale cut stub top plane + pink skin rim
        ".mSbmPppkrm.",  # 26: crimson/pink front face of cut stub + papery crown sheath
        "..sSbmmrmSs.",  # 27: earthy rhubarb crown & dark bracts at ground level
        "...ssSSSSss.",  # 28: crown rooted into soil shadow
    ]
    put_grid(img, 10, 24, crown_grid, crown_cmap)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-foxglove": (16, 32, draw_foxglove),
        "fa-garden-rhubarb": (32, 32, draw_rhubarb),
    }

    for sprite_id, (expected_w, expected_h, builder) in sprites.items():
        img = builder()
        if img.mode != "RGBA" or img.size != (expected_w, expected_h):
            raise ValueError(
                f"{sprite_id}: expected RGBA {(expected_w, expected_h)}, got {img.mode} {img.size}"
            )
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()