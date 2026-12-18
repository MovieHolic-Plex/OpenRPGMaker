import math
import os
import pathlib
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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


ALLOWED_RGBS = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


class Canvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = rgba

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, rgba)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, rgba)

    def rect(self, x1, y1, x2, y2, rgba):
        self.draw.rectangle([x1, y1, x2, y2], fill=rgba)

    def poly(self, pts, rgba):
        self.draw.polygon(pts, fill=rgba)


def draw_sunrise_travel_case():
    """
    32x32 px. A semicircular golden suitcase stands on its flat edge,
    with five blunt rays around its upper rim and two broad red straps
    buckled across its front.
    """
    c = Canvas(32, 32)

    # 1. Soft opaque contact shadow under the flat base edge
    c.hline(5, 26, 29, col("pavement", 1))
    c.hline(3, 28, 28, col("pavement", 1))
    c.hline(4, 27, 28, col("pavement", 0))
    c.hline(7, 24, 29, col("pavement", 0))
    c.hline(5, 26, 27, col("ink", 0))
    c.hline(6, 25, 28, col("ink", 0))

    # 2. 3D 3/4 top-down geometric model:
    # Screen X = x, Screen Y = y_origin - z + d
    # Front face at d = 6.0, back face at d = 0.0 (depth = 6 px top plane!)
    y_origin = 21.0
    cx = 15.5
    ray_angles_deg = [-77.0, -47.0, 0.0, 47.0, 77.0]
    ray_vecs = [
        (math.sin(math.radians(a)), math.cos(math.radians(a)))
        for a in ray_angles_deg
    ]

    def in_suitcase_body(dx, z):
        if z < 0.0:
            return False
        if z <= 1.6:
            return abs(dx) <= 10.6
        dz = z - 1.6
        return (dx * dx + dz * dz) <= (10.6 * 10.6)

    def which_ray(dx, z):
        if z < 1.2:
            return -1
        cz = 2.2
        dz = z - cz
        for idx, (sa, ca) in enumerate(ray_vecs):
            r_proj = dx * sa + dz * ca
            p_proj = abs(dx * ca - dz * sa)
            if 8.5 <= r_proj <= 14.1:
                t = (r_proj - 8.5) / (14.1 - 8.5)
                half_w = 2.05 - 0.50 * t
                # Blunt slightly chamfered ray tip
                tip_chamfer = max(0.0, p_proj - (half_w - 0.55)) * 0.65
                if p_proj <= half_w and (r_proj + tip_chamfer) <= 14.1:
                    return idx
        return -1

    # Raycast each pixel (x, y) to find the frontmost 3D surface hit (largest d)
    # surface_map[x, y] = (kind, d, z, extra)
    surface = {}
    for y in range(32):
        for x in range(32):
            dx = x - cx
            best = None
            # Step d from 6.0 down to 0.0 in 0.25 increments
            for step in range(24, -1, -1):
                d = step * 0.25
                z = y_origin - y + d
                if in_suitcase_body(dx, z):
                    kind = "front_body" if d >= 5.85 else "top_body"
                    best = (kind, d, z, -1)
                    break
                # Blunt rays sit centered along the upper rim thickness (1.0 <= d <= 5.0)
                if 1.0 <= d <= 5.0:
                    r_idx = which_ray(dx, z)
                    if r_idx >= 0:
                        kind = "front_ray" if d >= 4.8 else "top_ray"
                        best = (kind, d, z, r_idx)
                        break
            if best is not None:
                surface[(x, y)] = best

    # Render golden suitcase body and 5 blunt rays
    for (x, y), (kind, d, z, r_idx) in surface.items():
        dx = x - cx
        if kind == "top_ray":
            # Bright top planes of the 5 blunt rays, lit from top-left
            if dx < -3.0:
                rgba = col("yellow", 5) if d < 3.5 else col("yellow", 4)
            elif dx <= 3.0:
                rgba = col("yellow", 5) if (dx <= 0 and d < 3.5) else col("yellow", 4)
            else:
                rgba = col("yellow", 4) if d < 2.8 else col("yellow", 3)
            c.set(x, y, rgba)

        elif kind == "front_ray":
            # Front/lower bevel faces of the 5 blunt rays
            if dx < -2.0:
                rgba = col("yellow", 3)
            elif dx <= 3.0:
                rgba = col("yellow", 3) if z > 13.0 else col("yellow", 2)
            else:
                rgba = col("yellow", 2) if z > 8.0 else col("orange", 2)
            c.set(x, y, rgba)

        elif kind == "top_body":
            # Curved 3/4 top rim plane of the semicircular golden suitcase
            # Clamshell opening seam along d ~ 3.0
            if 2.65 <= d <= 3.35:
                rgba = col("yellow", 1) if dx <= 2.0 else col("orange", 1)
            else:
                light = -dx * 0.65 + (z - 6.0) * 0.85
                if light > 6.5:
                    rgba = col("yellow", 5)
                elif light > 1.5:
                    rgba = col("yellow", 4)
                elif light > -4.0:
                    rgba = col("yellow", 3)
                else:
                    rgba = col("yellow", 2)
            c.set(x, y, rgba)

        elif kind == "front_body":
            # Front semicircular face of suitcase (d = 6, z = 27 - y)
            dz = max(0.0, z - 1.6)
            rad = math.sqrt(dx * dx + dz * dz)
            # Top-edge rim gleam where front face meets curved 3/4 top plane
            if (x, y - 1) in surface and surface[(x, y - 1)][0] == "top_body":
                rgba = col("yellow", 5) if dx <= 3.5 else col("yellow", 4)
            # Outer golden frame bevel
            elif rad >= 8.2 or z <= 1.8:
                if dx < -3.0 and z > 3.0:
                    rgba = col("yellow", 4)
                elif dx <= 4.5 and z > 1.8:
                    rgba = col("yellow", 3)
                else:
                    rgba = col("yellow", 2)
            # Recessed groove border
            elif rad >= 7.2:
                rgba = col("orange", 2) if (dx < 2.5 and z > 4.0) else col("yellow", 4)
            # Inner front panel with embossed sunrise half-disc at bottom center
            else:
                sun_r = math.sqrt(dx * dx + max(0.0, z - 2.0) ** 2)
                if sun_r <= 3.3 and z >= 2.0:
                    rgba = col("yellow", 5) if dx <= 0.5 else col("yellow", 4)
                elif 3.3 < sun_r <= 4.2 and z >= 2.0:
                    rgba = col("orange", 2)
                else:
                    if dx < -2.0:
                        rgba = col("yellow", 3)
                    elif dx <= 3.0:
                        rgba = col("orange", 3)
                    else:
                        rgba = col("yellow", 2)
            c.set(x, y, rgba)

    # Crispen boundaries between rays and the curved top rim, plus outer gold outline
    for (x, y), (kind, d, z, r_idx) in list(surface.items()):
        is_silhouette = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in surface:
                is_silhouette = True
                break
        if is_silhouette:
            c.set(x, y, col("yellow", 0))
        elif kind in ("top_ray", "front_ray"):
            # Outline ray silhouettes where they jut past or step onto the suitcase rim
            for nx, ny in ((x - 1, y), (x + 1, y)):
                if (nx, ny) in surface and surface[(nx, ny)][0] == "top_body":
                    c.set(x, y, col("yellow", 1) if (x - cx) < 0 else col("yellow", 0))
            if kind == "front_ray" and (x, y + 1) in surface and surface[(x, y + 1)][0] == "top_body":
                c.set(x, y, col("orange", 1))

    # 3. Two broad red straps wrapping over the curved 3/4 top rim and down the front
    strap_spans = [(10, 12), (19, 21)]
    for sx1, sx2 in strap_spans:
        for y in range(32):
            for x in range(sx1, sx2 + 1):
                if (x, y) not in surface:
                    continue
                kind, d, z, _ = surface[(x, y)]
                if kind not in ("top_body", "front_body"):
                    continue
                # Material-matched dark red outline at top & bottom silhouette edges
                top_edge = (x, y - 1) not in surface or surface[(x, y - 1)][0] not in ("top_body", "front_body")
                bot_edge = (x, y + 1) not in surface
                if top_edge or bot_edge:
                    c.set(x, y, col("red", 0))
                    continue

                if kind == "top_body":
                    # Top plane of red strap receives bright top-left light
                    if x == sx1:
                        c.set(x, y, col("red", 5))
                    elif x == sx1 + 1:
                        c.set(x, y, col("red", 4))
                    else:
                        c.set(x, y, col("red", 2))
                else:
                    # Front vertical face of red strap
                    is_crest = (x, y - 1) in surface and surface[(x, y - 1)][0] == "top_body"
                    if is_crest:
                        c.set(x, y, col("red", 5) if x < sx2 else col("red", 3))
                    elif x == sx1:
                        c.set(x, y, col("red", 4) if y < 23 else col("red", 3))
                    elif x == sx1 + 1:
                        c.set(x, y, col("red", 3) if y < 24 else col("red", 2))
                    else:
                        c.set(x, y, col("red", 1))

                # Subtle cast shadow 1px to the right of the strap on the golden body
                if x == sx2 and (x + 1, y) in surface and surface[(x + 1, y)][0] in ("top_body", "front_body"):
                    # Keep silhouette outline dark if on outer edge
                    adj_out = any((x + 1 + ox, y + oy) not in surface for ox, oy in ((1, 0), (0, -1), (0, 1)))
                    if not adj_out:
                        c.set(x + 1, y, col("yellow", 1))

    # 4. Steel buckles across the front of both red straps (y = 20..23)
    buckle_centers = [11, 20]
    for bx in buckle_centers:
        # 5x4 buckle frame (bx-2 .. bx+2, y=20..23)
        # Outer dark steel outline on right/bottom edges
        c.hline(bx - 2, bx + 1, 20, col("steel", 5))
        c.set(bx - 2, 20, col("coolwhite", 5))
        c.set(bx + 2, 20, col("steel", 1))

        for by in (21, 22):
            c.set(bx - 2, by, col("steel", 5) if by == 21 else col("steel", 4))
            c.set(bx - 1, by, col("red", 2))
            c.set(bx, by, col("coolwhite", 5) if by == 21 else col("steel", 4))  # Buckle prong
            c.set(bx + 1, by, col("red", 1))
            c.set(bx + 2, by, col("steel", 0))

        c.set(bx - 2, 23, col("steel", 2))
        c.hline(bx - 1, bx + 1, 23, col("steel", 1))
        c.set(bx + 2, 23, col("steel", 0))
        # Dark red shadow right underneath the buckle on the strap
        c.hline(bx - 1, bx + 1, 24, col("red", 0))

    # Small brass clasp rivet at top center of front panel between straps
    c.rect(15, 17, 16, 18, col("yellow", 5))
    c.hline(15, 16, 19, col("orange", 2))

    return c.img


