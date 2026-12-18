import math
import os
import random
import sys
from PIL import Image, ImageDraw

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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgba[:3] for shades in RAMPS.values() for rgba in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_birch_bark_bathtub() -> Image.Image:
    """32x16: Curled strip of white birch bark forming an oval bath with high pinched ends,
    broad blue water surface and two hazelnut feet."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under hull and hazelnut feet
    draw.rectangle([4, 14, 27, 14], fill=col("asphalt", 1))
    draw.rectangle([5, 15, 26, 15], fill=col("asphalt", 1))
    hspan(img, 6, 25, 14, col("ink", 0))
    hspan(img, 6, 10, 15, col("ink", 0))
    hspan(img, 21, 25, 15, col("ink", 0))

    # Per-column profile indexed by distance d = min(x - 1, 30 - x) for x in 1..30
    # (y_top, y_front_rim, y_bottom)
    profile = {
        0: (1, 2, 4),    # x = 1, 30: outer prow tip
        1: (0, 2, 7),    # x = 2, 29: high pinched peak at y=0
        2: (1, 4, 9),    # x = 3, 28: sweeping pinched end
        3: (2, 6, 10),   # x = 4, 27: inner bark hollow
        4: (2, 7, 11),   # x = 5, 26: water edge starts
        5: (2, 8, 12),   # x = 6, 25
        6: (2, 8, 12),   # x = 7, 24
        7: (2, 8, 12),   # x = 8, 23
        8: (2, 9, 13),   # x = 9, 22
        9: (2, 9, 13),   # x = 10, 21
        10: (2, 9, 13),  # x = 11, 20
        11: (2, 9, 13),  # x = 12, 19
        12: (2, 9, 13),  # x = 13, 18
        13: (2, 9, 13),  # x = 14, 17
        14: (2, 9, 13),  # x = 15, 16
    }

    # 2. Build tub back wall, inner cedar bark lining, broad water surface, and curled white bark front
    for x in range(1, 31):
        d = min(x - 1, 30 - x)
        y_top, y_front, y_bot = profile[d]
        is_right = x > 16

        # Top outline of back rim / pinched ends
        put(img, x, y_top, col("white", 0))

        # Upper interior between y_top+1 and y_front-1
        for y in range(y_top + 1, y_front):
            if d <= 2:
                # High pinched bark fold exterior/crest
                shade = 4 if is_right else 6
                put(img, x, y, col("white", shade))
            elif d == 3:
                # Inner golden-tan birch bark visible inside pinched ends
                # Right inner pocket faces top-left light -> brighter cedar
                c_idx = 5 if is_right else 3
                if y == y_top + 1:
                    c_idx = 6 if is_right else 4
                put(img, x, y, col("cedar", c_idx))
            else:
                # d >= 4: Back rolled birch rim + 1px warm inner bark + broad blue water
                if y == y_top + 1:
                    # Rolled birch top edge with warm inner bark tint
                    if x < 18:
                        put(img, x, y, col("white", 5))
                    elif x < 24:
                        put(img, x, y, col("white", 4))
                    else:
                        put(img, x, y, col("cedar", 4))
                else:
                    # Broad blue water surface (x=5..26, y=4..8)
                    if y == y_top + 2:
                        # Subtle overhang shadow under back birch rim
                        w_col = col("blue", 2) if x < 14 else col("blue", 3)
                    elif y == y_front - 1 and 8 <= x <= 23:
                        # Bright water meniscus near front rim
                        w_col = col("blue", 5) if x < 20 else col("blue", 4)
                    else:
                        if x < 9:
                            w_col = col("blue", 3)
                        elif x < 21:
                            w_col = col("blue", 4)
                        else:
                            w_col = col("blue", 3)
                    put(img, x, y, w_col)

        # Front rolled rim at y_front
        if x in (1, 30):
            put(img, x, y_front, col("white", 0))
        else:
            if x <= 17:
                rim_col = col("white", 6)
            elif x <= 24:
                rim_col = col("white", 5)
            else:
                rim_col = col("white", 4)
            put(img, x, y_front, rim_col)

        # Curled white birch bark front belly (y_front+1 .. y_bot-1)
        for y in range(y_front + 1, y_bot):
            if x in (1, 30):
                put(img, x, y, col("white", 0))
                continue
            # 3/4 top-left lighting across curved hull
            rel_y = y - y_front
            if x <= 14:
                s = 6 if rel_y == 1 else (5 if rel_y == 2 else 3)
            elif x <= 21:
                s = 5 if rel_y == 1 else (4 if rel_y == 2 else 3)
            elif x <= 26:
                s = 4 if rel_y == 1 else (3 if rel_y == 2 else 2)
            else:
                s = 3 if rel_y == 1 else 2
            put(img, x, y, col("white", s))

        # Bottom outline of birch hull
        put(img, x, y_bot, col("white", 0))

    # Refine outer left/right vertical contour outlines
    for y in range(1, 5):
        put(img, 1, y, col("white", 0))
        put(img, 30, y, col("white", 0))
    put(img, 2, 7, col("white", 0))
    put(img, 29, 7, col("white", 0))
    put(img, 2, 6, col("white", 0))
    put(img, 29, 6, col("white", 0))
    put(img, 3, 8, col("white", 0))
    put(img, 28, 8, col("white", 0))

    # Pinched seam creases and spruce-root stitches at both high pinched ends
    for y in (2, 3, 4):
        put(img, 3, y, col("cedar", 1))
        put(img, 28, y, col("cedar", 0))
    put(img, 2, 3, col("cedar", 5))
    put(img, 3, 5, col("cedar", 4))
    put(img, 29, 3, col("cedar", 4))
    put(img, 28, 5, col("cedar", 3))

    # Warm inner cedar bark peek line just above water at y=3
    for x in range(7, 25):
        if x % 3 != 0:
            put(img, x, 3, col("cedar", 5 if x > 15 else 4))

    # Sparkling ripples and shoreline highlights on the broad blue water surface
    hspan(img, 9, 13, 5, col("glass", 6))
    put(img, 14, 5, col("blue", 5))
    hspan(img, 16, 20, 7, col("glass", 6))
    put(img, 15, 7, col("blue", 5))
    put(img, 7, 6, col("blue", 5))
    put(img, 23, 6, col("glass", 5))

    # Curled bark overlap flap seam across front belly + dark horizontal birch lenticels
    curl_seam = [(13, 10), (14, 10), (15, 11), (16, 11), (17, 12), (18, 12)]
    for sx, sy in curl_seam:
        put(img, sx, sy, col("cedar", 3))
        if sy + 1 < 13:
            put(img, sx, sy + 1, col("white", 2))

    # Classic horizontal birch bark lenticels
    hspan(img, 5, 6, 9, col("stone", 1))
    hspan(img, 8, 10, 11, col("white", 0))
    put(img, 9, 11, col("stone", 1))
    hspan(img, 11, 12, 10, col("white", 1))
    hspan(img, 19, 21, 10, col("stone", 1))
    put(img, 21, 10, col("white", 0))
    hspan(img, 24, 25, 9, col("white", 0))
    hspan(img, 14, 15, 12, col("white", 1))

    # 3. Two plump hazelnut feet (left at x=6..10, right at x=21..25, y=11..14)
    for fx in (6, 21):
        # Outline of hazelnut foot (5x4 rounded nut)
        hspan(img, fx + 1, fx + 3, 11, col("wood", 0))
        hspan(img, fx + 1, fx + 3, 14, col("wood", 0))
        for fy in (12, 13):
            put(img, fx, fy, col("wood", 0))
            put(img, fx + 4, fy, col("wood", 0))
        # Pale creamy hazelnut basal scar (hilum) at top-front + glossy chestnut shell below
        put(img, fx + 1, 12, col("cream", 4))
        put(img, fx + 2, 12, col("cream", 3))
        put(img, fx + 3, 12, col("wood", 5))
        put(img, fx + 1, 13, col("wood", 6))
        put(img, fx + 2, 13, col("wood", 4))
        put(img, fx + 3, 13, col("wood", 2))

    return img


def draw_petal_record(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    phase: float,
) -> None:
    """Draws one upright plum-colored gramophone record with an 8-lobed scalloped flower-petal rim
    and a large gleaming golden center."""
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))

    inside: set[tuple[int, int]] = set()
    polar: dict[tuple[int, int], tuple[float, float, float, float]] = {}

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            # 8 plump flower petals separated by crisp notches
            lobe = abs(math.cos(4.0 * (theta - phase))) ** 0.62
            r_edge = 0.77 + 0.23 * lobe
            if r <= r_edge:
                inside.add((x, y))
                polar[(x, y)] = (dx, dy, r, theta)

    outline: set[tuple[int, int]] = set()
    for (x, y) in inside:
        if (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        ):
            outline.add((x, y))

    icx = int(round(cx))
    icy = int(round(cy))

    for (x, y) in inside:
        dx, dy, r, theta = polar[(x, y)]

        # 1. Exact 1px closed plum outline
        if (x, y) in outline:
            put(img, x, y, col("pink", 0))
            continue

        # 2. Large golden center medallion
        if r <= 0.44:
            if x == icx and y == icy:
                # Center spindle hole
                put(img, x, y, col("yellow", 0))
            elif dx + dy < -0.22:
                put(img, x, y, col("yellow", 5))
            elif dx + dy < 0.08:
                put(img, x, y, col("yellow", 4))
            elif dx + dy < 0.32:
                put(img, x, y, col("yellow", 3))
            else:
                put(img, x, y, col("yellow", 2) if r < 0.36 else col("yellow", 1))
            continue

        # 3. Scalloped plum vinyl body with top-left petal rim catchlight & anisotropic record sheen
        touches_top_left_outline = ((x - 1, y) in outline or (x, y - 1) in outline) and (
            dx + dy < 0.15
        )
        if touches_top_left_outline:
            put(img, x, y, col("pink", 3) if dx + dy < -0.45 else col("pink", 2))
            continue

        # Diagonal vinyl record reflection wedges + subtle groove texture
        sheen = math.cos(2.0 * (theta + 0.78))
        groove = int(round(r * 7.0)) % 2
        if sheen > 0.68 and dx + dy < 0.25:
            p_col = col("pink", 3) if (dx < 0 and dy < 0 and groove == 0) else col("pink", 2)
        elif sheen > 0.25 or dx + dy < -0.35:
            p_col = col("pink", 2) if groove == 0 and dx + dy < -0.2 else col("pink", 1)
        elif dx + dy > 0.45:
            p_col = col("pink", 0) if groove == 1 else col("rooftile", 1)
        else:
            p_col = col("pink", 1) if groove == 0 else col("rooftile", 1)
        put(img, x, y, p_col)


def draw_flower_petal_gramophone_record_bin() -> Image.Image:
    """32x32: A low birch box holds three upright plum-colored records with scalloped petal rims
    and large golden centers visible above its sloping front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on ground (y=29..30)
    draw.rectangle([3, 29, 28, 30], fill=col("asphalt", 1))
    put(img, 2, 29, col("asphalt", 1))
    put(img, 29, 29, col("asphalt", 1))
    hspan(img, 4, 27, 29, col("ink", 0))
    hspan(img, 3, 7, 30, col("ink", 0))
    hspan(img, 24, 28, 30, col("ink", 0))

    # 2. Low birch box back rim and deep shaded wood interior cavity
    hspan(img, 2, 29, 10, col("cedar", 0))
    for x in range(2, 30):
        put(img, x, 11, col("cedar", 5 if x < 18 else 4))

    for y in range(12, 22):
        for x in range(4, 28):
            if x < 8 or y > 18:
                put(img, x, y, col("wood", 0))
            elif x > 23:
                # Right interior wall catches angled top-left light
                put(img, x, y, col("wood", 2))
            else:
                put(img, x, y, col("wood", 1))

    # 3. Three upright scalloped plum records with large golden centers (staggered back-to-front)
    # Back-left record
    draw_petal_record(img, cx=10.2, cy=7.6, rx=6.2, ry=5.8, phase=0.05)
    # Back-right record
    draw_petal_record(img, cx=21.0, cy=8.0, rx=6.2, ry=5.8, phase=0.30)
    # Front-center record (phase sets notches toward -135/-45 deg so back golden centers stay 100% clear)
    draw_petal_record(img, cx=15.5, cy=13.8, rx=6.5, ry=6.0, phase=math.pi / 8.0)

    # 4. Left and right side walls sloping downward from back (y=10) to front corners (y=17)
    for y in range(10, 18):
        # Left side wall (x=1..3)
        put(img, 1, y, col("cedar", 0))
        put(img, 3, y, col("cedar", 0))
        l_shade = 6 if y < 13 else (5 if y < 16 else 4)
        put(img, 2, y, col("cedar", l_shade))

        # Right side wall (x=28..30)
        put(img, 28, y, col("cedar", 0))
        put(img, 30, y, col("cedar", 0))
        r_shade = 5 if y < 13 else (4 if y < 16 else 3)
        put(img, 29, y, col("cedar", r_shade))

    # Subtle diagonal slope step cues on inner side walls
    put(img, 3, 12, col("cedar", 4))
    put(img, 3, 15, col("cedar", 3))
    put(img, 28, 12, col("cedar", 3))
    put(img, 28, 15, col("cedar", 2))

    # 5. Sloping front of the low birch box (dips gently toward center so records & golden centers stand proud)
    def front_lip_y(x_pos: int) -> int:
        if x_pos <= 4 or x_pos >= 27:
            return 17
        if x_pos <= 6 or x_pos >= 25:
            return 18
        if x_pos <= 8 or x_pos >= 23:
            return 19
        return 20

    for x in range(1, 31):
        y_lip = front_lip_y(x)

        # Outer left/right box edges
        if x in (1, 30):
            for y in range(y_lip, 29):
                put(img, x, y, col("cedar", 0) if y in (y_lip, y_lip + 1, 27, 28) else col("white", 0))
            continue

        # Warm cut birch-wood beveled top lip along the sloping front edge
        put(img, x, y_lip, col("cedar", 0))
        lip_shade = 6 if x < 16 else (5 if x < 24 else 4)
        put(img, x, y_lip + 1, col("cedar", lip_shade))

        # Sloping white birch-bark front face (y = y_lip+2 .. 26)
        for y in range(y_lip + 2, 27):
            if x in (2, 29):
                # Warm cedar wood corner finger-joint trim
                joint = (y % 2 == 0)
                if x == 2:
                    put(img, x, y, col("cedar", 5 if joint else 3))
                else:
                    put(img, x, y, col("cedar", 3 if joint else 2))
            else:
                # White birch bark front panel catching top-left light on its upward-angled slope
                dy_panel = y - (y_lip + 2)
                if x < 15:
                    w_idx = 6 if dy_panel <= 1 else (5 if dy_panel <= 3 else 4)
                elif x < 23:
                    w_idx = 5 if dy_panel <= 1 else (4 if dy_panel <= 3 else 3)
                else:
                    w_idx = 4 if dy_panel <= 1 else 3
                put(img, x, y, col("white", w_idx))

        # Bottom birch-wood base rail (y=27) and bottom outline (y=28)
        put(img, x, 27, col("cedar", 4 if x < 16 else (3 if x < 24 else 2)))
        put(img, x, 28, col("cedar", 0))

    # Characteristic dark horizontal birch-bark lenticels on the sloping front panel
    hspan(img, 5, 8, 21, col("stone", 1))
    put(img, 8, 21, col("white", 1))
    hspan(img, 6, 7, 24, col("white", 0))
    hspan(img, 11, 14, 23, col("stone", 1))
    put(img, 12, 24, col("white", 6))
    hspan(img, 16, 18, 25, col("white", 0))
    put(img, 17, 25, col("stone", 1))
    hspan(img, 20, 23, 22, col("stone", 1))
    put(img, 20, 22, col("white", 1))
    hspan(img, 24, 26, 25, col("white", 0))

    # Two sturdy low birch corner feet (y=28..29)
    for fx in (3, 25):
        put(img, fx, 28, col("cedar", 0))
        put(img, fx + 3, 28, col("cedar", 0))
        put(img, fx + 1, 28, col("cedar", 4 if fx < 15 else 3))
        put(img, fx + 2, 28, col("cedar", 3 if fx < 15 else 2))
        hspan(img, fx, fx + 3, 29, col("cedar", 0))

    return img


