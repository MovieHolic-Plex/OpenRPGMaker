import sys
import os
import math
import random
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}

def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)

def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)

def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, col)


def draw_giants_belt_roll():
    """
    fa-giants-belt-roll (32x16):
    A handspan-thick brown leather belt lies in a loose upright coil,
    its broad free end passing through a square iron buckle on the ground.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["wood"]       # 0..6 leather ramp
    ST = PAL["steel"]     # 0..6 iron buckle ramp
    SH = PAL["asphalt"]   # contact shadow

    # Soft opaque contact shadow under upright coil & buckle/free strap
    hline(img, 2, 17, 14, SH[1])
    hline(img, 3, 16, 15, SH[0])
    hline(img, 16, 30, 14, SH[1])
    hline(img, 18, 29, 15, SH[0])
    hline(img, 1, 2, 13, SH[1])

    # --- UPRIGHT LOOSE COIL (left: x=1..18, y=1..14) ---
    # 3/4 top-down: oval top plane (y=1..7) showing concentric coiled leather edges + dark gaps,
    # above a broad upright front cylinder face (y=7..14) showing handspan-thick belt height,
    # stitching, punch holes, and vertical curvature shading.

    # Back/outer top outline of the coil
    hline(img, 5, 14, 1, W[0])
    hline(img, 3, 16, 2, W[0])
    hline(img, 2, 17, 3, W[0])
    rect(img, 1, 4, 18, 7, W[0])

    # Outer loop top thickness (cut leather edge facing upward, lit top-left)
    hline(img, 5, 11, 2, W[5])
    hline(img, 12, 14, 2, W[4])
    px(img, 6, 2, W[6])
    px(img, 7, 2, W[6])

    # Left & right outer top rim
    hline(img, 3, 4, 3, W[5])
    px(img, 2, 4, W[5])
    px(img, 2, 5, W[4])
    px(img, 2, 6, W[3])
    hline(img, 15, 16, 3, W[4])
    px(img, 17, 4, W[3])
    px(img, 17, 5, W[2])
    px(img, 17, 6, W[2])

    # Loose gap dark channel between outer turn and inner turn
    hline(img, 5, 14, 3, W[0])
    px(img, 4, 4, W[0])
    px(img, 15, 4, W[0])
    px(img, 3, 5, W[0])
    px(img, 16, 5, W[0])
    hline(img, 4, 15, 7, W[0])

    # Inner spiral loop top edge (second turn inside loose coil)
    hline(img, 6, 13, 4, W[5])
    px(img, 7, 4, W[6])
    px(img, 8, 4, W[6])
    px(img, 13, 4, W[4])
    px(img, 14, 4, W[3])
    px(img, 5, 5, W[5])
    px(img, 14, 5, W[3])

    # Central hollow core of loose coil (showing shaded interior back wall of leather)
    hline(img, 6, 13, 5, W[1])
    px(img, 7, 5, W[2])
    px(img, 8, 5, W[2])
    px(img, 6, 5, W[0])
    px(img, 13, 5, W[0])

    # Front rim of inner turn & outer turn on top plane (y=6..7)
    hline(img, 6, 13, 6, W[4])
    hline(img, 7, 10, 6, W[5])
    px(img, 4, 6, W[4])
    px(img, 5, 6, W[0])
    px(img, 14, 6, W[0])
    px(img, 15, 6, W[3])

    # Front lip of outer belt wrap (y=7..8: bright top-edge highlight of front strap)
    hline(img, 3, 16, 7, W[5])
    hline(img, 5, 11, 7, W[6])
    hline(img, 14, 16, 7, W[4])
    px(img, 2, 7, W[4])
    px(img, 17, 7, W[2])

    # Front vertical face of upright handspan-thick belt coil (y=8..13)
    # Cylindrical shading left-to-right: W[3] -> W[5] -> W[4] -> W[3] -> W[2] -> W[1]
    for y in range(8, 14):
        px(img, 1, y, W[0])
        px(img, 2, y, W[3] if y < 12 else W[2])
        px(img, 3, y, W[4] if y < 12 else W[3])
        hline(img, 4, 8, y, W[5] if y < 11 else W[4])
        hline(img, 9, 12, y, W[4] if y < 12 else W[3])
        hline(img, 13, 15, y, W[3] if y < 12 else W[2])
        px(img, 16, y, W[2] if y < 12 else W[1])
        px(img, 17, y, W[1])
        px(img, 18, y, W[0])

    # Curved bottom outline of upright coil
    px(img, 1, 13, (0, 0, 0, 0))
    px(img, 18, 13, (0, 0, 0, 0))
    px(img, 2, 13, W[0])
    px(img, 17, 13, W[0])
    hline(img, 3, 16, 14, W[0])
    hline(img, 4, 15, 13, W[2])
    hline(img, 5, 10, 13, W[3])

    # Visible overlap seam where inner coil tucks behind outer wrap on left/front
    vline(img, 14, 8, 12, W[1])
    vline(img, 13, 8, 12, W[4])

    # Top & bottom saddle-stitching + giant belt punch holes on front face
    for sx in (4, 6, 8, 10, 12):
        px(img, sx, 8, W[6])
        px(img, sx, 12, W[3])
    # Two heavy punch holes along belt center line
    px(img, 6, 10, W[1])
    px(img, 7, 10, W[2])
    px(img, 10, 10, W[1])
    px(img, 11, 10, W[2])

    # --- TAIL EMERGING FROM COIL BASE TOWARD BUCKLE (x=15..30, y=7..14) ---
    # Broad leather strap curves down-right out of the bottom/front of coil, laying flat-ish
    # on the ground and passing straight through a heavy square iron buckle at x=20..26.

    # Strap section before buckle (x=16..21, y=8..13)
    hline(img, 16, 21, 8, W[0])
    hline(img, 16, 20, 9, W[5])
    px(img, 17, 9, W[6])
    hline(img, 16, 20, 10, W[4])
    hline(img, 16, 20, 11, W[4])
    # Thickness front edge of flat strap before buckle
    hline(img, 16, 20, 12, W[2])
    hline(img, 17, 20, 13, W[0])
    # Punch hole on strap near buckle
    px(img, 18, 10, W[1])

    # --- SQUARE IRON BUCKLE ON THE GROUND (x=19..26, y=7..14) ---
    # 3/4 perspective square frame: thick iron bars with top face (ST[5..6]) and dark front edge (ST[1..2]),
    # outlined in ST[0]. The broad leather strap passes OVER the left bar, UNDER the right bar, with an iron prong!
    # Outer buckle outline
    hline(img, 20, 25, 7, ST[0])
    hline(img, 20, 26, 14, ST[0])
    vline(img, 19, 8, 12, ST[0])
    vline(img, 26, 8, 13, ST[0])
    px(img, 20, 13, ST[0])

    # Top bar of square iron buckle (y=8..9)
    hline(img, 20, 25, 8, ST[5])
    px(img, 21, 8, ST[6])
    px(img, 22, 8, ST[6])
    hline(img, 21, 25, 9, ST[2])

    # Left bar of iron buckle (x=20, y=8..12)
    px(img, 20, 9, ST[5])
    px(img, 20, 10, ST[4])
    px(img, 20, 11, ST[4])
    px(img, 20, 12, ST[2])

    # Belt leather inside the buckle window & passing through (x=21..24, y=9..12)
    hline(img, 21, 24, 9, W[4])
    hline(img, 21, 24, 10, W[5])
    hline(img, 21, 24, 11, W[4])
    hline(img, 21, 24, 12, W[2])

    # Iron buckle tongue / prong resting across center into a belt hole
    hline(img, 20, 23, 10, ST[6])
    px(img, 23, 10, ST[5])
    px(img, 23, 11, W[0])  # hole where prong engages

    # Right bar of square iron buckle (passes OVER the emerging leather free end! x=24..25, y=8..13)
    vline(img, 24, 9, 12, ST[1])   # inner shadow edge
    vline(img, 25, 8, 12, ST[5])   # top plane of right iron bar
    px(img, 25, 8, ST[6])
    px(img, 25, 9, ST[6])
    px(img, 25, 13, ST[2])         # front thickness of right iron bar

    # Bottom bar of square iron buckle (y=12..13, x=20..25)
    hline(img, 21, 25, 12, ST[5])
    px(img, 21, 12, ST[6])
    hline(img, 21, 25, 13, ST[2])

    # --- BROAD FREE END OF BELT EMERGING PAST BUCKLE (x=26..30, y=8..13) ---
    # Emerges from under the right buckle bar and rests on ground with blunt tapered leather tip
    hline(img, 27, 29, 8, W[0])
    px(img, 30, 9, W[0])
    px(img, 30, 10, W[0])
    px(img, 30, 11, W[0])
    px(img, 30, 12, W[0])
    hline(img, 27, 29, 13, W[0])

    # Top plane of broad free end
    hline(img, 26, 29, 9, W[5])
    px(img, 27, 9, W[6])
    hline(img, 26, 29, 10, W[5])
    hline(img, 26, 29, 11, W[4])
    # Shadow right next to iron bar
    vline(img, 26, 9, 11, W[3])
    # Punch hole on free tip
    px(img, 28, 10, W[1])
    # Front thickness edge of broad leather tip (3/4 depth)
    hline(img, 26, 29, 12, W[2])
    px(img, 26, 12, W[1])

    return img


def draw_cave_chalk_shelf():
    """
    fa-cave-chalk-shelf (32x16):
    A low chalk boulder has three rounded white lips overhanging one another,
    with deep gray undercuts visible across its front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    WH = PAL["white"]      # 0:#6e6a84, 1:#9490a4, 2:#b4b0be, 3:#d0ccd4, 4:#e4e0e2, 5:#f2eeea, 6:#fcfaf4
    PV = PAL["pavement"]   # 0:#2a2640, 1:#403a56, 2:#5a546c, 3:#767084, 4:#948e98 (deep gray undercuts & outline)
    AS = PAL["asphalt"]    # contact shadow

    # Contact shadow along cave floor under the lowest overhanging lip
    hline(img, 2, 29, 14, AS[1])
    hline(img, 4, 27, 15, AS[0])
    px(img, 1, 13, AS[1])
    px(img, 30, 13, AS[1])

    # Layout:
    # A wide low chalk boulder (x=1..30, y=1..14) in strict 3/4 top-down view.
    # Three rounded white terraced lips cascade & overhang one another:
    #   1) Upper/top-left-to-center shelf lip (highest terrace: top plane y=2..5, rounded overhanging rim y=5..6, deep gray undercut y=6..7)
    #   2) Middle-right & broad sweeping middle lip (overhung by Lip 1, overhanging Lip 3: top plane y=5..8, rounded white lip y=8..9, deep gray undercut y=9..11)
    #   3) Lower wide front-left/center-right shelf lip (overhung by Lip 2, overhanging base undercut: top plane y=8..10, bright rounded lip y=10..11, deep gray undercut y=11..13 above floor)
    # Let's make all three overhanging rounded lips super legible, distinct, overlapping like terraced flowstone/chalk shelves!

    # First fill outer boulder silhouette outline in PV[0] (darkest gray-stone ramp)
    # Top silhouette
    hline(img, 6, 22, 1, PV[0])
    hline(img, 4, 26, 2, PV[0])
    hline(img, 2, 28, 3, PV[0])
    rect(img, 1, 4, 30, 12, PV[0])
    hline(img, 2, 29, 13, PV[0])
    hline(img, 5, 26, 14, PV[0])

    # --- TIER 3 (LOWEST BASE & FRONT SHELF, spans x=2..29, y=8..13) ---
    # Deep gray base undercut right above cave floor (y=12..13)
    hline(img, 3, 28, 12, PV[1])
    hline(img, 6, 25, 13, PV[1])
    hline(img, 8, 22, 12, PV[0])   # deepest shadow pocket under Tier 3 lip
    px(img, 5, 12, PV[2])
    px(img, 26, 12, PV[2])

    # Tier 3 Rounded White Overhanging Lip (left-to-right broad lower shelf: x=2..28, y=9..11)
    # Top shelf plane of Tier 3 (visible especially on left x=2..11 and right x=20..28, and center terrace)
    hline(img, 2, 28, 9, WH[4])
    hline(img, 3, 27, 10, WH[5])
    # Rounded bright white overhanging lip edge of Tier 3
    hline(img, 4, 15, 10, WH[6])
    hline(img, 16, 25, 10, WH[5])
    hline(img, 3, 27, 11, WH[3])
    hline(img, 5, 16, 11, WH[4])
    hline(img, 24, 28, 11, WH[2])
    px(img, 2, 10, WH[3])
    px(img, 28, 10, WH[2])
    px(img, 29, 10, WH[1])
    px(img, 29, 11, PV[2])

    # --- TIER 2 (MIDDLE OVERHANGING CHALK LIP, spans x=3..29, y=4..10) ---
    # Deep gray undercut shadow beneath Tier 2 lip (carving deeply across y=8..9, overhanging Tier 3!)
    hline(img, 5, 27, 8, PV[2])
    hline(img, 7, 25, 8, PV[1])
    hline(img, 9, 23, 9, PV[1])
    hline(img, 11, 21, 8, PV[0])   # deep dark cavern undercut under middle lip
    hline(img, 13, 19, 9, PV[0])
    # Soft gray chalk transition below undercut onto Tier 3 top plane
    hline(img, 6, 10, 9, WH[1])
    hline(img, 22, 26, 9, WH[1])

    # Tier 2 Rounded White Lip & Top Plane (y=4..7, curving down to y=8 at center lobe)
    hline(img, 3, 28, 5, WH[4])
    hline(img, 3, 28, 6, WH[5])
    # Rounded front lip of Tier 2 (scalloped double-curve overhanging Tier 3)
    hline(img, 5, 26, 7, WH[5])
    hline(img, 6, 17, 7, WH[6])    # bright lit white lip
    hline(img, 11, 21, 7, WH[6])
    # Center-right bulge of Tier 2 lip hangs down 1px lower for organic rounded overhang
    hline(img, 12, 20, 8, WH[4])
    hline(img, 13, 18, 8, WH[5])
    hline(img, 12, 20, 9, PV[1])   # push undercut 1px lower under the center bulge
    hline(img, 14, 18, 9, PV[0])
    # Left & right rounded ends of Tier 2 lip
    px(img, 2, 6, WH[3])
    px(img, 2, 7, WH[2])
    px(img, 3, 7, WH[3])
    px(img, 4, 7, WH[4])
    px(img, 27, 6, WH[3])
    px(img, 28, 6, WH[2])
    px(img, 29, 6, WH[1])
    px(img, 27, 7, WH[2])
    px(img, 28, 7, PV[3])

    # --- TIER 1 (UPPER/TOP ROUNDED CHALK LIP, spans x=4..25, y=2..6) ---
    # Deep gray undercut beneath Tier 1 lip (across y=5..6, casting shadow onto Tier 2's top shelf!)
    hline(img, 6, 23, 5, PV[1])
    hline(img, 8, 20, 5, PV[0])    # deep gray undercut pocket under top lip
    hline(img, 9, 21, 6, PV[2])
    hline(img, 11, 18, 6, PV[1])
    px(img, 5, 5, PV[2])
    px(img, 24, 5, PV[2])

    # Tier 1 Top Plane (3/4 top-down flat chalk boulder crown, y=2..4, ~30% height)
    hline(img, 6, 22, 2, WH[5])
    hline(img, 7, 17, 2, WH[6])    # top-left bright chalk surface
    hline(img, 23, 25, 2, WH[4])
    hline(img, 4, 26, 3, WH[5])
    hline(img, 5, 19, 3, WH[6])
    hline(img, 23, 27, 3, WH[4])
    # Subtle chalk pit / texture on flat top plane
    px(img, 11, 2, WH[4])
    px(img, 12, 2, WH[4])
    px(img, 18, 3, WH[4])
    px(img, 21, 3, WH[3])

    # Tier 1 Rounded White Overhanging Lip (y=4, dipping to y=5 on left-center lobe)
    hline(img, 5, 23, 4, WH[6])
    hline(img, 20, 24, 4, WH[5])
    px(img, 4, 4, WH[4])
    px(img, 25, 4, WH[3])
    # Rounded lobe overhang on Tier 1 (x=8..16)
    hline(img, 8, 16, 4, WH[6])
    hline(img, 9, 15, 5, WH[4])
    hline(img, 10, 14, 5, WH[5])
    # Shift Tier 1 undercut down 1px directly under that rounded lobe!
    hline(img, 9, 15, 6, PV[0])
    hline(img, 8, 16, 6, PV[1])
    px(img, 10, 6, PV[0])
    px(img, 13, 6, PV[0])

    # Right & left boulder shoulder shading so all 3 lips integrate into one cohesive chalk boulder
    px(img, 2, 4, WH[4])
    px(img, 3, 4, WH[5])
    px(img, 2, 5, WH[3])
    px(img, 2, 8, WH[2])
    px(img, 2, 9, WH[3])
    px(img, 2, 11, PV[2])

    px(img, 28, 4, WH[3])
    px(img, 29, 5, WH[2])
    px(img, 29, 7, PV[3])
    px(img, 29, 8, WH[2])
    px(img, 29, 9, WH[2])

    # Vertical/diagonal chalk striations & teeth inside the deep gray undercuts for crisp cave texture
    px(img, 7, 8, PV[2])
    px(img, 15, 9, PV[1])
    px(img, 22, 8, PV[2])
    px(img, 11, 12, PV[1])
    px(img, 18, 12, PV[1])

    return img


