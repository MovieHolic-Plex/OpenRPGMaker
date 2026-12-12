import math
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def shelf_bounds(x, cy_center):
    cx = 15.5
    rx = 14.9
    ry = 5.6
    dx = (x - cx) / rx
    val = max(0.0, 1.0 - dx * dx)
    dy = ry * math.sqrt(val)
    y_top = int(round(cy_center - dy))
    y_lip = int(round(cy_center + dy))
    y_bot = y_lip + 3
    return y_top, y_lip, y_bot


def draw_contact_shadow(img):
    asp = RAMPS["asphalt"]
    # Grounded soft two-tone opaque contact shadow slightly offset right/down
    hline(img, 5, 27, 43, asp[1])
    hline(img, 4, 28, 44, asp[1])
    hline(img, 7, 25, 44, asp[0])
    hline(img, 6, 26, 45, asp[1])
    hline(img, 9, 23, 45, asp[0])
    hline(img, 10, 22, 46, asp[1])


def draw_gilt_pedestal(img):
    g = RAMPS["yellow"]
    # Recessed neck directly beneath lower shelf
    for x in range(10, 22):
        if x in (10, 21):
            c = g[0]
        elif x < 15:
            c = g[2]
        elif x < 18:
            c = g[1]
        else:
            c = g[0]
        put(img, x, 39, c)

    # Turned gilt collar ring (y=40)
    for x in range(9, 23):
        if x in (9, 22):
            c = g[0]
        elif x in (10, 11):
            c = g[4]
        elif x in (12, 13, 14):
            c = g[5]
        elif x in (15, 16, 17):
            c = g[3]
        elif x in (18, 19):
            c = g[2]
        else:
            c = g[1]
        put(img, x, 40, c)

    # Flared gilt bell step (y=41)
    for x in range(7, 25):
        if x in (7, 24):
            c = g[0]
        elif x in (8, 9):
            c = g[4]
        elif x in (10, 11, 12, 13):
            c = g[5]
        elif x in (14, 15, 16, 17):
            c = g[4]
        elif x in (18, 19, 20):
            c = g[3]
        elif x in (21, 22):
            c = g[2]
        else:
            c = g[1]
        put(img, x, 41, c)

    # Wide low gilt plinth top bevel & fluted face (y=42..43, x=6..25)
    for x in range(6, 26):
        if x in (6, 25):
            put(img, x, 42, g[0])
            put(img, x, 43, g[0])
        else:
            # Top bevel of plinth
            if x <= 10:
                c_top = g[5]
            elif x <= 15:
                c_top = g[4]
            elif x <= 20:
                c_top = g[3]
            else:
                c_top = g[2]
            put(img, x, 42, c_top)

            # Fluted gilt front apron
            is_flute = (x % 3 == 0)
            if x <= 10:
                c_face = g[3] if is_flute else g[4]
            elif x <= 15:
                c_face = g[2] if is_flute else g[3]
            elif x <= 20:
                c_face = g[1] if is_flute else g[2]
            else:
                c_face = g[1]
            put(img, x, 43, c_face)

    # Curved front bottom outline of round pedestal
    put(img, 7, 44, g[0])
    put(img, 24, 44, g[0])
    for x in range(8, 24):
        put(img, x, 44, g[0])


def draw_round_wooden_shelf(img, cy_center):
    w = RAMPS["wood"]
    cd = RAMPS["cedar"]
    g = RAMPS["yellow"]

    plank_rows = {int(cy_center - 3.5), int(cy_center - 0.5), int(cy_center + 2.5)}

    for x in range(1, 31):
        y_top, y_lip, y_bot = shelf_bounds(x, cy_center)

        if x in (1, 30):
            for y in range(y_top, y_bot + 1):
                put(img, x, y, w[0])
            continue

        # 1. Top plane (3/4 visible elliptical wooden deck)
        for y in range(y_top, y_lip + 1):
            if y == y_top:
                # Back outer wood outline
                put(img, x, y, w[0])
            elif y == y_top + 1:
                # Raised inner gallery rim along the back curve
                if x < 12:
                    put(img, x, y, w[3])
                elif x < 20:
                    put(img, x, y, w[4])
                else:
                    put(img, x, y, w[2])
            elif y == y_lip:
                # Front beveled wooden tray rim lip catching top-left light
                if x < 9:
                    put(img, x, y, cd[5])
                elif x < 17:
                    put(img, x, y, cd[6])
                elif x < 23:
                    put(img, x, y, cd[4])
                else:
                    put(img, x, y, cd[3])
            else:
                # Flat planked honey-cedar deck
                if x < 8:
                    base_idx = 5
                elif x < 17:
                    base_idx = 4
                elif x < 24:
                    base_idx = 3
                else:
                    base_idx = 2

                # Subtle radial wood grain variation + horizontal plank seams
                if y in plank_rows:
                    idx = max(1, base_idx - 1)
                elif (x + y) % 7 == 0 and base_idx < 5:
                    idx = base_idx + 1
                else:
                    idx = base_idx
                put(img, x, y, cd[idx])

        # 2. Front face / vertical curved wooden apron with gilt trim band
        for y in range(y_lip + 1, y_bot + 1):
            if y == y_bot:
                put(img, x, y, w[0])
            elif y == y_bot - 1:
                # Courtly gilt inlay molding strip around lower rim
                if x < 7:
                    put(img, x, y, g[3])
                elif x < 14:
                    put(img, x, y, g[4])
                elif x < 20:
                    put(img, x, y, g[3])
                elif x < 25:
                    put(img, x, y, g[2])
                else:
                    put(img, x, y, g[1])
            else:
                # Turned solid wood apron shaded left-to-right
                if x < 6:
                    put(img, x, y, w[4])
                elif x < 13:
                    put(img, x, y, w[6])
                elif x < 19:
                    put(img, x, y, w[5])
                elif x < 24:
                    put(img, x, y, w[3])
                elif x < 28:
                    put(img, x, y, w[2])
                else:
                    put(img, x, y, w[1])


