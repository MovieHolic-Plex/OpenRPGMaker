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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w: int, h: int, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(px, w, h, x, y, color)


def vline(px, w: int, h: int, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        put(px, w, h, x, y, color)


def rect(px, w: int, h: int, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(px, w, h, x, y, color)


def draw_sandstone_crescent_lounger() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    maple = PAL["maple"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow (opaque dark ramp pixels only)
    hline(px, w, h, 5, 13, 28, pave[0])
    hline(px, w, h, 6, 12, 28, ink[0])
    hline(px, w, h, 13, 36, 27, pave[0])
    hline(px, w, h, 15, 34, 27, ink[0])
    hline(px, w, h, 37, 45, 28, pave[0])
    hline(px, w, h, 38, 44, 28, ink[0])
    put(px, w, h, 45, 27, pave[0])

    # 2. Sandstone lower base: left & right carved pedestal feet + dark front undercut
    # Left pedestal foot (x = 4..12, y = 24..27)
    hline(px, w, h, 4, 12, 27, cha[0])
    vline(px, w, h, 4, 24, 26, cedar[0])
    put(px, w, h, 5, 24, cedar[4])
    hline(px, w, h, 6, 11, 24, cedar[3])
    put(px, w, h, 12, 24, cedar[2])
    hline(px, w, h, 5, 10, 25, cedar[5])
    put(px, w, h, 5, 25, cedar[6])
    put(px, w, h, 11, 25, cedar[3])
    hline(px, w, h, 5, 10, 26, cedar[3])
    put(px, w, h, 5, 26, cedar[4])
    put(px, w, h, 11, 26, cedar[2])
    vline(px, w, h, 12, 25, 26, cha[0])

    # Deep dark recessed undercut along front center (x = 13..36, y = 25..26)
    hline(px, w, h, 13, 36, 24, cha[3])
    hline(px, w, h, 13, 36, 25, cha[0])
    hline(px, w, h, 13, 36, 26, cha[1])
    hline(px, w, h, 13, 15, 26, ink[0])
    hline(px, w, h, 34, 36, 26, ink[0])
    put(px, w, h, 24, 26, cha[0])
    put(px, w, h, 25, 26, cha[2])

    # Right pedestal foot (x = 37..45, y = 24..27)
    hline(px, w, h, 37, 44, 27, cha[0])
    vline(px, w, h, 37, 25, 26, cha[0])
    hline(px, w, h, 37, 42, 24, cedar[3])
    put(px, w, h, 43, 24, cha[2])
    put(px, w, h, 44, 24, cha[1])
    hline(px, w, h, 38, 42, 25, cedar[4])
    put(px, w, h, 38, 25, cedar[5])
    hline(px, w, h, 38, 42, 26, cedar[2])
    put(px, w, h, 43, 25, cha[3])
    put(px, w, h, 43, 26, cha[2])
    put(px, w, h, 44, 25, cha[2])
    put(px, w, h, 44, 26, cha[1])
    vline(px, w, h, 45, 24, 26, cha[0])

    # 3. Sandstone front cornice & carved relief frieze (x = 14..42, y = 19..23)
    rect(px, w, h, 14, 19, 33, 23, cedar[4])
    rect(px, w, h, 34, 19, 42, 23, cedar[3])
    # Chiselled upper cornice ledge (y = 19..20)
    hline(px, w, h, 15, 33, 19, cedar[6])
    hline(px, w, h, 34, 41, 19, cedar[5])
    hline(px, w, h, 15, 34, 20, cedar[4])
    hline(px, w, h, 35, 42, 20, cedar[3])
    # Masonry block joints on cornice
    for jx in (22, 34):
        put(px, w, h, jx, 19, cedar[3])
        put(px, w, h, jx, 20, cedar[2])
        put(px, w, h, jx + 1, 19, cedar[6])

    # Carved recessed relief panel 1 (x = 16..26, y = 21..23)
    hline(px, w, h, 16, 26, 21, cha[3])
    put(px, w, h, 16, 22, cedar[2])
    hline(px, w, h, 17, 25, 22, cha[4])
    put(px, w, h, 26, 22, cedar[5])
    hline(px, w, h, 16, 26, 23, cedar[5])

    # Center carved pilaster between panels (x = 27..28)
    vline(px, w, h, 27, 21, 23, cedar[5])
    vline(px, w, h, 28, 21, 23, cedar[4])

    # Carved recessed relief panel 2 (x = 29..39, y = 21..23)
    hline(px, w, h, 29, 39, 21, cha[3])
    put(px, w, h, 29, 22, cedar[2])
    hline(px, w, h, 30, 38, 22, cha[4])
    put(px, w, h, 39, 22, cedar[4])
    hline(px, w, h, 29, 39, 23, cedar[4])
    hline(px, w, h, 29, 35, 23, cedar[5])

    # 4. Scooped ochre sandstone back rail (x = 15..40, y = 7..10)
    for x in range(15, 41):
        if 21 <= x <= 35:
            yb = 8  # gentle crescent scoop in middle of back rail
        else:
            yb = 7
        put(px, w, h, x, yb, cedar[0])
        top_col = cedar[6] if x < 21 else cha[6]
        put(px, w, h, x, yb + 1, top_col)
        if yb == 7:
            put(px, w, h, x, 9, cha[6] if x < 25 else cha[5])
        put(px, w, h, x, 10, cha[4] if x < 34 else cha[3])

    # Subtle carved block seams on back rail
    for sx in (20, 28, 36):
        yb = 8 if 21 <= sx <= 35 else 7
        put(px, w, h, sx, yb + 1, cedar[3])
        put(px, w, h, sx + 1, yb + 1, cedar[6])

    # 5. Right low sandstone foot-bolster & 3/4 shaded right side face (x = 41..45)
    hline(px, w, h, 41, 43, 7, cedar[0])
    put(px, w, h, 44, 8, cha[0])
    vline(px, w, h, 45, 9, 23, cha[0])

    # Top plane of right stone end-rail (x = 41..43, y = 8..16)
    vline(px, w, h, 41, 8, 16, cedar[5])
    put(px, w, h, 41, 8, cedar[6])
    put(px, w, h, 41, 16, cedar[6])
    rect(px, w, h, 42, 8, 42, 15, cha[6])
    rect(px, w, h, 43, 8, 43, 15, cha[5])
    hline(px, w, h, 41, 43, 12, cedar[3])
    hline(px, w, h, 41, 42, 13, cedar[6])
    put(px, w, h, 42, 16, cedar[6])
    put(px, w, h, 43, 16, cedar[5])

    # Front & shaded right vertical wall of right end-rail
    hline(px, w, h, 41, 42, 17, cedar[4])
    hline(px, w, h, 41, 42, 18, cedar[3])
    vline(px, w, h, 43, 17, 23, cha[3])
    vline(px, w, h, 44, 9, 16, cha[3])
    vline(px, w, h, 44, 17, 23, cha[2])
    put(px, w, h, 44, 12, cha[1])
    put(px, w, h, 44, 18, cha[1])

    # 6. Left curved sandstone headrest (3/4 top ramp + carved scroll front cheek)
    # Outer left scroll nose overhang (x = 2..3)
    vline(px, w, h, 2, 7, 14, cedar[0])
    put(px, w, h, 3, 5, cedar[0])
    put(px, w, h, 3, 6, cedar[0])
    vline(px, w, h, 3, 7, 9, cedar[6])
    vline(px, w, h, 3, 10, 12, cedar[5])
    put(px, w, h, 3, 13, cedar[4])
    put(px, w, h, 3, 14, cedar[3])
    put(px, w, h, 3, 15, cedar[0])
    put(px, w, h, 3, 16, cedar[0])

    # Define 3/4 back & front contours of curved headrest across x = 4..14
    headrest_spans = {
        4: (4, 13),
        5: (4, 13),
        6: (4, 13),
        7: (5, 14),
        8: (5, 14),
        9: (6, 15),
        10: (6, 15),
        11: (7, 16),
        12: (7, 16),
        13: (7, 17),
        14: (7, 18),
    }

    for x, (yb, yf) in headrest_spans.items():
        # Back outline and bright chiselled upper rim
        put(px, w, h, x, yb, cedar[0])
        put(px, w, h, x, yb + 1, cedar[6] if x <= 9 else cha[7])

        # 3/4 curved ochre-tan top surface of the headrest
        for y in range(yb + 2, yf):
            if x <= 6:
                # Rounded scroll crest at left end
                if y <= yb + 3:
                    col = cedar[6]
                elif y <= yf - 2:
                    col = cha[6] if x == 6 else cedar[5]
                else:
                    col = cha[5]
            elif x == 7:
                # Carved scroll groove separating bolster crest from scooped slope
                col = cha[4] if y < yf - 1 else cedar[4]
            else:
                # Scooped ochre headrest ramp curving into flat seat
                if x <= 9:
                    col = cha[5] if y < yf - 2 else cha[6]
                else:
                    col = cha[6] if y < yf - 2 else cedar[5]
            put(px, w, h, x, y, col)

        # Continuous chiselled front sandstone molding sweeping down to y = 19 cornice
        put(px, w, h, x, yf, cedar[6])
        put(px, w, h, x, yf + 1, cedar[5] if x <= 10 else cedar[4])
        put(px, w, h, x, yf + 2, cedar[2])

        # Solid tan sandstone front cheek below curved molding down to y = 23
        for y in range(yf + 3, 24):
            put(px, w, h, x, y, cedar[4])

    # Left vertical outline and lit bevel of left cheek (x = 4..5)
    put(px, w, h, 4, 14, cedar[5])
    put(px, w, h, 4, 15, cedar[3])
    put(px, w, h, 4, 16, cedar[2])
    vline(px, w, h, 4, 17, 23, cedar[0])
    vline(px, w, h, 5, 17, 23, cedar[5])

    # Carved decorative sandstone scroll/boss relief on left cheek (x = 6..11, y = 17..22)
    hline(px, w, h, 7, 10, 17, cha[3])
    vline(px, w, h, 6, 18, 21, cha[3])
    rect(px, w, h, 7, 18, 10, 21, cedar[3])
    rect(px, w, h, 8, 19, 9, 20, cedar[5])
    put(px, w, h, 8, 19, cedar[6])
    vline(px, w, h, 11, 19, 21, cedar[5])
    hline(px, w, h, 7, 10, 22, cedar[5])

    # Vertical masonry block joint where curved headrest joins seat base (x = 14..15)
    vline(px, w, h, 14, 20, 23, cedar[2])
    vline(px, w, h, 15, 20, 23, cedar[5])

    # 7. Flat seat covered with striped cushion (cream & oasis-teal woven stripes)
    for x in range(13, 41):
        is_cream = ((x - 15) % 5) in (0, 1, 2)
        max_y = 16 if x == 13 else (17 if x == 14 else 18)

        # Back tucked seam against scooped sandstone rail
        if x >= 15:
            put(px, w, h, x, 10, cream[0] if is_cream else teal[0])

        for y in range(11, max_y + 1):
            if is_cream:
                if y == 11:
                    col = cream[3]
                elif y <= 15:
                    col = cream[4] if ((x + y) % 3 == 0) else cream[5]
                elif y == 16:
                    # Rounded front roll of cushion catching top-left light
                    col = cream[5] if ((x - 15) % 5 == 2) else cream[6]
                elif y == 17:
                    col = cream[3]
                else:
                    col = cream[0] if x >= 38 else cream[1]

                # Ambient occlusion crease against right stone bolster
                if x == 40:
                    col = cream[2] if y <= 16 else cream[0]
            else:
                if y == 11:
                    col = teal[2]
                elif y <= 15:
                    col = teal[4] if ((x + y) % 3 == 0) else teal[3]
                elif y == 16:
                    col = teal[3] if ((x - 15) % 5 == 4) else teal[4]
                elif y == 17:
                    col = teal[2]
                else:
                    col = teal[0] if x >= 38 else teal[1]

            put(px, w, h, x, y, col)

    # 8. Contact/cast shadow from small pillow onto striped cushion (preserves stripe hue)
    shadow_coords = [
        (17, 11), (18, 12), (18, 13), (18, 14), (18, 15), (17, 16), (18, 16),
        (14, 17), (15, 17), (16, 17), (17, 17), (13, 16),
    ]
    for sx, sy in shadow_coords:
        is_cream = ((sx - 15) % 5) in (0, 1, 2)
        if is_cream:
            put(px, w, h, sx, sy, cream[1] if sy >= 16 else cream[2])
        else:
            put(px, w, h, sx, sy, teal[0] if sy >= 16 else teal[1])

    # 9. Small plump pillow (crimson maple fabric with cream decorative band) at headrest
    pillow_rows = {
        9: [
            (11, maple[0]), (12, maple[0]), (13, maple[0]), (14, maple[0]),
        ],
        10: [
            (10, maple[0]), (11, red[5]), (12, maple[5]), (13, cream[6]),
            (14, maple[4]), (15, maple[0]),
        ],
        11: [
            (10, maple[0]), (11, maple[5]), (12, maple[5]), (13, maple[4]),
            (14, cream[5]), (15, maple[3]), (16, maple[0]),
        ],
        12: [
            (10, maple[0]), (11, maple[4]), (12, maple[5]), (13, maple[4]),
            (14, cream[5]), (15, maple[4]), (16, maple[2]), (17, maple[0]),
        ],
        13: [
            (11, maple[0]), (12, maple[4]), (13, maple[4]), (14, maple[4]),
            (15, cream[4]), (16, maple[2]), (17, maple[0]),
        ],
        14: [
            (11, maple[0]), (12, maple[3]), (13, maple[3]), (14, maple[3]),
            (15, cream[3]), (16, maple[2]), (17, maple[0]),
        ],
        15: [
            (12, maple[0]), (13, maple[2]), (14, maple[2]), (15, cream[2]),
            (16, maple[0]),
        ],
        16: [
            (13, maple[0]), (14, maple[0]), (15, maple[0]),
        ],
    }
    for py, row_pixels in pillow_rows.items():
        for px_x, pcol in row_pixels:
            put(px, w, h, px_x, py, pcol)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-sandstone-crescent-lounger"
    img = draw_sandstone_crescent_lounger()
    validate_sprite(img, (48, 32))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()