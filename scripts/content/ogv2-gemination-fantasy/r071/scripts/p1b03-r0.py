import math
import os
import random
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def set_px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_px(x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_carriage_fenders() -> Image.Image:
    """48x16: Three curved carriage mudguards nesting like long black crescents,
    with staggered copper edges and broad flared tips."""
    c = Canvas(48, 16)
    kuro = PAL["kuro"]
    cop = PAL["orange"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    steel = PAL["steel"]

    # Symmetric 18-column half-profile (dx = 0..17 from crescent center):
    # Swells from a sleek 4px neck (dx=8..10) into a 6px broad flared paddle tip (dx=12..15).
    half_profile = [
        (0, 4),  # dx=0  crest (5px)
        (0, 4),  # dx=1
        (0, 4),  # dx=2
        (0, 4),  # dx=3
        (0, 4),  # dx=4
        (1, 5),  # dx=5  upper arch (5px)
        (1, 5),  # dx=6
        (1, 5),  # dx=7
        (2, 5),  # dx=8  sleek neck (4px)
        (2, 5),  # dx=9
        (2, 5),  # dx=10
        (2, 6),  # dx=11 flare transition (5px)
        (1, 6),  # dx=12 broad flared tip (6px)
        (1, 6),  # dx=13 broad flared tip (6px)
        (1, 6),  # dx=14 broad flared tip (6px)
        (1, 6),  # dx=15 broad flared tip (6px)
        (2, 6),  # dx=16 rounded paddle shoulder (5px)
        (2, 5),  # dx=17 broad rounded tip edge (4px)
    ]

    # Soft opaque ground contact shadows under resting flared tips and front arch
    c.hline(2, 6, 7, ink[0])
    c.hline(7, 11, 11, ink[0])
    c.hline(12, 17, 15, pave[0])
    c.hline(13, 16, 15, ink[0])
    c.hline(41, 46, 15, pave[0])
    c.hline(42, 45, 15, ink[0])
    # Subtle hollow crescent floor shadow beneath front fender's raised center arch
    c.hline(21, 36, 13, pave[0])
    c.hline(24, 33, 13, ink[0])
    c.hline(18, 21, 14, pave[0])
    c.hline(36, 39, 14, pave[0])

    # Draw 3 nested fenders from back-left (idx=0) to front-right (idx=2)
    for idx in range(3):
        x0 = 1 + idx * 5
        base_y = idx * 4

        for i in range(36):
            x = x0 + i
            # Mirror index: 0..17 -> 17..0, then 0..17
            dx = (17 - i) if i < 18 else (i - 18)
            is_left = i < 18
            u = (i - 17.5) / 17.5  # -1.0 (left tip) to +1.0 (right tip)

            dy_top, dy_bot = half_profile[dx]
            yt = base_y + dy_top
            yb = base_y + dy_bot

            # Copper lighting along top-left light direction
            if u < -0.35:
                cop_lit = cop[5] if dx in (13, 14) else cop[4]
                cop_dark = cop[1]
            elif u < 0.20:
                cop_lit = cop[5] if -0.25 <= u <= -0.05 else cop[4]
                cop_dark = cop[0]
            elif u < 0.60:
                cop_lit = cop[3]
                cop_dark = cop[0]
            else:
                cop_lit = cop[3] if dx in (12, 13) else cop[2]
                cop_dark = cop[0]

            # Black lacquered top-plane lighting (3/4 top surface)
            if -0.45 <= u <= -0.10:
                blk_hi = kuro[6]
                blk_mid = kuro[4]
            elif -0.75 <= u < 0.25:
                blk_hi = kuro[5]
                blk_mid = kuro[3]
            elif u < 0.65:
                blk_hi = kuro[4]
                blk_mid = kuro[2]
            else:
                blk_hi = kuro[3]
                blk_mid = kuro[1]

            if dx == 17:
                # Outer spatulate edge of broad flared tip wrapped in copper trim
                c.set_px(x, yt, cop[0])
                for yy in range(yt + 1, yb):
                    c.set_px(x, yy, cop[4] if is_left else cop[2])
                c.set_px(x, yb, cop[0])
            elif dx == 16:
                # Shoulder of flared tip with copper wrap at bottom-outer corner
                c.set_px(x, yt, kuro[0])
                c.set_px(x, yt + 1, blk_hi if is_left else blk_mid)
                for yy in range(yt + 2, yb - 1):
                    c.set_px(x, yy, cop[4] if is_left else cop[2])
                c.set_px(x, yb - 1, cop_lit)
                c.set_px(x, yb, cop[0])
            else:
                # Standard crescent & broad paddle cross-section:
                # Top outline -> 3/4 black lacquered top surface -> copper front edge -> dark bottom lip
                c.set_px(x, yt, kuro[0])
                top_rows = (yb - 2) - (yt + 1) + 1
                if top_rows <= 1:
                    c.set_px(x, yt + 1, blk_hi)
                elif top_rows == 2:
                    c.set_px(x, yt + 1, blk_hi)
                    c.set_px(x, yt + 2, blk_mid)
                else:
                    # Broad 3-4px 3/4 paddle deck on the flared tips
                    c.set_px(x, yt + 1, blk_hi)
                    c.set_px(x, yt + 2, blk_hi if is_left else blk_mid)
                    for yy in range(yt + 3, yb - 1):
                        c.set_px(x, yy, kuro[2] if is_left else kuro[1])

                # Staggered copper beaded front edge + dark copper bottom outline
                c.set_px(x, yb - 1, cop_lit)
                c.set_px(x, yb, cop_dark)

            # Small copper corner rivet on each broad flared paddle tip
            if dx == 13:
                c.set_px(x, yt + 2, cop[5] if is_left else cop[4])

        # Subtle iron mounting stay tab peeking at center-left of each fender
        stay_x = x0 + 13
        c.set_px(stay_x, base_y + 1, steel[4])
        c.set_px(stay_x + 1, base_y + 1, steel[2])

    return c.img


def draw_copper_bugle_blank() -> Image.Image:
    """32x48: Unfinished copper tuba resting in a low wooden cradle,
    its broad bell opening upward above a single thick U-shaped return tube."""
    c = Canvas(32, 48)
    cop = PAL["orange"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the wooden cradle skids
    c.rect(3, 44, 28, 45, pave[0])
    c.hline(5, 26, 46, pave[0])
    c.rect(4, 44, 27, 45, ink[0])
    c.hline(8, 23, 46, ink[0])

    # 2. Back wooden cradle beam & side rail top planes (behind copper tube)
    c.rect(3, 31, 8, 35, wood[0])
    c.rect(4, 32, 7, 34, wood[4])
    c.hline(4, 7, 32, wood[5])

    c.rect(24, 31, 29, 35, wood[0])
    c.rect(25, 32, 28, 34, wood[3])
    c.hline(25, 28, 32, wood[4])

    # Back notched cross-bolster behind the U-bow
    c.rect(8, 32, 24, 36, wood[0])
    c.hline(8, 24, 33, wood[3])
    c.hline(8, 10, 32, wood[4])
    c.hline(22, 24, 32, wood[3])

    # 3. Build continuous spine for conical main branch + single thick U-shaped return tube
    spine: list[tuple[float, float, float]] = []
    # Upper conical flare below the bell mouth (x~12, y=9..18)
    flare_pts = [
        (12.0, 9.0, 7.6),
        (11.9, 10.5, 6.6),
        (11.7, 12.0, 5.6),
        (11.5, 13.5, 4.9),
        (11.3, 15.5, 4.4),
        (11.1, 18.0, 4.1),
    ]
    for idx in range(len(flare_pts) - 1):
        x1, y1, r1 = flare_pts[idx]
        x2, y2, r2 = flare_pts[idx + 1]
        for step in range(8):
            t = step / 8.0
            spine.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r1 + (r2 - r1) * t))

    # Left vertical main tube descending into the bottom bow (y=18..31.5)
    for step in range(28):
        t = step / 27.0
        spine.append((11.1 - 0.1 * t, 18.0 + 13.5 * t, 4.1 - 0.3 * t))

    # Bottom U-shaped bow centered at (16.8, 31.5), bend radius 5.8
    # Leaves a crisp 3px open gap (x=16..18) between left leg (x=7..15) and right leg (x=19..26)
    for step in range(49):
        t = step / 48.0
        ang = math.pi * (1.0 - t)  # pi (left) -> pi/2 (bottom) -> 0 (right)
        sx = 16.8 + 5.8 * math.cos(ang)
        sy = 31.5 + 5.8 * math.sin(ang)
        sr = 3.8 - 0.3 * t
        spine.append((sx, sy, sr))

    # Right vertical return leg rising up to y=18.5 (unfinished open tube top)
    for step in range(28):
        t = step / 27.0
        spine.append((22.6, 31.5 - 13.0 * t, 3.5))

    # Compute mask and closest spine normal for every pixel in 32x48
    mask: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(6, 43):
        for x in range(2, 30):
            best_u = 999.0
            best_n = (0.0, 0.0)
            for sx, sy, sr in spine:
                dx = x - sx
                dy = y - sy
                dist = math.hypot(dx, dy)
                u = dist / sr
                if u < best_u:
                    best_u = u
                    best_n = (dx / sr, dy / sr)
            if best_u <= 1.0:
                mask[(x, y)] = best_n

    # Shade the copper tube with cylindrical top-left lighting & hammered facets, outlined in cop[0]
    lx, ly, lz = -0.66, -0.52, 0.54
    for (x, y), (nx, ny) in mask.items():
        is_outline = False
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in mask:
                is_outline = True
                break
        if is_outline:
            c.set_px(x, y, cop[0])
        else:
            nz_sq = max(0.0, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz_sq)
            lit = nx * lx + ny * ly + nz * lz
            # Subtle hammered copper planishing facet variation
            facet = 0.05 if ((x // 2 + y // 2) % 2 == 0) else -0.04
            val = lit + facet
            if val > 0.66:
                col = cop[5]
            elif val > 0.42:
                col = cop[4]
            elif val > 0.14:
                col = cop[3]
            elif val > -0.16:
                col = cop[2]
            else:
                col = cop[1]
            c.set_px(x, y, col)

    # 4. Unfinished workshop braze / ferrule seam rings with raw silver-solder glints
    # Upper neck ferrule on main branch (y=17..18)
    for x in range(7, 16):
        if (x, 17) in mask:
            if x in (7, 15):
                c.set_px(x, 17, cop[0])
                c.set_px(x, 18, cop[0])
            elif x <= 10:
                c.set_px(x, 17, cop[5] if x == 9 else cop[4])
                c.set_px(x, 18, cop[2])
            elif x == 11:
                c.set_px(x, 17, cream[4])  # raw solder bead
                c.set_px(x, 18, cop[3])
            else:
                c.set_px(x, 17, cop[3])
                c.set_px(x, 18, cop[1])

    # Lower bow joint ferrules at y=30..31 on both legs of the U
    for leg_x0, leg_x1 in ((7, 15), (19, 26)):
        for x in range(leg_x0, leg_x1 + 1):
            if (x, 30) in mask:
                if x in (leg_x0, leg_x1):
                    c.set_px(x, 30, cop[0])
                elif x <= leg_x0 + 2:
                    c.set_px(x, 30, cop[4])
                    c.set_px(x, 31, cop[2])
                elif x == leg_x0 + 3:
                    c.set_px(x, 30, steel[5])  # raw unfiled braze tack
                    c.set_px(x, 31, cop[2])
                else:
                    c.set_px(x, 30, cop[2])
                    c.set_px(x, 31, cop[1])

    # 5. Open unfinished 3/4 pipe mouth on top of the right return leg (cx=22.5, cy=18.5)
    for y in range(16, 22):
        for x in range(18, 28):
            dx = (x - 22.5) / 3.8
            dy = (y - 18.3) / 2.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.62:
                    c.set_px(x, y, cop[0])
                elif d > 0.30:
                    c.set_px(x, y, cop[5] if (dx + dy < 0.0) else cop[3])
                else:
                    # Dark open pipe interior
                    c.set_px(x, y, cop[0] if dx < 0.1 else cop[1])

    # 6. Broad upward-opening copper bell in 3/4 top-down view (cx=12.0, cy=7.0, 21x11 ellipse)
    bell_mask: set[tuple[int, int]] = set()
    for y in range(1, 14):
        for x in range(1, 24):
            dx = (x - 12.0) / 10.0
            dy = (y - 7.0) / 5.0
            if dx * dx + dy * dy <= 1.0:
                bell_mask.add((x, y))

    for (x, y) in bell_mask:
        is_edge = any(
            (ox, oy) not in bell_mask
            for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            c.set_px(x, y, cop[0])
            continue

        dx_in = (x - 12.0) / 8.2
        dy_in = (y - 7.0) / 3.6
        d_in = dx_in * dx_in + dy_in * dy_in

        if d_in > 1.0:
            # Rolled copper bell flare rim
            if x + y <= 18:
                c.set_px(x, y, cop[5])
            elif x <= 15:
                c.set_px(x, y, cop[4])
            else:
                c.set_px(x, y, cop[3])
        else:
            # Concave horn interior: top-left wall in overhang shadow,
            # deep throat hole dark, inner right wall illuminated by top-left light
            tdx = (x - 11.6) / 3.1
            tdy = (y - 8.1) / 1.45
            throat_d = tdx * tdx + tdy * tdy
            if throat_d <= 0.55:
                c.set_px(x, y, cha[0])
            elif throat_d <= 1.15:
                c.set_px(x, y, cop[0])
            else:
                if dx_in < -0.30 and dy_in < 0.25:
                    c.set_px(x, y, cop[0] if (dx_in < -0.60 and dy_in < -0.1) else cop[1])
                elif dx_in < 0.15:
                    c.set_px(x, y, cop[2])
                elif dx_in < 0.62:
                    c.set_px(x, y, cop[3])
                else:
                    c.set_px(x, y, cop[4])

    # Crisp specular highlight along front-left rolled bell lip
    c.hline(6, 11, 10, cop[5])
    c.set_px(5, 9, cop[5])

    # 7. Front of the low wooden cradle (side blocks + U-notched front saddle beam)
    # Left wooden block (x=2..8, y=34..44)
    c.rect(2, 34, 8, 44, wood[0])
    # 3/4 top plane of left block (y=35..37)
    c.rect(3, 35, 7, 37, wood[5])
    c.hline(3, 7, 35, wood[6])
    c.set_px(3, 36, wood[6])
    # Front face of left block (y=38..43)
    c.rect(3, 38, 7, 43, wood[3])
    c.vline(3, 38, 42, wood[4])
    c.hline(4, 7, 41, wood[2])
    c.hline(3, 7, 43, wood[1])
    c.set_px(5, 40, wood[5])  # wooden peg

    # Right wooden block (x=24..29, y=34..44)
    c.rect(24, 34, 29, 44, wood[0])
    # 3/4 top plane of right block (y=35..37)
    c.rect(25, 35, 28, 37, wood[4])
    c.hline(25, 27, 35, wood[5])
    # Front face of right block (y=38..43)
    c.rect(25, 38, 28, 43, wood[2])
    c.vline(25, 38, 42, wood[3])
    c.hline(25, 28, 43, wood[1])
    c.set_px(27, 40, wood[4])  # wooden peg

    # Front notched saddle bolster (x=8..24) cradling the thick copper U-bow
    for x in range(8, 25):
        if x in (8, 24):
            yn = 37
        elif x in (9, 10, 22, 23):
            yn = 38
        elif x in (11, 12, 20, 21):
            yn = 39
        else:
            yn = 40

        # Saddle seam outline
        c.set_px(x, yn, wood[0])
        # Visible 3/4 beveled wooden saddle lip
        if x < 13:
            lip_col = wood[3]
        elif x <= 18:
            lip_col = wood[4]
        else:
            lip_col = wood[5]  # inner right saddle slope faces top-left light
        c.set_px(x, yn + 1, lip_col)

        # Front vertical beam face below saddle lip
        for y in range(yn + 2, 44):
            if y == 43:
                c.set_px(x, y, wood[1])
            elif y == yn + 2 and 12 <= x <= 20:
                c.set_px(x, y, wood[2])  # contact shadow from copper bow
            else:
                c.set_px(x, y, wood[3] if x <= 19 else wood[2])
        c.set_px(x, 44, wood[0])

    return c.img


def draw_solid_wheel(c: Canvas, cx: int, cy: int) -> None:
    """Draws a 13x13 solid cast-iron wheel in 3/4 view with thick tire rim and hub."""
    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]

    wheel_pts: set[tuple[int, int]] = set()
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 41:
                wheel_pts.add((cx + dx, cy + dy))

    for (x, y) in wheel_pts:
        dx = x - cx
        dy = y - cy
        is_outline = any(
            (ox, oy) not in wheel_pts
            for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            c.set_px(x, y, kuro[0])
            continue

        # Inner recessed disk vs thick 3/4 outer iron tire tread
        r_inner = (dx - 0.35) ** 2 + (dy - 0.35) ** 2
        if r_inner > 17.5:
            # Outer cylindrical iron tire flange
            if dx + dy <= -4:
                c.set_px(x, y, ibushi[5] if (dx + dy <= -6) else kuro[5])
            elif dx + dy <= 1:
                c.set_px(x, y, kuro[4])
            elif dx + dy <= 5:
                c.set_px(x, y, kuro[2])
            else:
                c.set_px(x, y, kuro[1])
        else:
            # Solid recessed cast-iron disk plate (no spokes)
            if dx + dy <= -3:
                c.set_px(x, y, kuro[1])  # recess shadow beneath top-left rim flange
            elif dx + dy <= 0:
                c.set_px(x, y, kuro[3])
            elif dx + dy <= 3:
                c.set_px(x, y, kuro[2])
            else:
                c.set_px(x, y, kuro[4])  # subtle bottom-right rim catch-light

    # Raised 3x3 central axle hub boss
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, kuro[2])
    c.set_px(cx - 1, cy - 1, ibushi[6])
    c.set_px(cx, cy - 1, kuro[5])
    c.set_px(cx - 1, cy, kuro[5])
    c.set_px(cx, cy, kuro[4])
    c.set_px(cx + 1, cy + 1, kuro[1])
    c.set_px(cx + 2, cy + 1, kuro[0])
    c.set_px(cx + 1, cy + 2, kuro[0])


def draw_steel_offcut(c: Canvas, x0: int, y0: int, length: int) -> None:
    """Draws an angled 2:1 thick rectangular blunt steel bar offcut with 3D top,
    front, and flat blunt sheared end-face."""
    steel = PAL["steel"]
    for i in range(length + 1):
        x = x0 + i
        yr = y0 - (i // 2)
        if i == 0:
            c.vline(x, yr, yr + 5, steel[0])
        elif i <= length - 3:
            c.set_px(x, yr, steel[0])
            c.set_px(x, yr + 1, steel[6] if (2 <= i <= length - 5) else steel[5])
            c.set_px(x, yr + 2, steel[5])
            c.set_px(x, yr + 3, steel[4])
            c.set_px(x, yr + 4, steel[3])
            c.set_px(x, yr + 5, steel[0])
        elif i == length - 2:
            # Corner edge meeting the flat blunt sheared end-face
            c.set_px(x, yr, steel[0])
            c.set_px(x, yr + 1, steel[6])
            c.set_px(x, yr + 2, steel[3])
            c.set_px(x, yr + 3, steel[2])
            c.set_px(x, yr + 4, steel[2])
            c.set_px(x, yr + 5, steel[0])
        elif i == length - 1:
            # Flat blunt rectangular end-face
            c.set_px(x, yr, steel[0])
            c.set_px(x, yr + 1, steel[0])
            c.set_px(x, yr + 2, steel[3])
            c.set_px(x, yr + 3, steel[2])
            c.set_px(x, yr + 4, steel[1])
            c.set_px(x, yr + 5, steel[0])
        else:
            # Crisp blunt vertical end outline
            c.vline(x, yr + 1, yr + 5, steel[0])


def draw_smiths_wedge_bin() -> Image.Image:
    """48x32: Low iron scrap cart with a deep V-shaped open box between two solid wheels,
    and three blunt steel offcuts projecting above its sloping nose."""
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]
    steel = PAL["steel"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows under wheels and V-hopper keel foot
    c.rect(9, 29, 31, 30, pave[0])
    c.hline(11, 29, 29, ink[0])
    c.hline(12, 20, 30, ink[0])
    c.hline(23, 28, 30, ink[0])

    # 2. Far solid iron wheel (on far side of axle, peeking clearly behind back rim at y=1..7)
    draw_solid_wheel(c, 17, 7)

    # 3. Wrought-iron rear push-handle bar on left end of cart (x=2..6, y=8..13)
    c.rect(2, 8, 6, 9, kuro[0])
    c.hline(3, 5, 9, kuro[5])
    c.vline(2, 9, 13, kuro[0])
    c.vline(3, 9, 12, kuro[4])
    c.rect(2, 12, 6, 13, kuro[0])
    c.hline(3, 6, 12, kuro[3])

    # 4. Deep V-shaped open box: 3/4 open top plane & shadowed interior trough (y=6..15)
    for x in range(5, 44):
        # Back top rim tapers slightly along the sloping nose on the right
        if x <= 34:
            yb_rim = 6
        else:
            yb_rim = 6 + ((x - 34) // 2)

        # Front top rim
        if x <= 34:
            yf_rim = 15
        else:
            yf_rim = 15 - ((x - 34) // 3)

        if x == 5:
            c.vline(x, 7, 13, kuro[0])
            continue
        if x == 6:
            c.set_px(x, 6, kuro[0])
            c.vline(x, 7, 14, kuro[5])
            c.set_px(x, 15, kuro[0])
            continue

        # Back angle-iron rim (outline + lit 3/4 flat top lip)
        c.set_px(x, yb_rim, kuro[0])
        c.set_px(x, yb_rim + 1, kuro[5] if x <= 26 else kuro[4])

        # Open V-hopper interior cavity
        for y in range(yb_rim + 2, yf_rim):
            if y == yb_rim + 2:
                c.set_px(x, y, kuro[0])  # inner back rim overhang shadow
            elif x < 19:
                # Steep left inner V-wall facing away from top-left light
                c.set_px(x, y, kuro[1] if x < 16 else kuro[0])
            elif x <= 21:
                # Deep bottom V-trough crease inside hopper
                c.set_px(x, y, kuro[0])
            else:
                # Right inner sloping nose ramp facing up-left toward top-left light
                c.set_px(x, y, kuro[2] if x < 31 else kuro[3])

    # Small scrap iron/steel bits resting down in the bottom of the open V-trough
    c.hline(15, 18, 12, steel[2])
    c.hline(16, 18, 11, steel[4])
    c.set_px(14, 13, cha[2])
    c.hline(20, 22, 13, steel[3])

    # 5. Three blunt steel offcuts resting on the inner nose slope and projecting above it
    draw_steel_offcut(c, 24, 8, 14)   # Back offcut -> projects to (38, 2..6)
    draw_steel_offcut(c, 26, 12, 19)  # Middle offcut -> projects to (45, 4..8)
    draw_steel_offcut(c, 25, 15, 17)  # Front offcut -> projects to (42, 8..12)

    # 6. Front face of the deep V-shaped iron box (x=7..44, y=12..28)
    # Overlaps the lower bases of the steel offcuts so they sit convincingly inside the hopper
    for x in range(7, 45):
        if x <= 34:
            yt = 15
        else:
            yt = 15 - ((x - 34) // 3)

        if x <= 23:
            # Steep left V-wall descending from (7, 16) down to (23, 28)
            yb = 16 + round((x - 7) * 12 / 16.0)
        elif x <= 26:
            # Deep V-wedge bottom keel
            yb = 28
        else:
            # Long sloping nose rising from (26, 28) up to (44, 13)
            yb = 28 - round((x - 26) * 15 / 18.0)

        if x == 7:
            c.set_px(x, 15, kuro[5])
            c.vline(x, 16, yb, kuro[0])
            continue
        if x == 44:
            c.set_px(x, 12, kuro[0])
            c.set_px(x, 13, kuro[0])
            continue

        for y in range(yt, yb + 1):
            if y == yt:
                # 3/4 rolled front iron top rim catching top-left light
                if x <= 24:
                    c.set_px(x, y, ibushi[5] if x <= 16 else kuro[5])
                else:
                    c.set_px(x, y, kuro[5] if x <= 35 else kuro[4])
            elif y == yb:
                # Bottom outline of the deep V-wedge
                c.set_px(x, y, kuro[0])
            elif y == yt + 1:
                # Lower flange of front rolled lip
                c.set_px(x, y, kuro[3] if x <= 34 else kuro[2])
            elif y == yt + 2:
                # Crisp shadow crease directly beneath the rolled rim
                c.set_px(x, y, kuro[1])
            elif y == yb - 1 and x >= 25:
                # Lower right shaded bevel along the sloping nose underside
                c.set_px(x, y, kuro[1])
            else:
                # Heavy forged iron V-side plates with central V-gusset seam at x=24..25
                if x == 24:
                    c.set_px(x, y, kuro[4])
                elif x == 25:
                    c.set_px(x, y, kuro[1])
                elif x < 24:
                    c.set_px(x, y, kuro[3] if y < 23 else kuro[2])
                else:
                    c.set_px(x, y, kuro[3] if (x + y < 54) else kuro[2])

    # Forged iron rest-foot block under the V-keel (x=23..26, y=28..29)
    c.rect(23, 28, 26, 29, kuro[0])
    c.hline(24, 25, 28, kuro[2])

    # Rivets along the iron V-box plates and sloping nose gusset
    for rx, ry in ((9, 17), (23, 19), (23, 25), (27, 19), (27, 25), (33, 18), (33, 22), (38, 16)):
        c.set_px(rx, ry, kuro[5])
        c.set_px(rx, ry + 1, kuro[1])

    # Cast shadow from the near solid wheel onto the V-wall behind/right of it
    for wy in range(19, 28):
        for wx in range(20, 23):
            if c.get_px(wx, wy)[3] == 255 and (wx + wy < 49):
                c.set_px(wx, wy, kuro[0] if wx == 21 else kuro[1])

    # 7. Near solid iron wheel mounted on front side of the V-box (x=9..21, y=17..29)
    draw_solid_wheel(c, 15, 23)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-carriage-fenders", (48, 16), draw_carriage_fenders()),
        ("fa-copper-bugle-blank", (32, 48), draw_copper_bugle_blank()),
        ("fa-smiths-wedge-bin", (48, 32), draw_smiths_wedge_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()