def draw_shelf_supports(img):
    w = RAMPS["wood"]
    cd = RAMPS["cedar"]
    g = RAMPS["yellow"]

    # Subtle contact shadow on lower shelf deck around support bases
    hline(img, 12, 19, 27, cd[2])
    hline(img, 3, 6, 27, cd[2])
    hline(img, 25, 28, 27, cd[1])

    # Stout central turned wood & gilt spindle (x=13..18, y=22..27)
    for y in range(22, 28):
        put(img, 13, y, g[0] if y in (24, 26, 27) else w[0])
        put(img, 18, y, g[0] if y in (24, 26, 27) else w[0])
        if y == 22:
            # Shadow directly under upper shelf
            put(img, 14, y, w[2])
            put(img, 15, y, w[2])
            put(img, 16, y, w[1])
            put(img, 17, y, w[1])
        elif y in (24, 26):
            # Gilt brass decorative ring collars
            put(img, 14, y, g[5])
            put(img, 15, y, g[4])
            put(img, 16, y, g[3])
            put(img, 17, y, g[1])
        elif y == 27:
            # Base ring bottom outline on lower shelf
            hline(img, 14, 17, y, g[0])
        else:
            # Turned wood shaft
            put(img, 14, y, w[6])
            put(img, 15, y, w[5])
            put(img, 16, y, w[3])
            put(img, 17, y, w[1])

    # Left & right turned back-side wooden shelf dowels (keep two-tier shelf architectural)
    for y in range(20, 27):
        # Left dowel (x=3..5)
        if y == 23:
            put(img, 3, y, g[0])
            put(img, 4, y, g[4])
            put(img, 5, y, g[1])
        else:
            put(img, 3, y, w[0])
            put(img, 4, y, w[2] if y == 20 else w[5])
            put(img, 5, y, w[1])

        # Right dowel (x=26..28)
        if y == 23:
            put(img, 26, y, g[0])
            put(img, 27, y, g[3])
            put(img, 28, y, g[0])
        else:
            put(img, 26, y, w[0])
            put(img, 27, y, w[1] if y == 20 else w[3])
            put(img, 28, y, w[0])


def draw_court_slipper(img, x0, y0, ramp, is_right_of_pair=False):
    """
    Draws one 4x10 pointed court slipper sitting flat on a shelf in 3/4 front-top view:
    - Rounded heel collar at back (y0..y0+1)
    - Deep 2x3 dark foot cavity with warm leather insole (y0+2..y0+4)
    - Gold court dance buckle/strap across instep (y0+5)
    - Sculpted top-left lit vamp tapering to a sharp pointed toe projecting over rim (y0+6..y0+9)
    """
    r0 = ramp[0]
    r1 = ramp[1]
    r2 = ramp[2]
    r3 = ramp[3]
    r4 = ramp[4]
    r5 = ramp[min(5, len(ramp) - 1)]

    cavity = RAMPS["darkwood"][0]
    insole = RAMPS["soil"][3]
    gold_hi = RAMPS["yellow"][5]
    gold_lo = RAMPS["yellow"][3]
    sole_sh = RAMPS["wood"][1]

    # dy = 0: rounded back heel outline
    put(img, x0 + 1, y0 + 0, r0)
    put(img, x0 + 2, y0 + 0, r0)

    # dy = 1: padded back heel collar catching top-left light
    put(img, x0 + 0, y0 + 1, r1)
    put(img, x0 + 1, y0 + 1, r5)
    put(img, x0 + 2, y0 + 1, r3)
    put(img, x0 + 3, y0 + 1, r0)

    # dy = 2: upper dark foot opening
    put(img, x0 + 0, y0 + 2, r3)
    put(img, x0 + 1, y0 + 2, cavity)
    put(img, x0 + 2, y0 + 2, cavity)
    put(img, x0 + 3, y0 + 2, r0)

    # dy = 3: mid foot opening showing leather insole catching top-left light
    put(img, x0 + 0, y0 + 3, r3)
    put(img, x0 + 1, y0 + 3, cavity)
    put(img, x0 + 2, y0 + 3, insole)
    put(img, x0 + 3, y0 + 3, r0)

    # dy = 4: front throat of foot opening
    put(img, x0 + 0, y0 + 4, r2)
    put(img, x0 + 1, y0 + 4, cavity)
    put(img, x0 + 2, y0 + 4, insole if is_right_of_pair else cavity)
    put(img, x0 + 3, y0 + 4, r0)

    # dy = 5: court dance instep strap with 2px gilt buckle
    put(img, x0 + 0, y0 + 5, r2)
    put(img, x0 + 1, y0 + 5, gold_hi)
    put(img, x0 + 2, y0 + 5, gold_lo)
    put(img, x0 + 3, y0 + 5, r0)

    # dy = 6: full sculpted shoe vamp over toes
    put(img, x0 + 0, y0 + 6, r1)
    put(img, x0 + 1, y0 + 6, r5)
    put(img, x0 + 2, y0 + 6, r3)
    put(img, x0 + 3, y0 + 6, r0)

    # dy = 7: tapering pointed toe box
    put(img, x0 + 0, y0 + 7, r0)
    put(img, x0 + 1, y0 + 7, r4)
    put(img, x0 + 2, y0 + 7, r2)
    put(img, x0 + 3, y0 + 7, r0)

    # dy = 8: narrow pointed toe projecting over shelf lip
    put(img, x0 + 1, y0 + 8, r4)
    put(img, x0 + 2, y0 + 8, r1)

    # dy = 9: sharp court-slipper point + 1px cast shadow on wooden front rim
    put(img, x0 + 1, y0 + 9, r0)
    put(img, x0 + 2, y0 + 9, sole_sh)

    # Subtle 1px contact shadow on shelf deck to the right of the outer shoe of each pair
    if is_right_of_pair and x0 + 4 <= 29:
        for dy in range(3, 8):
            put(img, x0 + 4, y0 + dy, RAMPS["cedar"][1])


