import math
import os
import pathlib
import random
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, x1, x2, y, rgba):
    for x in range(x1, x2 + 1):
        set_px(img, x, y, rgba)


def drum_dy(x):
    """Bottom-half ellipse vertical offset for the 22px wide upright drum (x = 1..22)."""
    if x in (1, 22):
        return 0
    if x in (2, 21):
        return 1
    if x in (3, 4, 19, 20):
        return 2
    if x in (5, 6, 7, 16, 17, 18):
        return 3
    return 4  # x in 8..15


def blue_cyl_shade(x):
    """Cylindrical blue shading across x = 1..22 with top-left light source."""
    b = RAMP["blue"]
    if x in (1, 22):
        return b[0]
    if x == 2:
        return b[2]
    if x in (3, 4):
        return b[3]
    if x == 5:
        return b[4]
    if x in (6, 7):
        return b[5]
    if x in (8, 9):
        return b[4]
    if x in (10, 11, 12, 13):
        return b[3]
    if x in (14, 15, 16, 17):
        return b[2]
    return b[1]  # x in 18..21


def steel_cyl_shade(x, bright=False):
    """Cylindrical steel rim shading across x = 1..22."""
    s = RAMP["steel"]
    if x in (1, 22):
        return s[0]
    if x == 2:
        return s[3] if not bright else s[4]
    if x in (3, 4):
        return s[4] if not bright else s[5]
    if x in (5, 6, 7, 8):
        return s[5] if not bright else s[6]
    if x in (9, 10, 11, 12, 13):
        return s[4] if not bright else s[5]
    if x in (14, 15, 16, 17):
        return s[3] if not bright else s[4]
    if x in (18, 19, 20):
        return s[2]
    return s[1]  # x == 21


def cream_cyl_shade(x):
    """Cylindrical paper label shading across x = 3..20."""
    c = RAMP["cream"]
    if x == 3:
        return c[1]
    if x == 20:
        return c[0]
    if x in (4, 5):
        return c[5]
    if x in (6, 7, 8, 9):
        return c[6]
    if x in (10, 11, 12, 13):
        return c[5]
    if x in (14, 15, 16):
        return c[4]
    if x in (17, 18):
        return c[3]
    return c[2]  # x == 19


def draw_ground_biscuit(img, ox, oy):
    """Draw a 9x7 round golden biscuit lying flat in 3/4 view at top-left (ox, oy)."""
    fw = RAMP["floorwood"]

    # Row 0: top outline (5 px)
    hspan(img, ox + 2, ox + 6, oy + 0, fw[0])

    # Row 1: upper curve (7 px)
    set_px(img, ox + 1, oy + 1, fw[0])
    set_px(img, ox + 2, oy + 1, fw[5])
    set_px(img, ox + 3, oy + 1, fw[5])
    set_px(img, ox + 4, oy + 1, fw[5])
    set_px(img, ox + 5, oy + 1, fw[5])
    set_px(img, ox + 6, oy + 1, fw[4])
    set_px(img, ox + 7, oy + 1, fw[0])

    # Row 2: middle-upper face with cracker dock holes (9 px)
    set_px(img, ox + 0, oy + 2, fw[0])
    set_px(img, ox + 1, oy + 2, fw[5])
    set_px(img, ox + 2, oy + 2, fw[5])
    set_px(img, ox + 3, oy + 2, fw[3])  # dock hole
    set_px(img, ox + 4, oy + 2, fw[5])
    set_px(img, ox + 5, oy + 2, fw[3])  # dock hole
    set_px(img, ox + 6, oy + 2, fw[4])
    set_px(img, ox + 7, oy + 2, fw[3])
    set_px(img, ox + 8, oy + 2, fw[0])

    # Row 3: middle-lower face with cracker dock holes (9 px)
    set_px(img, ox + 0, oy + 3, fw[0])
    set_px(img, ox + 1, oy + 3, fw[5])
    set_px(img, ox + 2, oy + 3, fw[3])  # dock hole
    set_px(img, ox + 3, oy + 3, fw[4])
    set_px(img, ox + 4, oy + 3, fw[3])  # dock hole
    set_px(img, ox + 5, oy + 3, fw[4])
    set_px(img, ox + 6, oy + 3, fw[3])  # dock hole
    set_px(img, ox + 7, oy + 3, fw[3])
    set_px(img, ox + 8, oy + 3, fw[0])

    # Row 4: lower top rim turning into side crust (9 px)
    set_px(img, ox + 0, oy + 4, fw[0])
    set_px(img, ox + 1, oy + 4, fw[2])
    set_px(img, ox + 2, oy + 4, fw[4])
    set_px(img, ox + 3, oy + 4, fw[4])
    set_px(img, ox + 4, oy + 4, fw[4])
    set_px(img, ox + 5, oy + 4, fw[4])
    set_px(img, ox + 6, oy + 4, fw[3])
    set_px(img, ox + 7, oy + 4, fw[1])
    set_px(img, ox + 8, oy + 4, fw[0])

    # Row 5: vertical baked biscuit side thickness (7 px)
    set_px(img, ox + 1, oy + 5, fw[0])
    set_px(img, ox + 2, oy + 5, fw[3])
    set_px(img, ox + 3, oy + 5, fw[3])
    set_px(img, ox + 4, oy + 5, fw[2])
    set_px(img, ox + 5, oy + 5, fw[2])
    set_px(img, ox + 6, oy + 5, fw[1])
    set_px(img, ox + 7, oy + 5, fw[0])

    # Row 6: bottom outline (5 px)
    hspan(img, ox + 2, ox + 6, oy + 6, fw[0])