def draw_acorn_bowl(
    img: Image.Image,
    cx: float,
    y_spans: dict[int, tuple[int, int]],
) -> None:
    """Draws an upturned scaly acorn-cap bowl outlined in cha[0] with diamond cupule scales."""
    y_keys = sorted(y_spans.keys())
    y_min, y_max = y_keys[0], y_keys[-1]
    bowl_pixels: set[tuple[int, int]] = set()
    for y, (x1, x2) in y_spans.items():
        for x in range(x1, x2 + 1):
            bowl_pixels.add((x, y))

    half_w = max((x2 - x1) / 2.0 for x1, x2 in y_spans.values())
    height = max(1.0, float(y_max - y_min))

    for (x, y) in bowl_pixels:
        is_outline = (
            (x - 1, y) not in bowl_pixels
            or (x + 1, y) not in bowl_pixels
            or (x, y + 1) not in bowl_pixels
        )
        if is_outline:
            put(img, x, y, col("cha", 0))
            continue

        nx = (x - cx) / half_w
        ny = (y - y_min) / height
        # Top-left illumination + checkerboard acorn cupule bump texture
        light = -0.65 * nx - 0.55 * (ny - 0.35)
        bump = 0.22 if ((x + y) % 2 == 0) else -0.18
        val = light + bump

        if val > 0.45:
            s = 6
        elif val > 0.20:
            s = 5
        elif val > -0.05:
            s = 4
        elif val > -0.30:
            s = 3
        elif val > -0.52:
            s = 2
        else:
            s = 1
        put(img, x, y, col("cha", s))


