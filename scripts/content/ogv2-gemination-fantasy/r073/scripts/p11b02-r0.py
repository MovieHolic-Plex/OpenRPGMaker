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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_gold_three_lobed_leaf(img, cx, y0, shaded=False):
    """Draws a crisp 7x5 three-lobed gold leaf patch centered at cx, top at y0."""
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    tip_col = yel[4] if shaded else yel[5]
    hi_col = yel[4]
    mid_col = yel[3]
    sh_col = yel[2]
    vein_hi = yel[2]
    vein_lo = yel[1]

    # Deep green notch pixels ensure crisp 3-lobe separation at 1x
    px(img, cx - 2, y0 + 1, fol[1])
    px(img, cx + 2, y0 + 1, fol[1])

    # Row 0: Center lobe peak
    px(img, cx, y0, tip_col)

    # Row 1: Left lobe tip, 3px center lobe, right lobe tip
    px(img, cx - 3, y0 + 1, hi_col)
    px(img, cx - 1, y0 + 1, hi_col)
    px(img, cx, y0 + 1, vein_hi)
    px(img, cx + 1, y0 + 1, mid_col)
    px(img, cx + 3, y0 + 1, mid_col)

    # Row 2: Full united 7px span across all three lobes
    px(img, cx - 3, y0 + 2, hi_col)
    px(img, cx - 2, y0 + 2, mid_col)
    px(img, cx - 1, y0 + 2, mid_col)
    px(img, cx, y0 + 2, vein_hi)
    px(img, cx + 1, y0 + 2, mid_col)
    px(img, cx + 2, y0 + 2, sh_col)
    px(img, cx + 3, y0 + 2, sh_col)

    # Row 3: Cupped 5px lower leaf belly
    px(img, cx - 2, y0 + 3, mid_col)
    px(img, cx - 1, y0 + 3, mid_col)
    px(img, cx, y0 + 3, vein_lo)
    px(img, cx + 1, y0 + 3, sh_col)
    px(img, cx + 2, y0 + 3, sh_col)

    # Row 4: Delicate 1px leaf stem
    px(img, cx, y0 + 4, vein_lo)


def draw_green_three_lobed_leaf(img, cx, y0):
    """Draws a crisp 7x5 three-lobed green leaf patch centered at cx, top at y0."""
    fol = PAL["foliage"]
    yel = PAL["yellow"]

    # Bright gold notch pixels ensure crisp 3-lobe separation at 1x
    px(img, cx - 2, y0 + 1, yel[4])
    px(img, cx + 2, y0 + 1, yel[4])

    # Row 0: Center lobe peak
    px(img, cx, y0, fol[3])

    # Row 1: Left lobe tip, 3px center lobe, right lobe tip
    px(img, cx - 3, y0 + 1, fol[3])
    px(img, cx - 1, y0 + 1, fol[4])
    px(img, cx, y0 + 1, fol[1])
    px(img, cx + 1, y0 + 1, fol[2])
    px(img, cx + 3, y0 + 1, fol[2])

    # Row 2: Full united 7px span across all three lobes
    px(img, cx - 3, y0 + 2, fol[3])
    px(img, cx - 2, y0 + 2, fol[3])
    px(img, cx - 1, y0 + 2, fol[2])
    px(img, cx, y0 + 2, fol[1])
    px(img, cx + 1, y0 + 2, fol[2])
    px(img, cx + 2, y0 + 2, fol[1])
    px(img, cx + 3, y0 + 2, fol[1])

    # Row 3: Cupped 5px lower leaf belly
    px(img, cx - 2, y0 + 3, fol[2])
    px(img, cx - 1, y0 + 3, fol[2])
    px(img, cx, y0 + 3, fol[0])
    px(img, cx + 1, y0 + 3, fol[1])
    px(img, cx + 2, y0 + 3, fol[1])

    # Row 4: Delicate 1px leaf stem
    px(img, cx, y0 + 4, fol[0])


