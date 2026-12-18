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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def validate_image(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: forbidden RGB {(r,g,b)} at ({x},{y})")


def draw_fanleaf_trundle():
    """
    48x32 px: A pale ash trundle bed has a low fan-shaped footboard,
    a moss-green mattress and two small wooden wheels visible beneath
    the silver front rail.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ash = PAL["cream"]       # pale ash wood [0..6]
    moss = PAL["moss"]       # moss-green mattress [0..5]
    silv = PAL["steel"]      # silver front rail [0..6]
    wheel = PAL["cedar"]     # wooden wheels [0..6]
    shd = PAL["asphalt"]     # opaque contact shadow [0..5]
    pill = PAL["kinari"]     # pale elven bolster/pillow [0..5]

    # --- Contact shadow under bed & wheels ---
    hline(img, 5, 43, 29, shd[1])
    hline(img, 3, 44, 28, shd[0])
    hline(img, 4, 43, 27, shd[1])

    # --- Pale ash headboard (left side, arched organic elven curve, 3/4 depth) ---
    # Back post + curved headboard top (x=2..8, y=4..25)
    for y in range(6, 26):
        hline(img, 3, 7, y, ash[4])
    # Top arch of headboard
    hline(img, 4, 6, 4, ash[0])
    hline(img, 3, 7, 5, ash[5])
    put(img, 3, 5, ash[0])
    put(img, 7, 5, ash[1])
    # Outline left & right of headboard
    vline(img, 2, 6, 25, ash[0])
    vline(img, 8, 6, 15, ash[1])
    # Headboard thickness highlight (top-left light) & carved leaf motif
    vline(img, 3, 6, 24, ash[6])
    vline(img, 4, 6, 23, ash[5])
    vline(img, 6, 7, 23, ash[3])
    vline(img, 7, 7, 24, ash[2])
    # Carved fan vein detail on headboard inner face
    put(img, 5, 8, ash[2])
    put(img, 5, 9, ash[3])
    put(img, 5, 11, ash[2])
    # Headboard foot / leg base
    hline(img, 2, 6, 26, ash[1])
    hline(img, 3, 5, 27, ash[0])
    put(img, 3, 25, ash[3])

    # --- Back pale ash side rail (behind mattress top edge, y=7..9, x=8..39) ---
    hline(img, 8, 38, 7, ash[0])
    hline(img, 8, 38, 8, ash[6])
    hline(img, 8, 38, 9, ash[4])

    # --- Moss-green mattress (3/4 top plane y=9..18, front rolled edge y=19..20) ---
    # Top plane: 10px tall (~38% of sprite height)
    rect(img, 7, 10, 39, 18, moss[3])
    # Top-left light gradient across mattress top plane
    hline(img, 7, 38, 10, moss[5])
    hline(img, 7, 38, 11, moss[4])
    hline(img, 7, 36, 12, moss[4])
    vline(img, 7, 10, 18, moss[4])
    # Subtle quilted elven leaf-stitch tufts & shading toward right/bottom
    hline(img, 8, 39, 17, moss[2])
    hline(img, 7, 39, 18, moss[4])  # front top highlight ridge before drop
    for tx in (16, 23, 30, 35):
        put(img, tx, 13, moss[2])
        put(img, tx + 1, 13, moss[4])
        put(img, tx, 15, moss[2])
        put(img, tx + 1, 15, moss[4])
    # Mattress top/back outline
    hline(img, 7, 39, 9, moss[0])
    vline(img, 6, 10, 20, moss[0])
    # Mattress front face (depth before silver rail)
    hline(img, 7, 39, 19, moss[2])
    hline(img, 7, 39, 20, moss[1])

    # Folded woven blanket accent near foot of mattress (moss + pale cream trim)
    vline(img, 32, 10, 19, moss[1])
    vline(img, 33, 10, 18, ash[5])
    vline(img, 33, 19, 20, ash[3])

    # --- Elven bolster pillow at head of mattress (x=7..13, y=10..17) ---
    rect(img, 8, 10, 12, 16, pill[4])
    hline(img, 8, 12, 9, pill[0])
    hline(img, 8, 12, 10, pill[5])
    vline(img, 8, 10, 16, pill[5])
    vline(img, 12, 11, 16, pill[3])
    hline(img, 8, 12, 17, pill[2])
    vline(img, 7, 10, 17, pill[0])
    vline(img, 13, 10, 17, pill[1])
    put(img, 13, 17, pill[0])

    # --- Silver front rail (x=6..39, y=21..24) with elven filigree ---
    hline(img, 6, 39, 20, silv[1])  # dark upper seam outline
    hline(img, 6, 39, 21, silv[6])  # bright top metallic catchlight
    hline(img, 6, 39, 22, silv[5])  # main silver body
    hline(img, 6, 39, 23, silv[3])  # lower shaded silver face
    hline(img, 6, 39, 24, silv[0])  # dark steel bottom outline
    vline(img, 5, 21, 24, silv[0])
    # Elven silver rivets / scrollwork rhythm along the rail
    for sx in range(9, 38, 5):
        put(img, sx, 22, silv[6])
        put(img, sx + 1, 22, silv[2])
        put(img, sx + 2, 21, silv[4])

    # --- Under-bed recessed trundle drawer shadow & ash trundle skirt (y=25..26) ---
    hline(img, 8, 38, 25, ash[1])
    hline(img, 9, 37, 26, ash[2])

    # --- Two small wooden wheels visible beneath the silver front rail ---
    # Wheel 1 centered at x=14, Wheel 2 centered at x=31 (y=24..28)
    for wx in (13, 30):
        # 5x5 rounded wooden caster wheel peeking beneath rail
        hline(img, wx + 1, wx + 3, 24, wheel[0])
        hline(img, wx, wx + 4, 25, wheel[0])
        hline(img, wx, wx + 4, 26, wheel[0])
        hline(img, wx, wx + 4, 27, wheel[0])
        hline(img, wx + 1, wx + 3, 28, wheel[0])
        # Interior wood shading (top-left lit)
        put(img, wx + 1, 25, wheel[5])
        put(img, wx + 2, 25, wheel[4])
        put(img, wx + 3, 25, wheel[3])
        put(img, wx + 1, 26, wheel[4])
        put(img, wx + 2, 26, silv[5])  # small silver axle pin
        put(img, wx + 3, 26, wheel[2])
        put(img, wx + 1, 27, wheel[3])
        put(img, wx + 2, 27, wheel[2])
        put(img, wx + 3, 27, wheel[1])
        # Small silver wheel bracket attached to rail
        put(img, wx + 2, 24, silv[4])
        put(img, wx + 1, 24, silv[1])
        put(img, wx + 3, 24, silv[1])

    # --- Low fan-shaped pale ash footboard (right end, x=37..45, y=9..27) ---
    # Built as a flared ginkgo/fan-leaf silhouette in 3/4 view showing top scalloped rim
    # and front ribbed fan face tapering down to the base post.
    fan_rows = [
        (10, 39, 43),
        (11, 38, 44),
        (12, 37, 45),
        (13, 37, 45),
        (14, 37, 45),
        (15, 37, 45),
        (16, 38, 45),
        (17, 38, 44),
        (18, 38, 44),
        (19, 39, 43),
        (20, 39, 43),
        (21, 39, 43),
        (22, 39, 42),
        (23, 39, 42),
        (24, 39, 42),
        (25, 39, 42),
        (26, 39, 41),
    ]
    # Outline pass
    for y, x0, x1 in fan_rows:
        hline(img, x0 - 1, x1 + 1, y, ash[0])
    # Scalloped top fan crown outline (y=9..10)
    hline(img, 39, 43, 9, ash[0])
    put(img, 38, 10, ash[0])
    put(img, 44, 10, ash[0])
    put(img, 41, 8, ash[0])
    put(img, 40, 9, ash[6])
    put(img, 41, 9, ash[6])
    put(img, 42, 9, ash[5])

    # Fill fan footboard body
    for y, x0, x1 in fan_rows:
        for x in range(x0, x1 + 1):
            if y <= 12:
                col = ash[6] if x <= 41 else ash[5]
            elif y <= 17:
                col = ash[5] if x <= 40 else (ash[4] if x <= 43 else ash[3])
            elif y <= 22:
                col = ash[4] if x <= 40 else ash[3]
            else:
                col = ash[3] if x <= 40 else ash[2]
            put(img, x, y, col)

    # Scalloped notch details & radiating fan ribs from base stem (40, 23) upward
    put(img, 39, 10, ash[1])  # scallop notch left
    put(img, 43, 10, ash[1])  # scallop notch right
    # Left rib
    put(img, 38, 13, ash[6])
    put(img, 39, 15, ash[2])
    put(img, 39, 17, ash[2])
    # Center rib
    for ry in range(11, 22):
        put(img, 41, ry, ash[2] if ry % 2 == 0 else ash[3])
        put(img, 40, ry, ash[5] if ry < 17 else ash[4])
    # Right rib
    put(img, 44, 13, ash[2])
    put(img, 43, 15, ash[2])
    put(img, 43, 17, ash[1])
    put(img, 42, 19, ash[2])

    # Footboard bottom leg cap
    hline(img, 39, 41, 27, ash[0])

    return img


def draw_sycamore_writing_slope():
    """
    32x32 px: A broad five-lobed wooden leaf forms a sloping writing surface,
    with its upturned stem serving as a paper stop above two low root feet.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["cedar"]        # warm golden-brown sycamore wood [0..6]
    dk = PAL["wood"]         # deeper carved wood / root feet & side box [0..6]
    shd = PAL["asphalt"]     # contact shadow
    pap = PAL["cream"]       # small parchment sheet resting against stem stop

    # --- Contact shadow at bottom ---
    hline(img, 5, 26, 29, shd[1])
    hline(img, 4, 27, 28, shd[0])
    hline(img, 6, 25, 27, shd[1])

    # --- Two low carved root feet (left x=5..11, right x=20..26, y=24..28) ---
    # Left root foot (organic flaring root toes)
    rect(img, 6, 24, 10, 27, dk[3])
    hline(img, 4, 10, 27, dk[2])
    hline(img, 4, 10, 28, dk[0])
    vline(img, 5, 24, 26, dk[0])
    put(img, 3, 27, dk[0])
    vline(img, 11, 25, 27, dk[0])
    # Root highlights (top-left lit)
    put(img, 6, 25, dk[5])
    put(img, 7, 25, dk[5])
    put(img, 5, 26, dk[5])
    put(img, 6, 26, dk[4])
    put(img, 8, 26, dk[3])
    put(img, 4, 27, dk[4])

    # Right root foot (shaded more on right)
    rect(img, 21, 24, 25, 27, dk[2])
    hline(img, 21, 27, 27, dk[1])
    hline(img, 21, 27, 28, dk[0])
    vline(img, 20, 25, 27, dk[0])
    vline(img, 26, 24, 26, dk[0])
    put(img, 28, 27, dk[0])
    # Highlights on left face of right root
    put(img, 21, 25, dk[4])
    put(img, 22, 25, dk[4])
    put(img, 21, 26, dk[3])
    put(img, 23, 26, dk[2])
    put(img, 26, 27, dk[2])

    # --- Sloping desk body / front wooden apron beneath leaf (3/4 front depth, y=17..25) ---
    # Shows the sturdy wedge/box under the leaf writing surface
    for y in range(17, 25):
        x0 = 6 + max(0, (y - 21))
        x1 = 25 - max(0, (y - 21))
        hline(img, x0, x1, y, dk[2])
        put(img, x0, y, dk[0])
        put(img, x1, y, dk[0])
    hline(img, 7, 24, 25, dk[0])
    # Shading & grain across front desk box (lit left, darker right)
    for y in range(19, 24):
        hline(img, 8, 14, y, dk[4] if y < 22 else dk[3])
        hline(img, 15, 20, y, dk[3] if y < 22 else dk[2])
        hline(img, 21, 23, y, dk[1])
    # Small brass/wood side drawer seam detail on front apron
    hline(img, 11, 20, 23, dk[1])
    hline(img, 12, 19, 22, dk[4])

    # --- Broad five-lobed sycamore leaf sloping writing surface (y=2..21) ---
    # 5 distinct pointed sycamore lobes radiating from petiole hub ~(16, 18):
    #   1. Crown apex lobe: tip at (16, 2)
    #   2. Upper-left lobe: tip at (4, 6)
    #   3. Upper-right lobe: tip at (27, 6)
    #   4. Lower-left lobe: tip at (2, 14)
    #   5. Lower-right lobe: tip at (29, 14)
    leaf_mask = set()

    def fill_poly_pts(pts):
        tmp = Image.new("L", (32, 32), 0)
        ImageDraw.Draw(tmp).polygon(pts, fill=255)
        p = tmp.load()
        for yy in range(32):
            for xx in range(32):
                if p[xx, yy] > 0:
                    leaf_mask.add((xx, yy))

    # Central palmate palm body
    fill_poly_pts([(9, 9), (16, 7), (22, 9), (24, 15), (21, 20), (10, 20), (7, 15)])
    # Lobe 1: Top crown lobe
    fill_poly_pts([(12, 9), (14, 4), (16, 2), (18, 4), (19, 9)])
    # Lobe 2: Upper-left lobe
    fill_poly_pts([(11, 12), (6, 9), (4, 6), (8, 6), (13, 9)])
    # Lobe 3: Upper-right lobe
    fill_poly_pts([(19, 9), (23, 6), (27, 6), (25, 9), (21, 12)])
    # Lobe 4: Lower-left lobe
    fill_poly_pts([(10, 18), (4, 16), (2, 14), (5, 12), (10, 13)])
    # Lobe 5: Lower-right lobe
    fill_poly_pts([(21, 13), (26, 12), (29, 14), (27, 16), (21, 18)])

    # Carve sharp sycamore sinuses between the 5 lobes for crisp 1x silhouette
    sinuses = [
        (11, 6), (11, 7), (12, 6),          # upper-left sinus
        (20, 6), (20, 7), (19, 6),          # upper-right sinus
        (5, 10), (6, 11), (5, 11),          # mid-left sinus
        (26, 10), (25, 11), (26, 11),       # mid-right sinus
    ]
    for s in sinuses:
        leaf_mask.discard(s)

    # Render thick 2px front rim of the leaf plank first (y+1, y+2 drop in dark cedar)
    for (x, y) in sorted(leaf_mask):
        put(img, x, y + 1, wd[1])
        if y >= 13:
            put(img, x, y + 2, wd[0])

    # Outline leaf surface with darkest ramp shade wd[0]
    for (x, y) in leaf_mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in leaf_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, wd[0])
        else:
            # Slope lighting: top-left bright (wd[6]/wd[5]), center warm mid (wd[4]), bottom-right (wd[3])
            score = (x - 15) * 0.45 + (y - 11) * 0.65
            if score < -3.8:
                col = wd[6]
            elif score < 0.8:
                col = wd[5]
            elif score < 4.8:
                col = wd[4]
            else:
                col = wd[3]
            # Subtle horizontal wood grain streaks
            if (y % 3 == 0) and ((x + y) % 5 == 0) and col != wd[6]:
                col = wd[4] if col == wd[5] else wd[3]
            put(img, x, y, col)

    # Highlight upper-left bevel edges inside the outline
    for (x, y) in leaf_mask:
        if (x, y - 1) not in leaf_mask and (x, y + 1) in leaf_mask and x < 20 and y < 15:
            put(img, x, y + 1, wd[6])

    # --- Engraved radiating sycamore veins converging at stem base (16, 18) ---
    # Central midrib vein
    for vy in range(4, 18):
        put(img, 16, vy, wd[2])
        if vy < 15:
            put(img, 15, vy, wd[5])
    # Upper-left vein
    for i, (vx, vy) in enumerate([(14, 15), (12, 13), (10, 11), (8, 9), (6, 7)]):
        if (vx, vy) in leaf_mask:
            put(img, vx, vy, wd[2])
    # Upper-right vein
    for (vx, vy) in [(18, 15), (20, 13), (22, 11), (24, 9), (25, 7)]:
        if (vx, vy) in leaf_mask:
            put(img, vx, vy, wd[2])
    # Lower-left vein
    for (vx, vy) in [(13, 17), (10, 16), (8, 15), (5, 14)]:
        if (vx, vy) in leaf_mask:
            put(img, vx, vy, wd[2])
    # Lower-right vein
    for (vx, vy) in [(19, 17), (22, 16), (24, 15), (26, 14)]:
        if (vx, vy) in leaf_mask:
            put(img, vx, vy, wd[2])

    # --- Small sheet of parchment resting on the slope, held by the stem stop ---
    # Positioned slightly askew on left-center of writing surface (x=10..15, y=11..16)
    rect(img, 10, 11, 14, 16, pap[5])
    hline(img, 10, 14, 11, pap[6])
    vline(img, 10, 11, 16, pap[6])
    hline(img, 10, 14, 17, wd[2])  # cast contact shadow on wood slope
    vline(img, 15, 12, 16, pap[2])
    # Tiny ink writing lines on the parchment
    hline(img, 11, 13, 13, pap[2])
    hline(img, 11, 13, 15, pap[2])

    # --- Upturned wooden stem at bottom center serving as paper stop (x=11..20, y=17..23) ---
    # Thick curved petiole emerging from (16,19), curling forward & upward into a wide lip stop
    # Horizontal curved paper-stop bar across bottom lip (x=10..21, y=18..20)
    hline(img, 10, 21, 17, wd[0])
    hline(img, 10, 21, 18, wd[6])  # bright top ridge of upturned paper-stop lip
    hline(img, 10, 21, 19, wd[4])
    hline(img, 11, 20, 20, wd[1])
    put(img, 9, 18, wd[0])
    put(img, 9, 19, wd[0])
    put(img, 22, 18, wd[0])
    put(img, 22, 19, wd[0])

    # Central upturned stem curl (petiole curving down to y=23 then hooking up to y=17)
    rect(img, 14, 18, 17, 23, wd[4])
    vline(img, 13, 19, 23, wd[0])
    vline(img, 18, 19, 23, wd[0])
    hline(img, 14, 17, 24, wd[0])
    # Upturned stem tip knob at front center (y=16..18)
    hline(img, 14, 17, 16, wd[0])
    hline(img, 14, 17, 17, wd[6])
    put(img, 13, 17, wd[0])
    put(img, 18, 17, wd[0])
    put(img, 15, 18, wd[6])
    put(img, 16, 18, wd[5])
    put(img, 15, 19, wd[5])
    put(img, 16, 19, wd[4])
    put(img, 15, 21, wd[3])
    put(img, 16, 21, wd[2])
    put(img, 15, 23, wd[2])
    put(img, 16, 23, wd[1])

    return img