def draw_forked_twigs(
    img: Image.Image,
    lit_pixels: list[tuple[int, int, int]],
) -> None:
    """Draws forked twig feet with explicit straw[0] outer outline against transparent/shadow pixels."""
    twig_coords = {(x, y) for x, y, _ in lit_pixels}
    # Outline neighbors that lie outside the twig (only over transparent or ground shadow rows)
    for (x, y) in twig_coords:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) in twig_coords:
                continue
            if 0 <= ox < img.width and 0 <= oy < img.height:
                cur = img.getpixel((ox, oy))
                # Outline cleanly against transparent space, contact shadow, or lower bowl edge
                if cur[3] == 0 or cur[:3] in (col("ink", 0)[:3], col("asphalt", 1)[:3]):
                    put(img, ox, oy, col("straw", 0))

    for x, y, shade in lit_pixels:
        put(img, x, y, col("straw", shade))


def draw_acorn_cap_kettledrums() -> Image.Image:
    """32x16: Two upturned acorn caps of unequal size rest in forked twig feet,
    with pale drumheads stretched across their wide rims."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under both unequal kettledrums (y=14..15)
    hspan(img, 2, 16, 14, col("asphalt", 1))
    hspan(img, 2, 16, 15, col("asphalt", 1))
    hspan(img, 4, 14, 14, col("ink", 0))
    hspan(img, 2, 4, 15, col("ink", 0))
    hspan(img, 8, 10, 15, col("ink", 0))
    hspan(img, 14, 16, 15, col("ink", 0))

    hspan(img, 19, 29, 14, col("asphalt", 1))
    hspan(img, 20, 29, 15, col("asphalt", 1))
    hspan(img, 21, 28, 14, col("ink", 0))
    hspan(img, 20, 21, 15, col("ink", 0))
    hspan(img, 28, 29, 15, col("ink", 0))

    # 2. LARGE KETTLEDRUM (left: x=1..17, width 17, y=1..14)
    large_bowl = {
        5: (1, 17),
        6: (1, 17),
        7: (1, 17),
        8: (2, 16),
        9: (2, 16),
        10: (3, 15),
        11: (5, 13),
        12: (7, 11),
    }
    draw_acorn_bowl(img, cx=9.0, y_spans=large_bowl)
    # Upturned bottom stem nub of large acorn cap
    put(img, 9, 12, col("cha", 3))
    put(img, 9, 13, col("cha", 0))

    # Pale drumhead stretched across wide rim of large drum (y=1..6, ~43% top plane)
    large_head = {
        1: (5, 13),
        2: (3, 15),
        3: (2, 16),
        4: (1, 17),
        5: (2, 16),
        6: (5, 13),
    }
    for y, (x1, x2) in large_head.items():
        for x in range(x1, x2 + 1):
            if y == 1 or x in (x1, x2) and y <= 4:
                put(img, x, y, col("cream", 0))
            elif y == 6 or (y == 5 and x in (x1, x2)):
                # Stretched front parchment edge with periodic tension stitches
                put(img, x, y, col("cream", 4) if x in (6, 9, 12) else col("cream", 1))
            else:
                # Taut pale parchment lit from top-left
                if x <= 7 and y <= 4:
                    put(img, x, y, col("cream", 6))
                elif x <= 11:
                    put(img, x, y, col("cream", 5))
                elif x <= 14:
                    put(img, x, y, col("cream", 4))
                else:
                    put(img, x, y, col("cream", 3))
    # Subtle rim-lacing dark tacks right below drumhead lip
    for tx in (4, 7, 11, 14):
        put(img, tx, 6 if tx in (4, 14) else 7, col("cha", 1))

    # Forked twig feet cradling the large acorn cap (distinct Y-forks on left & right + center brace)
    large_twigs = [
        # Left Y-forked twig foot: ground foot (3,14)->(4,13)->junction (4,12) splitting to (3,11),(2,10) and (5..7,12..13)
        (3, 14, 3),
        (4, 13, 4),
        (4, 12, 4),
        (3, 11, 4),
        (2, 10, 3),
        (5, 12, 3),
        (6, 12, 3),
        (7, 13, 2),
        # Center-front twig branch under stem
        (8, 13, 2),
        (9, 13, 3),
        (9, 14, 2),
        (10, 13, 2),
        # Right Y-forked twig foot: ground foot (15,14)->(14,13)->junction (14,12) splitting to (15,11),(16,10) and (11..13,12..13)
        (11, 13, 1),
        (12, 12, 2),
        (13, 12, 2),
        (14, 12, 3),
        (15, 11, 2),
        (16, 10, 2),
        (14, 13, 2),
        (15, 14, 1),
    ]
    draw_forked_twigs(img, large_twigs)
    # Dark separation shadow along bottom-right of twig prongs against the acorn bowl
    for sx, sy in ((2, 11), (3, 12), (16, 11), (15, 12)):
        put(img, sx, sy, col("straw", 0))

    # 3. SMALLER KETTLEDRUM (right: x=19..30, width 12, y=4..14)
    small_bowl = {
        7: (19, 30),
        8: (19, 30),
        9: (20, 29),
        10: (20, 29),
        11: (21, 28),
        12: (23, 26),
    }
    draw_acorn_bowl(img, cx=24.5, y_spans=small_bowl)

    # Pale drumhead stretched across wide rim of smaller drum (y=4..8, ~45% top plane)
    small_head = {
        4: (22, 27),
        5: (20, 29),
        6: (19, 30),
        7: (20, 29),
        8: (22, 27),
    }
    for y, (x1, x2) in small_head.items():
        for x in range(x1, x2 + 1):
            if y == 4 or (x in (x1, x2) and y <= 6):
                put(img, x, y, col("cream", 0))
            elif y == 8 or (y == 7 and x in (x1, x2)):
                put(img, x, y, col("cream", 4) if x in (23, 26) else col("cream", 1))
            else:
                if x <= 23 and y <= 6:
                    put(img, x, y, col("cream", 6))
                elif x <= 26:
                    put(img, x, y, col("cream", 5))
                elif x <= 28:
                    put(img, x, y, col("cream", 4))
                else:
                    put(img, x, y, col("cream", 3))
    for tx in (21, 24, 27):
        put(img, tx, 8 if tx == 21 else 9, col("cha", 1))

    # Forked twig feet cradling the smaller acorn cap
    small_twigs = [
        # Left Y-forked twig foot
        (20, 14, 3),
        (21, 13, 4),
        (21, 12, 4),
        (20, 11, 4),
        (19, 10, 3),
        (22, 12, 3),
        (23, 13, 2),
        # Center twig cradle under small cap stem
        (24, 13, 2),
        (25, 13, 2),
        # Right Y-forked twig foot
        (26, 13, 1),
        (27, 12, 2),
        (28, 12, 3),
        (29, 11, 2),
        (30, 10, 2),
        (28, 13, 2),
        (29, 14, 1),
    ]
    draw_forked_twigs(img, small_twigs)
    for sx, sy in ((19, 11), (20, 12), (30, 11), (29, 12)):
        put(img, sx, sy, col("straw", 0))

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-birch-bark-bathtub", (32, 16), draw_birch_bark_bathtub()),
        (
            "fa-flower-petal-gramophone-record-bin",
            (32, 32),
            draw_flower_petal_gramophone_record_bin(),
        ),
        ("fa-acorn-cap-kettledrums", (32, 16), draw_acorn_cap_kettledrums()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()