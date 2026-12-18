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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(h) for ramp in PALETTE.values() for h in ramp}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)

    def ellipse_pts(self, cx, cy, rx, ry, angle_deg=0.0):
        pts = set()
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        x_min = max(0, int(math.floor(cx - max(rx, ry) - 2)))
        x_max = min(self.w - 1, int(math.ceil(cx + max(rx, ry) + 2)))
        y_min = max(0, int(math.floor(cy - max(rx, ry) - 2)))
        y_max = min(self.h - 1, int(math.ceil(cy + max(rx, ry) + 2)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = x - cx
                dy = y - cy
                ux = dx * ca + dy * sa
                uy = -dx * sa + dy * ca
                if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                    pts.add((x, y))
        return pts


def is_border_4(x, y, mask):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def make_split_roll_serving_board():
    """32x16: Flower of seven joined bread rolls on a low round board, one pulled forward."""
    cv = SpriteCanvas(32, 16)

    # 1. Soft opaque contact shadow under the low board, left tab handle, and pulled roll
    shadow_outer = cv.ellipse_pts(16.2, 11.2, 12.6, 4.1)
    shadow_inner = cv.ellipse_pts(16.2, 11.0, 10.6, 3.3)
    for x, y in shadow_outer:
        if y >= 11:
            cv.px(x, y, C("pavement", 0))
    for x, y in shadow_inner:
        if y >= 11:
            cv.px(x, y, C("ink", 0))
    cv.hline(2, 4, 11, C("pavement", 0))
    cv.px(3, 11, C("ink", 0))
    cv.hline(20, 27, 14, C("ink", 0))
    cv.hline(19, 28, 14, C("pavement", 0))
    cv.hline(21, 26, 14, C("ink", 0))
    cv.hline(11, 24, 15, C("pavement", 0))
    cv.hline(14, 22, 15, C("ink", 0))

    # 2. Low round wooden serving board (with small left tab handle)
    board_top = cv.ellipse_pts(15.5, 8.4, 11.8, 4.3)
    board_rim = cv.ellipse_pts(15.5, 9.9, 11.8, 4.4)
    handle_pts = {
        (x, y)
        for x in range(1, 6)
        for y in range(6, 11)
        if not (x == 1 and y in (6, 10))
    }
    board_all = board_top | board_rim | handle_pts

    for x, y in board_all:
        if is_border_4(x, y, board_all):
            cv.px(x, y, C("wood", 0))
        elif (x, y) in board_top:
            # Top plane of oak serving board
            if x < 9 and y < 9:
                cv.px(x, y, C("wood", 5))
            elif x < 15:
                cv.px(x, y, C("wood", 4))
            else:
                cv.px(x, y, C("wood", 3))
        elif (x, y) in handle_pts:
            if y <= 7:
                cv.px(x, y, C("wood", 5))
            elif y == 8:
                cv.px(x, y, C("wood", 4))
            else:
                cv.px(x, y, C("wood", 2))
        else:
            # Front beveled thickness of low round board
            if x < 10:
                cv.px(x, y, C("wood", 4))
            elif x < 18:
                cv.px(x, y, C("wood", 3))
            elif x < 24:
                cv.px(x, y, C("wood", 2))
            else:
                cv.px(x, y, C("wood", 1))

    # Board rim separation highlight & wood grain detail
    for x, y in board_top:
        if (x, y + 1) not in board_top and (x, y + 1) in board_all:
            if x < 11:
                cv.px(x, y, C("wood", 6))
            elif x < 19:
                cv.px(x, y, C("wood", 5))
            else:
                cv.px(x, y, C("wood", 4))
    # Handle hanging hole & top highlight
    cv.px(2, 7, C("wood", 6))
    cv.px(3, 7, C("wood", 5))
    cv.px(3, 8, C("wood", 0))

    # Cast shadow on board surface beneath the bread flower
    bread_board_shadow = cv.ellipse_pts(15.0, 8.8, 9.8, 3.4)
    for x, y in bread_board_shadow:
        if (x, y) in board_top and not is_border_4(x, y, board_all):
            cv.px(x, y, C("wood", 2))

    # 3. Six joined rolls arranged in a flower around the center roll
    # Ordered back-to-front for natural 3/4 overlap
    joined_rolls = [
        (10.6, 3.4, 3.5, 2.4),  # 0: Back-left
        (17.2, 3.3, 3.5, 2.4),  # 1: Back-right
        (7.8, 6.3, 3.6, 2.6),   # 2: Mid-left
        (20.2, 5.6, 3.5, 2.5),  # 3: Mid-right
        (14.0, 6.0, 3.6, 2.6),  # 4: Center bun
        (10.8, 9.1, 3.8, 2.6),  # 5: Front-left
    ]
    roll_masks = [cv.ellipse_pts(cx, cy, rx, ry) for (cx, cy, rx, ry) in joined_rolls]
    cluster_union = set()
    for m in roll_masks:
        cluster_union |= m

    # Carve clean separation notch on front-right where the 7th roll was pulled away
    gap_carve = {
        (17, 10), (18, 10), (18, 9), (19, 9), (19, 8), (20, 8), (21, 8), (22, 8)
    }
    cluster_union -= gap_carve
    for m in roll_masks:
        m -= gap_carve

    for x, y in cluster_union:
        if is_border_4(x, y, cluster_union):
            cv.px(x, y, C("orange", 0))
            continue

        # Front-most roll owning this pixel
        owner = 0
        for idx, m in enumerate(roll_masks):
            if (x, y) in m:
                owner = idx

        cx, cy, rx, ry = joined_rolls[owner]
        m_own = roll_masks[owner]

        # Check if pixel sits on an interior joined seam between adjacent buns
        on_seam = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in m_own and (nx, ny) in cluster_union:
                on_seam = True
                break

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        light = -0.65 * dx - 0.75 * dy

        if on_seam:
            cv.px(x, y, C("orange", 2) if light > 0.0 else C("orange", 1))
        else:
            if light > 0.48:
                cv.px(x, y, C("cream", 5))
            elif light > 0.22:
                cv.px(x, y, C("orange", 5))
            elif light > -0.12:
                cv.px(x, y, C("orange", 4))
            elif light > -0.45:
                cv.px(x, y, C("orange", 3))
            else:
                cv.px(x, y, C("orange", 2))

    # Pale torn crumb edge exposed inside the flower notch (on center, mid-right & front-left buns)
    cluster_tear = [
        (15, 9, C("cream", 5)),
        (15, 10, C("cream", 3)),
        (16, 8, C("cream", 6)),
        (16, 9, C("cream", 4)),
        (16, 10, C("cream", 0)),
        (17, 7, C("cream", 5)),
        (17, 8, C("cream", 4)),
        (17, 9, C("cream", 0)),
        (18, 7, C("cream", 6)),
        (18, 8, C("cream", 3)),
        (19, 7, C("cream", 4)),
        (20, 7, C("cream", 3)),
    ]
    for tx, ty, col in cluster_tear:
        cv.px(tx, ty, col)

    # Dark board shadow visible inside the pull-apart gap
    for gx, gy in ((17, 10), (18, 9), (18, 10), (19, 8), (19, 9), (20, 8)):
        cv.px(gx, gy, C("wood", 1))

    # 4. Seventh roll pulled forward & right, exposing a broad pale torn crumb face on its back-left
    r7_cx, r7_cy, r7_rx, r7_ry = 23.0, 10.2, 4.2, 2.8
    r7_mask = cv.ellipse_pts(r7_cx, r7_cy, r7_rx, r7_ry)
    # Slightly flatten/roughen the torn upper-left face
    r7_mask -= {(19, 8), (19, 12)}
    r7_mask |= {(20, 8), (21, 8), (19, 10), (19, 11)}

    for x, y in r7_mask:
        is_tear_side = (x <= 22 and y <= 11) or (x <= 21 and y == 12)
        if is_border_4(x, y, r7_mask):
            if x <= 21 and 8 <= y <= 11:
                cv.px(x, y, C("cream", 0))
            else:
                cv.px(x, y, C("orange", 0))
        else:
            if is_tear_side:
                # Fluffy pale torn bread interior facing the flower notch
                if y <= 9:
                    cv.px(x, y, C("cream", 6) if (x + y) % 2 == 0 else C("cream", 5))
                elif y == 10:
                    cv.px(x, y, C("cream", 5) if x == 20 else C("cream", 4))
                else:
                    cv.px(x, y, C("cream", 3))
            else:
                # Golden baked crust on the outer dome of the pulled roll
                dx = (x - (r7_cx + 0.6)) / 3.4
                dy = (y - r7_cy) / r7_ry
                light = -0.6 * dx - 0.8 * dy
                if light > 0.38:
                    cv.px(x, y, C("cream", 5))
                elif light > 0.14:
                    cv.px(x, y, C("orange", 5))
                elif light > -0.18:
                    cv.px(x, y, C("orange", 4))
                elif light > -0.48:
                    cv.px(x, y, C("orange", 3))
                else:
                    cv.px(x, y, C("orange", 2))

    # Crisp fluffy torn top lip highlights on the pulled roll so the pale tear pops at 1x
    cv.px(20, 9, C("cream", 6))
    cv.px(21, 8, C("cream", 6))
    cv.px(21, 9, C("cream", 5))
    cv.px(22, 9, C("cream", 6))
    cv.px(22, 10, C("cream", 4))
    cv.px(23, 8, C("orange", 5))
    cv.px(24, 9, C("orange", 5))

    return cv.img


def draw_bentwood_loop(cv, xf):
    """
    Draws one thick 3D bentwood toast-rack arch spanning from the front rail (xf..xf+3, y=22)
    up over y=1..4 and down to the back rail (xf+6..xf+8, y=13), leaving an open 2px-wide
    window (xf+4..xf+5) showing sky above and the red plank seat below.
    """
    O = C("wood", 0)
    W1 = C("wood", 1)
    W2 = C("wood", 2)
    W3 = C("wood", 3)
    W4 = C("wood", 4)
    W5 = C("wood", 5)
    C4 = C("cedar", 4)
    C5 = C("cedar", 5)
    C6 = C("cedar", 6)

    # Top arch rows (y = 1..4), dx = 0..8
    top_rows = {
        1: [None, None, O, O, O, O, O, None, None],
        2: [None, O, C6, C6, C5, C4, W5, O, None],
        3: [O, C6, C5, C4, O, O, W5, W4, O],
        4: [O, C6, C4, O, None, None, O, W4, O],
    }
    for y, row in top_rows.items():
        for dx, col in enumerate(row):
            if col is not None:
                cv.px(xf + dx, y, col)

    # Back post rising from back edge of red seat (y = 5..13, dx = 6..8)
    for y in range(5, 14):
        cv.px(xf + 6, y, O)
        if y < 8:
            cv.px(xf + 7, y, W4)
        elif y < 12:
            cv.px(xf + 7, y, W3)
        else:
            cv.px(xf + 7, y, W2)
        cv.px(xf + 8, y, O)
    # Clean mortise base of back post on back edge of bench
    cv.hline(xf + 6, xf + 8, 14, O)
    # Cast shadow from back post onto red plank seat
    cv.px(xf + 9, 14, C("maple", 1))
    cv.px(xf + 9, 15, C("maple", 1))

    # Front post rising from front oak apron (y = 5..22, dx = 0..3)
    for y in range(5, 23):
        cv.px(xf + 0, y, O)
        if y < 9:
            cv.px(xf + 1, y, C6)
            cv.px(xf + 2, y, C4)
        elif y < 16:
            cv.px(xf + 1, y, C5)
            cv.px(xf + 2, y, W5)
        elif y < 21:
            cv.px(xf + 1, y, C4)
            cv.px(xf + 2, y, W4)
        else:
            cv.px(xf + 1, y, W5)
            cv.px(xf + 2, y, W3)
        cv.px(xf + 3, y, O)

    # Front post rounded joint into front oak rail (y = 23)
    cv.hline(xf + 1, xf + 2, 23, O)

    # Cast shadow from front post onto the red front plank
    if xf + 4 <= 44:
        cv.px(xf + 4, 20, C("maple", 1))
        cv.px(xf + 4, 21, C("maple", 1))


def make_tavern_toast_rack_bench():
    """48x32: Three thick bentwood loops across a low oak bench dividing its red plank seat into two places."""
    cv = SpriteCanvas(48, 32)

    # 1. Soft opaque contact shadow on tavern floor
    cv.rect(4, 28, 43, 29, C("pavement", 0))
    cv.rect(6, 28, 41, 29, C("ink", 0))
    cv.hline(7, 45, 27, C("pavement", 0))
    cv.hline(9, 43, 27, C("ink", 0))
    for lx in (2, 19, 36):
        cv.hline(lx, lx + 4, 30, C("pavement", 0))
        cv.hline(lx + 1, lx + 3, 30, C("ink", 0))

    # 2. Recessed back oak legs & low stretcher rails
    for bx in (8, 25, 42):
        cv.rect(bx, 18, bx + 2, 27, C("wood", 0))
        cv.vline(bx + 1, 19, 26, C("wood", 2) if bx < 42 else C("wood", 3))
    # Horizontal oak stretcher connecting legs underneath
    cv.hline(5, 42, 25, C("wood", 0))
    cv.hline(5, 42, 26, C("wood", 3))
    cv.hline(22, 42, 26, C("wood", 2))
    cv.hline(5, 42, 27, C("wood", 0))
    # Right side cross-stretcher
    for step in range(4):
        sx = 39 + step
        sy = 26 - step // 2
        cv.px(sx, sy - 1, C("wood", 0))
        cv.px(sx, sy, C("wood", 2))
        cv.px(sx, sy + 1, C("wood", 0))

    # 3. Oak frame under-apron & three sturdy front oak legs
    # Front oak apron (x = 1..40, y = 23..24)
    cv.rect(1, 23, 40, 24, C("wood", 0))
    for x in range(2, 40):
        cv.px(x, 23, C("wood", 4) if x < 26 else C("wood", 3))
        cv.px(x, 24, C("wood", 0))
    # Right side oak apron (x = 40..45, slanting up to back corner)
    for dx in range(1, 6):
        rx = 40 + dx
        ry_bot = 24 - (dx * 8) // 5
        cv.px(rx, ry_bot - 1, C("wood", 2))
        cv.px(rx, ry_bot, C("wood", 1))
        cv.px(rx, ry_bot + 1, C("wood", 0))

    # Three front oak legs aligned under the three bentwood loop stations
    for lx in (2, 19, 36):
        cv.rect(lx, 23, lx + 3, 29, C("wood", 0))
        for y in range(24, 29):
            if y == 24:
                cv.px(lx + 1, y, C("wood", 3))
                cv.px(lx + 2, y, C("wood", 2))
            else:
                cv.px(lx + 1, y, C("cedar", 4))
                cv.px(lx + 2, y, C("wood", 4))
        # Subtle right-side depth on each leg
        cv.vline(lx + 4, 24, 28, C("wood", 0))
        cv.vline(lx + 3, 24, 28, C("wood", 2))
        # Oak peg detail
        cv.px(lx + 1, 25, C("cedar", 5))

    # 4. Red Plank Seat (3 horizontal planks in strict 3/4 top-down view)
    # Top plane y = 13..21; front edge x = 1..40 at y=21, back edge x = 6..45 at y=13
    for y in range(13, 22):
        shift = ((21 - y) * 5 + 4) // 8
        x_left = 1 + shift
        x_right = 40 + shift

        if y == 13:
            cv.hline(x_left, x_right, y, C("maple", 0))
            continue

        # Left & right plank boundary outlines
        cv.px(x_left, y, C("maple", 0))
        cv.px(x_right, y, C("maple", 0))

        # Horizontal plank seams at y=16 and y=19 divide the seat into 3 red planks
        if y in (16, 19):
            for x in range(x_left + 1, x_right):
                cv.px(x, y, C("maple", 1) if x % 11 != 0 else C("red", 1))
        else:
            for x in range(x_left + 1, x_right):
                # Warm tavern red planks with worn sheen in the two sitting places
                in_place_1 = (8 + shift) <= x <= (17 + shift)
                in_place_2 = (25 + shift) <= x <= (34 + shift)
                if y == 21:
                    # Lit front top bevel of seat plank
                    cv.px(x, y, C("red", 5) if (in_place_1 or in_place_2) else C("red", 4))
                elif (in_place_1 or in_place_2) and y in (15, 17, 18, 20):
                    if (x + y * 3) % 7 == 0 and y in (17, 20):
                        cv.px(x, y, C("red", 5))
                    else:
                        cv.px(x, y, C("red", 4))
                elif x > x_right - 4:
                    cv.px(x, y, C("red", 2))
                else:
                    cv.px(x, y, C("red", 3))

    # Front vertical edge of red plank seat (y = 22, x = 1..40)
    cv.px(1, 22, C("maple", 0))
    for x in range(2, 40):
        cv.px(x, 22, C("red", 2) if x < 28 else C("red", 1))
    cv.px(40, 22, C("maple", 0))

    # Shaded right end-grain of the red planks (x = 41..45)
    for y in range(14, 22):
        shift = ((21 - y) * 5 + 4) // 8
        xr = 40 + shift
        cv.px(xr, y, C("maple", 1) if y not in (16, 19) else C("maple", 0))
        if xr + 1 <= 46:
            cv.px(xr + 1, y, C("maple", 0))

    # 5. Three thick bentwood loops rising like a toast rack across the bench (dividing into 2 places)
    for xf in (2, 19, 36):
        draw_bentwood_loop(cv, xf)

    return cv.img


def draw_iron_leg(cv, spine_pts, highlight_left=True):
    """Draws a dark forged-iron stand foot from spine coordinates with kuro[0] outline."""
    body = set()
    for sx, sy, rad in spine_pts:
        for dy in range(-1, 2):
            for dx in range(-rad, rad + 1):
                if abs(dx) + abs(dy) <= rad + 1:
                    body.add((sx + dx, sy + dy))
    for x, y in body:
        if is_border_4(x, y, body):
            cv.px(x, y, C("kuro", 0))
        else:
            # Metallic left highlight, dark iron right core
            if highlight_left and (x - 1, y) not in body or (
                (x - 1, y) in body and is_border_4(x - 1, y, body)
            ):
                cv.px(x, y, C("kuro", 4) if y < 25 else C("kuro", 3))
            else:
                cv.px(x, y, C("kuro", 2))


def make_carrot_stew_pot():
    """32x32: Orange carrot-shaped stew pot leaning in a dark 3-footed stand, leafy green lid tipped aside."""
    cv = SpriteCanvas(32, 32)

    # 1. Soft opaque contact shadow under tripod feet and low carrot tip
    sh_outer = cv.ellipse_pts(15.2, 27.8, 12.2, 2.7)
    sh_inner = cv.ellipse_pts(15.2, 27.8, 9.8, 1.9)
    for x, y in sh_outer:
        cv.px(x, y, C("pavement", 0))
    for x, y in sh_inner:
        cv.px(x, y, C("ink", 0))
    # Individual foot pad shadows
    for fx, fy in ((4, 28), (19, 29), (25, 26)):
        for dx in range(-2, 3):
            cv.px(fx + dx, fy, C("ink", 0))
        cv.px(fx - 3, fy, C("pavement", 0))
        cv.px(fx + 3, fy, C("pavement", 0))

    # 2. Back half of dark three-footed iron stand & back-right foot
    ring_back_outer = cv.ellipse_pts(13.8, 16.8, 9.6, 3.2)
    ring_back_inner = cv.ellipse_pts(13.8, 16.8, 7.2, 1.8)
    ring_back = {p for p in (ring_back_outer - ring_back_inner) if p[1] <= 17}
    for x, y in ring_back:
        if is_border_4(x, y, ring_back):
            cv.px(x, y, C("kuro", 0))
        else:
            cv.px(x, y, C("kuro", 2))

    # Foot 3: Back-right iron foot
    foot3_spine = [
        (22, 16, 1),
        (23, 17, 1),
        (24, 19, 1),
        (25, 21, 1),
        (25, 23, 1),
        (25, 25, 1),
        (26, 25, 1),
    ]
    draw_iron_leg(cv, foot3_spine, highlight_left=True)

    # 3. Leaning Orange Carrot-Shaped Stew Pot Body
    # Axis leans up-left: mouth centered at (11.5, 9.5), blunt carrot root tip at (15.0, 27)
    carrot_body = set()
    row_geom = {}
    for y in range(9, 28):
        # Smooth leaning centerline
        t_y = (y - 9) / 18.0
        cx = 11.5 + 3.6 * t_y
        # Plump upper carrot shoulder tapering to conical root point
        if y <= 13:
            rx = 7.8 + 0.7 * math.sin(((y - 9) / 4.0) * (math.pi / 2.0))
        else:
            u = (y - 13) / 14.0
            rx = 8.5 * ((1.0 - u) ** 0.78) + 1.15 * u
        row_geom[y] = (cx, rx)
        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        for x in range(x0, x1 + 1):
            carrot_body.add((x, y))

    # Add rounded bottom tip pixel
    carrot_body.add((15, 27))

    for x, y in carrot_body:
        if is_border_4(x, y, carrot_body):
            cv.px(x, y, C("orange", 0))
        else:
            cx, rx = row_geom.get(y, (15.0, 1.5))
            rel = (x - cx) / max(rx, 1.0)
            if rel < -0.58:
                cv.px(x, y, C("orange", 3))
            elif rel < -0.26:
                cv.px(x, y, C("orange", 5) if y <= 21 else C("orange", 4))
            elif rel < 0.05:
                cv.px(x, y, C("orange", 4))
            elif rel < 0.45:
                cv.px(x, y, C("orange", 3))
            elif rel < 0.74:
                cv.px(x, y, C("orange", 2))
            else:
                cv.px(x, y, C("orange", 1))

    # Characteristic horizontal carrot root striations/dimples across the ceramic body
    striations = [
        (13, 12, 16),
        (15, 7, 11),
        (21, 13, 17),
        (23, 11, 14),
        (25, 14, 16),
    ]
    for sy, sx0, sx1 in striations:
        for sx in range(sx0, sx1 + 1):
            if (sx, sy) in carrot_body and not is_border_4(sx, sy, carrot_body):
                cv.px(sx, sy, C("orange", 2) if sx < 13 else C("orange", 1))
            if (sx, sy + 1) in carrot_body and not is_border_4(sx, sy + 1, carrot_body):
                if sx < 13:
                    cv.px(sx, sy + 1, C("orange", 5))

    # Cast shadow on carrot lower cone just beneath the front iron band
    for x in range(8, 20):
        if (x, 20) in carrot_body and not is_border_4(x, 20, carrot_body):
            cv.px(x, 20, C("orange", 1))

    # 4. Broad Exposed Mouth & Bubbling Stew (tilted 3/4 ellipse perpendicular to leaning axis)
    rim_outer = cv.ellipse_pts(11.4, 9.6, 8.3, 4.1, angle_deg=-11.0)
    rim_inner = cv.ellipse_pts(11.4, 9.5, 6.2, 2.7, angle_deg=-11.0)

    for x, y in rim_outer:
        if is_border_4(x, y, rim_outer):
            # Blend bottom outer border smoothly into carrot shoulder while outlining upper rim
            if y >= 12 and (x, y + 1) in carrot_body and not is_border_4(x, y, carrot_body | rim_outer):
                cv.px(x, y, C("orange", 2) if x > 13 else C("orange", 3))
            else:
                cv.px(x, y, C("orange", 0))
        elif (x, y) not in rim_inner:
            # Thick rolled ceramic rim lit from top-left
            if x < 9 and y <= 11:
                cv.px(x, y, C("orange", 5))
            elif y <= 8 or x < 13:
                cv.px(x, y, C("orange", 4))
            elif x < 17:
                cv.px(x, y, C("orange", 3))
            else:
                cv.px(x, y, C("orange", 2))

    # Inner pot wall & rich stew inside the broad mouth
    for x, y in rim_inner:
        if is_border_4(x, y, rim_inner):
            cv.px(x, y, C("orange", 0) if y <= 8 else C("orange", 1))
        elif y <= 8:
            # Upper-back inner ceramic wall of pot
            cv.px(x, y, C("orange", 1) if x > 10 else C("orange", 2))
        else:
            # Savory bubbling stew broth
            if (x + y) % 5 == 0:
                cv.px(x, y, C("rooftile", 4))
            elif x > 14:
                cv.px(x, y, C("brick", 2))
            else:
                cv.px(x, y, C("rooftile", 3))

    # Chunks of stew veggies, broth sheen, and herb flecks inside the open mouth
    cv.px(8, 10, C("yellow", 4))
    cv.px(9, 10, C("cream", 5))
    cv.px(12, 9, C("orange", 4))
    cv.px(13, 10, C("yellow", 3))
    cv.px(11, 10, C("foliage", 4))
    cv.px(14, 9, C("cream", 4))
    cv.px(10, 11, C("rooftile", 5))

    # 5. Front half of dark three-footed stand & two front iron feet
    front_band = set()
    for x in range(5, 23):
        # Curved front iron collar hugging the pot waist at y=17..19
        arc_y = int(round(17.2 + 1.6 * math.sin(((x - 5) / 17.0) * math.pi)))
        for dy in (-1, 0, 1):
            front_band.add((x, arc_y + dy))

    for x, y in front_band:
        if is_border_4(x, y, front_band):
            cv.px(x, y, C("kuro", 0))
        else:
            if x < 11:
                cv.px(x, y, C("kuro", 5))
            elif x < 17:
                cv.px(x, y, C("kuro", 3))
            else:
                cv.px(x, y, C("kuro", 2))
    # Forged iron rivets on front band
    cv.px(8, 18, C("kuro", 6))
    cv.px(16, 19, C("kuro", 5))

    # Foot 1: Front-left curved iron foot
    foot1_spine = [
        (6, 17, 1),
        (5, 19, 1),
        (4, 21, 1),
        (4, 23, 1),
        (4, 25, 1),
        (4, 27, 1),
        (3, 27, 1),
    ]
    draw_iron_leg(cv, foot1_spine, highlight_left=True)

    # Foot 2: Front-right/center curved iron foot (leaving orange carrot point exposed between Foot 1 & Foot 2)
    foot2_spine = [
        (18, 19, 1),
        (18, 21, 1),
        (19, 23, 1),
        (19, 25, 1),
        (19, 27, 1),
        (19, 28, 1),
        (20, 28, 1),
    ]
    draw_iron_leg(cv, foot2_spine, highlight_left=True)

    # 6. Leafy Green Lid Tipped Aside (resting angled on the right rim & stand shoulder)
    # Shadow cast by tipped lid onto right shoulder of pot
    for sx, sy in ((18, 12), (19, 12), (19, 13), (20, 13), (20, 14), (21, 14)):
        if (sx, sy) in carrot_body:
            cv.px(sx, sy, C("orange", 0) if sx == 21 else C("orange", 1))

    # Tilted green carrot-crown lid disc (steep ~55 deg angle off the right side of the mouth)
    lid_disc = cv.ellipse_pts(20.8, 10.5, 5.6, 2.5, angle_deg=54.0)
    for x, y in lid_disc:
        if is_border_4(x, y, lid_disc):
            cv.px(x, y, C("foliage", 0))
        else:
            # Left/lower rim bevel vs upper-right domed leafy cap
            along = (x - 20.8) * 0.58 + (y - 10.5) * 0.81
            across = -(x - 20.8) * 0.81 + (y - 10.5) * 0.58
            if across > 0.6:
                # Shaded underside rim facing the pot
                cv.px(x, y, C("foliage", 2))
            elif along < -1.5:
                # Top-left lit dome of green lid
                cv.px(x, y, C("foliage", 6) if across < -0.2 else C("foliage", 5))
            elif along < 1.5:
                cv.px(x, y, C("foliage", 5) if across < 0.0 else C("foliage", 4))
            else:
                cv.px(x, y, C("foliage", 3))

    # Lush feathery carrot-top leaf fronds sprouting up-right from the tipped lid's center
    leaf_pixels = {
        # Stem crown base on lid
        (22, 8): C("foliage", 4),
        (22, 9): C("foliage", 3),
        (23, 9): C("foliage", 4),
        # Upper arching frond (curling toward top)
        (22, 7): C("foliage", 5),
        (22, 6): C("foliage", 5),
        (21, 5): C("foliage", 6),
        (22, 5): C("foliage", 5),
        (21, 4): C("foliage", 6),
        (22, 4): C("green", 5),
        (20, 3): C("foliage", 6),
        (21, 3): C("green", 5),
        (23, 3): C("foliage", 5),
        (20, 2): C("green", 5),
        (22, 2): C("foliage", 6),
        # Middle lush feathery frond (shooting up-right)
        (23, 8): C("foliage", 5),
        (24, 7): C("foliage", 5),
        (25, 7): C("foliage", 4),
        (24, 6): C("foliage", 6),
        (25, 6): C("foliage", 5),
        (26, 6): C("foliage", 4),
        (25, 5): C("foliage", 6),
        (26, 5): C("foliage", 5),
        (27, 5): C("foliage", 4),
        (26, 4): C("green", 5),
        (27, 4): C("foliage", 6),
        (28, 4): C("foliage", 5),
        (27, 3): C("foliage", 6),
        (28, 3): C("green", 5),
        (29, 3): C("foliage", 5),
        (29, 5): C("foliage", 4),
        # Lower curving frond (arching out right)
        (24, 9): C("foliage", 4),
        (25, 9): C("foliage", 5),
        (26, 9): C("foliage", 5),
        (27, 9): C("foliage", 4),
        (26, 10): C("foliage", 4),
        (27, 10): C("foliage", 5),
        (28, 10): C("foliage", 5),
        (29, 10): C("foliage", 4),
        (27, 11): C("foliage", 3),
        (28, 11): C("foliage", 4),
        (29, 11): C("foliage", 3),
    }

    # Wrap all 4-neighbors of the carrot leaves in dark foliage[0] outline (without erasing lid interior)
    lid_interior = {p for p in lid_disc if not is_border_4(p[0], p[1], lid_disc)}
    for lx, ly in leaf_pixels:
        for nx, ny in ((lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)):
            if (nx, ny) not in leaf_pixels and (nx, ny) not in lid_interior:
                cv.px(nx, ny, C("foliage", 0))

    for (lx, ly), col in leaf_pixels.items():
        cv.px(lx, ly, col)

    return cv.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-roll-serving-board", (32, 16), make_split_roll_serving_board),
        ("fa-tavern-toast-rack-bench", (48, 32), make_tavern_toast_rack_bench),
        ("fa-carrot-stew-pot", (32, 32), make_carrot_stew_pot),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()