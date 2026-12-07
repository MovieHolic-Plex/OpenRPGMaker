import sys
import os
import math
import random
from PIL import Image

PALETTE_RAW = {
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

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def verify_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")

def draw_lawn_roller():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(42)

    mid = PAL["midori"]
    stn = PAL["stone"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]
    wd  = PAL["wood"]

    # 1. Ground contact shadow under the cylinder and rear scraper bar
    for y in range(25, 31):
        for x in range(3, 30):
            dx = (x - 16.0) / 13.0
            dy = (y - 27.5) / 3.0
            if dx * dx + dy * dy <= 1.0:
                sh = asp[0] if dy < 0.35 else asp[1]
                set_px(img, x, y, sh)

    # 2. Rear/upper green iron frame & bent handle rising behind the cylinder
    # T-handle Grip at top (y=2..5, x=11..20)
    for x in range(11, 21):
        set_px(img, x, 2, mid[0])
        set_px(img, x, 5, mid[0])
        if x in (11, 20):
            set_px(img, x, 3, mid[0])
            set_px(img, x, 4, mid[0])
        elif x in (12, 13, 18, 19):
            # Dark wood or rubberized end grips on the crossbar
            set_px(img, x, 3, wd[4] if x < 16 else wd[3])
            set_px(img, x, 4, wd[2] if x < 16 else wd[1])
        else:
            # Green iron center collar
            set_px(img, x, 3, mid[4])
            set_px(img, x, 4, mid[2])

    # Bent central stem rising from y=13 up to y=5 (curves slightly right-to-left for 3/4 bend)
    stem_rows = [
        (5, 14, 17),
        (6, 14, 17),
        (7, 15, 18),
        (8, 15, 18),
        (9, 15, 18),
        (10, 14, 17),
        (11, 14, 17),
        (12, 14, 17),
    ]
    for y, x0, x1 in stem_rows:
        set_px(img, x0, y, mid[0])
        set_px(img, x0 + 1, y, mid[4] if y < 9 else mid[3])
        set_px(img, x0 + 2, y, mid[2] if y < 9 else mid[1])
        set_px(img, x1, y, mid[0])

    # Horizontal yoke spreader bar behind upper cylinder (y=12..14, x=3..28)
    for x in range(3, 29):
        set_px(img, x, 11, mid[0])
        set_px(img, x, 12, mid[4] if x < 16 else mid[3])
        set_px(img, x, 13, mid[2] if x < 20 else mid[1])
        set_px(img, x, 14, mid[0])

    # Left side bracket arm reaching from x=2..4 down to left axle at y=20
    for y in range(12, 22):
        set_px(img, 2, y, mid[0])
        set_px(img, 3, y, mid[3] if y < 17 else mid[2])
        set_px(img, 4, y, mid[0])

    # 3. Broad Granite Cylinder (3/4 top-down perspective, slight diagonal axis)
    # Main stone body sits across x=4..27, y=14..27
    # Left end cap / chamfer at x=4..6, main drum at x=6..23, visible right end face at x=22..27
    def cyl_bounds(x):
        # Slight 3/4 tilt: right side is 1px lower than left side
        shift = (x - 6) // 9
        top = 13 + shift
        bot = 26 + shift
        if x == 4:
            return top + 3, bot - 3
        if x == 5:
            return top + 1, bot - 1
        return top, bot

    for x in range(4, 26):
        top, bot = cyl_bounds(x)
        for y in range(top, bot + 1):
            if y == top or y == bot or x == 4:
                set_px(img, x, y, stn[0])
            else:
                # Calculate normalized vertical coordinate along drum cross-section (0.0 at top, 1.0 at bottom)
                rel = (y - top) / float(bot - top)
                # 3/4 top-down lighting: top plane (~38% of height) catches direct overhead-left light
                if rel < 0.16:
                    base_idx = 4
                elif rel < 0.36:
                    base_idx = 6 if x < 19 else 5  # Bright top plane highlight
                elif rel < 0.58:
                    base_idx = 4 if x < 20 else 3  # Upper-front transition
                elif rel < 0.80:
                    base_idx = 3 if x < 18 else 2  # Lower-front body
                else:
                    base_idx = 1  # Bottom core shadow

                # Granite speckle texture (deterministic noise)
                n = (x * 13 + y * 29 + (x ^ y) * 7) % 11
                if n == 0 and base_idx < 6:
                    idx = base_idx + 1
                elif n in (1, 2) and base_idx > 1:
                    idx = base_idx - 1
                else:
                    idx = base_idx

                # Left bevel rim shadow/highlight
                if x == 5 and top + 1 < y < bot - 1:
                    idx = max(1, idx - 1)

                set_px(img, x, y, stn[idx])

    # 4. Visible right end face of the granite cylinder (ellipse centered at cx=24.5, cy=21.0, rx=3.2, ry=6.2)
    cx, cy = 24.5, 21.0
    rx, ry = 3.2, 6.2
    for y in range(14, 28):
        for x in range(21, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                # Check 4-neighbors to determine 1px dark stone outline around the elliptical face
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / rx
                    ndy = (ny - cy) / ry
                    if ndx * ndx + ndy * ndy > 1.05:
                        is_edge = True
                        break
                if is_edge:
                    set_px(img, x, y, stn[0])
                else:
                    # End face is turned slightly away from top-left light -> medium-dark granite
                    if dy < -0.25 and dx < 0.1:
                        c = stn[3]
                    elif dy > 0.35 or dx > 0.3:
                        c = stn[1]
                    else:
                        c = stn[2]
                    if (x + y) % 4 == 0 and c == stn[2]:
                        c = stn[3]
                    set_px(img, x, y, c)

    # 5. Right side green iron arm reaching from upper yoke (x=27..28, y=12..15) to axle hub (x=25..28, y=19..22)
    right_arm_pixels = [
        (26, 13, mid[0]), (27, 13, mid[3]), (28, 13, mid[1]), (29, 13, mid[0]),
        (26, 14, mid[0]), (27, 14, mid[3]), (28, 14, mid[1]), (29, 14, mid[0]),
        (26, 15, mid[0]), (27, 15, mid[2]), (28, 15, mid[1]), (29, 15, mid[0]),
        (26, 16, mid[0]), (27, 16, mid[2]), (28, 16, mid[1]), (29, 16, mid[0]),
        (26, 17, mid[0]), (27, 17, mid[2]), (28, 17, mid[1]), (29, 17, mid[0]),
        (25, 18, mid[0]), (26, 18, mid[2]), (27, 18, mid[1]), (28, 18, mid[0]),
        (25, 19, mid[0]), (26, 19, mid[2]), (27, 19, mid[1]), (28, 19, mid[0]),
    ]
    for x, y, col in right_arm_pixels:
        set_px(img, x, y, col)

    # 6. Brass axle pin on the visible right end (centered around x=24..26, y=20..22)
    brass_pin = [
        (24, 19, yel[0]), (25, 19, yel[0]),
        (23, 20, yel[0]), (24, 20, yel[5]), (25, 20, yel[4]), (26, 20, yel[0]),
        (23, 21, yel[0]), (24, 21, yel[4]), (25, 21, yel[3]), (26, 21, yel[1]), (27, 21, yel[0]),
        (23, 22, yel[0]), (24, 22, yel[2]), (25, 22, yel[1]), (26, 22, yel[0]),
        (24, 23, yel[0]), (25, 23, yel[0]),
    ]
    for x, y, col in brass_pin:
        set_px(img, x, y, col)

    # Tiny hint of left axle nut peeking out on the left bracket (x=2..3, y=20..21)
    set_px(img, 2, 20, yel[0])
    set_px(img, 3, 20, yel[3])
    set_px(img, 3, 21, yel[1])
    set_px(img, 2, 21, yel[0])

    # 7. Grass clippings clinging along the lower front curve of the granite cylinder
    clippings = [
        # Left cluster
        (6, 24, fol[3]), (7, 24, fol[4]), (7, 25, fol[2]), (8, 25, fol[5]), (8, 24, fol[0]),
        (9, 25, fol[3]), (9, 26, fol[1]), (10, 25, fol[4]),
        # Center-left thick clump
        (11, 24, fol[0]), (12, 24, fol[5]), (12, 25, fol[3]), (13, 25, fol[6]), (13, 26, fol[2]),
        (14, 24, fol[4]), (14, 25, fol[3]), (15, 25, fol[5]), (15, 26, fol[1]),
        # Center-right blades & clippings
        (16, 26, fol[3]), (17, 25, fol[5]), (17, 26, fol[2]), (18, 25, fol[4]), (18, 26, fol[3]),
        (19, 26, fol[4]), (19, 27, fol[1]), (20, 26, fol[3]), (21, 26, fol[2]),
        # A few stray higher blades stuck to the front stone face
        (10, 22, fol[4]), (11, 23, fol[3]), (16, 23, fol[5]), (17, 24, fol[3]), (20, 24, fol[4])
    ]
    for x, y, col in clippings:
        set_px(img, x, y, col)

    return img

def draw_garden_kneeler():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    mos = PAL["moss"]
    cha = PAL["cha"]
    asp = PAL["asphalt"]

    # 1. Soft contact shadow beneath the pad (y=13..14, x=2..14)
    for x in range(2, 14):
        set_px(img, x, 13, asp[0])
    for x in range(3, 13):
        set_px(img, x, 14, asp[1])
    set_px(img, 14, 12, asp[1])

    # 2. Outer moss-green outline of the plump rectangular cushion in 3/4 view (x=1..14, y=3..12)
    for x in range(2, 14):
        set_px(img, x, 3, mos[0])   # Top edge
        set_px(img, x, 12, mos[0])  # Bottom edge
    for y in range(4, 12):
        set_px(img, 1, y, mos[0])   # Left edge
        set_px(img, 14, y, mos[0])  # Right edge
    # Rounded corners
    set_px(img, 2, 4, mos[0])
    set_px(img, 13, 4, mos[0])
    set_px(img, 2, 11, mos[0])
    set_px(img, 13, 11, mos[0])

    # 3. Top quilted canvas plane (y=4..8, x=2..13) — clearly visible ~45% of object height
    for y in range(4, 9):
        for x in range(2, 14):
            if (x, y) in ((2, 4), (13, 4)):
                continue
            # Top-left highlight grading toward right/bottom
            if y == 4:
                col = mos[5] if x < 9 else mos[4]
            elif y == 5:
                col = mos[4] if x < 10 else mos[3]
            elif y == 6:
                col = mos[4] if x < 8 else mos[3]
            elif y == 7:
                col = mos[3] if x < 11 else mos[2]
            else:  # y == 8: front rim highlight right above the seam
                col = mos[4] if x < 9 else mos[3]

            # Subtle quilted stitch dimples outside the knee dents
            if x in (7, 8) and y in (5, 7):
                col = mos[2]

            set_px(img, x, y, col)

    # 4. Two shallow knee dents in the quilted top plane
    # Left dent (x=3..6, y=5..7) and Right dent (x=9..12, y=5..7)
    # In top-left lighting, the upper-left wall of a concave dent is in shadow,
    # and the lower-right floor/lip catches the light.
    for x0 in (3, 9):
        # Upper-left recessed shadow inside dent
        set_px(img, x0, 5, mos[1])
        set_px(img, x0 + 1, 5, mos[1])
        set_px(img, x0 + 2, 5, mos[2])
        set_px(img, x0, 6, mos[1])
        # Center floor of dent
        set_px(img, x0 + 1, 6, mos[2])
        set_px(img, x0 + 2, 6, mos[3])
        set_px(img, x0 + 3, 6, mos[3])
        # Lower-right lit inner rim of dent
        set_px(img, x0 + 1, 7, mos[4])
        set_px(img, x0 + 2, 7, mos[5])
        set_px(img, x0 + 3, 7, mos[4])

    # 5. Horizontal welt / piping seam separating top plane and front sidewall (y=9, x=2..13)
    for x in range(2, 14):
        set_px(img, x, 9, mos[1] if x < 11 else mos[0])

    # 6. Front face showing cushion thickness & material depth (y=10..11, x=2..13)
    for x in range(2, 14):
        # y=10: upper front wall
        c10 = mos[3] if x < 6 else (mos[2] if x < 11 else mos[1])
        set_px(img, x, 10, c10)
    for x in range(3, 13):
        # y=11: lower front wall roll-under shadow
        c11 = mos[2] if x < 6 else mos[1]
        set_px(img, x, 11, c11)

    # 7. Tan leather carrying loop sewn into the front seam (centered at x=5..10, y=9..14)
    # Outline in cha[0], shaded with cha[3..6] so it reads unmistakably against the green canvas
    leather_loop = [
        # Stitch anchor bar on the front seam (y=9..10)
        (5, 9, cha[0]), (6, 9, cha[5]), (7, 9, cha[4]), (8, 9, cha[4]), (9, 9, cha[3]), (10, 9, cha[0]),
        (4, 10, cha[0]), (5, 10, cha[6]), (6, 10, cha[5]), (7, 10, cha[2]), (8, 10, cha[1]), (9, 10, cha[4]), (10, 10, cha[3]), (11, 10, cha[0]),
        # Left & right leather strap sides looping out around dark gap at (7..8, 11)
        (4, 11, cha[0]), (5, 11, cha[5]), (6, 11, cha[4]), (7, 11, cha[0]), (8, 11, cha[0]), (9, 11, cha[4]), (10, 11, cha[2]), (11, 11, cha[0]),
        # Bottom front curve of the leather strap (y=12..13)
        (4, 12, cha[0]), (5, 12, cha[4]), (6, 12, cha[6]), (7, 12, cha[5]), (8, 12, cha[4]), (9, 12, cha[3]), (10, 12, cha[2]), (11, 12, cha[0]),
        (5, 13, cha[0]), (6, 13, cha[0]), (7, 13, cha[0]), (8, 13, cha[0]), (9, 13, cha[0]), (10, 13, cha[0]),
    ]
    for x, y, col in leather_loop:
        set_px(img, x, y, col)

    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lawn-roller": draw_lawn_roller(),
        "fa-garden-kneeler": draw_garden_kneeler(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")

if __name__ == "__main__":
    main()