def draw_slipper_pair(img, x_pair, y_pair, ramp_name):
    ramp = RAMPS[ramp_name]
    draw_court_slipper(img, x_pair, y_pair, ramp, is_right_of_pair=False)
    draw_court_slipper(img, x_pair + 4, y_pair, ramp, is_right_of_pair=True)


def draw_carrying_loop(img):
    g = RAMPS["yellow"]
    cd = RAMPS["cedar"]

    # Contact shadow around central boss on upper shelf deck
    hline(img, 12, 19, 9, cd[2])

    # Stout central gilt carrying ring (x=11..20, y=1..8) with open 4x2 transparent hole
    rows = {
        1: (13, [g[0], g[0], g[0], g[0], g[0], g[0]]),
        2: (12, [g[0], g[5], g[5], g[4], g[3], g[3], g[2], g[0]]),
        3: (11, [g[0], g[5], g[4], g[0], g[0], g[0], g[0], g[2], g[1], g[0]]),
        4: (11, [g[0], g[4], g[0], None, None, None, None, g[0], g[1], g[0]]),
        5: (11, [g[0], g[3], g[0], None, None, None, None, g[0], g[1], g[0]]),
        6: (12, [g[0], g[3], g[0], g[0], g[0], g[0], g[1], g[0]]),
        7: (13, [g[0], g[4], g[3], g[2], g[1], g[0]]),
        8: (13, [g[0], g[5], g[4], g[3], g[2], g[0]]),
        9: (14, [g[0], g[0], g[0], g[0]]),
    }

    for y, (x_start, cols) in rows.items():
        for i, col in enumerate(cols):
            if col is not None:
                put(img, x_start + i, y, col)


def make_court_dance_shoe_wheel():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Floor contact shadow & low gilt pedestal base
    draw_contact_shadow(img)
    draw_gilt_pedestal(img)

    # 2. Lower round wooden shelf (Tier 1)
    draw_round_wooden_shelf(img, cy_center=30.5)

    # 3. Supports connecting lower shelf to upper shelf
    draw_shelf_supports(img)

    # 4. Three pairs of pointed court slippers sitting flat side-by-side on Lower Shelf
    draw_slipper_pair(img, x_pair=2, y_pair=27, ramp_name="glass")
    draw_slipper_pair(img, x_pair=12, y_pair=28, ramp_name="kuro")
    draw_slipper_pair(img, x_pair=22, y_pair=27, ramp_name="navy")

    # 5. Upper round wooden shelf (Tier 2)
    draw_round_wooden_shelf(img, cy_center=13.5)

    # 6. Three pairs of pointed court slippers sitting flat side-by-side on Upper Shelf
    draw_slipper_pair(img, x_pair=2, y_pair=10, ramp_name="blue")
    draw_slipper_pair(img, x_pair=12, y_pair=11, ramp_name="stone")
    draw_slipper_pair(img, x_pair=22, y_pair=10, ramp_name="brick")

    # 7. Stout central gilt carrying loop mounted on top
    draw_carrying_loop(img)

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-court-dance-shoe-wheel"
    img = make_court_dance_shoe_wheel()
    verify_sprite(img, (32, 48))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()