def draw_wizards_boot_umbrella():
    """
    32x48 px. A silver umbrella lamp opens above a single planted blue boot,
    with a stout brass shaft rising from the cuff and a scalloped canopy
    casting shade over the toe.
    """
    c = Canvas(32, 48)

    # 1. Soft opaque contact shadow under the planted boot
    c.hline(5, 25, 45, col("pavement", 1))
    c.hline(7, 23, 46, col("pavement", 1))
    c.hline(4, 25, 44, col("pavement", 0))
    c.hline(6, 24, 45, col("pavement", 0))
    c.hline(6, 23, 44, col("asphalt", 0))

    # 2. Back half of the blue boot's open 3/4 cuff collar & dark interior (y = 27..31)
    for y in range(27, 32):
        for x in range(11, 24):
            dx = (x - 17.0) / 6.0
            dy = (y - 29.5) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.68:
                    if y == 27 or x == 11 or x == 23:
                        c.set(x, y, col("blue", 0))
                    else:
                        c.set(x, y, col("blue", 5) if x < 18 else col("blue", 4))
                else:
                    # Deep cuff interior opening
                    c.set(x, y, col("navy", 0) if y >= 29 else col("blue", 0))

    # 3. Stout brass shaft rising vertically out of the cuff interior (x = 15..18, y = 19..31)
    for y in range(19, 32):
        c.set(15, y, col("yellow", 0))
        c.set(16, y, col("yellow", 5) if y <= 23 else col("yellow", 4))
        c.set(17, y, col("yellow", 3) if y <= 24 else col("yellow", 2))
        c.set(18, y, col("yellow", 0))

    # Stout brass decorative collar rings along the shaft
    for ry in (22, 26):
        c.set(14, ry, col("yellow", 0))
        c.set(15, ry, col("yellow", 5))
        c.set(16, ry, col("yellow", 4))
        c.set(17, ry, col("yellow", 3))
        c.set(18, ry, col("yellow", 1))
        c.set(19, ry, col("yellow", 0))

    # 4. Planted Blue Wizard's Boot (front folded cuff, ankle, heel, shaded toe, leather sole)
    # Build boot upper mask first (x = 4..24, y = 30..42)
    boot_px = set()
    cuff_px = set()

    # Front folded wizard cuff collar wrapping in front of the shaft base (y = 30..34)
    for y in range(30, 35):
        for x in range(11, 24):
            # Curved 3/4 cuff band dipping down at center-front
            top_lim = 29.8 + 1.2 * (1.0 - ((x - 17.0) / 6.2) ** 2)
            bot_lim = 32.8 + 1.5 * (1.0 - ((x - 16.5) / 6.2) ** 2)
            if top_lim <= y <= bot_lim:
                cuff_px.add((x, y))

    # Boot ankle, heel counter, instep, and plump upturned wizard toe
    for y in range(33, 43):
        for x in range(4, 24):
            in_shape = False
            # Ankle & heel column (x = 13..23, y = 33..42)
            if 33 <= y <= 36 and 13 <= x <= 22:
                in_shape = True
            if 36 <= y <= 42 and 14 <= x <= 23:
                if not (x == 23 and y in (36, 42)):
                    in_shape = True
            # Sloping 3/4 instep & forefoot (x = 7..16, y = 35..42)
            instep_top = 34.8 + max(0.0, (14.0 - x) * 0.22)
            if x >= 8 and instep_top <= y <= 41.8 and x <= 16:
                in_shape = True
            # Plump slightly upturned wizard toe cap (x = 4..10, y = 34..41)
            tdx = (x - 7.2) / 3.4
            tdy = (y - 38.0) / 3.4
            if tdx * tdx + tdy * tdy <= 1.0:
                in_shape = True
            # Subtle upward wizard toe curl tip at (x = 4..6, y = 34..36)
            if x in (5, 6) and y in (34, 35):
                in_shape = True
            if x == 4 and y in (35, 36):
                in_shape = True

            if in_shape:
                boot_px.add((x, y))

    all_blue = boot_px | cuff_px

    # Shade main boot body with clear 3/4 top plane AND canopy cast shade over the toe
    for (x, y) in boot_px:
        # Canopy casts a curved scalloped shade over the forward jutting toe (x <= ~13.8)
        in_canopy_shade = (x + 0.28 * (y - 36.0)) <= 13.8

        # Determine 3/4 top plane vs front/lower side plane
        is_top_plane = (
            (x <= 8 and y <= 37)
            or (8 < x <= 14 and y <= 38)
            or (x > 14 and y <= 36 and x <= 19)
        )

        if in_canopy_shade:
            # Toe under scalloped canopy shade: cool shaded blues with 3-shade 3D volume
            if x in (5, 6, 7) and y in (35, 36):
                rgba = col("blue", 3)  # Soft top-left catch highlight on curled toe ridge
            elif is_top_plane:
                rgba = col("blue", 2)
            elif y <= 40 and x <= 12:
                rgba = col("blue", 1)
            else:
                rgba = col("navy", 1)
        else:
            # Upper ankle & heel illuminated by top-left light + warm lamp overhead
            if x <= 16 and y <= 36:
                rgba = col("blue", 4)
            elif x <= 19 and y <= 39:
                rgba = col("blue", 3)
            elif x <= 21:
                rgba = col("blue", 2)
            else:
                rgba = col("blue", 1)
        c.set(x, y, rgba)

    # Shade front folded cuff collar (sits slightly proud of the ankle)
    for (x, y) in cuff_px:
        is_top_rim = (x, y - 1) not in cuff_px
        is_bot_fold = (x, y + 1) not in cuff_px
        if is_bot_fold:
            c.set(x, y, col("blue", 0))
        elif is_top_rim:
            c.set(x, y, col("blue", 5) if x <= 19 else col("blue", 4))
        else:
            if x <= 15:
                c.set(x, y, col("blue", 4))
            elif x <= 19:
                c.set(x, y, col("blue", 3))
            else:
                c.set(x, y, col("blue", 2))

    # Material-matched dark blue outline around the blue boot silhouette
    for (x, y) in all_blue:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_blue and c.get(nx, ny)[3] == 0:
                c.set(x, y, col("blue", 0))
                break

    # Crisp brass ankle strap & small buckle (y = 35..36)
    c.hline(14, 21, 35, col("darkwood", 2))
    c.set(13, 35, col("darkwood", 0))
    c.set(22, 35, col("darkwood", 0))
    # Brass buckle on front-left of ankle
    c.set(15, 35, col("yellow", 5))
    c.set(16, 35, col("yellow", 3))
    c.set(15, 36, col("yellow", 3))
    c.set(16, 36, col("yellow", 1))

    # Thick dark-wood leather boot sole & stacked heel block (y = 41..44)
    sole_px = set()
    for x in range(5, 16):
        sy = 41 if x == 5 else 42
        sole_px.add((x, sy))
        sole_px.add((x, sy + 1))
    for x in range(16, 18):
        sole_px.add((x, 42))
    for x in range(18, 24):
        for sy in range(42, 45):
            if not (x == 23 and sy == 44):
                sole_px.add((x, sy))

    for (x, y) in sole_px:
        is_edge = any(
            (x + ox, y + oy) not in sole_px and (x + ox, y + oy) not in all_blue
            for ox, oy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge or x in (5, 18, 23) or y == 44:
            c.set(x, y, col("darkwood", 0))
        elif x <= 11:
            c.set(x, y, col("darkwood", 4))
        elif x <= 19:
            c.set(x, y, col("darkwood", 3))
        else:
            c.set(x, y, col("darkwood", 2))

    # 5. Warm glowing umbrella lamp bulb & illuminated under-canopy cavity (y = 16..20)
    for y in range(16, 20):
        for x in range(7, 27):
            if abs(x - 16.5) <= 9.5 and y <= 19:
                c.set(x, y, col("cream", 1) if abs(x - 16.5) > 5.0 else col("cream", 3))

    # Glowing lamp bulb centered right under the canopy's central scalloped arch
    c.rect(14, 17, 19, 19, col("orange", 4))
    c.rect(15, 17, 18, 19, col("yellow", 4))
    c.rect(15, 18, 17, 19, col("yellow", 5))
    c.hline(15, 18, 20, col("orange", 3))
    c.set(14, 19, col("orange", 2))
    c.set(19, 19, col("orange", 2))

    # 6. 3/4 Top-Down Scalloped Silver Canopy (x = 3..30, y = 4..20)
    # 5 ribbed panels with pointed rib tips at x = [3, 8, 13, 20, 25, 30]
    ribs = [(3, 15), (8, 18), (13, 20), (20, 20), (25, 18), (30, 15)]
    canopy_px = {}

    for p_idx in range(5):
        xL, yL = ribs[p_idx]
        xR, yR = ribs[p_idx + 1]
        for x in range(xL, xR + 1):
            # Upper dome curve (3/4 top plane)
            nx = (x - 16.5) / 13.8
            if abs(nx) > 1.0:
                continue
            y_top = int(round(15.3 - 11.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))

            # Front scalloped rim curve arching upward between rib tips
            t = (x - xL) / float(xR - xL)
            y_linear = yL + t * (yR - yL)
            arch_lift = (2.6 if p_idx == 2 else 2.0) * math.sin(math.pi * t)
            y_bot = int(round(y_linear - arch_lift))

            for y in range(y_top, y_bot + 1):
                canopy_px[(x, y)] = p_idx

    # Shade the 5 silver canopy panels (broad 3/4 dome lit from top-left)
    for (x, y), p_idx in canopy_px.items():
        # Specular metallic silver gradient across panels 0..4
        ny = (y - 4.0) / 16.0
        if p_idx == 0:
            rgba = col("coolwhite", 4) if ny < 0.55 else col("steel", 5)
        elif p_idx == 1:
            if 6 <= y <= 11 and 9 <= x <= 12:
                rgba = col("coolwhite", 5)
            elif ny < 0.65:
                rgba = col("steel", 6)
            else:
                rgba = col("steel", 5)
        elif p_idx == 2:
            if y <= 8 and x <= 16:
                rgba = col("coolwhite", 5)
            elif x <= 16 and ny < 0.6:
                rgba = col("steel", 5)
            elif ny < 0.72:
                rgba = col("steel", 4)
            else:
                rgba = col("steel", 3)
        elif p_idx == 3:
            rgba = col("steel", 3) if ny < 0.58 else col("steel", 2)
        else:
            rgba = col("steel", 2) if ny < 0.5 else col("steel", 1)
        c.set(x, y, rgba)

    # Draw curved silver umbrella ribs from apex (16.5, 4) to interior rib tips
    for rx_end, ry_end in ribs[1:-1]:
        steps = 20
        for s in range(1, steps):
            t = s / float(steps)
            # Slight outward dome bow on each rib
            rx = int(round(16.5 + (rx_end - 16.5) * (t ** 0.88)))
            ry = int(round(4.0 + (ry_end - 4.0) * t))
            if (rx, ry) in canopy_px:
                c.set(rx, ry, col("steel", 2) if rx < 17 else col("steel", 1))
                if rx < 16 and (rx + 1, ry) in canopy_px:
                    c.set(rx + 1, ry, col("coolwhite", 5))

    # Material-matched dark steel outline on canopy dome & scalloped front edge
    for (x, y) in canopy_px:
        is_top_or_side = (
            (x - 1, y) not in canopy_px
            or (x + 1, y) not in canopy_px
            or (x, y - 1) not in canopy_px
        )
        is_front_scallop = (x, y + 1) not in canopy_px
        if is_top_or_side or is_front_scallop:
            c.set(x, y, col("steel", 0))

    # Tiny silver rib tip beads at the 6 scallop points
    for rx_tip, ry_tip in ribs:
        c.set(rx_tip, ry_tip, col("steel", 0))
        if (rx_tip, ry_tip - 1) in canopy_px:
            c.set(rx_tip, ry_tip - 1, col("steel", 5) if rx_tip < 20 else col("steel", 3))

    # 7. Brass finial spire & cap atop the umbrella canopy (x = 15..18, y = 1..4)
    c.hline(16, 17, 1, col("yellow", 0))
    c.set(15, 2, col("yellow", 0))
    c.set(16, 2, col("yellow", 5))
    c.set(17, 2, col("yellow", 3))
    c.set(18, 2, col("yellow", 0))
    c.set(15, 3, col("yellow", 0))
    c.set(16, 3, col("yellow", 4))
    c.set(17, 3, col("yellow", 2))
    c.set(18, 3, col("yellow", 0))
    c.hline(15, 18, 4, col("yellow", 1))
    c.set(16, 4, col("yellow", 4))

    return c.img


def draw_ribbon_page_fountain():
    """
    32x32 px. A thick turquoise ribbon of water curls from the spout of a
    closed stone book into a shallow rectangular basin, with the book's
    gold-edged pages facing forward.
    """
    c = Canvas(32, 32)

    # 1. Soft opaque contact shadow under the rectangular stone basin
    c.hline(3, 28, 30, col("pavement", 1))
    c.hline(2, 29, 29, col("pavement", 1))
    c.hline(3, 28, 29, col("pavement", 0))
    c.hline(4, 27, 28, col("ink", 0))

    # 2. Shallow Rectangular Stone Basin in strict 3/4 top-down view (x = 2..29, y = 15..28)
    # Outer basin silhouette with 1px chamfered corners
    basin_top = set()
    for y in range(15, 25):
        for x in range(2, 30):
            if (x in (2, 29)) and (y in (15, 24)):
                continue
            basin_top.add((x, y))

    for (x, y) in basin_top:
        if x < 16:
            c.set(x, y, col("stone", 5) if y <= 17 or y == 23 else col("stone", 4))
        else:
            c.set(x, y, col("stone", 4) if y == 23 else col("stone", 3))

    # Top-left bright bevel highlight on the stone rim
    c.hline(3, 18, 23, col("stone", 5))
    c.hline(4, 12, 23, col("stone", 6))
    c.vline(3, 16, 23, col("stone", 5))

    # Inner rectangular basin opening (x = 5..26, y = 16..22)
    # Visible rear inner stone wall above water level (y = 16..17)
    c.rect(5, 16, 26, 17, col("stone", 1))
    c.hline(6, 15, 17, col("stone", 2))
    # Inner side shadow step at x = 5 and x = 26
    c.vline(5, 16, 22, col("stone", 1))
    c.vline(26, 16, 22, col("stone", 2))

    # Turquoise water pool inside the shallow basin (x = 6..25, y = 18..22)
    for y in range(18, 23):
        for x in range(6, 26):
            if y == 18 or x == 6:
                c.set(x, y, col("teal", 1))
            elif y == 19 or x >= 24:
                c.set(x, y, col("teal", 2))
            else:
                c.set(x, y, col("teal", 3))

    # Subtle water surface glints in the basin corners
    c.hline(7, 10, 20, col("teal", 4))
    c.hline(21, 24, 21, col("teal", 4))
    c.hline(8, 12, 22, col("teal", 4))

    # Inner basin outline crease
    c.hline(5, 26, 16, col("stone", 0))

    # Front vertical carved stone wall of the shallow basin (x = 2..29, y = 24..28)
    for y in range(25, 28):
        for x in range(3, 29):
            if x <= 10:
                rgba = col("stone", 4) if y == 25 else col("stone", 3)
            elif x <= 20:
                rgba = col("stone", 3) if y == 25 else col("stone", 2)
            else:
                rgba = col("stone", 2) if y == 25 else col("stone", 1)
            c.set(x, y, rgba)

    # Carved masonry block joints on basin front face & rim
    for jx in (9, 16, 23):
        c.vline(jx, 25, 27, col("stone", 1))
    c.set(8, 23, col("stone", 3))
    c.set(22, 23, col("stone", 2))

    # Dark stone outline around the rectangular basin
    c.hline(3, 28, 15, col("stone", 0))
    c.hline(3, 28, 28, col("stone", 0))
    c.vline(2, 16, 27, col("stone", 0))
    c.vline(29, 16, 27, col("stone", 0))
    c.set(3, 24, col("stone", 2))
    c.hline(4, 27, 24, col("stone", 1))
    c.set(28, 24, col("stone", 1))

    # 3. Closed Stone Book resting on the rear edge of the basin (x = 5..26, y = 2..16)
    # Bottom stone cover lip (x = 5..26, y = 15..16)
    c.hline(5, 26, 16, col("stone", 0))
    for x in range(5, 27):
        if x in (5, 26):
            c.set(x, 15, col("stone", 0))
        elif x <= 13:
            c.set(x, 15, col("stone", 4))
        elif x <= 20:
            c.set(x, 15, col("stone", 3))
        else:
            c.set(x, 15, col("stone", 2))

    # Side stone cover cheeks / clasps flanking the book block (y = 10..14)
    for y in range(10, 15):
        c.set(5, y, col("stone", 0))
        c.set(6, y, col("stone", 3) if y >= 12 else col("stone", 1))
        c.set(25, y, col("stone", 2) if y >= 12 else col("stone", 1))
        c.set(26, y, col("stone", 0))

    # Gold-edged pages facing forward (x = 7..24, y = 11..14)
    for y in range(11, 15):
        for x in range(7, 25):
            if y == 11:
                # Subtle overhang shadow directly beneath the top stone cover
                rgba = col("yellow", 2) if x <= 15 else col("yellow", 1)
            elif y == 12:
                # Gleaming upper-mid gold edge
                if x <= 11:
                    rgba = col("yellow", 5)
                elif x <= 19:
                    rgba = col("yellow", 4)
                else:
                    rgba = col("yellow", 3)
            elif y == 13:
                # Fine horizontal page-striation texture
                even = (x % 2 == 0)
                if x <= 12:
                    rgba = col("yellow", 4) if even else col("yellow", 5)
                elif x <= 19:
                    rgba = col("yellow", 3) if even else col("yellow", 4)
                else:
                    rgba = col("yellow", 2) if even else col("yellow", 3)
            else:
                # Lower page block edge meeting bottom stone cover
                if x <= 12:
                    rgba = col("yellow", 3)
                elif x <= 19:
                    rgba = col("yellow", 2)
                else:
                    rgba = col("yellow", 1)
            c.set(x, y, rgba)

    # Top Stone Cover (3/4 top plane, x = 5..26, y = 2..10 -> 9px tall!)
    for y in range(2, 11):
        x1 = 6 if y == 2 else 5
        x2 = 25 if y == 2 else 26
        for x in range(x1, x2 + 1):
            # Dark stone outline on back spine and left/right edges
            if y == 2 or x == x1 or x == x2:
                c.set(x, y, col("stone", 0))
            elif y == 3:
                # Raised rounded spine highlight along back of closed book
                c.set(x, y, col("stone", 6) if x <= 16 else col("stone", 5))
            elif y == 9:
                # Front bevel edge of top stone cover
                c.set(x, y, col("stone", 6) if x <= 13 else (col("stone", 5) if x <= 20 else col("stone", 4)))
            elif y == 10:
                # Front thickness underside of top stone cover above the gold pages
                c.set(x, y, col("stone", 0) if x >= 19 else col("stone", 1))
            else:
                # Broad 3/4 top cover surface (y = 4..8)
                if x <= 12:
                    c.set(x, y, col("stone", 5))
                elif x <= 20:
                    c.set(x, y, col("stone", 4))
                else:
                    c.set(x, y, col("stone", 3))

    # Carved inset border & fountain glyph on the 3/4 top stone cover (x = 9..22, y = 4..7)
    c.hline(9, 22, 4, col("stone", 2))
    c.hline(9, 22, 7, col("stone", 5))
    c.vline(9, 4, 7, col("stone", 2))
    c.vline(22, 4, 7, col("stone", 5))
    # Central carved turquoise-inlaid rune / droplet emblem on book cover
    c.hline(14, 17, 5, col("teal", 2))
    c.hline(15, 16, 6, col("teal", 4))

    # Carved U-shaped stone spout mounted at front-center of the book (x = 13..18, y = 10..15)
    # Leaves x = 7..12 (left) and x = 19..24 (right) of gold-edged pages wide open!
    for y in range(10, 15):
        c.set(13, y, col("stone", 5) if y <= 12 else col("stone", 4))
        c.set(18, y, col("stone", 2) if y <= 12 else col("stone", 1))
    c.set(12, 11, col("yellow", 1))  # Subtle shadow of spout on adjacent gold pages
    c.set(19, 12, col("yellow", 1))
    c.set(19, 13, col("yellow", 1))
    c.hline(13, 18, 15, col("stone", 1))
    c.hline(14, 17, 10, col("stone", 2))

    # 4. Frothy splash & concentric ripple ring in the basin pool around landing zone
    c.hline(12, 20, 22, col("teal", 4))
    c.hline(11, 13, 21, col("teal", 5))
    c.hline(19, 21, 21, col("teal", 5))
    c.set(10, 21, col("teal", 4))
    c.set(22, 21, col("teal", 4))
    c.set(14, 22, col("teal", 5))
    c.set(18, 22, col("teal", 5))
    c.hline(15, 17, 22, col("coolwhite", 5))

    # 5. Thick Turquoise Ribbon of Water curling from the spout into the basin
    # Piecewise smooth S-curl centerline from spout (15.5, 11.8) -> left curl (10.3, 16.0)
    # -> right curl (20.4, 19.1) -> basin splash entry (16.0, 21.3)
    ctrl = [
        (15.5, 11.6),
        (15.2, 12.6),
        (13.2, 14.2),
        (10.4, 15.8),
        (11.4, 17.0),
        (15.8, 17.9),
        (20.2, 19.0),
        (19.4, 20.3),
        (16.2, 21.4),
    ]

    def catmull_rom(p0, p1, p2, p3, t):
        t2 = t * t
        t3 = t2 * t
        x = 0.5 * (
            (2.0 * p1[0])
            + (-p0[0] + p2[0]) * t
            + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
            + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
        )
        y = 0.5 * (
            (2.0 * p1[1])
            + (-p0[1] + p2[1]) * t
            + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
            + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
        )
        return (x, y)

    samples = []
    padded = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(len(ctrl) - 1):
        for step in range(16):
            t = step / 16.0
            samples.append(catmull_rom(padded[i], padded[i + 1], padded[i + 2], padded[i + 3], t))
    samples.append(ctrl[-1])

    # Collect ribbon pixels with cross-sectional offset for flat-band ribbon shading
    ribbon_core = {}
    for idx, (sx, sy) in enumerate(samples):
        prog = idx / float(len(samples) - 1)
        # Wide flat ribbon profile (rx ~ 1.85, ry ~ 1.30)
        rx = 1.65 if prog < 0.12 else 1.95
        ry = 1.25 if prog < 0.12 else 1.38
        x_min = int(math.floor(sx - rx - 1))
        x_max = int(math.ceil(sx + rx + 1))
        y_min = int(math.floor(sy - ry - 1))
        y_max = int(math.ceil(sy + ry + 1))
        for py in range(y_min, y_max + 1):
            if py < 11 or py > 22:
                continue
            for px in range(x_min, x_max + 1):
                # Keep upper spout start neatly inside spout walls (x = 14..17 for y <= 12)
                if py <= 12 and not (14 <= px <= 17):
                    continue
                if py == 13 and not (12 <= px <= 17):
                    continue
                ndx = (px - sx) / rx
                ndy = (py - sy) / ry
                dist2 = ndx * ndx + ndy * ndy
                if dist2 <= 1.0:
                    # Signed top-left lighting offset across the ribbon thickness
                    lit = -0.45 * ndx - 0.75 * ndy
                    prev = ribbon_core.get((px, py))
                    # Later samples (closer to front sweep/curl) take subtle priority at bends
                    if prev is None or prog > prev[0] + 0.25 or lit > prev[1]:
                        ribbon_core[(px, py)] = (prog, lit)

    # First draw 1px dark teal outline around the ribbon (except where it merges into pool at y=22)
    outline_px = set()
    for (px, py) in ribbon_core:
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) not in ribbon_core:
                if ny <= 11 or ny >= 22:
                    continue
                # Don't overwrite the stone spout's outer left/right cheeks at y=11..13
                if ny <= 13 and nx in (13, 18):
                    continue
                outline_px.add((nx, ny))

    for (ox, oy) in outline_px:
        c.set(ox, oy, col("teal", 0))

    # Paint the thick curling turquoise ribbon with 5 shades + coolwhite specular edge
    for (px, py), (prog, lit) in ribbon_core.items():
        top_exposed = (px, py - 1) not in ribbon_core
        left_exposed = (px - 1, py) not in ribbon_core
        if (top_exposed and left_exposed and py >= 14) or lit > 0.58:
            rgba = col("coolwhite", 5) if (px + py) % 3 == 0 else col("teal", 5)
        elif top_exposed or lit > 0.22:
            rgba = col("teal", 5) if lit > 0.38 else col("teal", 4)
        elif lit > -0.25:
            rgba = col("teal", 4) if prog < 0.65 else col("teal", 3)
        elif lit > -0.58:
            rgba = col("teal", 3)
        else:
            rgba = col("teal", 2)
        c.set(px, py, rgba)

    # Extra crisp ribbon fold highlight & splash foam accents so the S-curl pops at 1x
    c.set(15, 11, col("teal", 5))
    c.set(16, 11, col("teal", 4))
    c.set(15, 12, col("coolwhite", 5))
    c.set(10, 15, col("coolwhite", 5))
    c.set(11, 15, col("teal", 5))
    c.set(14, 17, col("coolwhite", 5))
    c.set(17, 18, col("teal", 5))
    c.set(20, 18, col("coolwhite", 5))
    c.set(16, 21, col("coolwhite", 5))
    c.set(17, 21, col("teal", 5))

    return c.img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sunrise-travel-case", (32, 32), draw_sunrise_travel_case()),
        ("fa-wizards-boot-umbrella", (32, 48), draw_wizards_boot_umbrella()),
        ("fa-ribbon-page-fountain", (32, 32), draw_ribbon_page_fountain()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()