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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_trail_biscuit_ring_rack():
    """
    fa-trail-biscuit-ring-rack (32x32):
    Wooden rack made of one horizontal dowel on two posts (with trestle feet and
    low stretcher base in strict 3/4 top-down view), five golden baked ring biscuits
    threaded onto the horizontal dowel in a row like beads.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # 1. Opaque ground contact shadow
    rect(img, 1, 28, 6, 29, asphalt[0])
    rect(img, 2, 28, 5, 29, ink[0])
    rect(img, 26, 28, 30, 29, asphalt[0])
    rect(img, 27, 28, 29, 29, ink[0])
    rect(img, 6, 28, 25, 28, ink[0])
    rect(img, 7, 29, 24, 29, asphalt[0])

    # 2. Low connecting wooden stretcher rail between the two post feet (y=23..27)
    #    Leaves y=21..22 open air beneath the hanging ring biscuits (y=4..20)
    rect(img, 5, 23, 26, 27, wood[0])
    # Top plane of stretcher (y=24..25), darkened under the hanging biscuits
    rect(img, 5, 24, 26, 24, wood[4])
    rect(img, 7, 24, 23, 24, wood[2])
    rect(img, 5, 25, 26, 25, wood[3])
    rect(img, 7, 25, 23, 25, wood[2])
    # Front face of stretcher (y=26)
    rect(img, 5, 26, 26, 26, wood[1])
    rect(img, 5, 26, 7, 26, wood[2])

    # 3. Trestle feet (3/4 top-down: visible top plane y=23..24, front face y=25..27)
    # Left foot (x=1..5, y=22..28)
    rect(img, 1, 22, 5, 28, wood[0])
    rect(img, 2, 23, 4, 24, wood[4])
    px(img, 2, 23, wood[5])
    rect(img, 2, 25, 3, 27, wood[3])
    rect(img, 4, 25, 4, 27, wood[2])

    # Right foot (x=26..30, y=22..28)
    rect(img, 26, 22, 30, 28, wood[0])
    rect(img, 27, 23, 29, 24, wood[3])
    px(img, 27, 23, wood[4])
    rect(img, 27, 25, 28, 27, wood[2])
    rect(img, 29, 25, 29, 27, wood[1])

    # 4. Two vertical wooden posts (left x=1..3, right x=28..30, y=7..25)
    # Left post
    rect(img, 1, 7, 3, 25, wood[0])
    # Top plane of left post (y=8..9)
    px(img, 2, 8, wood[5])
    px(img, 2, 9, wood[4])
    # Front face of left post (y=10..25)
    rect(img, 2, 10, 2, 25, wood[4])
    px(img, 2, 16, wood[3])
    px(img, 2, 21, wood[3])
    rect(img, 3, 14, 3, 22, wood[1])
    rect(img, 3, 9, 3, 22, wood[0])

    # Right post
    rect(img, 28, 7, 30, 25, wood[0])
    # Top plane of right post (y=8..9)
    px(img, 29, 8, wood[4])
    px(img, 29, 9, wood[3])
    # Front face of right post (y=10..25)
    rect(img, 29, 10, 29, 25, wood[2])
    px(img, 29, 15, wood[3])
    px(img, 29, 20, wood[1])

    # 5. Horizontal wooden dowel running across both posts (x=0..31, y=10..13)
    # Left protruding peg tip (x=0) and mortise tenon face on left post (x=2)
    px(img, 0, 10, darkwood[0])
    px(img, 0, 11, wood[5])
    px(img, 0, 12, wood[3])
    px(img, 0, 13, darkwood[0])
    px(img, 2, 11, wood[5])
    px(img, 2, 12, wood[2])

    # Main dowel span between posts (x=4..27, y=10..13)
    rect(img, 4, 10, 27, 10, darkwood[0])
    rect(img, 4, 11, 27, 11, wood[5])
    rect(img, 4, 12, 27, 12, wood[3])
    rect(img, 4, 13, 27, 13, darkwood[0])
    # Slight post shadow on dowel ends
    px(img, 4, 11, wood[4])
    px(img, 27, 11, wood[4])

    # Right protruding peg tip (x=31) and tenon on right post (x=29)
    px(img, 31, 10, darkwood[0])
    px(img, 31, 11, wood[4])
    px(img, 31, 12, wood[2])
    px(img, 31, 13, darkwood[0])
    px(img, 29, 11, wood[4])
    px(img, 29, 12, wood[1])

    # 6. Five ring biscuits threaded onto the dowel in a row like beads (y=4..20)
    # Biscuits 1..4 (x0 = 5, 9, 13, 17; each 4px visible bead stride)
    biscuit_starts = [5, 9, 13, 17]
    for idx, x0 in enumerate(biscuit_starts):
        # Rounded top & bottom scalloped caps so all 5 biscuits count clearly at 1x
        px(img, x0 + 1, 4, floorwood[0])
        px(img, x0 + 2, 4, floorwood[0])
        px(img, x0 + 1, 20, floorwood[0])
        px(img, x0 + 2, 20, floorwood[0])

        # Left dark baked-crust outline (y=5..19)
        rect(img, x0, 5, x0, 19, floorwood[0])

        # Top-lit 3/4 arch of the thick ring biscuit (y=5..8)
        px(img, x0 + 1, 5, cream[5])
        px(img, x0 + 2, 5, cedar[5])
        px(img, x0 + 3, 5, floorwood[0])

        px(img, x0 + 1, 6, cream[4])
        px(img, x0 + 2, 6, cedar[5])
        px(img, x0 + 3, 6, floorwood[2])

        px(img, x0 + 1, 7, cedar[6])
        px(img, x0 + 2, 7, cedar[5])
        px(img, x0 + 3, 7, floorwood[2])

        px(img, x0 + 1, 8, cedar[6])
        px(img, x0 + 2, 8, cedar[4])
        px(img, x0 + 3, 8, floorwood[1])

        # Plump curved front face of ring biscuit (y=9..15)
        for y in range(9, 12):
            px(img, x0 + 1, y, cedar[5])
            px(img, x0 + 2, y, floorwood[4])
            px(img, x0 + 3, y, floorwood[2])
        for y in range(12, 15):
            px(img, x0 + 1, y, cedar[4])
            px(img, x0 + 2, y, floorwood[3])
            px(img, x0 + 3, y, floorwood[2])
        px(img, x0 + 1, 15, floorwood[4])
        px(img, x0 + 2, 15, floorwood[3])
        px(img, x0 + 3, 15, floorwood[1])

        # Shaded lower curve of ring biscuit (y=16..19)
        for y in range(16, 18):
            px(img, x0 + 1, y, floorwood[3])
            px(img, x0 + 2, y, floorwood[2])
            px(img, x0 + 3, y, floorwood[1])
        px(img, x0 + 1, 18, floorwood[2])
        px(img, x0 + 2, 18, floorwood[1])
        px(img, x0 + 3, 18, floorwood[1])

        px(img, x0 + 1, 19, floorwood[2])
        px(img, x0 + 2, 19, floorwood[1])
        px(img, x0 + 3, 19, floorwood[0])

        # Subtle baked flour flecks & rustic docking marks
        if idx % 2 == 0:
            px(img, x0 + 2, 6, cream[4])
            px(img, x0 + 2, 11, floorwood[3])
        else:
            px(img, x0 + 1, 7, cream[5])
            px(img, x0 + 2, 13, floorwood[2])

    # Biscuit 5 (x=21..26, y=4..20): rightmost ring biscuit in 3/4 view showing
    # its far arch looping behind the dowel and near arch passing in front of the dowel.
    # 6a. Far/right arch of Biscuit 5 (behind the emerging dowel)
    rect(img, 22, 4, 24, 4, floorwood[0])
    rect(img, 22, 20, 24, 20, floorwood[0])

    # Upper-right bridge & arch (y=5..9)
    px(img, 24, 5, cedar[5])
    px(img, 25, 5, floorwood[0])
    px(img, 24, 6, cedar[5])
    px(img, 25, 6, floorwood[3])
    px(img, 26, 6, floorwood[0])
    px(img, 24, 7, cedar[4])
    px(img, 25, 7, floorwood[3])
    px(img, 26, 7, floorwood[0])
    px(img, 24, 8, floorwood[3])
    px(img, 25, 8, floorwood[2])
    px(img, 26, 8, floorwood[0])
    px(img, 24, 9, floorwood[0])
    px(img, 25, 9, floorwood[2])
    px(img, 26, 9, floorwood[0])

    # Lower-right arch & bridge looping beneath dowel (y=14..19)
    px(img, 24, 14, cedar[4])  # top-left light catching inner lower rim of torus
    px(img, 25, 14, floorwood[2])
    px(img, 26, 14, floorwood[0])
    px(img, 24, 15, floorwood[3])
    px(img, 25, 15, floorwood[2])
    px(img, 26, 15, floorwood[0])
    px(img, 24, 16, floorwood[3])
    px(img, 25, 16, floorwood[2])
    px(img, 26, 16, floorwood[0])
    px(img, 24, 17, floorwood[2])
    px(img, 25, 17, floorwood[1])
    px(img, 26, 17, floorwood[0])
    px(img, 24, 18, floorwood[2])
    px(img, 25, 18, floorwood[1])
    px(img, 26, 18, floorwood[0])
    px(img, 24, 19, floorwood[1])
    px(img, 25, 19, floorwood[0])

    # 6b. Dowel emerging cleanly through Biscuit 5's center hole (x=24..27, y=10..13)
    rect(img, 24, 10, 27, 10, darkwood[0])
    px(img, 24, 11, wood[3])
    rect(img, 25, 11, 27, 11, wood[5])
    px(img, 27, 11, wood[4])
    px(img, 24, 12, wood[2])
    rect(img, 25, 12, 27, 12, wood[3])
    rect(img, 24, 13, 27, 13, darkwood[0])

    # 6c. Near/left arch of Biscuit 5 passing in front of the dowel (x=21..23, y=5..19)
    rect(img, 21, 5, 21, 19, floorwood[0])

    px(img, 22, 5, cream[5])
    px(img, 23, 5, cedar[5])
    px(img, 22, 6, cream[4])
    px(img, 23, 6, cedar[5])
    px(img, 22, 7, cedar[6])
    px(img, 23, 7, cedar[4])
    px(img, 22, 8, cedar[6])
    px(img, 23, 8, cedar[4])
    px(img, 22, 9, cedar[5])
    px(img, 23, 9, floorwood[3])

    px(img, 22, 10, cedar[5])
    px(img, 23, 10, floorwood[2])
    px(img, 22, 11, cedar[5])
    px(img, 23, 11, floorwood[0])
    px(img, 22, 12, cedar[4])
    px(img, 23, 12, floorwood[0])
    px(img, 22, 13, cedar[4])
    px(img, 23, 13, floorwood[1])

    px(img, 22, 14, cedar[4])
    px(img, 23, 14, floorwood[3])
    px(img, 22, 15, floorwood[4])
    px(img, 23, 15, floorwood[3])
    px(img, 22, 16, floorwood[3])
    px(img, 23, 16, floorwood[2])
    px(img, 22, 17, floorwood[3])
    px(img, 23, 17, floorwood[2])
    px(img, 22, 18, floorwood[2])
    px(img, 23, 18, floorwood[1])
    px(img, 22, 19, floorwood[2])
    px(img, 23, 19, floorwood[1])

    return img


def draw_split_log(img, x0, y0, x1, cut_left=True, split_up=True, bark_ramp="darkwood"):
    """Helper to draw one stacked split firewood log inside the open log box top."""
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    bark = darkwood if bark_ramp == "darkwood" else cha
    b_hi = bark[4]
    b_mid = bark[3]
    b_lo = bark[2]
    outline = darkwood[0]

    # 4px tall log slice (y0..y0+3)
    rect(img, x0, y0, x1, y0 + 3, outline)

    if split_up:
        # Pale axe-split heartwood plane on top + bark underside
        rect(img, x0 + 1, y0 + 1, x1 - 1, y0 + 1, cream[4])
        rect(img, x0 + 2, y0 + 1, max(x0 + 2, x1 - 3), y0 + 1, cream[5])
        rect(img, x0 + 1, y0 + 2, x1 - 1, y0 + 2, cedar[5])
        # Subtle wood grain streak
        mid_x = (x0 + x1) // 2
        if x0 + 1 < mid_x < x1 - 1:
            px(img, mid_x, y0 + 2, cedar[4])
        # Bark edge along bottom lip
        rect(img, x0 + 1, y0 + 3, x1 - 1, y0 + 3, b_lo)
    else:
        # Rough rounded bark exterior facing up
        rect(img, x0 + 1, y0 + 1, x1 - 1, y0 + 1, b_hi)
        rect(img, x0 + 1, y0 + 2, x1 - 1, y0 + 2, b_mid)
        for bx in range(x0 + 2, x1 - 1, 3):
            px(img, bx, y0 + 1, b_mid)
            px(img, bx, y0 + 2, b_lo)

    # Wedge / semicircular cut end-grain face
    if cut_left and (x1 - x0) >= 5:
        px(img, x0 + 1, y0 + 1, cream[6])
        px(img, x0 + 2, y0 + 1, cream[5])
        px(img, x0 + 1, y0 + 2, cream[4])
        px(img, x0 + 2, y0 + 2, cedar[5])
        px(img, x0 + 3, y0 + 1, outline)
        px(img, x0 + 3, y0 + 2, darkwood[2])
    elif (not cut_left) and (x1 - x0) >= 5:
        px(img, x1 - 2, y0 + 1, cream[5])
        px(img, x1 - 1, y0 + 1, cream[4])
        px(img, x1 - 2, y0 + 2, cedar[5])
        px(img, x1 - 1, y0 + 2, cedar[4])
        px(img, x1 - 3, y0 + 1, outline)
        px(img, x1 - 3, y0 + 2, darkwood[2])


def draw_lodge_horn_shaped_log_bin():
    """
    fa-lodge-horn-shaped-log-bin (48x32):
    Plain rectangular wooden log box on short feet in strict 3/4 top-down view,
    its front panel carved with a small hunting horn emblem, split logs stacked
    inside visible from above.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]

    # 1. Ground contact shadow under short feet and elevated box apron (y=27..30)
    rect(img, 2, 29, 10, 30, asphalt[0])
    rect(img, 3, 30, 9, 30, ink[0])
    rect(img, 37, 29, 45, 30, asphalt[0])
    rect(img, 38, 30, 44, 30, ink[0])
    rect(img, 45, 28, 45, 29, asphalt[0])
    # Shadow in the recessed clearance gap beneath the elevated wooden box
    rect(img, 10, 27, 37, 28, ink[0])
    rect(img, 10, 29, 37, 29, asphalt[0])

    # 2. Top plane of open rectangular wooden log box (x=3..44, y=5..13)
    rect(img, 3, 5, 44, 13, wood[0])
    # Back plank top edge (y=6)
    rect(img, 4, 6, 43, 6, wood[5])
    rect(img, 4, 6, 22, 6, wood[6])
    # Left side wall top edge (x=4..5, y=6..12)
    rect(img, 4, 6, 5, 12, wood[5])
    rect(img, 4, 6, 4, 10, wood[6])
    # Right side wall top edge (x=42..43, y=6..12)
    rect(img, 42, 6, 43, 12, wood[4])
    rect(img, 43, 7, 43, 12, wood[3])
    # Deep dark interior cavity (x=7..40, y=7..12)
    rect(img, 7, 7, 40, 12, darkwood[0])

    # 3. Stacked split firewood logs inside visible from above (drawn back-to-front)
    # Back row peeking slightly above the back rim (y=4..7)
    draw_split_log(img, 8, 4, 19, cut_left=True, split_up=True, bark_ramp="darkwood")
    draw_split_log(img, 19, 4, 30, cut_left=True, split_up=False, bark_ramp="cha")
    draw_split_log(img, 29, 4, 39, cut_left=False, split_up=True, bark_ramp="darkwood")

    # Middle row (y=6..9)
    draw_split_log(img, 7, 6, 17, cut_left=False, split_up=False, bark_ramp="cha")
    draw_split_log(img, 16, 6, 28, cut_left=True, split_up=True, bark_ramp="darkwood")
    draw_split_log(img, 28, 6, 40, cut_left=True, split_up=False, bark_ramp="darkwood")

    # Front row nestled behind front wall lip (y=8..11)
    draw_split_log(img, 7, 8, 19, cut_left=True, split_up=True, bark_ramp="darkwood")
    draw_split_log(img, 19, 8, 30, cut_left=False, split_up=False, bark_ramp="darkwood")
    draw_split_log(img, 30, 8, 40, cut_left=True, split_up=True, bark_ramp="cha")

    # Clean side inner rim outlines and front wall top rim occluding the front logs
    rect(img, 6, 7, 6, 12, wood[0])
    rect(img, 41, 7, 41, 12, wood[0])
    rect(img, 3, 12, 44, 12, wood[0])
    rect(img, 4, 13, 43, 13, wood[5])
    rect(img, 4, 13, 27, 13, wood[6])
    px(img, 3, 13, wood[0])
    px(img, 44, 13, wood[0])

    # 4. Front face of wooden log box (x=3..44, y=14..26) & short feet (y=26..29)
    rect(img, 3, 14, 44, 26, wood[0])

    # Left corner post (x=3..6)
    rect(img, 4, 14, 4, 25, wood[5])
    rect(img, 5, 14, 5, 25, wood[4])
    rect(img, 6, 14, 6, 25, wood[1])

    # Right corner post (x=41..44)
    rect(img, 41, 14, 41, 25, wood[1])
    rect(img, 42, 14, 42, 25, wood[3])
    rect(img, 43, 14, 43, 25, wood[2])

    # Short sturdy wooden feet at left (x=3..9) and right (x=38..44)
    rect(img, 3, 26, 9, 29, wood[0])
    rect(img, 4, 27, 5, 28, wood[4])
    rect(img, 6, 27, 7, 28, wood[3])
    rect(img, 8, 27, 8, 28, wood[2])

    rect(img, 38, 26, 44, 29, wood[0])
    rect(img, 39, 27, 40, 28, wood[3])
    rect(img, 41, 27, 42, 28, wood[2])
    rect(img, 43, 27, 43, 28, wood[1])

    # Front horizontal plank panel (x=7..40, y=14..25)
    rect(img, 7, 14, 40, 14, wood[1])  # overhang shadow under front top lip
    rect(img, 7, 15, 40, 19, wood[3])
    rect(img, 7, 15, 13, 16, wood[4])
    rect(img, 8, 18, 12, 18, wood[4])
    rect(img, 35, 17, 40, 19, wood[2])

    # Plank seam at y=20
    rect(img, 7, 20, 40, 20, wood[1])
    rect(img, 7, 21, 40, 24, wood[3])
    rect(img, 7, 21, 13, 21, wood[4])
    rect(img, 34, 22, 40, 24, wood[2])

    # Sturdy bottom frame rail (y=25)
    rect(img, 4, 25, 43, 25, wood[2])
    rect(img, 4, 25, 20, 25, wood[3])

    # Small wrought-iron corner studs on posts for lodge detail
    for sx, sy in [(4, 15), (4, 23), (42, 15), (42, 23)]:
        px(img, sx, sy, steel[4])
        px(img, sx + 1, sy, steel[2])
        px(img, sx, sy + 1, steel[1])
        px(img, sx + 1, sy + 1, steel[0])

    # 5. Recessed carved cartouche & small hunting horn emblem on front panel
    # Chamfered recessed plaque (x=14..33, y=15..24)
    rect(img, 15, 15, 32, 24, wood[1])
    rect(img, 14, 16, 33, 23, wood[1])
    # Top and left recessed shadow bevel
    rect(img, 15, 15, 32, 15, wood[0])
    rect(img, 14, 16, 14, 23, wood[0])
    px(img, 15, 16, wood[0])
    # Bottom and right carved bevel catching top-left light
    rect(img, 15, 24, 32, 24, wood[4])
    rect(img, 33, 16, 33, 23, wood[4])
    px(img, 32, 23, wood[3])
    # Subtle wood grain in lower-right recess
    rect(img, 26, 22, 31, 23, wood[2])

    # Relief-carved small hunting horn emblem (coiled post-horn, x=16..31, y=16..23)
    # Mouthpiece cup (x=16) & narrow leadpipe (x=17..19)
    px(img, 16, 17, cedar[6])
    px(img, 16, 18, cedar[4])
    px(img, 17, 18, cedar[5])
    px(img, 18, 18, cedar[5])
    px(img, 19, 18, cedar[5])
    rect(img, 16, 19, 19, 19, wood[0])

    # Central circular coil loop (x=20..25, y=16..21) with hollow center (x=21..24, y=17..19)
    px(img, 21, 16, cedar[6])
    px(img, 22, 16, cedar[6])
    px(img, 23, 16, cedar[5])
    px(img, 24, 16, cedar[5])

    px(img, 20, 17, cedar[6])
    px(img, 20, 18, cedar[5])
    px(img, 20, 19, cedar[4])

    px(img, 25, 17, cedar[5])
    px(img, 25, 18, cedar[4])
    px(img, 25, 19, cedar[4])

    rect(img, 21, 17, 24, 19, wood[0])

    # Lower horn tube sweeping from loop into flared bell (y=20..21)
    px(img, 21, 20, cedar[5])
    px(img, 24, 20, cedar[5])
    px(img, 25, 20, cedar[5])
    px(img, 26, 20, cedar[6])  # carved ferrule ring
    px(img, 27, 20, cedar[5])
    px(img, 28, 20, cedar[5])

    rect(img, 22, 21, 28, 21, cedar[4])
    px(img, 22, 21, cedar[3])
    px(img, 26, 21, cedar[5])  # carved ferrule ring
    rect(img, 22, 22, 28, 22, wood[0])

    # Flared bell on right (x=28..31, y=17..23) with dark hollow bell opening
    px(img, 28, 19, cedar[5])
    px(img, 28, 20, cedar[5])
    px(img, 28, 21, cedar[3])

    px(img, 29, 18, cedar[6])
    px(img, 29, 19, cedar[5])
    px(img, 29, 20, cedar[5])
    px(img, 29, 21, cedar[4])
    px(img, 29, 22, cedar[3])

    px(img, 30, 17, cedar[6])
    px(img, 30, 18, cedar[6])
    px(img, 30, 19, cedar[5])
    px(img, 30, 20, cedar[5])
    px(img, 30, 21, cedar[4])
    px(img, 30, 22, cedar[4])
    px(img, 30, 23, cedar[3])

    px(img, 31, 17, cedar[5])
    rect(img, 31, 18, 31, 22, wood[0])
    px(img, 31, 23, cedar[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Output directory required as sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trail-biscuit-ring-rack", (32, 32), draw_trail_biscuit_ring_rack()),
        ("fa-lodge-horn-shaped-log-bin", (48, 32), draw_lodge_horn_shaped_log_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()