def draw_biscuit_drum():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    s = RAMP["steel"]
    b = RAMP["blue"]
    c = RAMP["cream"]
    fw = RAMP["floorwood"]
    sh_dark = RAMP["asphalt"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Opaque ground contact shadow (offset slightly down-right from top-left light)
    hspan(img, 3, 5, 26, sh_soft)
    hspan(img, 4, 8, 27, sh_dark)
    set_px(img, 3, 27, sh_soft)
    hspan(img, 6, 19, 28, sh_dark)
    set_px(img, 5, 28, sh_soft)
    hspan(img, 9, 17, 29, sh_dark)
    set_px(img, 8, 29, sh_soft)
    hspan(img, 18, 20, 29, sh_soft)

    # Contact shadows under the two biscuits beside the drum
    set_px(img, 30, 22, sh_soft)
    set_px(img, 29, 23, sh_dark)
    set_px(img, 30, 23, sh_soft)
    hspan(img, 26, 29, 24, sh_soft)

    set_px(img, 27, 28, sh_soft)
    set_px(img, 28, 28, sh_soft)
    set_px(img, 26, 29, sh_dark)
    set_px(img, 27, 29, sh_dark)
    set_px(img, 28, 29, sh_soft)
    hspan(img, 22, 25, 30, sh_dark)
    set_px(img, 21, 30, sh_soft)
    hspan(img, 26, 27, 30, sh_soft)

    # 2. Cylindrical drum body rows (r = 8..24, y = r + drum_dy(x))
    for x in range(1, 23):
        dy = drum_dy(x)

        # r = 8: vertical rolled front lip of the closed flat steel lid
        set_px(img, x, 8 + dy, steel_cyl_shade(x, bright=False))

        # r = 9: crisp overhang shadow under lid lip (top of upper blue band)
        if x in (1, 22):
            set_px(img, x, 9 + dy, b[0])
        elif x <= 13:
            set_px(img, x, 9 + dy, b[1])
        else:
            set_px(img, x, 9 + dy, b[0])

        # r = 10..11: upper painted blue band
        for r in (10, 11):
            set_px(img, x, r + dy, blue_cyl_shade(x))

        # r = 12..20: central band (paper label across x = 3..20, blue tin at sides x = 1,2,21,22)
        for r in range(12, 21):
            if x in (1, 2, 21, 22):
                set_px(img, x, r + dy, blue_cyl_shade(x))
            elif x == 3:
                set_px(img, x, r + dy, c[1] if r < 20 else c[0])
            elif x == 20:
                set_px(img, x, r + dy, c[0])
            elif r == 12:
                # Top edge of paper label
                set_px(img, x, r + dy, c[1] if x <= 13 else c[0])
            elif r == 20:
                # Bottom edge of paper label
                set_px(img, x, r + dy, c[0])
            else:
                # Interior cream paper (r = 13..19)
                set_px(img, x, r + dy, cream_cyl_shade(x))

        # r = 21..22: lower painted blue band
        for r in (21, 22):
            set_px(img, x, r + dy, blue_cyl_shade(x))

        # r = 23: bottom rolled tin/steel rim
        set_px(img, x, 23 + dy, steel_cyl_shade(x, bright=False))

        # r = 24: bottom steel outline of drum
        set_px(img, x, 24 + dy, s[0])

    # 3. Printed golden biscuit picture centered on the paper label (x = 9..14, y = 18..22)
    # Note: for x in 8..15, drum_dy(x) == 4, so label interior spans y = 17..23 cleanly.
    set_px(img, 10, 18, fw[2])
    set_px(img, 11, 18, fw[2])
    set_px(img, 12, 18, fw[1])
    set_px(img, 13, 18, fw[1])

    set_px(img, 9, 19, fw[2])
    set_px(img, 10, 19, fw[5])
    set_px(img, 11, 19, fw[3])  # diamond top dock dot
    set_px(img, 12, 19, fw[5])
    set_px(img, 13, 19, fw[4])
    set_px(img, 14, 19, fw[1])

    set_px(img, 9, 20, fw[2])
    set_px(img, 10, 20, fw[3])  # diamond left dock dot
    set_px(img, 11, 20, fw[5])
    set_px(img, 12, 20, fw[3])  # diamond right dock dot
    set_px(img, 13, 20, fw[4])
    set_px(img, 14, 20, fw[1])

    set_px(img, 9, 21, fw[2])
    set_px(img, 10, 21, fw[4])
    set_px(img, 11, 21, fw[3])  # diamond bottom dock dot
    set_px(img, 12, 21, fw[4])
    set_px(img, 13, 21, fw[3])
    set_px(img, 14, 21, fw[1])

    set_px(img, 10, 22, fw[2])
    set_px(img, 11, 22, fw[1])
    set_px(img, 12, 22, fw[1])
    set_px(img, 13, 22, fw[1])

    # Subtle printed vintage rule marks on left/right of label (asymmetric lengths, non-facial)
    set_px(img, 5, 18, c[2])
    set_px(img, 6, 18, c[2])
    set_px(img, 5, 20, c[3])
    set_px(img, 6, 20, c[3])
    set_px(img, 7, 20, c[3])

    set_px(img, 16, 19, c[2])
    set_px(img, 17, 19, c[2])
    set_px(img, 18, 19, c[1])
    set_px(img, 16, 21, c[2])
    set_px(img, 17, 21, c[1])

    # 4. Closed flat tin lid top plane (22x10 ellipse at x = 1..22, y = 2..11)
    ellipse_spans = {
        2: (8, 15),
        3: (5, 18),
        4: (3, 20),
        5: (2, 21),
        6: (1, 22),
        7: (1, 22),
        8: (2, 21),
        9: (3, 20),
        10: (5, 18),
        11: (8, 15),
    }

    # Base fill of raised outer rolled rim of lid
    for y, (x1, x2) in ellipse_spans.items():
        for x in range(x1, x2 + 1):
            if x <= 6:
                col = s[6] if y <= 6 else s[5]
            elif x <= 12:
                col = s[6] if y <= 5 else s[5]
            elif x <= 17:
                col = s[5] if y <= 5 else s[4]
            else:
                col = s[3] if y <= 6 else s[2]
            set_px(img, x, y, col)

    # Top/side outer steel[0] outline of the lid top ellipse
    hspan(img, 8, 15, 2, s[0])
    hspan(img, 5, 7, 3, s[0])
    hspan(img, 16, 18, 3, s[0])
    hspan(img, 3, 4, 4, s[0])
    hspan(img, 19, 20, 4, s[0])
    set_px(img, 2, 5, s[0])
    set_px(img, 21, 5, s[0])
    set_px(img, 1, 6, s[0])
    set_px(img, 22, 6, s[0])
    set_px(img, 1, 7, s[0])
    set_px(img, 22, 7, s[0])

    # Front rolled edge highlight of lid top plane (r = 7, y = 7 + drum_dy(x))
    for x in range(2, 22):
        set_px(img, x, 7 + drum_dy(x), steel_cyl_shade(x, bright=True))

    # Recessed flat closed inner lid panel (y = 4..10)
    recess_spans = {
        4: (8, 15),
        5: (5, 18),
        6: (4, 19),
        7: (4, 19),
        8: (4, 19),
        9: (5, 18),
        10: (8, 15),
    }
    for y, (x1, x2) in recess_spans.items():
        for x in range(x1, x2 + 1):
            # Smooth top-left to bottom-right flat metal sheen
            d = (x - 4) + (y - 4) * 1.4
            if d < 6.0:
                col = s[5]
            elif d < 13.0:
                col = s[4]
            else:
                col = s[3]
            set_px(img, x, y, col)

    # Inner recessed rim crease shadow along top-left & inner catchlight along bottom-right
    hspan(img, 8, 13, 4, s[2])
    hspan(img, 14, 15, 4, s[3])
    hspan(img, 5, 7, 5, s[2])
    set_px(img, 4, 6, s[2])
    set_px(img, 4, 7, s[3])

    set_px(img, 19, 7, s[5])
    set_px(img, 19, 8, s[5])
    hspan(img, 17, 18, 9, s[5])
    hspan(img, 9, 14, 10, s[5])

    # 5. Two round golden-baked biscuits lying beside the drum (back-right & front-right)
    draw_ground_biscuit(img, 22, 17)
    draw_ground_biscuit(img, 19, 23)

    return img


def verify_sprite(img, expected_size=(32, 32)):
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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-camp-biscuit-drum"
    img = draw_biscuit_drum()
    verify_sprite(img, (32, 32))

    out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()