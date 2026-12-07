import os
import sys
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_DICT = {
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}

def validate_and_save(img, out_dir, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: Color {(r,g,b)} at ({x},{y}) not in palette")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


def make_pickle_crock():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    def put_row(y, x0, x1, color):
        for x in range(x0, x1 + 1):
            px[x, y] = color

    # Contact shadow at bottom
    S0 = P["pavement"][0]
    S1 = P["pavement"][1]
    put_row(14, 1, 14, S1)
    put_row(15, 2, 13, S0)

    # Crock material (glazed brown earthenware -> cha)
    C = P["cha"]
    # Amber brine -> yellow & orange
    Y = P["yellow"]
    O = P["orange"]
    # Pickles (green cucumbers) -> foliage & green
    F = P["foliage"]
    G = P["green"]
    # Wooden lid -> cedar
    W = P["cedar"]

    # --- 1. Wide-mouthed brown crock top rim & opening (y=1..6) ---
    # Row 1: Top outer rim edge
    put_row(1, 3, 12, C[0])
    # Row 2: Top rim highlight & inner dark lip
    px[2, 2] = C[0]
    px[3, 2] = C[5]
    put_row(4, 5, 2, C[6])
    put_row(6, 9, 2, C[5])
    put_row(10, 12, 2, C[4])
    px[13, 2] = C[0]

    # Wait: fix helper arguments: put_row(y, x0, x1, color)
    put_row(2, 2, 2, C[0])
    put_row(2, 3, 3, C[5])
    put_row(2, 4, 6, C[6])
    put_row(2, 7, 10, C[5])
    put_row(2, 11, 12, C[4])
    put_row(2, 13, 13, C[0])

    # Row 3: Rim sides + inner back wall + brine top
    px[1, 3] = C[0]
    px[2, 3] = C[6]
    px[3, 3] = C[1]  # inner shadow under back lip
    put_row(3, 4, 11, O[2])  # deep amber brine near back wall
    px[12, 3] = C[1]
    px[13, 3] = C[3]
    px[14, 3] = C[0]

    # Row 4: Wide mouth filled with amber brine & floating green cucumbers
    px[1, 4] = C[0]
    px[2, 4] = C[5]
    # Brine & cucumber 1 (left-back) & cucumber 2 (right-back)
    px[3, 4] = Y[2]
    px[4, 4] = F[1]  # cucumber dark edge
    px[5, 4] = F[5]  # cucumber highlight
    px[6, 4] = F[4]  # cucumber body
    px[7, 4] = Y[4]  # bright amber brine glint
    px[8, 4] = Y[3]  # amber brine
    px[9, 4] = F[5]  # cucumber 2 highlight
    px[10, 4] = F[3] # cucumber 2 body
    px[11, 4] = F[1] # cucumber 2 edge
    px[12, 4] = O[3] # shaded brine right
    px[13, 4] = C[3]
    px[14, 4] = C[0]

    # Row 5: Front of brine pool + 3rd cucumber + brine highlight
    px[1, 5] = C[0]
    px[2, 5] = C[4]
    px[3, 5] = F[2]
    px[4, 5] = F[4]
    px[5, 5] = F[2]
    px[6, 5] = Y[3]
    px[7, 5] = F[6]  # center-front cucumber bump highlight
    px[8, 5] = F[4]
    px[9, 5] = F[2]
    px[10, 5] = Y[4] # amber brine ripple
    px[11, 5] = Y[2]
    px[12, 5] = O[2]
    px[13, 5] = C[2]
    px[14, 5] = C[0]

    # Row 6: Front rim lip of the wide mouth
    px[1, 6] = C[0]
    px[2, 6] = C[3]
    put_row(6, 3, 6, C[6])   # lit front lip left
    put_row(6, 7, 10, C[5])  # mid front lip
    put_row(6, 11, 12, C[3]) # shaded front lip right
    px[13, 6] = C[2]
    px[14, 6] = C[0]

    # --- 2. Glazed brown crock body (y=7..14) ---
    # Row 7: Under-rim neck Groove + glazed shoulder highlight
    px[1, 7] = C[0]
    px[2, 7] = C[3]
    put_row(7, 3, 5, C[2])
    put_row(7, 6, 11, C[1])
    put_row(7, 12, 13, C[1])
    px[14, 7] = C[0]

    # Rows 8..12: Wide glazed belly (left side visible; right-front covered by tipped lid)
    for y in range(8, 13):
        px[1, y] = C[0]
        if y in (8, 9):
            px[2, y] = C[5]
            px[3, y] = C[7]  # specular glaze highlight on left-front curve
            px[4, y] = C[6]
            px[5, y] = C[4]
        elif y in (10, 11):
            px[2, y] = C[4]
            px[3, y] = C[6]
            px[4, y] = C[5]
            px[5, y] = C[4]
        else:
            px[2, y] = C[3]
            px[3, y] = C[4]
            px[4, y] = C[3]
            px[5, y] = C[2]
        put_row(y, 6, 12, C[2])
        px[13, y] = C[1]
        px[14, y] = C[0]

    # Row 13: Crock lower base taper
    px[2, 13] = C[0]
    px[3, 13] = C[3]
    px[4, 13] = C[2]
    put_row(13, 5, 12, C[1])
    px[13, 13] = C[0]

    # Row 14: Crock bottom outline (left side visible beside lid)
    put_row(14, 3, 6, C[0])

    # --- 3. Round wooden lid tipped against the glazed front (x=5..14, y=7..14) ---
    # Cast shadow of the lid onto the crock just to its left (x=5, y=8..13)
    for y in range(8, 13):
        px[5, y] = C[1]

    # Lid outline & bevels (round wooden disc in 3/4 view leaning back against crock)
    # Row 7: Top edge of tilted round lid
    put_row(7, 8, 12, W[0])

    # Row 8: Top thickness bevel of wooden lid
    px[7, 8] = W[0]
    put_row(8, 8, 10, W[6])  # bright top bevel
    put_row(8, 11, 12, W[5])
    px[13, 8] = W[0]

    # Row 9: Upper face of wooden lid
    px[6, 9] = W[0]
    px[7, 9] = W[6]
    px[8, 9] = W[5]
    px[9, 9] = W[4]  # wood grain line
    px[10, 9] = W[5]
    px[11, 9] = W[4]
    px[12, 9] = W[3]
    px[13, 9] = W[2]
    px[14, 9] = W[0]

    # Row 10: Center of lid with raised wooden handle/knob
    px[6, 10] = W[0]
    px[7, 10] = W[5]
    px[8, 10] = W[4]
    px[9, 10] = W[6]   # knob top-left highlight
    px[10, 10] = W[5]  # knob top-right
    px[11, 10] = W[2]  # knob cast shadow right
    px[12, 10] = W[3]
    px[13, 10] = W[2]
    px[14, 10] = W[0]

    # Row 11: Lower half of lid & bottom of knob
    px[6, 11] = W[0]
    px[7, 11] = W[5]
    px[8, 11] = W[3]
    px[9, 11] = W[4]   # knob lower left
    px[10, 11] = W[2]  # knob lower right shadow
    px[11, 11] = W[1]  # deep shadow under knob
    px[12, 11] = W[3]
    px[13, 11] = W[2]
    px[14, 11] = W[0]

    # Row 12: Lower wooden plank face
    px[6, 12] = W[0]
    px[7, 12] = W[4]
    px[8, 12] = W[4]
    px[9, 12] = W[3]
    px[10, 12] = W[3]
    px[11, 12] = W[2]  # wood grain
    px[12, 12] = W[2]
    px[13, 12] = W[1]
    px[14, 12] = W[0]

    # Row 13: Bottom curve of round lid
    px[7, 13] = W[0]
    px[8, 13] = W[3]
    put_row(13, 9, 11, W[2])
    px[12, 13] = W[1]
    px[13, 13] = W[0]

    # Row 14: Bottom outline of lid resting on ground
    put_row(14, 8, 12, W[0])

    return img


def make_beeswax_tapers():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()

    def put_row(y, x0, x1, color):
        for x in range(x0, x1 + 1):
            px[x, y] = color

    # Contact shadow at base (y=29..31)
    S0 = P["pavement"][0]
    S1 = P["pavement"][1]
    put_row(29, 1, 14, S1)
    put_row(30, 1, 14, S0)
    put_row(31, 3, 12, S0)

    # Ramps:
    # Honey-yellow tapers & wax cake -> yellow (Y) & orange (O) for warm beeswax depth
    Y = P["yellow"]
    O = P["orange"]
    # Paired black wicks -> kuro (K)
    K = P["kuro"]
    # Blue cord -> blue (B)
    B = P["blue"]

    # --- 1. Paired black wicks bent over the top (y=1..5) ---
    # Pair 1 (left pair, arches left-up and bends over between left & center-left tapers)
    px[4, 2] = K[1]
    px[5, 1] = K[2]
    px[6, 1] = K[1]
    px[4, 3] = K[0]
    px[6, 2] = K[0]
    px[6, 3] = K[0]

    # Pair 2 (center pair, arches over between center-left & center-right tapers)
    px[7, 1] = K[2]
    px[8, 1] = K[3]
    px[9, 2] = K[1]
    px[7, 2] = K[0]
    px[7, 3] = K[0]
    px[9, 3] = K[0]

    # Pair 3 (right pair, bends over to the right of the right tapers)
    px[10, 1] = K[2]
    px[11, 1] = K[1]
    px[12, 2] = K[0]
    px[10, 2] = K[0]
    px[11, 3] = K[0]

    # --- 2. Top plane of the bundle of tapers (3/4 view cluster of circular/oval candle tops, y=3..7) ---
    # Back-row taper tops (y=3..5)
    put_row(3, 5, 6, Y[0])
    put_row(3, 8, 10, Y[0])

    # Row 4: Top crown of back tapers + outlines of front tapers
    px[3, 4] = Y[0]
    px[4, 4] = K[0]  # wick root
    px[5, 4] = Y[5]  # lit wax crown
    px[6, 4] = Y[4]
    px[7, 4] = K[0]  # wick root
    px[8, 4] = Y[5]
    px[9, 4] = Y[4]
    px[10, 4] = K[0] # wick root
    px[11, 4] = Y[3]
    px[12, 4] = Y[0]

    # Row 5: Top plane of the 4 front/main tapers in 3/4 perspective
    px[3, 5] = Y[0]
    px[4, 5] = Y[5]  # Taper 1 top highlight
    px[5, 5] = Y[4]
    px[6, 5] = Y[5]  # Taper 2 top highlight
    px[7, 5] = Y[4]
    px[8, 5] = Y[5]  # Taper 3 top highlight
    px[9, 5] = Y[3]
    px[10, 5] = Y[4] # Taper 4 top
    px[11, 5] = Y[3]
    px[12, 5] = Y[0]

    # Row 6: Lower lip of taper top ellipses
    px[3, 6] = Y[0]
    px[4, 6] = Y[4]
    px[5, 6] = Y[2]
    px[6, 6] = Y[4]
    px[7, 6] = Y[3]
    px[8, 6] = Y[4]
    px[9, 6] = Y[2]
    px[10, 6] = Y[3]
    px[11, 6] = Y[2]
    px[12, 6] = Y[0]

    # --- 3. Long honey-yellow tapers standing upright (y=7..22) ---
    # 4 distinct vertical candle columns bundled tightly together:
    # Taper 1 (left): x=4..5
    # Taper 2 (mid-left, furthest forward): x=6..7
    # Taper 3 (mid-right, forward): x=8..9
    # Taper 4 (right, shaded): x=10..11
    # Outer outlines at x=3 and x=12
    for y in range(7, 23):
        px[3, y] = Y[0]
        # Taper 1 (left, receives strong top-left light)
        px[4, y] = Y[5] if y < 16 else Y[4]
        px[5, y] = Y[3] if y < 18 else Y[2]  # crease between taper 1 & 2
        # Taper 2 (center-left)
        px[6, y] = Y[5] if y < 19 else Y[4]
        px[7, y] = Y[4] if y < 14 else Y[3]
        # Seam shadow between center tapers
        if y % 3 == 0:
            px[7, y] = Y[2]
        # Taper 3 (center-right)
        px[8, y] = Y[4] if y < 16 else Y[3]
        px[9, y] = Y[2]  # crease between taper 3 & 4
        # Taper 4 (rightmost, shaded honey/amber)
        px[10, y] = Y[3] if y < 15 else Y[2]
        px[11, y] = O[3] if y < 15 else Y[1]
        px[12, y] = Y[0]

    # Add subtle beeswax drip/texture highlights along the tapers
    px[4, 8] = Y[5]
    px[6, 7] = Y[5]
    px[6, 11] = Y[5]
    px[8, 9] = Y[5]
    px[10, 8] = Y[4]

    # --- 4. Blue cord tied across the front (y=12..17) ---
    # Shadow immediately under the blue cord on the wax (y=15)
    px[4, 15] = Y[2]
    px[5, 15] = Y[1]
    px[6, 15] = Y[2]
    px[7, 15] = Y[1]
    px[8, 15] = Y[1]
    px[9, 15] = Y[1]
    px[10, 15] = Y[1]
    px[11, 15] = Y[0]

    # Row 12: Upper wrap of the double-looped blue cord + knot top
    px[3, 12] = B[0]
    px[4, 12] = B[4]
    px[5, 12] = B[5]
    px[6, 12] = B[4]
    px[7, 12] = B[5]  # knot top highlight
    px[8, 12] = B[4]
    px[9, 12] = B[3]
    px[10, 12] = B[3]
    px[11, 12] = B[2]
    px[12, 12] = B[0]

    # Row 13: Main horizontal cord band & central knot
    px[2, 13] = B[0]  # slight bulge on side of bundle
    px[3, 13] = B[4]
    px[4, 13] = B[5]
    px[5, 13] = B[3]
    px[6, 13] = B[2]  # shadow left of knot
    px[7, 13] = B[5]  # center knot bright highlight
    px[8, 13] = B[4]  # center knot body
    px[9, 13] = B[1]  # shadow right of knot
    px[10, 13] = B[3]
    px[11, 13] = B[2]
    px[12, 13] = B[1]
    px[13, 13] = B[0]

    # Row 14: Lower wrap of blue cord
    px[3, 14] = B[0]
    px[4, 14] = B[3]
    px[5, 14] = B[2]
    px[6, 14] = B[4]  # left hanging tail start
    px[7, 14] = B[2]  # under knot
    px[8, 14] = B[4]  # right hanging tail start
    px[9, 14] = B[2]
    px[10, 14] = B[2]
    px[11, 14] = B[1]
    px[12, 14] = B[0]

    # Rows 15..17: Two blue cord tails hanging down the front of the tapers
    px[5, 15] = B[1]
    px[6, 15] = B[4]
    px[8, 15] = B[3]
    px[9, 15] = B[1]

    px[5, 16] = B[4]
    px[6, 16] = B[1]
    px[9, 16] = B[3]
    px[10, 16] = B[1]

    px[5, 17] = B[0]
    px[9, 17] = B[0]

    # --- 5. Thick beeswax cake base in 3/4 top-down view (y=20..29) ---
    # The tapers stand planted inside the top plane of a wide round/octagonal wax cake.
    # Top plane of wax cake: y=20..25 (visible around and in front of the taper bases)
    # Front vertical face of wax cake: y=25..29

    # Row 20: Back edge of the wax cake peeking out behind the taper bundle
    px[2, 20] = Y[0]
    px[3, 20] = Y[0]
    px[12, 20] = Y[0]
    px[13, 20] = Y[0]

    # Row 21: Left & right shoulders of the wax cake top plane flanking the tapers
    px[1, 21] = Y[0]
    px[2, 21] = Y[5]
    px[3, 21] = Y[4]
    # x=4..11 is the lower end of the tapers standing on the cake
    px[12, 21] = Y[3]
    px[13, 21] = Y[2]
    px[14, 21] = Y[0]

    # Row 22: Base of tapers meeting the wax cake top plane (with melted wax collar)
    px[1, 22] = Y[0]
    px[2, 22] = Y[5]
    px[3, 22] = Y[4]
    px[4, 22] = Y[4]
    px[5, 22] = Y[2]
    px[6, 22] = Y[4]
    px[7, 22] = Y[3]
    px[8, 22] = Y[3]
    px[9, 22] = Y[2]
    px[10, 22] = Y[2]
    px[11, 22] = O[2]
    px[12, 22] = Y[3]
    px[13, 22] = Y[2]
    px[14, 22] = Y[0]

    # Row 23: Front part of wax cake top plane directly in front of taper bases
    px[1, 23] = Y[0]
    px[2, 23] = Y[5]
    px[3, 23] = Y[5]
    px[4, 23] = Y[4]
    px[5, 23] = Y[3]
    px[6, 23] = Y[4]
    px[7, 23] = Y[4]
    px[8, 23] = Y[3]
    px[9, 23] = Y[3]
    px[10, 23] = Y[2]
    px[11, 23] = Y[2]
    px[12, 23] = Y[3]
    px[13, 23] = Y[2]
    px[14, 23] = Y[0]

    # Row 24: Bright top-front bevel of the wax cake top plane
    px[1, 24] = Y[0]
    px[2, 24] = Y[4]
    put_row(24, 3, 7, Y[5])   # bright top-left highlight on wax cake edge
    put_row(24, 8, 11, Y[4])
    put_row(24, 12, 13, Y[3])
    px[14, 24] = Y[0]

    # Row 25: Upper front face of the wax cake (showing molded edge & warm honey shading)
    px[1, 25] = Y[0]
    px[2, 25] = Y[3]
    put_row(25, 3, 6, Y[4])
    put_row(25, 7, 10, Y[3])
    put_row(25, 11, 12, O[3])
    px[13, 25] = Y[1]
    px[14, 25] = Y[0]

    # Row 26: Middle front face of the wax cake
    px[1, 26] = Y[0]
    px[2, 26] = Y[3]
    put_row(26, 3, 5, Y[4])
    put_row(26, 6, 9, Y[3])
    put_row(26, 10, 11, O[3])
    put_row(26, 12, 13, Y[1])
    px[14, 26] = Y[0]

    # Row 27: Lower front face of the wax cake
    px[1, 27] = Y[0]
    px[2, 27] = Y[2]
    put_row(27, 3, 5, Y[3])
    put_row(27, 6, 9, O[3])
    put_row(27, 10, 12, Y[1])
    px[13, 27] = O[1]
    px[14, 27] = Y[0]

    # Row 28: Bottom rim of the wax cake
    px[2, 28] = Y[0]
    put_row(28, 3, 5, Y[2])
    put_row(28, 6, 9, Y[1])
    put_row(28, 10, 12, O[1])
    px[13, 28] = Y[0]

    # Row 29: Bottom outline of the wax cake
    put_row(29, 3, 12, Y[0])

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]

    random.seed(42)

    crock = make_pickle_crock()
    validate_and_save(crock, out_dir, "fa-pickle-crock")

    tapers = make_beeswax_tapers()
    validate_and_save(tapers, out_dir, "fa-beeswax-tapers")


if __name__ == "__main__":
    main()