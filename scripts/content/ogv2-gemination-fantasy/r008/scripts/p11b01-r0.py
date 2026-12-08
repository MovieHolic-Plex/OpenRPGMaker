import math
import os
import random
import sys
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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        set_px(img, x, y, color)


def draw_thin_plate(img, x0, y0, width, edge_kind, tilt, bore_dx, bore_w, show_under_plate=False):
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    orange = PAL["orange"]

    def y_shift(dx):
        if tilt > 0:
            return 1 if dx >= width - 3 else 0
        if tilt < 0:
            return 1 if dx <= 2 else 0
        return 0

    # Soft cast shadow onto underlying plates (1px right and 1px below)
    shadow_col = steel[1]
    for dx in range(1, width):
        sx = x0 + dx
        sy = y0 + 7 + y_shift(dx) + 1
        if 0 <= sx < img.width and 0 <= sy < img.height:
            cur = img.getpixel((sx, sy))
            if cur[3] == 255 and cur in (steel[3], steel[4], steel[5], steel[6]):
                set_px(img, sx, sy, shadow_col)
    for dy in range(1, 7):
        sx = x0 + width
        sy = y0 + dy + y_shift(width - 1)
        if 0 <= sx < img.width and 0 <= sy < img.height:
            cur = img.getpixel((sx, sy))
            if cur[3] == 255 and cur in (steel[3], steel[4], steel[5], steel[6]):
                set_px(img, sx, sy, steel[2])

    # Draw solid plate body (top face dy=1..5, front stepped edge dy=6, thin dark outlines dy=0 and dy=7)
    for dx in range(width):
        ys = y_shift(dx)
        px_x = x0 + dx

        # Chamfer extreme back outer corners by 1px for forged plate silhouette
        top_start = 1 if (dx == 0 and tilt >= 0) or (dx == width - 1 and tilt <= 0) else 0

        for dy in range(top_start, 8):
            px_y = y0 + dy + ys
            if dy == top_start or dx == 0 or dx == width - 1:
                if dy == 6 and (dx == 0 or dx == width - 1):
                    col = orange[0] if edge_kind == "copper" else kuro[0]
                elif dy == 7:
                    col = orange[0] if edge_kind == "copper" else kuro[0]
                else:
                    col = steel[0]
            elif dy == 7:
                col = orange[0] if edge_kind == "copper" else kuro[0]
            elif dy == 6:
                # Stepped front face alternating metallic copper and charcoal
                if edge_kind == "copper":
                    if dx <= 2:
                        col = orange[5] if dx == 1 else orange[4]
                    elif dx <= width - 5:
                        col = orange[3]
                    else:
                        col = orange[2]
                else:
                    if dx <= 3:
                        col = kuro[4]
                    elif dx <= width - 5:
                        col = kuro[3]
                    else:
                        col = kuro[2]
            else:
                # 3/4 top iron face with top-left lighting
                if dy == 1 and dx <= width - 4:
                    col = steel[6] if dx in (1, 2) else steel[5]
                elif dx == 1 and dy <= 4:
                    col = steel[5]
                elif dy == 5:
                    col = steel[5] if dx <= 4 else steel[4]
                elif dx >= width - 3 or (dy >= 4 and dx >= width - 4):
                    col = steel[3]
                else:
                    col = steel[4]
            set_px(img, px_x, px_y, col)

    # Subtle forged hammer texture on top iron face
    set_px(img, x0 + 2, y0 + 3 + y_shift(2), steel[3])
    set_px(img, x0 + width - 3, y0 + 2 + y_shift(width - 3), steel[5])

    # Round punched bore through the plate's top face (dy=2..4, dx=bore_dx..bore_dx+bore_w-1)
    bx0 = bore_dx
    bx1 = bore_dx + bore_w - 1
    inner_wall = orange[1] if edge_kind == "copper" else kuro[1]

    for dy in (2, 3, 4):
        c0 = bx0 + 1 if dy in (2, 4) else bx0
        c1 = bx1 - 1 if dy in (2, 4) else bx1
        for dx in range(c0, c1 + 1):
            px_x = x0 + dx
            px_y = y0 + dy + y_shift(dx)
            if dy == 2:
                # Visible inner vertical bore thickness wall
                set_px(img, px_x, px_y, inner_wall)
            else:
                if show_under_plate and dx >= c1 - 1 and dy == 3:
                    set_px(img, px_x, px_y, kuro[2])
                else:
                    set_px(img, px_x, px_y, kuro[0])

    # Crisp rim bevel around the punched bore (shaded top-left rim, lit bottom-right lip)
    set_px(img, x0 + bx0, y0 + 2 + y_shift(bx0), steel[2])
    set_px(img, x0 + bx1, y0 + 2 + y_shift(bx1), steel[2])
    set_px(img, x0 + bx1, y0 + 4 + y_shift(bx1), steel[6])
    set_px(img, x0 + bx1 - 1, y0 + 5 + y_shift(bx1 - 1), steel[6])
    set_px(img, x0 + bx0, y0 + 4 + y_shift(bx0), steel[3])