def draw_fallen_torch_quiver():
    """
    fa-fallen-torch-quiver (32x16):
    A broad leather carrier lies on its side with three unlit pitch torches
    jutting from the open end, their fat wrapped heads splayed across the floor.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CH = PAL["cha"]        # 0..7 rich warm leather carrier ramp
    WD = PAL["cedar"]      # 0..6 wooden torch shafts
    PT = PAL["kuro"]       # 0..7 dark unlit pitch-soaked wrapped heads
    ST = PAL["straw"]      # 0..5 twine/cord binding around pitch heads & carrier strap
    SH = PAL["asphalt"]    # contact shadow

    # Contact shadow under fallen leather quiver (left x=1..18) and splayed torch heads (right x=18..30)
    hline(img, 2, 18, 13, SH[1])
    hline(img, 3, 16, 14, SH[0])
    hline(img, 18, 25, 14, SH[1])
    hline(img, 23, 29, 15, SH[0])
    hline(img, 25, 30, 10, SH[1])
    hline(img, 23, 28, 6, SH[1])

    # --- BROAD LEATHER CARRIER LYING ON ITS SIDE (left: x=1..17, y=3..13) ---
    # 3/4 top-down cylinder/quiver lying slightly angled:
    # Closed base end on far left (x=1..3), broad cylindrical leather body (x=3..16),
    # thick reinforced leather collar & dark open mouth facing right (x=14..17, y=3..12)
    # from which 3 wooden shafts jut out at splayed angles!

    # Outer outline of leather quiver body (CH[0])
    hline(img, 3, 15, 3, CH[0])
    hline(img, 2, 16, 4, CH[0])
    rect(img, 1, 5, 17, 11, CH[0])
    hline(img, 2, 16, 12, CH[0])
    hline(img, 4, 15, 13, CH[0])

    # Top plane of broad leather quiver (y=4..6, ~35% of quiver height, lit from top-left)
    hline(img, 3, 14, 4, CH[5])
    hline(img, 4, 11, 4, CH[6])
    hline(img, 2, 14, 5, CH[6])
    hline(img, 5, 10, 5, CH[7])   # specular leather sheen on top ridge
    hline(img, 2, 14, 6, CH[5])

    # Front curved side of broad leather quiver (y=7..12, shaded downward)
    hline(img, 2, 14, 7, CH[4])
    hline(img, 2, 14, 8, CH[4])
    hline(img, 2, 14, 9, CH[3])
    hline(img, 2, 14, 10, CH[2])
    hline(img, 3, 14, 11, CH[1])
    hline(img, 4, 14, 12, CH[1])

    # Rounded stitched leather bottom cap on left end (x=2..3)
    vline(img, 2, 5, 10, CH[3])
    px(img, 2, 5, CH[5])
    px(img, 2, 6, CH[4])
    vline(img, 3, 4, 11, CH[2])
    px(img, 3, 5, CH[5])

    # Decorative / structural buckled leather bands & carry-strap around quiver body
    # Band 1 near base (x=5)
    vline(img, 5, 4, 11, CH[4])
    px(img, 5, 4, CH[7])
    px(img, 5, 5, CH[7])
    px(img, 5, 10, CH[2])
    px(img, 5, 11, CH[1])
    # Slack shoulder strap loop draped across middle of fallen carrier (x=7..11)
    px(img, 8, 3, CH[0])
    px(img, 9, 3, CH[0])
    px(img, 8, 4, ST[3])
    px(img, 9, 4, ST[4])
    px(img, 9, 5, ST[3])
    px(img, 10, 6, ST[2])
    px(img, 10, 7, ST[3])  # brass/straw buckle glint on strap
    px(img, 10, 8, ST[1])
    px(img, 9, 9, CH[1])
    px(img, 9, 10, CH[1])

    # Thick rolled leather rim/collar at the open right end (x=13..15, y=3..12)
    vline(img, 13, 4, 11, CH[2])   # crease behind collar
    vline(img, 14, 4, 12, CH[5])
    px(img, 14, 4, CH[7])
    px(img, 14, 5, CH[7])
    px(img, 14, 6, CH[6])
    px(img, 14, 10, CH[3])
    px(img, 14, 11, CH[2])
    px(img, 14, 12, CH[1])

    # Dark open mouth interior of quiver (3/4 oval opening at x=15..17, y=4..11)
    vline(img, 15, 4, 11, CH[0])
    vline(img, 16, 5, 11, CH[0])
    vline(img, 15, 5, 10, CH[1])
    px(img, 16, 4, CH[4])          # far rim edge visible
    px(img, 17, 5, CH[3])
    px(img, 17, 11, CH[1])

    # --- THREE UNLIT PITCH TORCHES JUTTING & SPLAYED ACROSS FLOOR (x=15..30) ---
    # Torch 1 (Upper-back torch): angles up-right from upper mouth (x=16..24, y=3..6), fat wrapped head at x=23..28, y=1..5
    # Torch 2 (Middle-right torch): juts straight/slightly down-right (x=16..25, y=7..9), fat wrapped head at x=25..30, y=6..10
    # Torch 3 (Lower-front torch): angles down-right toward foreground (x=15..22, y=9..13), fat wrapped head at x=21..27, y=10..14

    # === TORCH 1 (Upper splayed torch) ===
    # Wooden handle shaft (x=16..22, y=4..6)
    hline(img, 16, 22, 4, WD[0])
    hline(img, 16, 22, 5, WD[5])
    hline(img, 18, 21, 4, WD[5])
    hline(img, 18, 21, 3, WD[0])
    hline(img, 16, 22, 6, WD[2])
    # Twine neck binding (x=22)
    px(img, 22, 3, ST[1])
    px(img, 22, 4, ST[4])
    px(img, 22, 5, ST[2])
    # Fat wrapped unlit pitch head 1 (x=23..28, y=1..5)
    hline(img, 24, 27, 1, PT[0])
    hline(img, 23, 28, 2, PT[0])
    hline(img, 23, 28, 3, PT[0])
    hline(img, 23, 28, 4, PT[0])
    hline(img, 24, 27, 5, PT[0])
    # Shading & wrapped cloth/tar texture on fat head 1
    hline(img, 24, 27, 2, PT[4])
    px(img, 24, 2, PT[5])
    px(img, 26, 2, PT[5])
    hline(img, 23, 27, 3, PT[3])
    px(img, 25, 3, PT[4])
    hline(img, 23, 27, 4, PT[1])
    px(img, 25, 4, PT[2])
    # Criss-cross cord/rag wrap bands on pitch head
    px(img, 25, 2, PT[2])
    px(img, 24, 3, PT[2])

    # === TORCH 2 (Middle-far-right splayed torch) ===
    # Wooden handle shaft (x=16..24, y=6..9)
    hline(img, 17, 24, 6, WD[0])
    hline(img, 16, 24, 7, WD[5])
    px(img, 18, 7, WD[6])
    px(img, 19, 7, WD[6])
    hline(img, 16, 24, 8, WD[3])
    hline(img, 17, 24, 9, WD[0])
    # Twine neck collar (x=24)
    px(img, 24, 6, ST[0])
    px(img, 24, 7, ST[4])
    px(img, 24, 8, ST[2])
    # Fat wrapped unlit pitch head 2 (x=25..30, y=5..10)
    hline(img, 26, 29, 5, PT[0])
    rect(img, 25, 6, 30, 9, PT[0])
    hline(img, 26, 29, 10, PT[0])
    # Top plane & wrapped pitch volume
    hline(img, 26, 29, 6, PT[4])
    px(img, 26, 6, PT[5])
    px(img, 28, 6, PT[5])
    hline(img, 25, 29, 7, PT[3])
    px(img, 27, 7, PT[4])
    hline(img, 25, 29, 8, PT[2])
    px(img, 26, 8, PT[1])
    hline(img, 26, 29, 9, PT[1])

    # === TORCH 3 (Lower-foreground splayed torch) ===
    # Wooden handle shaft angling down-right from lower mouth (x=15..21, y=9..13)
    px(img, 15, 9, WD[4])
    px(img, 16, 9, WD[5])
    px(img, 17, 9, WD[0])
    hline(img, 18, 20, 10, WD[0])
    hline(img, 15, 18, 10, WD[5])
    px(img, 17, 10, WD[6])
    hline(img, 19, 21, 11, WD[5])
    hline(img, 16, 18, 11, WD[3])
    hline(img, 19, 21, 12, WD[3])
    hline(img, 16, 18, 12, WD[0])
    hline(img, 19, 21, 13, WD[0])
    # Twine neck binding (x=21, y=10..13)
    px(img, 21, 10, ST[0])
    px(img, 21, 11, ST[5])
    px(img, 21, 12, ST[3])
    # Fat wrapped unlit pitch head 3 resting in foreground (x=22..27, y=10..14)
    hline(img, 23, 26, 9, PT[0])
    rect(img, 22, 10, 27, 13, PT[0])
    hline(img, 23, 26, 14, PT[0])
    # Top plane & thick wrapped pitch folds on head 3
    hline(img, 23, 26, 10, PT[4])
    px(img, 23, 10, PT[5])
    px(img, 25, 10, PT[5])
    hline(img, 22, 26, 11, PT[3])
    px(img, 24, 11, PT[4])
    px(img, 26, 11, PT[2])
    hline(img, 22, 26, 12, PT[2])
    px(img, 23, 12, PT[1])
    px(img, 25, 12, PT[1])
    hline(img, 23, 26, 13, PT[1])

    return img


def validate_sprite(img, name, expected_size=(32, 16)):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal color {(r, g, b)} at ({x},{y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = {
        "fa-giants-belt-roll": draw_giants_belt_roll(),
        "fa-cave-chalk-shelf": draw_cave_chalk_shelf(),
        "fa-fallen-torch-quiver": draw_fallen_torch_quiver(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 16))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()