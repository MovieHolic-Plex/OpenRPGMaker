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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def draw_peel(px, x0: int, y0: int, variant: int) -> None:
    """Draw one upright flat square-headed wooden bread peel leaning back in 3/4 view."""
    c = PAL["cedar"]

    # --- 8x8 flat square wooden paddle at top (x0..x0+7, y0..y0+7) ---
    # Top square outline
    for dx in range(8):
        px[x0 + dx, y0] = c[0]

    # Left & right vertical outlines of square paddle
    for dy in range(1, 7):
        px[x0, y0 + dy] = c[0]
        px[x0 + 7, y0 + dy] = c[0]

    # Row dy=1: Beveled thin leading blade edge (tilted toward top-left light)
    if variant < 2:
        bevel_row1 = [c[6], c[6], c[6], c[6], c[5], c[5]]
    else:
        bevel_row1 = [c[6], c[6], c[6], c[5], c[5], c[4]]
    for i, col in enumerate(bevel_row1):
        px[x0 + 1 + i, y0 + 1] = col

    # Row dy=2: Bevel transition ridge into flat wooden board
    bevel_row2 = [c[5], c[5], c[4], c[4], c[4], c[3]] if variant != 2 else [c[5], c[4], c[4], c[4], c[3], c[3]]
    for i, col in enumerate(bevel_row2):
        px[x0 + 1 + i, y0 + 2] = col

    # Rows dy=3..5: Broad flat square wooden face with subtle vertical plank grain
    for dy in (3, 4, 5):
        px[x0 + 1, y0 + dy] = c[5] if (dy < 5 and variant != 2) else c[4]
        px[x0 + 2, y0 + dy] = c[4]
        px[x0 + 3, y0 + dy] = c[4] if dy == 3 else c[3]
        px[x0 + 4, y0 + dy] = c[3] if (dy == 5 or variant == 2) else c[4]
        px[x0 + 5, y0 + dy] = c[3]
        px[x0 + 6, y0 + dy] = c[2]

    # Individual handcrafted vertical wood-grain accents per peel
    if variant == 0:
        px[x0 + 2, y0 + 4] = c[3]
        px[x0 + 2, y0 + 5] = c[3]
        px[x0 + 4, y0 + 3] = c[5]
    elif variant == 1:
        px[x0 + 3, y0 + 3] = c[5]
        px[x0 + 3, y0 + 4] = c[4]
        px[x0 + 5, y0 + 4] = c[2]
    else:
        px[x0 + 2, y0 + 3] = c[5]
        px[x0 + 4, y0 + 4] = c[3]
        px[x0 + 5, y0 + 5] = c[2]

    # Row dy=6: Lower paddle face showing front-bottom board thickness & central handle spine
    px[x0 + 1, y0 + 6] = c[2]
    px[x0 + 2, y0 + 6] = c[2]
    px[x0 + 3, y0 + 6] = c[5] if variant != 2 else c[4]
    px[x0 + 4, y0 + 6] = c[3]
    px[x0 + 5, y0 + 6] = c[1]
    px[x0 + 6, y0 + 6] = c[1]

    # Row dy=7: Crisp flat bottom shoulders of square blade + carved neck transition
    px[x0 + 0, y0 + 7] = c[0]
    px[x0 + 1, y0 + 7] = c[0]
    px[x0 + 2, y0 + 7] = c[2]
    px[x0 + 3, y0 + 7] = c[5] if variant != 2 else c[4]
    px[x0 + 4, y0 + 7] = c[3]
    px[x0 + 5, y0 + 7] = c[1]
    px[x0 + 6, y0 + 7] = c[0]
    px[x0 + 7, y0 + 7] = c[0]

    # --- Long straight wooden handle (x0+2..x0+5, y = y0+8 .. 24) ---
    hx = x0 + 2
    for y in range(y0 + 8, 24):
        px[hx, y] = c[0]
        px[hx + 3, y] = c[0]

        if y <= 14:
            left_col = c[5] if variant != 2 else c[4]
            right_col = c[3]
        elif y <= 21:
            left_col = c[4]
            right_col = c[2]
        else:
            left_col = c[3]
            right_col = c[1]

        # Subtle wood grain highlight along shaft
        if y == 17 + (variant % 2):
            left_col = c[5]

        px[hx + 1, y] = left_col
        px[hx + 2, y] = right_col

    # Handle bottom outline tucked inside the base trough (behind the y=25 front lip)
    for dx in range(4):
        px[hx + dx, 24] = c[0]