def build_plate_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow underneath the offset stack
    hline(img, 2, 10, 13, ink[0])
    hline(img, 11, 17, 14, ink[0])
    hline(img, 14, 17, 13, asphalt[0])
    hline(img, 20, 29, 15, ink[0])
    set_px(img, 1, 13, asphalt[0])
    set_px(img, 30, 15, asphalt[0])

    # 5 thin square iron plates stacked askew with generous horizontal & vertical offsets;
    # every plate exposes its top face, round punched bore, thin dark border, and alternating copper/charcoal front edge
    plates = [
        # (x0, y0, width, edge_kind, tilt, bore_dx, bore_w, show_under_plate)
        (18, 7, 13, "copper", -1, 4, 6, False),
        (13, 5, 13, "charcoal", 1, 4, 6, False),
        (8, 3, 13, "copper", -1, 4, 6, False),
        (3, 1, 13, "charcoal", 0, 3, 6, False),
        (1, 5, 13, "copper", 1, 3, 7, True),
    ]

    for spec in plates:
        draw_thin_plate(img, *spec)

    return img


def build_swarf():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    O = PAL["orange"][0]  # #4a2028 darkest copper outline & deep coil shadow
    D = PAL["orange"][1]  # #783420 dark shaded copper underside
    M = PAL["orange"][2]  # #a85420 mid copper body
    B = PAL["orange"][3]  # #d07a2c bright freshly-cut orange copper
    H = PAL["orange"][4]  # #e8a448 golden-copper lit curl ridge
    S = PAL["orange"][5]  # #f6cc7c bright specular highlight
    K = PAL["ink"][0]     # #1a1226 opaque contact shadow
    C = PAL["cha"][0]     # #24142a warm outer contact shadow

    # 1. Soft opaque ground contact shadow
    hline(img, 4, 11, 14, K)
    set_px(img, 3, 14, C)
    set_px(img, 12, 14, C)
    set_px(img, 2, 13, C)
    hline(img, 6, 9, 13, K)
    set_px(img, 13, 13, C)

    # 2. Upright hollow copper loop rising above the heap (x=3..11, y=0..5, open hole at x=6..8, y=3..4)
    hline(img, 5, 9, 0, O)
    hline(img, 4, 10, 1, O)
    hline(img, 5, 9, 1, H)
    set_px(img, 5, 1, S)
    set_px(img, 9, 1, B)

    hline(img, 3, 11, 2, O)
    set_px(img, 4, 2, S)
    set_px(img, 5, 2, H)
    set_px(img, 10, 2, M)

    # Left & right limbs of upright loop around transparent center opening (6..8, 3..4)
    vline(img, 3, 3, 4, O)
    set_px(img, 4, 3, H)
    set_px(img, 4, 4, B)
    vline(img, 5, 3, 4, O)

    vline(img, 9, 3, 4, O)
    set_px(img, 10, 3, M)
    set_px(img, 10, 4, D)
    vline(img, 11, 3, 4, O)

    # 3. Low wide tangled heap base silhouette in darkest copper outline (x=0..15, y=5..13)
    hline(img, 11, 13, 4, O)
    hline(img, 1, 14, 5, O)
    draw.rectangle([0, 6, 15, 9], fill=O)
    hline(img, 1, 15, 10, O)
    hline(img, 1, 14, 11, O)
    hline(img, 1, 14, 12, O)
    hline(img, 3, 5, 13, O)
    hline(img, 10, 12, 13, O)

    # Connect upright loop into heap
    set_px(img, 4, 5, B)

    # 4. Left helical corkscrew shaving (x=1..5, y=6..10)
    set_px(img, 1, 6, S)
    set_px(img, 2, 6, H)
    set_px(img, 3, 6, H)
    set_px(img, 4, 6, B)
    set_px(img, 1, 7, H)
    # Dark inner spiral trough at (2..3, 7) remains O
    set_px(img, 4, 7, M)
    set_px(img, 1, 8, H)
    set_px(img, 2, 8, B)
    set_px(img, 4, 8, D)
    set_px(img, 1, 9, B)
    set_px(img, 2, 9, M)
    set_px(img, 2, 10, D)

    # 5. Upper-right curly spiral ribbon (x=10..14, y=5..8)
    set_px(img, 10, 5, S)
    set_px(img, 11, 5, H)
    set_px(img, 12, 5, H)
    set_px(img, 13, 5, B)
    # Dark inner hollow at (10..12, 6) remains O
    set_px(img, 13, 6, B)
    set_px(img, 14, 6, M)
    set_px(img, 12, 7, H)
    set_px(img, 13, 7, B)
    set_px(img, 14, 7, M)
    set_px(img, 12, 8, D)
    set_px(img, 13, 8, B)
    set_px(img, 14, 8, M)

    # 6. Center overlapping spiral ribbon (x=7..9, y=6..8)
    set_px(img, 7, 6, S)
    set_px(img, 8, 6, H)
    set_px(img, 7, 7, H)
    set_px(img, 8, 7, B)
    set_px(img, 9, 7, M)
    set_px(img, 8, 8, B)
    set_px(img, 9, 8, M)

    # 7. Front-left curling ribbon ending in a broad freshly-cut bright orange face (x=3..8, y=9..12)
    set_px(img, 5, 9, S)
    set_px(img, 6, 9, H)
    set_px(img, 7, 9, H)
    set_px(img, 8, 9, B)
    set_px(img, 5, 10, B)
    set_px(img, 6, 10, B)
    set_px(img, 7, 10, M)
    # Broad freshly cut orange end facing forward-left
    set_px(img, 3, 11, H)
    set_px(img, 4, 11, B)
    set_px(img, 5, 11, B)
    set_px(img, 6, 11, M)
    set_px(img, 3, 12, B)
    set_px(img, 4, 12, B)
    set_px(img, 5, 12, M)

    # 8. Front-right curling ribbon ending in a second broad freshly-cut orange face (x=9..14, y=9..12)
    set_px(img, 11, 9, S)
    set_px(img, 12, 9, H)
    set_px(img, 13, 9, H)
    set_px(img, 14, 9, B)
    set_px(img, 11, 10, H)
    set_px(img, 12, 10, B)
    set_px(img, 13, 10, B)
    set_px(img, 14, 10, M)
    # Broad freshly cut orange end facing forward-right
    set_px(img, 9, 11, S)
    set_px(img, 10, 11, H)
    set_px(img, 11, 11, B)
    set_px(img, 12, 11, B)
    set_px(img, 13, 11, M)
    set_px(img, 10, 12, B)
    set_px(img, 11, 12, B)
    set_px(img, 12, 12, M)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-plate-stack", (32, 16), build_plate_stack()),
        ("fa-dwarven-swarf", (16, 16), build_swarf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()