def draw_elven_leaf_patch_quilt():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fol = PAL["foliage"]
    yel = PAL["yellow"]
    strw = PAL["straw"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # ------------------------------------------------------------------
    # 1. Opaque Soft Contact Shadow (bottom & right-side ground tuck)
    # ------------------------------------------------------------------
    hline(img, 3, 28, 30, asp[0])
    px(img, 2, 30, asp[1])
    px(img, 29, 30, asp[1])
    hline(img, 5, 12, 29, asp[0])
    hline(img, 18, 25, 29, asp[0])
    px(img, 29, 29, asp[0])
    px(img, 30, 29, asp[1])
    px(img, 30, 28, asp[1])
    px(img, 29, 27, asp[1])

    # ------------------------------------------------------------------
    # 2. Top Plane (3/4 Foreshortened Perspective Trapezoid: y = 1..14)
    #    Neat 2x2 patchwork square stack with stitched borders
    # ------------------------------------------------------------------
    # Top back outline (y = 1)
    hline(img, 5, 15, 1, fol[0])
    hline(img, 16, 25, 1, yel[0])

    # Row y = 2: Tapered corners + back stitched binding border
    px(img, 4, 2, fol[0])
    px(img, 26, 2, yel[0])
    hline(img, 5, 14, 2, fol[1])
    for sx in (6, 8, 12, 14):
        px(img, sx, 2, yel[4])
    px(img, 15, 2, fol[0])
    hline(img, 16, 25, 2, yel[3])
    for sx in (16, 18, 22, 24):
        px(img, sx, 2, yel[1])

    # Rows y = 3..5: Upper patchwork squares (x = 3..27)
    for y in range(3, 6):
        px(img, 3, y, fol[0])
        px(img, 4, y, yel[4] if y in (3, 5) else fol[1])
        hline(img, 5, 13, y, fol[2])
        px(img, 14, y, fol[1])

        px(img, 15, y, crm[5] if y in (3, 5) else fol[0])

        hline(img, 16, 24, y, yel[4])
        px(img, 25, y, yel[3])
        px(img, 26, y, yel[1] if y in (3, 5) else yel[2])
        px(img, 27, y, yel[0])

    # Subtle quilted top-left puff highlights in back patches
    px(img, 5, 3, fol[3])
    px(img, 6, 3, fol[3])
    px(img, 5, 4, fol[3])
    px(img, 16, 3, yel[5])
    px(img, 17, 3, yel[5])
    px(img, 16, 4, yel[5])

    # Rows y = 6..7: Perspective widens to x = 2..28
    for y in range(6, 8):
        px(img, 2, y, fol[0])
        px(img, 3, y, yel[4] if y == 7 else fol[1])
        hline(img, 4, 13, y, fol[1] if y == 7 else fol[2])
        px(img, 14, y, fol[1])

        px(img, 15, y, crm[5] if y == 7 else fol[0])

        hline(img, 16, 25, y, yel[3] if y == 7 else yel[4])
        px(img, 26, y, yel[3])
        px(img, 27, y, yel[1] if y == 7 else yel[2])
        px(img, 28, y, yel[0])

    # Row y = 8: Center Horizontal Stitched Seam
    px(img, 2, 8, fol[0])
    px(img, 3, 8, fol[1])
    hline(img, 4, 14, 8, yel[0])
    for sx in (5, 7, 9, 11, 13):
        px(img, sx, 8, yel[5])
    px(img, 15, 8, fol[0])
    hline(img, 16, 26, 8, fol[0])
    for sx in (17, 19, 23, 25):
        px(img, sx, 8, yel[5])
    px(img, 27, 8, fol[1])
    px(img, 28, 8, fol[0])

    # Rows y = 9..13: Front patchwork squares (Gold left, Forest Green right)
    for y in range(9, 14):
        px(img, 2, y, yel[0])
        px(img, 3, y, yel[1] if y in (9, 11, 13) else yel[3])
        hline(img, 4, 13, y, yel[3] if y == 13 else yel[4])
        px(img, 14, y, yel[3])

        px(img, 15, y, crm[5] if y in (9, 11, 13) else yel[0])

        hline(img, 16, 24, y, fol[1] if y == 13 else fol[2])
        hline(img, 25, 26, y, fol[1])
        px(img, 27, y, yel[3] if y in (9, 11, 13) else fol[1])
        px(img, 28, y, fol[0])

    # Subtle quilted top-left puff highlights in front patches
    px(img, 4, 9, yel[5])
    px(img, 5, 9, yel[5])
    px(img, 4, 10, yel[5])
    px(img, 16, 9, fol[3])
    px(img, 17, 9, fol[3])

    # Draw the 4 Three-Lobed Leaf Patches on the Top Plane
    draw_gold_three_lobed_leaf(img, 10, 3, shaded=False)
    draw_green_three_lobed_leaf(img, 20, 3)
    draw_green_three_lobed_leaf(img, 9, 9)
    draw_gold_three_lobed_leaf(img, 21, 9, shaded=True)

    # Row y = 14: Front Fold Rim / Stitched Crease Highlight
    px(img, 2, 14, yel[0])
    hline(img, 3, 14, 14, yel[5])
    for sx in (5, 7, 9, 11, 13):
        px(img, sx, 14, yel[2])
    px(img, 15, 14, yel[1])
    hline(img, 16, 27, 14, fol[4])
    for sx in (17, 19):
        px(img, sx, 14, yel[4])
    px(img, 27, 14, fol[2])
    px(img, 28, 14, fol[0])

    # ------------------------------------------------------------------
    # 3. Front Face (y = 15..29): 3 Plush S-Folded Quilt Layers
    # ------------------------------------------------------------------
    # --- Layer 1 (y = 15..19): Gold left, Green right, Left U-Fold Loop ---
    for y in range(15, 19):
        px(img, 2, y, yel[0])
        px(img, 28, y, fol[0])

    # Left gold half of Layer 1
    hline(img, 3, 6, 15, yel[5])
    hline(img, 7, 14, 15, yel[4])
    hline(img, 3, 5, 16, yel[4])
    hline(img, 6, 14, 16, yel[3])
    hline(img, 3, 4, 17, yel[4])
    hline(img, 5, 14, 17, yel[2])
    for sx in (6, 8, 10, 12, 14):
        px(img, sx, 17, yel[0])
    hline(img, 3, 4, 18, yel[3])
    hline(img, 5, 14, 18, yel[1])

    # Center vertical stitched seam wrapping down Layer 1
    for y in range(15, 19):
        px(img, 15, y, crm[5] if y % 2 == 1 else yel[0])

    # Right green half of Layer 1
    hline(img, 16, 26, 15, fol[3])
    px(img, 27, 15, fol[2])
    hline(img, 16, 26, 16, fol[2])
    px(img, 27, 16, fol[1])
    hline(img, 16, 27, 17, fol[1])
    for sx in (17, 19):
        px(img, sx, 17, yel[4])
    hline(img, 16, 27, 18, fol[0])
    hline(img, 16, 19, 18, fol[1])

    # Row y = 19: Crease between Layer 1 & Layer 2 + Left U-fold bend + Right pinch
    px(img, 2, 19, yel[0])
    px(img, 3, 19, yel[3])
    px(img, 4, 19, yel[2])
    hline(img, 5, 14, 19, yel[0])
    hline(img, 15, 27, 19, fol[0])
    # x = 28 left transparent on y = 19 for realistic soft folded pinch

    # --- Layer 2 (y = 20..24): Green left, Gold right, Right U-Fold Loop ---
    for y in range(20, 24):
        px(img, 2, y, fol[0])
        px(img, 28, y, yel[0])

    # Left green half of Layer 2 (x = 3..13) with golden leaf lobe peek
    px(img, 3, 20, yel[2])  # U-fold gold binding tucking in
    hline(img, 4, 13, 20, fol[3])
    hline(img, 3, 13, 21, fol[2])
    # Small quilted gold leaf-lobe peek inside middle fold
    px(img, 8, 20, yel[4])
    hline(img, 7, 9, 21, yel[3])
    hline(img, 3, 13, 22, fol[1])
    for sx in (4, 6, 8, 10, 12):
        px(img, sx, 22, yel[4])
    hline(img, 3, 13, 23, fol[1])
    hline(img, 10, 13, 23, fol[0])

    # Layer 2 vertical stitched seam at x = 14
    for y in range(20, 24):
        px(img, 14, y, crm[5] if y % 2 == 0 else fol[0])

    # Right gold half of Layer 2 (x = 15..27) with green leaf-tip peek
    hline(img, 15, 22, 20, yel[3])
    hline(img, 23, 27, 20, yel[2])
    hline(img, 15, 22, 21, yel[3])
    hline(img, 23, 27, 21, yel[2])
    # Small quilted green leaf-lobe peek inside gold fold
    px(img, 18, 20, fol[3])
    hline(img, 17, 19, 21, fol[2])
    hline(img, 15, 25, 22, yel[2])
    hline(img, 26, 27, 22, yel[1])
    for sx in (16, 18, 20, 22, 24):
        px(img, sx, 22, yel[0])
    hline(img, 15, 25, 23, yel[1])
    hline(img, 26, 27, 23, yel[2])

    # Row y = 24: Crease between Layer 2 & Layer 3 + Left pinch + Right U-fold bend
    # x = 2 left transparent on y = 24 for alternating S-fold pinch
    hline(img, 3, 14, 24, fol[0])
    hline(img, 15, 25, 24, yel[0])
    px(img, 26, 24, yel[2])
    px(img, 27, 24, yel[1])
    px(img, 28, 24, yel[0])

    # --- Folded Golden Corner Flap (x = 20..26, y = 14..20) ---
    # Crisp triangular pointed golden corner draping over Layer 1 into Layer 2
    px(img, 20, 14, yel[1])
    hline(img, 21, 25, 14, yel[5])
    px(img, 26, 14, yel[1])

    px(img, 20, 15, yel[0])
    px(img, 21, 15, yel[4])
    px(img, 22, 15, yel[4])
    px(img, 23, 15, yel[3])
    px(img, 24, 15, yel[3])
    px(img, 25, 15, yel[2])
    px(img, 26, 15, yel[0])

    px(img, 20, 16, yel[0])
    px(img, 21, 16, yel[4])
    px(img, 22, 16, yel[1])
    px(img, 23, 16, yel[3])
    px(img, 24, 16, yel[1])
    px(img, 25, 16, yel[2])
    px(img, 26, 16, yel[0])

    px(img, 21, 17, yel[0])
    px(img, 22, 17, yel[4])
    px(img, 23, 17, yel[3])
    px(img, 24, 17, yel[2])
    px(img, 25, 17, yel[0])
    px(img, 26, 17, fol[0])  # Cast shadow on Layer 1

    px(img, 21, 18, yel[0])
    px(img, 22, 18, yel[3])
    px(img, 23, 18, yel[1])
    px(img, 24, 18, yel[2])
    px(img, 25, 18, yel[0])
    px(img, 26, 18, fol[0])

    px(img, 22, 19, yel[0])
    px(img, 23, 19, yel[3])
    px(img, 24, 19, yel[0])

    px(img, 23, 20, yel[0])  # Pointed golden corner tip
    px(img, 24, 20, yel[1])  # Soft shadow on Layer 2

    # --- Layer 3 (y = 25..29): Green / Gold / Green + Pointed Leaf Hems ---
    for y in range(25, 28):
        px(img, 2, y, fol[0])
        px(img, 28, y, fol[0])

    # Left green patch (x = 3..10)
    hline(img, 3, 6, 25, fol[3])
    hline(img, 7, 10, 25, fol[2])
    hline(img, 3, 10, 26, fol[2])
    hline(img, 3, 10, 27, fol[1])
    for sx in (4, 6, 8, 10):
        px(img, sx, 27, yel[3])

    # Seam at x = 11
    for y in range(25, 28):
        px(img, 11, y, strw[4] if y == 26 else fol[0])

    # Center gold patch (x = 12..18)
    hline(img, 12, 18, 25, yel[3])
    hline(img, 12, 18, 26, yel[2])
    hline(img, 14, 16, 26, fol[2])  # Subtle leaf-edge peek
    hline(img, 12, 18, 27, yel[2])
    for sx in (13, 15, 17):
        px(img, sx, 27, yel[0])

    # Seam at x = 19
    for y in range(25, 28):
        px(img, 19, y, strw[4] if y == 26 else yel[0])

    # Right shaded green patch (x = 20..27)
    hline(img, 20, 26, 25, fol[2])
    px(img, 27, 25, yel[1])  # Right U-fold gold binding tucking in
    hline(img, 20, 27, 26, fol[1])
    hline(img, 20, 27, 27, fol[1])
    for sx in (21, 23, 25):
        px(img, sx, 27, yel[2])

    # Bottom Hem & Pointed Leaf-Hem Corners Breaking the Outline (y = 28..29)
    # Left pointed corner hem flaring 1px out to x = 1
    px(img, 1, 28, yel[0])
    px(img, 2, 28, yel[3])
    px(img, 3, 28, fol[1])
    px(img, 4, 28, fol[0])
    hline(img, 2, 3, 29, yel[0])

    # Left-mid arched quilt bottom outline
    hline(img, 5, 11, 28, fol[0])

    # Center pointed golden leaf-hem dipping 1px to y = 29
    px(img, 12, 28, yel[0])
    px(img, 13, 28, yel[2])
    px(img, 14, 28, yel[3])
    px(img, 15, 28, yel[3])
    px(img, 16, 28, yel[2])
    px(img, 17, 28, yel[1])
    px(img, 18, 28, yel[0])
    hline(img, 13, 17, 29, yel[0])

    # Right-mid arched quilt bottom outline
    hline(img, 19, 25, 28, fol[0])

    # Right pointed corner hem flaring 1px out to x = 29
    px(img, 26, 28, fol[0])
    px(img, 27, 28, fol[1])
    px(img, 28, 28, yel[2])
    px(img, 29, 28, yel[0])
    hline(img, 27, 28, 29, yel[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_elven_leaf_patch_quilt()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-elven-leaf-patch-quilt.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()