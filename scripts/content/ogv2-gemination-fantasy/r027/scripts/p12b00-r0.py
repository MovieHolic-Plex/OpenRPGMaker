import os
import sys
from PIL import Image

PALETTE = {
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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def draw_scroll_face(
    px,
    x0: int,
    y0: int,
    direction: str,
    bright: int,
    top_rim_color: tuple[int, int, int, int],
    left_rim_color: tuple[int, int, int, int],
    right_rim_color: tuple[int, int, int, int],
) -> None:
    """Draw a 9x6 elliptical scroll end with a crisp 1px dark spiral curl."""
    C = RAMP["cream"]
    # Brightness levels clamped within cream[2..6] so C[0] spiral always pops
    hi = C[min(6, bright)]
    lt = C[min(6, bright - 1)]
    md = C[max(3, bright - 2)]
    sh = C[max(2, bright - 3)]
    dk = C[0]

    # Top and bottom rounded ellipse edges (dx = 2..6)
    for dx in range(2, 7):
        px[x0 + dx, y0 + 0] = top_rim_color
        px[x0 + dx, y0 + 5] = dk

    # Row 1 (dy = 1): rounded shoulders + upper parchment turn
    px[x0 + 1, y0 + 1] = left_rim_color
    px[x0 + 2, y0 + 1] = hi
    px[x0 + 3, y0 + 1] = hi
    px[x0 + 4, y0 + 1] = lt
    px[x0 + 5, y0 + 1] = lt
    px[x0 + 6, y0 + 1] = md
    px[x0 + 7, y0 + 1] = right_rim_color

    # Rows 2..3 outer vertical walls
    px[x0 + 0, y0 + 2] = dk
    px[x0 + 8, y0 + 2] = dk
    px[x0 + 0, y0 + 3] = dk
    px[x0 + 8, y0 + 3] = dk

    # Row 4 outer rounded walls
    px[x0 + 1, y0 + 4] = dk
    px[x0 + 7, y0 + 4] = dk

    if direction == "ccw":
        # Row 2: left cheek + top spiral bar (dx = 3..5) + right cheek
        px[x0 + 1, y0 + 2] = hi
        px[x0 + 2, y0 + 2] = lt
        px[x0 + 3, y0 + 2] = dk
        px[x0 + 4, y0 + 2] = dk
        px[x0 + 5, y0 + 2] = dk
        px[x0 + 6, y0 + 2] = lt
        px[x0 + 7, y0 + 2] = md

        # Row 3: left cheek + spiral sides (dx = 3, 5) around bright core (dx = 4) + right cheek
        px[x0 + 1, y0 + 3] = hi
        px[x0 + 2, y0 + 3] = lt
        px[x0 + 3, y0 + 3] = dk
        px[x0 + 4, y0 + 3] = C[6]
        px[x0 + 5, y0 + 3] = dk
        px[x0 + 6, y0 + 3] = md
        px[x0 + 7, y0 + 3] = sh

        # Row 4: outer flap + spiral stem rising at dx = 3 + inward lower curl
        px[x0 + 2, y0 + 4] = md
        px[x0 + 3, y0 + 4] = dk
        px[x0 + 4, y0 + 4] = lt
        px[x0 + 5, y0 + 4] = md
        px[x0 + 6, y0 + 4] = sh
    else:
        # CW mirrored spiral: rises from dx = 5, curls over top to dx = 3 around core dx = 4
        px[x0 + 1, y0 + 2] = hi
        px[x0 + 2, y0 + 2] = lt
        px[x0 + 3, y0 + 2] = dk
        px[x0 + 4, y0 + 2] = dk
        px[x0 + 5, y0 + 2] = dk
        px[x0 + 6, y0 + 2] = lt
        px[x0 + 7, y0 + 2] = md

        px[x0 + 1, y0 + 3] = hi
        px[x0 + 2, y0 + 3] = lt
        px[x0 + 3, y0 + 3] = dk
        px[x0 + 4, y0 + 3] = C[6]
        px[x0 + 5, y0 + 3] = dk
        px[x0 + 6, y0 + 3] = md
        px[x0 + 7, y0 + 3] = sh

        px[x0 + 2, y0 + 4] = lt
        px[x0 + 3, y0 + 4] = md
        px[x0 + 4, y0 + 4] = lt
        px[x0 + 5, y0 + 4] = dk
        px[x0 + 6, y0 + 4] = sh


def build_scroll_pyramid() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    C = RAMP["cream"]
    R = RAMP["red"]
    W = RAMP["wood"]
    INK = RAMP["ink"]
    ASP = RAMP["asphalt"]

    # ------------------------------------------------------------------
    # 1. Plain wooden board in 3/4 top-down view (x = 0..30, y = 7..15)
    # ------------------------------------------------------------------
    # Back outline & side outlines of the board's top plane
    for x in range(0, 31):
        px[x, 7] = W[0]
    for y in range(8, 15):
        px[0, y] = W[0]
        px[30, y] = W[0]

    # Receding flat top surface of the wooden board (y = 8..13)
    for y in range(8, 14):
        for x in range(1, 30):
            if x <= 3:
                px[x, y] = W[6] if (x == 1 and y in (8, 9, 13)) else W[5]
            elif x >= 27:
                px[x, y] = W[4] if x == 28 else W[3]
            else:
                px[x, y] = W[2]

    # Subtle wood grain & cast shadows on the board's top surface near scroll bases
    px[2, 10] = W[4]
    px[2, 11] = W[2]
    px[3, 9] = W[2]
    px[3, 12] = W[1]
    px[4, 13] = W[2]

    px[27, 9] = W[2]
    px[27, 12] = W[1]
    px[26, 13] = W[2]
    px[29, 13] = W[3]

    # Under-scroll valley shadows on the top lip of the board (y = 12..13)
    px[11, 12] = W[1]
    px[19, 12] = W[1]
    for vx in (10, 11, 12, 18, 19, 20):
        px[vx, 13] = W[1] if vx in (11, 19) else W[2]

    # Solid wooden plank front face (y = 14) with natural grain & top-left lighting
    front_plank = [
        W[5], W[5], W[4], W[4], W[3], W[3], W[4], W[4], W[3], W[4],
        W[4], W[3], W[2], W[3], W[3], W[4], W[3], W[3], W[4], W[3],
        W[2], W[3], W[3], W[3], W[2], W[3], W[2], W[2], W[2],
    ]
    for i, col in enumerate(front_plank):
        px[1 + i, 14] = col

    # Board bottom outline + weighted opaque contact shadow (y = 15 and x = 31)
    for x in range(1, 30):
        px[x, 15] = INK[0] if 5 <= x <= 25 else W[0]
    px[30, 15] = ASP[0]
    px[31, 9] = ASP[1]
    for y in range(10, 14):
        px[31, y] = ASP[0]
    px[31, 14] = ASP[1]

    # ------------------------------------------------------------------
    # 2. Bottom row receding 3/4 cylindrical scroll barrels (B1, B2, B3)
    # ------------------------------------------------------------------
    # B1 (bottom-left, x = 3..11): plain cream parchment barrel on left flank
    px[5, 4] = C[0]
    px[6, 4] = C[0]
    px[4, 5] = C[0]
    px[5, 5] = C[6]
    px[6, 5] = C[5]
    px[3, 6] = C[0]
    px[4, 6] = C[5]
    px[5, 6] = C[6]
    px[6, 6] = C[5]
    px[3, 7] = C[0]
    px[4, 7] = C[5]
    px[5, 7] = C[6]
    px[6, 7] = C[6]
    px[7, 7] = C[4]
    px[3, 8] = C[0]
    px[4, 8] = C[5]

    # B3 (bottom-right, x = 19..27): cream barrel tied with the 2nd RED RIBBON
    px[24, 4] = C[0]
    px[25, 4] = C[0]
    # Cream parchment visible behind B3's red ribbon
    px[24, 5] = C[5]
    px[25, 5] = C[4]
    px[26, 5] = C[0]
    # Red ribbon wrapping around B3's barrel + knot on right (y = 6..8)
    px[24, 6] = R[4]
    px[25, 6] = R[3]
    px[26, 6] = R[2]
    px[27, 6] = R[5]
    px[28, 6] = R[0]
    # Cream parchment visible in front of B3's curved red ribbon + ribbon tail
    px[23, 7] = C[4]
    px[24, 7] = C[5]
    px[25, 7] = C[4]
    px[26, 7] = R[2]
    px[27, 7] = R[0]
    px[28, 7] = R[3]
    px[29, 7] = R[0]
    px[26, 8] = R[1]
    px[27, 8] = R[0]
    px[28, 8] = R[0]

    # ------------------------------------------------------------------
    # 3. Bottom row 3 scroll front faces with crisp dark spiral curls
    # ------------------------------------------------------------------
    # B1 (bottom-left): x = 3..11, y = 8..13, CW spiral
    draw_scroll_face(
        px,
        x0=3,
        y0=8,
        direction="cw",
        bright=6,
        top_rim_color=C[1],
        left_rim_color=C[1],
        right_rim_color=C[0],
    )
    # B2 (bottom-middle): x = 11..19, y = 8..13, CCW spiral
    draw_scroll_face(
        px,
        x0=11,
        y0=8,
        direction="ccw",
        bright=5,
        top_rim_color=C[0],
        left_rim_color=C[0],
        right_rim_color=C[0],
    )
    # B3 (bottom-right): x = 19..27, y = 8..13, CW spiral
    draw_scroll_face(
        px,
        x0=19,
        y0=8,
        direction="cw",
        bright=5,
        top_rim_color=C[1],
        left_rim_color=C[0],
        right_rim_color=C[1],
    )

    # Seal recessed valley crevices between touching bottom scrolls
    px[11, 9] = C[0]
    px[19, 9] = C[0]
    px[15, 7] = C[2]

    # ------------------------------------------------------------------
    # 4. Top row receding 3/4 cylindrical scroll barrels (T1, T2)
    # ------------------------------------------------------------------
    # T1 (top-left, x = 7..15): barrel tied with 1st RED RIBBON + bow on top
    for x in range(9, 14):
        px[x, 0] = R[0]
    px[8, 1] = R[0]
    px[9, 1] = R[3]
    px[10, 1] = R[5]  # left bow loop
    px[11, 1] = R[2]  # center knot
    px[12, 1] = R[5]  # right bow loop
    px[13, 1] = R[2]
    px[14, 1] = R[0]

    # Curved ribbon down T1 flanks + bright cream barrel in front of ribbon
    px[7, 2] = R[0]
    px[8, 2] = R[4]
    px[9, 2] = C[6]
    px[10, 2] = C[6]
    px[11, 2] = C[5]
    px[12, 2] = C[5]
    px[13, 2] = C[4]
    px[14, 2] = R[2]
    px[15, 2] = C[0]

    px[7, 3] = R[0]
    px[8, 3] = R[3]
    px[14, 3] = R[1]
    px[15, 3] = C[0]

    # T2 (top-right, x = 15..23): plain cream parchment barrel for clear contrast
    for x in range(17, 22):
        px[x, 0] = C[0]
    px[16, 1] = C[0]
    px[17, 1] = C[5]
    px[18, 1] = C[6]
    px[19, 1] = C[6]
    px[20, 1] = C[5]
    px[21, 1] = C[4]
    px[22, 1] = C[0]

    px[16, 2] = C[5]
    px[17, 2] = C[6]
    px[18, 2] = C[6]
    px[19, 2] = C[5]
    px[20, 2] = C[4]
    px[21, 2] = C[4]
    px[22, 2] = C[3]
    px[23, 2] = C[0]

    px[16, 3] = C[4]
    px[22, 3] = C[3]
    px[23, 3] = C[0]

    # ------------------------------------------------------------------
    # 5. Top row 2 scroll front faces nestled in 3-2 grooves (T1, T2)
    # ------------------------------------------------------------------
    # T1 (top-left): x = 7..15, y = 3..8, CCW spiral
    draw_scroll_face(
        px,
        x0=7,
        y0=3,
        direction="ccw",
        bright=6,
        top_rim_color=C[1],
        left_rim_color=C[1],
        right_rim_color=C[1],
    )
    # T2 (top-right): x = 15..23, y = 3..8, CW spiral
    draw_scroll_face(
        px,
        x0=15,
        y0=3,
        direction="cw",
        bright=5,
        top_rim_color=C[1],
        left_rim_color=C[1],
        right_rim_color=C[1],
    )
    # Valley seam between T1 and T2 at x = 15, y = 4
    px[15, 4] = C[0]

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_scroll_pyramid()
    verify_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-library-scroll-pyramid.png"))


if __name__ == "__main__":
    main()