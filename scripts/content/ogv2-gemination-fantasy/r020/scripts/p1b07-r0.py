import math
import os
import pathlib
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def dist_to_segment(px_x, px_y, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return math.hypot(px_x - x1, px_y - y1)
    t = max(0.0, min(1.0, ((px_x - x1) * dx + (px_y - y1) * dy) / len_sq))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px_x - proj_x, px_y - proj_y)


def validate_image(img, expected_size, sprite_id):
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
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_salt_lick_block():
    """16x16 px: Dusty pink rock salt block with sloping white crown and deep front scoop."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    cmap = {
        ".": None,
        # Contact shadow
        "s": PAL["pavement"][0],
        "S": PAL["ink"][1],
        # Sloping white salt crown
        "w": PAL["white"][0],
        "1": PAL["white"][2],
        "2": PAL["white"][3],
        "3": PAL["white"][4],
        "4": PAL["white"][5],
        "5": PAL["white"][6],
        # Dusty mineral transitions
        "q": PAL["kinari"][0],
        "k": PAL["kinari"][2],
        "K": PAL["kinari"][4],
        # Dusty pink rock salt ramp
        "p": PAL["pink"][0],
        "a": PAL["pink"][1],
        "b": PAL["pink"][2],
        "c": PAL["pink"][3],
        "d": PAL["pink"][4],
        "e": PAL["pink"][5],
    }

    # 3/4 view: top white crown y=1..5 (~36% height), broad front face x=2..11 with
    # 6x6 concave worn scoop at x=4..9, y=6..11 (cast shadow top-left inside hollow,
    # smooth worn catchlight bottom-right), shaded 2px right side face x=12..13.
    grid = [
        "................",
        "...wwwwwww......",
        "..w5555443www...",
        ".w55544433221w..",
        ".w444332222111w.",
        ".w33K211223K11p.",
        ".pedbpaabdcbqap.",
        ".pdcpaabcdcbqap.",
        ".pdcaabcdekbqap.",
        ".pckabcdKecbqqp.",
        ".pccbcdeedcbqap.",
        ".pckccdedckbaqp.",
        ".pccbbccccbbaps.",
        ".pbbbkbbaaaapss.",
        "..ppppppppppss..",
        "...ssSSSSSSss...",
    ]

    for y, row in enumerate(grid):
        if len(row) != 16:
            raise AssertionError(f"Row {y} width {len(row)} != 16")
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                px(img, x, y, col)

    return img


def draw_bracket_shelf(
    img, cx, cy, rx, ry, ax, ay, lobe_phase, shadow_target_fn=None
):
    """Draws one 3/4 rust-orange bracket fungus shelf with concentric zones and a cream rim."""
    w, h = img.size
    cap_mask = set()
    zone_map = {}

    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            theta = math.atan2(dy, dx)
            lobe = 1.0 + 0.06 * math.sin(3.0 * theta + lobe_phase)
            r_norm = math.hypot(dx, dy) / lobe
            if r_norm <= 1.0:
                cap_mask.add((x, y))

    # Determine attachment direction vector from shelf center to log attachment point
    att_vx = ax - cx
    att_vy = ay - cy
    att_len = max(0.001, math.hypot(att_vx, att_vy))
    att_ux = att_vx / att_len
    att_uy = att_vy / att_len

    # Classify each cap pixel as "cream" rim or "rust" cap
    for (x, y) in cap_mask:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        theta = math.atan2(dy, dx)
        lobe = 1.0 + 0.06 * math.sin(3.0 * theta + lobe_phase)
        r_norm = math.hypot(dx, dy) / lobe

        # Dot product toward attachment side suppresses cream rim inside log junction
        px_vx = x - cx
        px_vy = y - cy
        proj_att = (px_vx * att_ux + px_vy * att_uy) / max(rx, ry)
        d_att = math.hypot((x - ax) / (rx * 1.65), (y - ay) / (ry * 1.65))

        is_attached_edge = (proj_att > 0.35 and d_att < 0.42)
        if not is_attached_edge and r_norm >= 0.72:
            zone_map[(x, y)] = ("cream", r_norm, d_att, is_attached_edge)
        else:
            zone_map[(x, y)] = ("rust", r_norm, d_att, is_attached_edge)

    # Optional cast shadow onto log below this shelf
    if shadow_target_fn is not None:
        for (x, y) in cap_mask:
            for sy in (y + 2, y + 3):
                if (x, sy) not in cap_mask:
                    shadow_target_fn(x, sy)

    # 1. Draw front/underside shelf thickness (1-2px below front outer rim)
    underside_pixels = {}
    for (x, y) in cap_mask:
        ztype, _, _, is_att = zone_map[(x, y)]
        if is_att:
            continue
        if (x, y + 1) not in cap_mask and y >= cy - 0.5:
            # Front/lower lip thickness
            lit = (x - cx) < (rx * 0.25)
            underside_pixels[(x, y + 1)] = (
                PAL["cream"][2] if lit else PAL["cream"][1]
            )
            underside_pixels[(x, y + 2)] = PAL["cream"][0]

    for (ux, uy), ucol in underside_pixels.items():
        px(img, ux, uy, ucol)

    # 2. Draw top surface and material-matched perimeter outlines
    for (x, y) in sorted(cap_mask, key=lambda p: p[1]):
        ztype, r_norm, d_att, is_att = zone_map[(x, y)]
        is_border = any(
            (nx, ny) not in cap_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )

        # Light from top-left
        light_bias = -0.55 * ((x - cx) / rx) - 0.45 * ((y - cy) / ry)

        if is_att and d_att < 0.28:
            # Root crease against bark
            col = PAL["brick"][0] if d_att < 0.16 else PAL["orange"][0]
        elif is_border:
            if (x, y + 1) in underside_pixels and (x - 1, y) in cap_mask and (x + 1, y) in cap_mask:
                # Smooth transition into front cream lip
                col = PAL["cream"][4] if light_bias >= -0.1 else PAL["cream"][3]
            elif ztype == "cream":
                col = PAL["cream"][0]
            else:
                col = PAL["orange"][0]
        elif ztype == "cream":
            if light_bias > 0.18:
                col = PAL["cream"][6]
            elif light_bias > -0.18:
                col = PAL["cream"][5]
            else:
                col = PAL["cream"][4]
        else:
            # Concentric rust-orange growth rings radiating from log attachment point
            ring_wave = math.sin(d_att * 13.5)
            if d_att < 0.34:
                col = PAL["brick"][2] if light_bias < 0 else PAL["orange"][1]
            elif ring_wave < -0.42:
                # Concentric darker rust furrow
                col = PAL["orange"][1] if light_bias >= -0.1 else PAL["brick"][2]
            elif r_norm > 0.58:
                # Sub-rim warm rust belt
                col = PAL["orange"][3] if light_bias >= -0.15 else PAL["orange"][2]
            else:
                if light_bias > 0.22:
                    col = PAL["orange"][4]
                elif light_bias > -0.15:
                    col = PAL["orange"][3]
                else:
                    col = PAL["orange"][2]

        px(img, x, y, col)


def draw_cave_shelf_fungus():
    """32x32 px: Three broad rust-orange bracket fungi with cream rims on a short fallen log."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow under the short fallen log and front cut end
    for y in range(26, 32):
        for x in range(5, 27):
            # Main shadow under front cut end + log body
            d_front = math.hypot((x - 16.0) / 8.2, (y - 29.0) / 2.4)
            d_left = math.hypot((x - 10.0) / 5.0, (y - 27.5) / 1.8)
            d = min(d_front, d_left)
            if d <= 1.0:
                px(img, x, y, PAL["ink"][0] if d < 0.65 else PAL["pavement"][0])

    # 2. Short fallen log barrel in 3/4 view (from rear-upper-left to front-center)
    cx0, cy0, rx0, ry0 = 12.8, 5.8, 5.2, 3.6
    cx1, cy1, rx1, ry1 = 15.8, 24.4, 6.6, 5.3

    log_mask = {}
    steps = 48
    for i in range(steps + 1):
        t = i / float(steps)
        cx = cx0 + (cx1 - cx0) * t
        cy = cy0 + (cy1 - cy0) * t
        rx = rx0 + (rx1 - rx0) * t
        ry = ry0 + (ry1 - ry0) * t
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    # Keep latest/frontmost cross-section parameter
                    if (x, y) not in log_mask or t > log_mask[(x, y)][0]:
                        log_mask[(x, y)] = (t, dx, dy)

    for (x, y), (t, dx, dy) in log_mask.items():
        is_border = any(
            (nx, ny) not in log_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            px(img, x, y, PAL["darkwood"][0])
            continue

        # Top-left lighting across cylindrical bark + longitudinal bark furrows
        furrow = ((int(round(dx * 7.0)) + (y // 3)) % 3 == 0)
        if t < 0.08 and dy < -0.3:
            col = PAL["darkwood"][2]
        elif dx < -0.68:
            col = PAL["darkwood"][2]
        elif dx < -0.12:
            if furrow:
                col = PAL["darkwood"][4]
            else:
                col = PAL["wood"][5] if (dx > -0.45 and t < 0.55) else PAL["wood"][4]
        elif dx < 0.35:
            col = PAL["darkwood"][3] if furrow else PAL["darkwood"][4]
        elif dx < 0.72:
            col = PAL["darkwood"][1] if furrow else PAL["darkwood"][2]
        else:
            col = PAL["darkwood"][1]
        px(img, x, y, col)

    # 3. Dark round cut end at the front (centered at cx1, cy1)
    cut_mask = set()
    for y in range(int(cy1 - ry1 - 1), int(cy1 + ry1 + 2)):
        for x in range(int(cx1 - rx1 - 1), int(cx1 + rx1 + 2)):
            dx = (x - cx1) / rx1
            dy = (y - cy1) / ry1
            r = math.hypot(dx, dy)
            if r <= 1.0:
                cut_mask.add((x, y))

    for (x, y) in cut_mask:
        dx = (x - cx1) / rx1
        dy = (y - cy1) / ry1
        r = math.hypot(dx, dy)
        is_border = any(
            (nx, ny) not in cut_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            px(img, x, y, PAL["darkwood"][0])
        elif r >= 0.78:
            # Dark rough bark ring around the cut face
            col = PAL["darkwood"][2] if (dx < -0.2 and dy < 0.1) else PAL["darkwood"][1]
            px(img, x, y, col)
        else:
            # Dark damp heartwood with subtle concentric growth rings & pith
            if r < 0.16:
                col = PAL["darkwood"][1]
            elif 0.24 <= r <= 0.34:
                col = PAL["wood"][3] if (dx < 0.3 and dy > -0.3) else PAL["darkwood"][4]
            elif 0.44 <= r <= 0.54:
                col = PAL["darkwood"][2]
            elif 0.55 < r <= 0.67:
                col = PAL["wood"][3] if (dx < 0.25 and dy > -0.2) else PAL["darkwood"][3]
            else:
                col = PAL["darkwood"][3] if dx < 0.3 else PAL["darkwood"][2]

            # Subtle dark radial heartwood check crack going down-left
            if abs(dx + 0.7 * dy) < 0.11 and dy > 0.0 and r < 0.62:
                col = PAL["darkwood"][0]
            px(img, x, y, col)

    def darken_log_pixel(sx, sy):
        if (sx, sy) in cut_mask:
            cur = img.getpixel((sx, sy))
            if cur != PAL["darkwood"][0]:
                px(img, sx, sy, PAL["darkwood"][1])
        elif (sx, sy) in log_mask:
            cur = img.getpixel((sx, sy))
            if cur != PAL["darkwood"][0]:
                px(img, sx, sy, PAL["darkwood"][1])

    # 4. Three broad rust-orange bracket fungi projecting in staggered shelves
    # Shelf 1: Upper-right broad bracket shelf
    draw_bracket_shelf(
        img,
        cx=22.0,
        cy=7.0,
        rx=7.6,
        ry=3.7,
        ax=15.5,
        ay=7.4,
        lobe_phase=0.4,
        shadow_target_fn=darken_log_pixel,
    )

    # Shelf 2: Mid-left broad bracket shelf (cream rim above left of front cut end)
    draw_bracket_shelf(
        img,
        cx=8.4,
        cy=12.3,
        rx=7.3,
        ry=3.9,
        ax=14.6,
        ay=11.6,
        lobe_phase=2.1,
        shadow_target_fn=darken_log_pixel,
    )

    # Shelf 3: Lower front-right broad shelf (cream rim right above dark round cut end)
    draw_bracket_shelf(
        img,
        cx=20.4,
        cy=15.0,
        rx=8.1,
        ry=3.7,
        ax=15.6,
        ay=14.0,
        lobe_phase=1.1,
        shadow_target_fn=darken_log_pixel,
    )

    return img


def draw_beam_mask(x1, y1, x2, y2, radius):
    pts = set()
    xmin = max(0, int(min(x1, x2) - radius - 2))
    xmax = min(47, int(max(x1, x2) + radius + 2))
    ymin = max(0, int(min(y1, y2) - radius - 2))
    ymax = min(31, int(max(y1, y2) + radius + 2))
    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            if dist_to_segment(x, y, x1, y1, x2, y2) <= radius:
                pts.add((x, y))
    return pts


def render_masked_wood(img, pts, ramp, outline_col, light_nx=-0.7, light_ny=-0.7):
    if not pts:
        return
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for (x, y) in pts:
        is_border = any(
            (nx, ny) not in pts
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            px(img, x, y, outline_col)
        else:
            # Local top-left directional highlight across beam thickness
            top_open = (x, y - 1) not in pts or (x, y - 2) not in pts
            left_open = (x - 1, y) not in pts or (x - 2, y) not in pts
            if top_open and left_open:
                px(img, x, y, ramp[-1])
            elif top_open or left_open:
                px(img, x, y, ramp[-2])
            else:
                bias = (x - cx) * light_nx + (y - cy) * light_ny
                px(img, x, y, ramp[1] if bias > -1.0 else ramp[0])


def draw_ore_chute():
    """48x32 px: Tilted freestanding timber trough on crossed rear trestle to gravel mouth."""
    rng = random.Random(42)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Trough geometric helpers along x = 4..37 (tilting from raised rear to floor mouth)
    def y_back_top(x):
        t = max(0.0, min(1.0, (x - 4.0) / 33.0))
        return int(round(2.0 + 7.4 * t))

    def y_bed_bounds(x):
        t = max(0.0, min(1.0, (x - 4.0) / 33.0))
        yb0 = y_back_top(x) + 4
        # Bed flares broadly toward the floor mouth on the right
        w_bed = 6.0 + 2.2 * t + 3.3 * (t ** 2.4)
        yb1 = int(round(yb0 + w_bed)) - 1
        return yb0, yb1

    def y_front_wall_bottom(x):
        _, yb1 = y_bed_bounds(x)
        return yb1 + 6

    # 1. Soft opaque ground contact shadows (under rear trestle feet & floor mouth/gravel)
    # Trestle floor shadow pad
    for y in range(25, 31):
        for x in range(2, 19):
            d_front_l = math.hypot((x - 4.5) / 2.8, (y - 29.2) / 1.2)
            d_front_r = math.hypot((x - 14.0) / 2.8, (y - 29.2) / 1.2)
            d_rear_l = math.hypot((x - 7.5) / 2.4, (y - 25.5) / 1.1)
            d_rear_r = math.hypot((x - 16.5) / 2.4, (y - 25.5) / 1.1)
            d_bar_l = dist_to_segment(x, y, 4.5, 29.0, 7.5, 25.5) / 1.6
            d_bar_r = dist_to_segment(x, y, 14.0, 29.0, 16.5, 25.5) / 1.6
            d = min(d_front_l, d_front_r, d_rear_l, d_rear_r, d_bar_l, d_bar_r)
            if d <= 1.0:
                px(img, x, y, PAL["ink"][0] if d < 0.55 else PAL["pavement"][0])

    # Floor mouth & spilled gravel apron contact shadow
    for y in range(24, 31):
        for x in range(28, 47):
            d_mouth = math.hypot((x - 37.5) / 9.2, (y - 27.5) / 3.3)
            if d_mouth <= 1.0:
                px(img, x, y, PAL["ink"][0] if d_mouth < 0.72 else PAL["pavement"][0])

    # 2. Far-side (rear) crossed trestle frame & side foot-ties for 3D depth
    rear_leg_a = draw_beam_mask(7, 13, 16, 25, 1.15)
    rear_leg_b = draw_beam_mask(16, 13, 7, 25, 1.15)
    tie_left = draw_beam_mask(4, 28, 7, 25, 0.9)
    tie_right = draw_beam_mask(14, 28, 16, 25, 0.9)
    rear_trestle = rear_leg_a | rear_leg_b | tie_left | tie_right
    render_masked_wood(
        img,
        rear_trestle,
        [PAL["darkwood"][1], PAL["darkwood"][2], PAL["darkwood"][3], PAL["darkwood"][4]],
        PAL["darkwood"][0],
    )

    # 3. Back timber wall of the trough (top rim + inner vertical drop)
    for x in range(4, 38):
        ybt = y_back_top(x)
        px(img, x, ybt, PAL["wood"][0])
        # Top plank thickness lit from top-left
        rim_col = PAL["cedar"][5] if x < 18 else (PAL["cedar"][4] if x < 30 else PAL["wood"][5])
        px(img, x, ybt + 1, rim_col)
        # Inner wall of back plank
        px(img, x, ybt + 2, PAL["wood"][2])
        px(img, x, ybt + 3, PAL["wood"][3])

    # Cut plank end of back wall at x = 37
    ybt37 = y_back_top(37)
    for yy in range(ybt37 + 1, ybt37 + 4):
        px(img, 37, yy, PAL["wood"][0])

    # 4. Tilted wooden trough bed + Three Dark Sorting Slots across its bed
    slot_xs = [12, 18, 24]
    slot_cols = {}
    for sx in slot_xs:
        slot_cols[sx] = 0
        slot_cols[sx + 1] = 1

    for x in range(6, 37):
        yb0, yb1 = y_bed_bounds(x)
        bed_h = max(1, yb1 - yb0)
        s_idx = int(round(yb0 + bed_h * 0.34))
        s_idx2 = int(round(yb0 + bed_h * 0.68))

        for y in range(yb0, yb1 + 1):
            if x in slot_cols:
                # Three dark transverse sorting slots cutting across the bed
                if slot_cols[x] == 0:
                    px(img, x, y, PAL["darkwood"][0])
                else:
                    px(img, x, y, PAL["ink"][0] if y < yb1 else PAL["darkwood"][1])
            elif (x - 1) in slot_cols and slot_cols[x - 1] == 1:
                # Downstream cut-wood lip catching top-left light
                px(img, x, y, PAL["cedar"][5] if y < yb1 else PAL["wood"][5])
            elif (x + 1) in slot_cols and slot_cols[x + 1] == 0:
                # Upstream bevel approaching slot
                px(img, x, y, PAL["wood"][3])
            else:
                if y == yb1:
                    col = PAL["wood"][2]
                elif y == s_idx or y == s_idx2:
                    col = PAL["wood"][3]
                elif (x + y * 3) % 7 == 0 and x < 26:
                    col = PAL["cedar"][4]
                else:
                    col = PAL["wood"][5] if x < 22 else PAL["wood"][4]
                px(img, x, y, col)

    # Rear wooden headboard closing high left end of trough (x = 4..6)
    yb0_4, yb1_4 = y_bed_bounds(4)
    ybt_4 = y_back_top(4)
    for y in range(ybt_4, yb1_4 + 3):
        px(img, 4, y, PAL["wood"][0])
        if y > ybt_4:
            px(img, 5, y, PAL["cedar"][5] if y < yb0_4 + 2 else PAL["cedar"][4])
    for y in range(yb0_4 - 1, yb1_4 + 1):
        px(img, 6, y, PAL["wood"][4] if y < yb1_4 - 1 else PAL["wood"][3])

    # 5. Broad gravel-filled mouth on the floor (filling x=29..37 and fanning out to x=45)
    gravel_mask = set()
    for y in range(11, 30):
        for x in range(28, 47):
            yb0_x, yb1_x = y_bed_bounds(min(x, 37))
            # Inside mouth region (x = 29..37)
            in_trough_mouth = (
                29 <= x <= 37
                and (yb0_x - 1) <= y <= (yb1_x + 1)
                and (x - 29) + ((y - yb0_x) % 3) >= 1
            )
            # Broad spilled gravel fan on the floor (x = 34..45, y = 12..29)
            dx_fan = (x - 38.2) / 7.4
            dy_fan = (y - 20.8) / 8.0
            ang = math.atan2(dy_fan, dx_fan)
            bump = 1.0 + 0.06 * math.sin(5.0 * ang + 0.7)
            in_floor_fan = (x >= 34) and (math.hypot(dx_fan, dy_fan) <= bump)

            if in_trough_mouth or in_floor_fan:
                gravel_mask.add((x, y))

    # Base shading + outer outline of the broad gravel mound
    gravel_interior = set()
    for (x, y) in gravel_mask:
        is_border = any(
            (nx, ny) not in gravel_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        # Only outline the exposed gravel perimeter (not deep inside back wall)
        if is_border and (x >= 36 or x <= 30 or y >= 25):
            px(img, x, y, PAL["pavement"][0])
        else:
            gravel_interior.add((x, y))
            light = -0.55 * ((x - 37.5) / 7.5) - 0.55 * ((y - 20.5) / 8.0)
            if light > 0.2:
                base_col = PAL["pavement"][3]
            elif light > -0.2:
                base_col = PAL["pavement"][2]
            else:
                base_col = PAL["pavement"][1]
            px(img, x, y, base_col)

    # Individual multi-shaded angular pebbles across the gravel bed
    pebble_centers = [
        (31, 15), (31, 19), (32, 22), (33, 14), (33, 17), (34, 20), (34, 23),
        (35, 15), (35, 18), (36, 13), (36, 21), (36, 24), (37, 16), (37, 19),
        (38, 14), (38, 22), (38, 26), (39, 17), (39, 20), (39, 24), (40, 15),
        (40, 18), (40, 22), (40, 26), (41, 16), (41, 20), (41, 24), (42, 18),
        (42, 21), (42, 25), (43, 19), (43, 23), (44, 21),
    ]
    for idx, (gx, gy) in enumerate(pebble_centers):
        bright = (gy < 21 and gx < 41) or (idx % 4 == 0)
        hi = PAL["concrete"][5] if (bright and idx % 3 == 0) else PAL["concrete"][4]
        mid = PAL["pavement"][4] if bright else PAL["stone"][3]
        sh = PAL["concrete"][0] if idx % 2 == 0 else PAL["pavement"][1]

        if (gx, gy) in gravel_interior:
            px(img, gx, gy, hi)
        if (gx + 1, gy) in gravel_interior:
            px(img, gx + 1, gy, mid)
        if (gx, gy + 1) in gravel_interior:
            px(img, gx, gy + 1, mid if bright else PAL["pavement"][2])
        if (gx + 1, gy + 1) in gravel_interior:
            px(img, gx + 1, gy + 1, sh)

    # Two stray gravel pebbles sliding down the bed just above the mouth
    for sx, sy in ((27, 15), (28, 18)):
        px(img, sx, sy, PAL["concrete"][4])
        px(img, sx + 1, sy, PAL["pavement"][2])
        px(img, sx + 1, sy + 1, PAL["pavement"][0])

    # 6. Front timber plank wall of trough (drawn over inside bed edge up to x=37)
    for x in range(4, 38):
        _, yb1 = y_bed_bounds(x)
        yft0 = yb1 + 1
        yft1 = yb1 + 2
        yfw_bot = yb1 + 6

        if x == 4:
            for yy in range(yft0, yfw_bot + 1):
                px(img, x, yy, PAL["wood"][0])
            continue

        if x == 37:
            # Cut front plank end resting on the floor at mouth corner
            px(img, x, yft0, PAL["wood"][0])
            px(img, x, yft1, PAL["cedar"][3])
            px(img, x, yft1 + 1, PAL["wood"][4])
            px(img, x, yft1 + 2, PAL["wood"][3])
            px(img, x, yft1 + 3, PAL["wood"][0])
            px(img, x, yfw_bot, PAL["wood"][0])
            continue

        # Top rim of front plank
        px(img, x, yft0, PAL["cedar"][5] if x < 24 else PAL["cedar"][4])
        px(img, x, yft1, PAL["cedar"][4] if x < 20 else PAL["wood"][5])

        # Outer vertical front face of timber wall
        grain = ((x + 2) % 6 == 0)
        px(img, x, yft1 + 1, PAL["wood"][4] if grain else PAL["wood"][3])
        px(img, x, yft1 + 2, PAL["wood"][3] if grain else PAL["wood"][2])
        px(img, x, yft1 + 3, PAL["wood"][1])
        px(img, x, yfw_bot, PAL["wood"][0])

        # Steel tie-straps clamping the timber chute at x=16 and x=28
        if x in (16, 28):
            px(img, x, yft1, PAL["steel"][4])
            px(img, x, yft1 + 1, PAL["steel"][5])
            px(img, x, yft1 + 2, PAL["steel"][3])
            px(img, x, yft1 + 3, PAL["steel"][1])
            px(img, x, yfw_bot, PAL["steel"][0])

    # Small cluster of spilled pebbles overlapping right out of the open mouth floor corner
    for gx, gy, hi, lo in (
        (38, 26, PAL["concrete"][4], PAL["pavement"][2]),
        (40, 27, PAL["pavement"][4], PAL["pavement"][1]),
    ):
        px(img, gx, gy, hi)
        px(img, gx + 1, gy, lo)
        px(img, gx, gy + 1, PAL["pavement"][0])
        px(img, gx + 1, gy + 1, PAL["pavement"][0])

    # 7. Front crossed rear trestle supporting the raised left end of the trough
    # Horizontal bearer saddle beam directly under trough at x = 3..14
    saddle_pts = set()
    for x in range(3, 15):
        ys = y_front_wall_bottom(max(4, x))
        for yy in (ys, ys + 1, ys + 2):
            saddle_pts.add((x, yy))
    render_masked_wood(
        img,
        saddle_pts,
        [PAL["wood"][1], PAL["wood"][2], PAL["wood"][4], PAL["cedar"][4]],
        PAL["wood"][0],
    )

    # Diagonal leg 1 (\) from upper-left to lower-right
    front_leg_1 = draw_beam_mask(4.5, 18.0, 14.0, 29.0, 1.35)
    render_masked_wood(
        img,
        front_leg_1,
        [PAL["wood"][1], PAL["wood"][3], PAL["wood"][5], PAL["cedar"][4]],
        PAL["wood"][0],
    )

    # Diagonal leg 2 (/) crossing in front from upper-right to lower-left
    front_leg_2 = draw_beam_mask(13.5, 19.0, 4.5, 29.0, 1.35)
    render_masked_wood(
        img,
        front_leg_2,
        [PAL["wood"][1], PAL["wood"][3], PAL["wood"][5], PAL["cedar"][5]],
        PAL["wood"][0],
    )

    # Iron bolt/pin at the crossed X intersection (9, 24)
    draw.rectangle([8, 23, 10, 25], fill=PAL["steel"][0])
    px(img, 9, 23, PAL["steel"][5])
    px(img, 8, 24, PAL["steel"][4])
    px(img, 9, 24, PAL["steel"][3])
    px(img, 10, 24, PAL["steel"][1])

    # Stray small stone chips on floor near mouth edge for scale
    for sx, sy in ((45, 27), (33, 29)):
        px(img, sx, sy, PAL["pavement"][3])
        px(img, sx + 1, sy, PAL["pavement"][0])

    _ = rng.randint(0, 1)
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)

    sprites = [
        ("fa-salt-lick-block", (16, 16), draw_salt_lick_block),
        ("fa-cave-shelf-fungus", (32, 32), draw_cave_shelf_fungus),
        ("fa-ore-chute", (48, 32), draw_ore_chute),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()