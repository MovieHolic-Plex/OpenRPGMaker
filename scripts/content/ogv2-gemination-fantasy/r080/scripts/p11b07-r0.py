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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def draw_round_bun_foot_warmer() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cu = RAMPS["aka"]       # Copper ramp (8 shades: dark plum-umber outline -> bright rose-copper specular)
    st = RAMPS["steel"]     # Forged steel/iron ramp for side lugs & arched bail handle
    wd = RAMPS["wood"]      # Turned wood grip on the carrying handle
    ink = RAMPS["ink"]      # Contact shadow core
    pav = RAMPS["pavement"] # Soft outer contact shadow

    # -------------------------------------------------------------------------
    # 1. Opaque ground contact shadow hugging the curved base of the round drum
    # -------------------------------------------------------------------------
    hspan(img, 9, 21, 15, pav[0])
    hspan(img, 11, 19, 15, ink[0])
    for x in (7, 8, 22, 23):
        set_px(img, x, 14, ink[0])
    for x in (8, 22):
        set_px(img, x, 15, pav[0])
    for x in (5, 6, 24, 25):
        set_px(img, x, 13, pav[0])
    set_px(img, 4, 12, pav[0])
    set_px(img, 26, 12, pav[0])
    set_px(img, 27, 11, pav[0])

    # -------------------------------------------------------------------------
    # 2. Cylindrical copper box body & overhanging rolled lid rim
    #    Elliptical step profile (dx from center x=15): 11 -> 3 -> 2 -> 1
    # -------------------------------------------------------------------------
    def cylinder_wall_shade(x: int, band: str) -> tuple[int, int, int, int]:
        # Vertical metallic copper shading: top-left light -> front-left specular -> right shadow + bounce
        if band == "rim":
            if x <= 6:
                return cu[5]
            if x <= 11:
                return cu[7] if x in (9, 10) else cu[6]
            if x <= 16:
                return cu[5]
            if x <= 20:
                return cu[4]
            if x <= 23:
                return cu[3]
            return cu[2]
        if band == "crease":
            if x in (9, 10, 11):
                return cu[3]
            if x <= 15:
                return cu[2]
            return cu[1]
        if band == "waist":
            # Embossed decorative copper bead curving around the mid-cylinder
            if x <= 6:
                return cu[5]
            if x in (9, 10):
                return cu[7]
            if x in (7, 8, 11, 12):
                return cu[6]
            if x <= 16:
                return cu[5]
            if x <= 19:
                return cu[4]
            if x <= 23:
                return cu[2]
            return cu[3]  # Subtle right-edge metallic bounce reflection
        # band == "lower"
        if x <= 6:
            return cu[4]
        if x in (9, 10):
            return cu[6]
        if x in (7, 8, 11, 12):
            return cu[5]
        if x <= 15:
            return cu[4]
        if x <= 18:
            return cu[3]
        if x <= 23:
            return cu[1] if x in (21, 22) else cu[2]
        return cu[2]

    for x in range(4, 27):
        dx = abs(x - 15)
        if dx <= 5:
            y_back, y_rim, y_bot = 4, 10, 14
        elif dx <= 8:
            y_back, y_rim, y_bot = 5, 9, 13
        elif dx <= 10:
            y_back, y_rim, y_bot = 6, 8, 12
        else:  # dx == 11 (x = 4, 26)
            set_px(img, x, 7, cu[0])
            set_px(img, x, 8, cu[5] if x < 15 else cu[2])
            for yw in range(9, 12):
                set_px(img, x, yw, cu[0])
            continue

        # Back outline of the copper lid
        set_px(img, x, y_back, cu[0])

        # Lid top plane base shading (top-left sheen grading to warm copper and right shadow)
        for yl in range(y_back + 1, y_rim):
            diag = (x - 6) + (yl - 5) * 2
            if diag <= 5:
                lid_col = cu[6]
            elif diag <= 12:
                lid_col = cu[5]
            elif diag <= 18:
                lid_col = cu[4]
            else:
                lid_col = cu[3]
            set_px(img, x, yl, lid_col)

        # Overhanging rolled copper lid rim
        set_px(img, x, y_rim, cylinder_wall_shade(x, "rim"))

        # Front cylindrical copper wall: under-rim crease, embossed waist bead, lower belly, bottom outline
        set_px(img, x, y_rim + 1, cylinder_wall_shade(x, "crease"))
        set_px(img, x, y_rim + 2, cylinder_wall_shade(x, "waist"))
        set_px(img, x, y_rim + 3, cylinder_wall_shade(x, "lower"))
        set_px(img, x, y_bot, cu[0])

    # Outer overhanging lid rim tips at x=3 and x=27
    set_px(img, 3, 7, cu[0])
    set_px(img, 3, 8, cu[0])
    set_px(img, 27, 7, cu[0])
    set_px(img, 27, 8, cu[0])

    # -------------------------------------------------------------------------
    # 3. Perforated 8-ray star pattern on the copper lid (centered on (15, 7))
    # -------------------------------------------------------------------------
    # Inner star holes (deep cavity cu[0]) and outer tip holes near edges (cu[1])
    star_holes_deep = [
        (11, 6), (19, 6),          # NW & NE inner star rays
        (9, 7), (6, 7),            # West star ray & point
        (21, 7), (24, 7),          # East star ray & point
        (11, 8), (19, 8),          # SW & SE inner star rays
        (15, 9),                   # South star point
    ]
    star_holes_tip = [
        (15, 5),                   # North star point
        (10, 5), (20, 5),          # NW & NE outer star points
        (10, 9), (20, 9),          # SW & SE outer star points
    ]
    # Punched-metal rim catchlights on the bottom-right lip of perforations
    hole_catchlights = [
        (10, 7, cu[6]), (7, 7, cu[6]),
        (12, 6, cu[6]), (12, 8, cu[5]),
        (16, 5, cu[5]), (16, 9, cu[5]),
        (20, 6, cu[5]), (22, 7, cu[4]), (20, 8, cu[4]),
    ]
    for cx, cy, ccol in hole_catchlights:
        set_px(img, cx, cy, ccol)
    for hx, hy in star_holes_deep:
        set_px(img, hx, hy, cu[0])
    for hx, hy in star_holes_tip:
        set_px(img, hx, hy, cu[1])

    # -------------------------------------------------------------------------
    # 4. Plump round bun-shaped knob centered on the lid (x=13..17, y=6..8)
    # -------------------------------------------------------------------------
    # Subtle recessed seating ring behind the bun dome
    set_px(img, 14, 5, cu[3])
    set_px(img, 16, 5, cu[3])

    # Upper dome of the bun knob (y=6)
    set_px(img, 13, 6, cu[1])
    set_px(img, 14, 6, cu[7])  # Bright top-left specular highlight
    set_px(img, 15, 6, cu[6])
    set_px(img, 16, 6, cu[4])
    set_px(img, 17, 6, cu[0])

    # Wide rounded equator of the bun knob (y=7)
    set_px(img, 13, 7, cu[1])
    set_px(img, 14, 7, cu[6])
    set_px(img, 15, 7, cu[5])
    set_px(img, 16, 7, cu[2])
    set_px(img, 17, 7, cu[0])

    # Tucked underside collar & tiny bottom-right cast shadow on lid (y=8)
    set_px(img, 14, 8, cu[0])
    set_px(img, 15, 8, cu[0])
    set_px(img, 16, 8, cu[0])
    set_px(img, 17, 8, cu[1])

    # -------------------------------------------------------------------------
    # 5. Riveted steel side lugs & arched carrying handle with turned wood grip
    # -------------------------------------------------------------------------
    # Left riveted side lug (x=1..3, y=6..9)
    set_px(img, 1, 7, st[0])
    set_px(img, 1, 8, st[0])
    set_px(img, 2, 6, st[0])
    set_px(img, 2, 7, st[4])
    set_px(img, 2, 8, st[2])
    set_px(img, 2, 9, st[0])
    set_px(img, 3, 9, st[0])

    # Right riveted side lug (x=27..29, y=6..9)
    set_px(img, 29, 7, st[0])
    set_px(img, 29, 8, st[0])
    set_px(img, 28, 6, st[0])
    set_px(img, 28, 7, st[3])
    set_px(img, 28, 8, st[1])
    set_px(img, 28, 9, st[0])
    set_px(img, 27, 9, st[0])

    # Left steel bail wire arm arching up from left lug to wooden grip
    left_bail = [
        (3, 6, st[3]), (4, 6, st[0]),
        (2, 5, st[0]), (3, 5, st[4]), (4, 5, st[0]),
        (2, 4, st[0]), (3, 4, st[5]), (4, 4, st[0]),
        (3, 3, st[0]), (4, 3, st[5]), (5, 3, st[0]),
        (4, 2, st[0]), (5, 2, st[5]), (6, 2, st[4]), (7, 2, st[0]), (8, 2, st[0]), (9, 2, st[0]), (10, 2, st[0]),
        (6, 1, st[0]), (7, 1, st[5]), (8, 1, st[5]), (9, 1, st[4]), (10, 1, st[3]),
        (8, 0, st[0]), (9, 0, st[0]), (10, 0, st[0]),
    ]
    for bx, by, bcol in left_bail:
        set_px(img, bx, by, bcol)

    # Right steel bail wire arm arching down from wooden grip to right lug
    right_bail = [
        (20, 0, st[0]), (21, 0, st[0]), (22, 0, st[0]),
        (20, 1, st[3]), (21, 1, st[3]), (22, 1, st[3]), (23, 1, st[2]), (24, 1, st[0]),
        (20, 2, st[0]), (21, 2, st[0]), (22, 2, st[0]), (23, 2, st[0]), (24, 2, st[3]), (25, 2, st[2]), (26, 2, st[0]),
        (25, 3, st[0]), (26, 3, st[3]), (27, 3, st[0]),
        (26, 4, st[0]), (27, 4, st[2]), (28, 4, st[0]),
        (26, 5, st[0]), (27, 5, st[2]), (28, 5, st[0]),
        (26, 6, st[0]), (27, 6, st[2]),
    ]
    for bx, by, bcol in right_bail:
        set_px(img, bx, by, bcol)

    # Turned wooden carrying grip at top center of bail handle (x=11..19, y=0..2)
    hspan(img, 11, 19, 0, wd[0])
    hspan(img, 11, 19, 2, wd[0])
    grip_core = [wd[0], wd[6], wd[6], wd[5], wd[5], wd[4], wd[3], wd[2], wd[0]]
    for idx, gx in enumerate(range(11, 20)):
        set_px(img, gx, 1, grip_core[idx])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-round-bun-foot-warmer"
    sprite = draw_round_bun_foot_warmer()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()