def make_bread_peel_screen() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    dw = PAL["darkwood"]
    st = PAL["steel"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the stand (shifted slightly bottom-right)
    for x in range(2, 31):
        px[x, 30] = sh[1] if (x <= 3 or x >= 29) else sh[0]

    # 2. Low horizontal rail crossbar behind the peels (x=4..27, y=12..17)
    # 3/4 top plane at y=13..14, front face at y=15..16, outlines at y=12 and y=17
    for x in range(4, 28):
        px[x, 12] = dw[0]
        px[x, 13] = dw[4] if x < 19 else dw[3]  # Rail top plane (back)
        px[x, 14] = dw[5] if x < 19 else dw[4]  # Rail top plane (lit front-top edge)
        px[x, 15] = dw[3] if x < 19 else dw[2]  # Rail front face (upper)
        px[x, 16] = dw[2] if x < 18 else dw[1]  # Rail front face (lower shaded)
        px[x, 17] = dw[0]

    # Subtle wood grain on visible rail spans
    px[10, 13] = dw[5]
    px[11, 13] = dw[5]
    px[20, 14] = dw[3]
    px[10, 15] = dw[4]
    px[21, 15] = dw[3]

    # Occlusion shadows cast rightward onto the rail by the leaning peel handles
    for sx in (8, 18):
        px[sx, 13] = dw[2]
        px[sx, 14] = dw[3]
        px[sx, 15] = dw[1]
        px[sx, 16] = dw[1]

    # 3. 3/4 Base foot trough (back outline & recessed inner channel, x=1..30, y=21..24)
    for x in range(1, 31):
        px[x, 21] = dw[0]
    px[1, 22] = dw[0]
    px[30, 22] = dw[0]
    for x in range(2, 30):
        if x < 14:
            px[x, 22] = dw[5]
        elif x < 24:
            px[x, 22] = dw[4]
        else:
            px[x, 22] = dw[3]

    for y in (23, 24):
        px[1, y] = dw[0]
        px[30, y] = dw[0]
        px[2, y] = dw[4]   # Left side rim of base top plane
        px[3, y] = dw[1]   # Inner shadow of left rim
        px[29, y] = dw[3]  # Right side rim of base top plane
        for x in range(4, 29):
            if y == 23:
                px[x, y] = dw[2]
            else:
                px[x, y] = dw[3] if x < 21 else dw[2]

    # Diagonal cast shadows inside the trough top plane going back-right from each leaning handle
    for hx_right in (8, 18):
        px[hx_right, 24] = dw[1]
        px[hx_right, 23] = dw[1]
        px[hx_right + 1, 23] = dw[1]
        px[hx_right + 1, 22] = dw[2]
    px[28, 24] = dw[1]
    px[28, 23] = dw[1]

    # 4. Left & right end posts supporting the low rail (x=1..4 and x=27..30, y=11..23)
    # Left post wrought-iron cap (3/4 top face at y=12..13)
    for x in range(1, 5):
        px[x, 11] = st[0]
        px[x, 14] = st[0]
    px[1, 12], px[2, 12], px[3, 12], px[4, 12] = st[0], st[5], st[4], st[0]
    px[1, 13], px[2, 13], px[3, 13], px[4, 13] = st[0], st[3], st[2], st[0]

    # Left wooden post shaft
    for y in range(15, 23):
        px[1, y] = dw[0]
        px[2, y] = dw[4] if y < 19 else dw[3]
        px[3, y] = dw[2] if y < 22 else dw[1]
        px[4, y] = dw[0]
    px[2, 23] = dw[1]
    px[3, 23] = dw[1]

    # Right post wrought-iron cap (3/4 top face at y=12..13)
    for x in range(27, 31):
        px[x, 11] = st[0]
        px[x, 14] = st[0]
    px[27, 12], px[28, 12], px[29, 12], px[30, 12] = st[0], st[4], st[3], st[0]
    px[27, 13], px[28, 13], px[29, 13], px[30, 13] = st[0], st[3], st[2], st[0]

    # Right wooden post shaft
    for y in range(15, 23):
        px[27, y] = dw[0]
        px[28, y] = dw[2] if (y in (15, 16)) else (dw[3] if y < 19 else dw[2])
        px[29, y] = dw[1]
        px[30, y] = dw[0]
    px[28, 23] = dw[1]
    px[29, 23] = dw[1]

    # 5. Three flat square-headed wooden bread peels leaning side by side against the rail
    draw_peel(px, x0=2, y0=2, variant=0)
    draw_peel(px, x0=12, y0=1, variant=1)
    draw_peel(px, x0=22, y0=2, variant=2)

    # 6. Foreground front retaining lip & front face of the base trough (y=25..29)
    # Holds the peel handles inside the trough from the front
    for x in range(4, 28):
        px[x, 25] = dw[5] if x < 19 else dw[4]  # Bright top edge of front retaining lip
        px[x, 26] = dw[3] if x < 18 else dw[2]  # Upper front face
        px[x, 27] = dw[2] if x < 20 else dw[1]  # Mid front face
        px[x, 28] = dw[1]                       # Lower shaded bevel
        px[x, 29] = dw[0]                       # Bottom outline

    # Subtle ambient contact shading & plank grain on the wooden front retaining lip/face
    for hx_mid in (6, 16, 26):
        px[hx_mid, 25] = dw[3]
    px[8, 26], px[9, 26], px[10, 26] = dw[4], dw[4], dw[4]
    px[18, 26], px[19, 26] = dw[3], dw[3]
    px[13, 27], px[22, 27] = dw[1], dw[1]

    # Wrought-iron corner straps wrapping the front corners of the base trough
    # Left iron strap (x=1..3, y=24..29)
    for x in range(1, 4):
        px[x, 24] = st[0]
        px[x, 29] = st[0]
    for y in range(25, 29):
        px[1, y] = st[0]
        px[3, y] = st[0]
    px[2, 25] = st[5]  # Top plane of iron strap wrap
    px[2, 26] = st[3]
    px[2, 27] = st[4]  # Rivet highlight
    px[2, 28] = st[2]

    # Right iron strap (x=28..30, y=24..29)
    for x in range(28, 31):
        px[x, 24] = st[0]
        px[x, 29] = st[0]
    for y in range(25, 29):
        px[28, y] = st[0]
        px[30, y] = st[0]
    px[29, 25] = st[4]  # Top plane of right iron strap wrap
    px[29, 26] = st[2]
    px[29, 27] = st[3]  # Rivet highlight
    px[29, 28] = st[1]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-tavern-bread-peel-screen"
    img = make_bread_peel_screen()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()