def draw_maple_key_caddy():
    """
    32x16 px: Two wing-shaped tea compartments spread from a round central hinge,
    with one bronze wing lid folded back to expose dark leaves.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    brz = PAL["floorwood"]   # warm burnished bronze [0..5]
    brz_hi = PAL["yellow"]   # metallic specular accents [0..5]
    wood = PAL["cha"]        # maple-seed wood box walls [0..7]
    tea = PAL["foliage"]     # dark tea leaves [0..6]
    tea2 = PAL["darkwood"]   # extra dark roasted tea leaf bits [0..5]
    shd = PAL["asphalt"]     # contact shadow [0..5]

    # --- Contact shadow beneath samara wings and central hinge ---
    hline(img, 3, 29, 14, shd[0])
    hline(img, 5, 27, 15, shd[1])
    put(img, 2, 13, shd[1])
    put(img, 30, 13, shd[1])

    # =========================================================================
    # LEFT WING COMPARTMENT (closed bronze wing lid in place, x=1..13, y=3..13)
    # Shaped like a maple samara ("maple key") wing flaring up-left
    # =========================================================================
    left_top = [
        (3, 3, 7),
        (4, 2, 10),
        (5, 1, 12),
        (6, 1, 13),
        (7, 2, 13),
        (8, 3, 13),
        (9, 5, 13),
    ]
    # Wooden lower front wall of left compartment (3/4 depth, y=9..13)
    for y, x0, x1 in [(9, 2, 13), (10, 2, 13), (11, 3, 13), (12, 4, 13), (13, 6, 13)]:
        hline(img, x0, x1, y, wood[2])
        put(img, x0, y, wood[0])
    hline(img, 6, 13, 13, wood[0])
    hline(img, 4, 6, 12, wood[0])
    put(img, 3, 11, wood[0])
    put(img, 2, 10, wood[0])
    # Front wall wood shading (top-left lit)
    hline(img, 3, 8, 10, wood[4])
    hline(img, 9, 12, 10, wood[3])
    hline(img, 4, 9, 11, wood[3])
    hline(img, 10, 12, 11, wood[2])
    hline(img, 6, 12, 12, wood[1])

    # Closed bronze wing lid on top of left compartment
    # Outline first
    for y, x0, x1 in left_top:
        hline(img, x0, x1, y, brz[0])
    hline(img, 3, 7, 2, brz[0])
    # Fill bronze wing lid with metallic veining & specular ridge along thick leading edge
    for y, x0, x1 in left_top:
        for x in range(x0 + 1, x1):
            if y <= 4:
                col = brz_hi[4] if x < 8 else brz[5]
            elif y <= 6:
                col = brz[5] if x < 7 else brz[4]
            elif y == 7:
                col = brz[4] if x < 8 else brz[3]
            else:
                col = brz[3]
            put(img, x, y, col)
    # Leading-edge thick samara rib highlight along top curve
    hline(img, 3, 7, 3, brz_hi[5])
    hline(img, 8, 10, 4, brz_hi[4])
    put(img, 2, 4, brz[5])
    # Delicate bronze samara wing veins
    put(img, 5, 5, brz[2])
    put(img, 7, 5, brz[3])
    put(img, 9, 6, brz[2])
    put(img, 6, 7, brz[2])
    put(img, 10, 7, brz[2])
    # Bottom rim outline of bronze lid resting on compartment front
    hline(img, 3, 5, 8, brz[0])
    hline(img, 5, 13, 9, brz[0])

    # =========================================================================
    # RIGHT WING COMPARTMENT (open compartment exposing dark tea leaves +
    # bronze wing lid folded back behind/towards hinge, x=18..30, y=1..13)
    # =========================================================================
    # Folded-back bronze wing lid rising behind the open right compartment (up-left / back, x=17..26, y=1..5)
    folded_lid = [
        (1, 20, 25),
        (2, 19, 27),
        (3, 18, 27),
        (4, 18, 25),
        (5, 18, 22),
    ]
    for y, x0, x1 in folded_lid:
        hline(img, x0, x1, y, brz[0])
    for y, x0, x1 in folded_lid:
        for x in range(x0 + 1, x1):
            # Underside of folded bronze lid visible: concave warm bronze with bright top rim
            if y == 2:
                col = brz_hi[4] if x <= 23 else brz[5]
            elif y == 3:
                col = brz[4] if x <= 23 else brz[3]
            else:
                col = brz[2]
            put(img, x, y, col)
    hline(img, 20, 24, 1, brz[0])
    put(img, 20, 2, brz_hi[5])
    put(img, 21, 2, brz_hi[4])

    # Wooden front & side wall of right compartment (3/4 view, y=8..13, x=18..30)
    for y, x0, x1 in [(8, 18, 30), (9, 18, 30), (10, 18, 29), (11, 18, 28), (12, 18, 27), (13, 18, 25)]:
        hline(img, x0, x1, y, wood[2])
        put(img, x1, y, wood[0])
    hline(img, 18, 25, 13, wood[0])
    hline(img, 25, 27, 12, wood[0])
    put(img, 28, 11, wood[0])
    put(img, 29, 10, wood[0])
    put(img, 30, 9, wood[0])
    # Front wall shading (darker toward right end)
    hline(img, 19, 24, 10, wood[4])
    hline(img, 25, 28, 10, wood[2])
    hline(img, 19, 23, 11, wood[3])
    hline(img, 24, 27, 11, wood[1])
    hline(img, 19, 25, 12, wood[1])

    # Open right wing rim & interior well filled with dark tea leaves (y=4..9, x=18..30)
    right_well = [
        (4, 22, 29),
        (5, 19, 30),
        (6, 18, 30),
        (7, 18, 29),
        (8, 18, 28),
        (9, 18, 26),
    ]
    # Wooden lip around open compartment
    for y, x0, x1 in right_well:
        put(img, x0, y, wood[0])
        put(img, x1, y, wood[0])
    hline(img, 22, 29, 3, wood[0])
    hline(img, 22, 28, 4, wood[5])  # lit back inner wooden rim
    put(img, 29, 4, wood[0])
    put(img, 30, 5, wood[0])
    put(img, 30, 6, wood[0])
    # Front inner lip separating tea leaves from wooden front face
    hline(img, 19, 25, 9, wood[5])
    hline(img, 26, 28, 8, wood[4])
    put(img, 29, 7, wood[3])

    # Dark curled tea leaves packed inside right compartment cavity
    tea_coords = [
        (5, 20, 29),
        (6, 19, 29),
        (7, 19, 28),
        (8, 19, 25),
    ]
    rng = random.Random(42)
    tea_shades = [tea[0], tea[0], tea[1], tea[1], tea[2], tea2[1], tea2[0]]
    for y, x0, x1 in tea_coords:
        for x in range(x0, x1 + 1):
            c = tea_shades[(x * 3 + y * 5 + rng.randint(0, 2)) % len(tea_shades)]
            put(img, x, y, c)
    # Crisp intentional dark leaf curls & subtle green-tea highlights for unmistakable texture
    put(img, 21, 6, tea[3])
    put(img, 24, 5, tea[2])
    put(img, 26, 6, tea[3])
    put(img, 23, 7, tea[2])
    put(img, 20, 7, tea2[0])
    put(img, 22, 6, tea[0])
    put(img, 25, 7, tea[0])
    put(img, 27, 5, tea2[0])

    # =========================================================================
    # ROUND CENTRAL HINGE / SEED-POD HUB (x=13..18, y=5..13)
    # Connects both wings like the central seed body of a twin maple samara
    # =========================================================================
    # Cylinder front depth (y=10..13)
    rect(img, 14, 10, 17, 12, brz[2])
    hline(img, 14, 17, 13, brz[0])
    vline(img, 13, 7, 12, brz[0])
    vline(img, 18, 7, 12, brz[0])
    put(img, 14, 11, brz[4])
    put(img, 15, 11, brz[3])
    put(img, 16, 11, brz[2])
    put(img, 17, 11, brz[1])

    # Round top face of central bronze hinge (x=13..18, y=5..10)
    hline(img, 14, 17, 5, brz[0])
    hline(img, 14, 17, 6, brz_hi[4])
    hline(img, 14, 17, 7, brz[5])
    hline(img, 14, 17, 8, brz[4])
    hline(img, 14, 17, 9, brz[3])
    hline(img, 14, 17, 10, brz[0])
    # Central pivot pin & specular highlight
    put(img, 14, 6, brz_hi[5])
    put(img, 15, 7, brz_hi[5])
    put(img, 16, 7, brz[2])
    put(img, 15, 8, brz[2])
    put(img, 16, 8, brz[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-fanleaf-trundle": (draw_fanleaf_trundle(), (48, 32)),
        "fa-elven-sycamore-writing-slope": (draw_sycamore_writing_slope(), (32, 32)),
        "fa-elven-maple-key-caddy": (draw_maple_key_caddy(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()