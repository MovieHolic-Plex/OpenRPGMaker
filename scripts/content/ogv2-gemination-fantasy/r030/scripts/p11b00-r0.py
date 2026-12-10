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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for shades in PALETTE.values()
    for color in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def hspan(px, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        px[x, y] = color


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                )


def draw_split_saffron_crocus():
    """16x16 low clump of three open cup-shaped violet crocus flowers with
    bright forked orange saffron threads and thin grass-like leaves."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    cmap = {
        ".": (0, 0, 0, 0),
        "K": c("ink", 0),       # darkest violet petal outline
        "0": c("ink", 1),       # dark violet shaded outline
        "1": c("rooftile", 1),  # deep plum cup throat hollow
        "2": c("ink", 2),       # dark violet shaded petal
        "3": c("navy", 4),      # saturated iris/crocus violet midtone
        "4": c("navy", 5),      # bright lilac-violet sunlit petal
        "5": c("white", 2),     # pale lavender top-left rim highlight
        "o": c("orange", 3),    # vivid saffron thread stem
        "O": c("orange", 4),    # bright orange saffron thread fork
        "Y": c("orange", 5),    # glowing saffron stigma tip
        "g": c("foliage", 0),   # darkest green blade outline & shadow
        "G": c("foliage", 1),   # dark green blade base
        "l": c("foliage", 2),   # mid green grass blade
        "L": c("foliage", 4),   # bright green grass blade
        "y": c("foliage", 5),   # sunlit grass blade highlight
        "s": c("asphalt", 0),   # opaque ground contact shadow core
    }

    grid = [
        "....KKKKK...gg..",
        ".g.K54YO3K.gyg..",
        "gygK4Oo13KgLg...",
        "gLgK454320KKKKK.",
        ".glgK3320K54YO3K",
        "..KKKKKKgK4Oo13K",
        ".K54YO3KgK454320",
        "gK4Oo13KLgK3320g",
        "gK454320LlgKKKyg",
        "gyK3320gyLgLlLg.",
        ".gLKKKglLgLlgLg.",
        "..gLlglLglLglg..",
        "...gLllGlLlgg...",
        "...ggGllGGggg...",
        "....ggssssgg....",
        "................",
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            px[x, y] = cmap[ch]

    return img


def draw_half_buried_flask(px, bx, ry, ramp_name):
    """Draws an upright 8px-wide round glass flask in 3/4 view with a 6px flared
    hollow mouth, 4px cylindrical neck, upper glass bulb, specular reflection,
    and raised sand collar where it sits half-buried in the sand tray."""
    c0 = c(ramp_name, 0)
    c1 = c(ramp_name, 1)
    c2 = c(ramp_name, 2)
    c3 = c(ramp_name, 3)
    c4 = c(ramp_name, 4)
    c5 = c(ramp_name, 5)
    W = c("white", 6)

    s1 = c("cream", 1)
    s2 = c("cream", 2)
    s3 = c("cream", 3)
    s4 = c("cream", 4)
    s5 = c("cream", 5)
    s6 = c("cream", 6)

    # dy=0: Top rim of 3/4 open glass mouth (4px wide)
    rows = [
        (0, 2, [c0, c1, c1, c0]),
        # dy=1: Flared horizontal glass lip (6px wide)
        (1, 1, [c0, W, c5, c3, c1, c0]),
        # dy=2: Under-lip neck shadow (4px wide)
        (2, 2, [c0, c4, c2, c0]),
        # dy=3..5: Upright cylindrical glass neck (4px wide)
        (3, 2, [c0, W, c3, c0]),
        (4, 2, [c0, c5, c3, c0]),
        (5, 2, [c0, c5, c2, c0]),
        # dy=6: Upper shoulder flaring into round bulb (6px wide)
        (6, 1, [c0, c5, W, c3, c2, c0]),
        # dy=7..9: Upper hemisphere of round glass bulb (8px wide)
        (7, 0, [c0, c4, W, W, c4, c3, c1, c0]),
        (8, 0, [c0, c4, W, c5, c3, c2, c1, c0]),
        (9, 0, [c0, c3, c4, c3, c2, c4, c1, c0]),
        # dy=10: Submerged equator overlapping into raised sand edges
        (10, 0, [s5, c0, c2, c3, c2, c1, c0, s2]),
        # dy=11: Curved pale sand burial mound & cast shadow to bottom-right
        (11, 0, [s5, s6, s5, s4, s4, s3, s2, s1]),
    ]

    for dy, dx_off, cols in enumerate_rows(rows):
        y = ry + dy
        for i, col in enumerate(cols):
            px[bx + dx_off + i, y] = col

    # Extra directional sand shadow cast to the bottom-right of the buried bulb
    if bx + 8 <= 28:
        px[bx + 8, ry + 10] = s2
        px[bx + 8, ry + 11] = s1
    for dx, col in ((2, s4), (3, s3), (4, s3), (5, s2), (6, s2)):
        if ry + 12 <= 19:
            px[bx + dx, ry + 12] = col


def enumerate_rows(rows):
    return rows


def draw_buried_sand_flasks():
    """32x32 shallow wooden tray of pale sand in strict 3/4 view with three
    upright round glass flasks of different colours half-buried in the sand."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    w0 = c("wood", 0)
    w1 = c("wood", 1)
    w2 = c("wood", 2)
    w3 = c("wood", 3)
    w4 = c("wood", 4)
    w5 = c("wood", 5)
    w6 = c("wood", 6)
    ced5 = c("cedar", 5)
    dw0 = c("darkwood", 0)

    s1 = c("cream", 1)
    s2 = c("cream", 2)
    s3 = c("cream", 3)
    s4 = c("cream", 4)
    s5 = c("cream", 5)
    s6 = c("cream", 6)

    # 1. Soft opaque contact shadow beneath the tray (shifted slightly bottom-right)
    hspan(px, 27, 2, 30, w0)
    hspan(px, 27, 4, 29, dw0)
    hspan(px, 28, 4, 29, w0)

    # 2. Shallow wooden tray - 3/4 receding top plane (y=9..20)
    # y=9..10: Back rim (x=3..28)
    hspan(px, 9, 3, 28, w0)
    px[3, 10] = w0
    hspan(px, 10, 4, 13, w6)
    hspan(px, 10, 14, 21, w5)
    hspan(px, 10, 22, 27, w4)
    px[28, 10] = w0

    # y=11: Inner back wooden wall + side rims widening to x=2..29
    px[2, 11] = w0
    px[3, 11] = w6
    hspan(px, 11, 4, 5, w1)
    hspan(px, 11, 6, 17, w2)
    hspan(px, 11, 18, 27, w3)
    px[28, 11] = w4
    px[29, 11] = w0

    # y=12..13: Side rims at x=2..29, inner sand bed starting at y=12
    for y in (12, 13):
        px[2, y] = w0
        px[3, y] = w6
        px[4, y] = w1 if y == 12 else s2
        if y == 12:
            hspan(px, 12, 5, 15, s1)
            hspan(px, 12, 16, 27, s2)
        else:
            hspan(px, 13, 5, 16, s5)
            hspan(px, 13, 17, 24, s4)
            hspan(px, 13, 25, 27, s3)
        px[28, y] = w4
        px[29, y] = w0

    # y=14..19: Side rims widen to x=1..30; pale sand fills x=3..28
    for y in range(14, 20):
        px[1, y] = w0
        px[2, y] = w6 if y < 18 else w5
        px[3, y] = s2  # inner left rim cast shadow on sand
        hspan(px, y, 4, 15, s5 if y < 17 else s4)
        hspan(px, y, 16, 23, s4)
        hspan(px, y, 24, 28, s3)
        px[29, y] = w4 if y < 18 else w3
        px[30, y] = w0

    # Subtle sand dune ripples across open sand areas before flasks are placed
    for sx, sy, scol in (
        (6, 18, s6), (7, 18, s6), (8, 18, s5), (7, 19, s3), (8, 19, s3),
        (11, 15, s6), (11, 16, s5), (10, 18, s5), (11, 18, s5),
        (20, 16, s5), (20, 17, s6), (21, 17, s5),
        (23, 17, s5), (24, 17, s6), (25, 17, s5), (24, 18, s3), (25, 18, s3),
        (15, 19, s5), (16, 19, s5), (17, 19, s3),
    ):
        px[sx, sy] = scol

    # y=20: Front wooden rim top lip (x=1..30)
    px[1, 20] = w0
    hspan(px, 20, 2, 4, ced5)
    hspan(px, 20, 5, 18, w6)
    hspan(px, 20, 19, 25, w5)
    hspan(px, 20, 26, 29, w4)
    px[30, 20] = w0

    # 3. Shallow wooden tray - front face with plank grain & corner box joints (y=21..26)
    for y in range(21, 26):
        px[1, y] = w0
        px[30, y] = w0
        # Left & right finger-joint corners
        left_pin = w5 if (y % 2 == 1) else w2
        right_pin = w3 if (y % 2 == 1) else w1
        px[2, y] = left_pin
        px[3, y] = left_pin
        px[4, y] = w1
        px[27, y] = w1
        px[28, y] = right_pin
        px[29, y] = right_pin

    # Front timber plank shading and horizontal grain (x=5..26, y=21..25)
    hspan(px, 21, 5, 16, w5)
    hspan(px, 21, 17, 26, w4)

    hspan(px, 22, 5, 18, w4)
    hspan(px, 22, 19, 26, w3)
    hspan(px, 22, 7, 11, w5)

    hspan(px, 23, 5, 8, w4)
    hspan(px, 23, 9, 15, w2)
    hspan(px, 23, 16, 20, w3)
    hspan(px, 23, 21, 26, w2)

    hspan(px, 24, 5, 13, w3)
    hspan(px, 24, 14, 23, w2)
    hspan(px, 24, 15, 19, w4)
    hspan(px, 24, 24, 26, w1)

    hspan(px, 25, 5, 11, w2)
    hspan(px, 25, 12, 26, w1)

    # Bottom wooden outline
    hspan(px, 26, 1, 30, w0)

    # 4. Three upright round glass flasks of different colours half-buried in sand
    # Back-to-front order: Right (emerald green), Left (cobalt blue), Center (ruby red)
    draw_half_buried_flask(px, bx=21, ry=4, ramp_name="green")
    draw_half_buried_flask(px, bx=3, ry=5, ramp_name="blue")
    draw_half_buried_flask(px, bx=12, ry=6, ramp_name="red")

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-saffron-crocus", (16, 16), draw_split_saffron_crocus()),
        ("fa-buried-sand-flasks", (32, 32), draw_buried_sand_flasks()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()