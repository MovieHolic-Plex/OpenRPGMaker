import math
import os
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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def draw_pea_pod(buf, mask_fn, x0, y0, x1, y1, radius, light_bias=0.0, split=False):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 0.1:
        return
    ux = dx / length
    uy = dy / length
    nx = -uy
    ny = ux

    fol = RAMPS["foliage"]
    xmin = max(0, int(math.floor(min(x0, x1) - radius - 2)))
    xmax = min(31, int(math.ceil(max(x0, x1) + radius + 2)))
    ymin = max(0, int(math.floor(min(y0, y1) - radius - 2)))
    ymax = min(31, int(math.ceil(max(y0, y1) + radius + 2)))

    bumps = (0.24, 0.50, 0.76)

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            if not mask_fn(x, y):
                continue
            px = x - x0
            py = y - y0
            proj = px * ux + py * uy
            s = max(0.0, min(1.0, proj / length))
            cx = x0 + ux * (s * length)
            cy = y0 + uy * (s * length)

            # Slight organic pod fullness without creating curved bands
            bow = 0.25 * math.sin(math.pi * s)
            cx += nx * bow
            cy += ny * bow

            ddx = x - cx
            ddy = y - cy
            dist = math.hypot(ddx, ddy)
            d_perp = ddx * nx + ddy * ny

            # Tapered tips + subtle 3-pea segmented bulges
            if s < 0.16:
                taper = 0.45 + 0.55 * (s / 0.16)
            elif s > 0.84:
                taper = 0.45 + 0.55 * ((1.0 - s) / 0.16)
            else:
                taper = 1.0

            bulge = 0.22 * math.sin(3.0 * math.pi * min(1.0, max(0.0, (s - 0.1) / 0.8))) ** 2
            w = radius * taper + bulge * taper

            if dist <= w:
                if split and 0.18 <= s <= 0.82 and abs(d_perp) <= 0.95:
                    # Dark split trough to cradle round peas
                    buf[y][x] = fol[1] if d_perp < 0 else fol[0]
                    continue

                # Cross-sectional normal + individual internal pea bump lighting
                inv_w = 1.0 / max(0.6, w)
                snx = ddx * inv_w
                sny = ddy * inv_w
                cross_lit = -(snx * 0.72 + sny * 0.69)

                bump_boost = 0.0
                for bs in bumps:
                    bx = x0 + ux * (bs * length) + nx * (0.25 * math.sin(math.pi * bs)) - 0.45
                    by = y0 + uy * (bs * length) + ny * (0.25 * math.sin(math.pi * bs)) - 0.45
                    bdist = math.hypot(x - bx, y - by)
                    if bdist < 1.55:
                        bump_boost = max(bump_boost, (1.55 - bdist) * 0.28)

                lit = cross_lit * 0.65 + bump_boost + light_bias
                if lit < -0.34:
                    col = fol[1]
                elif lit < -0.06:
                    col = fol[2]
                elif lit < 0.24:
                    col = fol[3]
                elif lit < 0.56:
                    col = fol[4]
                elif lit < 0.84:
                    col = fol[5]
                else:
                    col = fol[6]
                buf[y][x] = col
            elif dist <= w + 0.88:
                # Subtle dark seam separating overlapping pods
                side_dot = ddx * 0.7 + ddy * 0.7
                seam_col = fol[0] if side_dot > 0.15 else fol[1]
                if buf[y][x] is None or side_dot > 0.15:
                    buf[y][x] = seam_col


def draw_yellow_pea(px, x, y, shade_shift=0, plump=False):
    yel = RAMPS["yellow"]
    fol = RAMPS["foliage"]

    def y_idx(i):
        return yel[max(0, min(len(yel) - 1, i + shade_shift))]

    # Nestle shadow pocket on bottom-right
    shadow_pts = [(x + 2, y + 1), (x + 1, y + 2)]
    if plump:
        shadow_pts.append((x + 2, y + 2))
    for sx, sy in shadow_pts:
        if 0 <= sx < 32 and 0 <= sy < 32 and px[sx, sy][3] == 255:
            px[sx, sy] = fol[0]

    # Crisp 2x2 shaded round sphere
    px[x, y] = y_idx(5)
    px[x + 1, y] = y_idx(4)
    px[x, y + 1] = y_idx(3)
    px[x + 1, y + 1] = y_idx(2)

    if plump:
        # Extra half-pixel roundness on upper/left rim
        if 0 <= x - 1 < 32 and px[x - 1, y + 1][3] == 255:
            px[x, y] = y_idx(5)
            px[x, y + 1] = y_idx(4)
            px[x + 1, y + 1] = y_idx(2)
            if 0 <= y + 2 < 32 and px[x, y + 2][3] == 255:
                px[x, y + 2] = y_idx(1)


def generate_sprite():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    brick = RAMPS["brick"]
    fol = RAMPS["foliage"]
    asphalt = RAMPS["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow under the basket (shifted slightly bottom-right)
    for y in range(20, 31):
        for x in range(3, 30):
            dx = (x - 16.2) / 11.4
            dy = (y - 24.4) / 5.4
            d2 = dx * dx + dy * dy
            if d2 <= 0.78:
                px[x, y] = asphalt[0]
            elif d2 <= 1.0:
                px[x, y] = asphalt[1]

    # Precompute basket body mask (tapered round woven bowl from rim plane to base plane)
    body_mask = [[False] * 32 for _ in range(32)]
    for step in range(45):
        t = step / 44.0
        t_curve = t ** 1.12
        cy_t = 13.6 + t * (22.7 - 13.6)
        rx_t = 13.4 - t_curve * (13.4 - 10.4)
        ry_t = 6.7 - t_curve * (6.7 - 5.6)
        for y in range(13, 30):
            for x in range(2, 30):
                val = ((x - cx) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2
                if val <= 1.0:
                    body_mask[y][x] = True

    # Precompute braided rim mask (outer minus inner opening ellipse)
    rim_outer = [[False] * 32 for _ in range(32)]
    rim_inner = [[False] * 32 for _ in range(32)]
    rim_mask = [[False] * 32 for _ in range(32)]
    for y in range(6, 22):
        for x in range(1, 31):
            do2 = ((x - cx) / 13.75) ** 2 + ((y - 13.5) / 6.9) ** 2
            di2 = ((x - cx) / 11.55) ** 2 + ((y - 13.7) / 5.2) ** 2
            if do2 <= 1.0:
                rim_outer[y][x] = True
            if di2 <= 1.0:
                rim_inner[y][x] = True
            if do2 <= 1.0 and di2 > 1.0:
                rim_mask[y][x] = True

    def rim_pixel_color(x, y):
        # Diagonal cord-wrap texture along the red-dyed woven rim
        nx_norm = (x - cx) / 13.75
        ny_norm = (y - 13.5) / 6.9
        # Check outer edge of rim
        is_outer = False
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if not (0 <= ox < 32 and 0 <= oy < 32) or not (rim_outer[oy][ox] or body_mask[oy][ox]):
                is_outer = True
                break
        if is_outer:
            return brick[0] if (nx_norm > 0.25 or ny_norm > 0.5) else brick[1]

        # Lower seam between rolled rim and plain woven sides
        if y > 14 and y + 1 < 32 and not rim_mask[y + 1][x] and body_mask[y + 1][x]:
            return brick[1] if nx_norm >= 0 else brick[2]

        twist = (x + y) % 3
        if nx_norm < -0.35:
            base = 5 if ny_norm < 0.3 else 4
        elif nx_norm < 0.2:
            base = 4
        else:
            base = 3 if ny_norm < 0.2 else 2

        if twist == 0:
            shade = min(6, base + 1)
        elif twist == 2:
            shade = max(1, base - 1)
        else:
            shade = base
        return brick[shade]

    # 2. Back half of rim (y <= 13)
    for y in range(6, 14):
        for x in range(1, 31):
            if rim_mask[y][x]:
                px[x, y] = rim_pixel_color(x, y)

    # 3. Plain woven basket sides (no bands, staggered curved wicker courses)
    for y in range(13, 30):
        for x in range(2, 30):
            if not body_mask[y][x] or rim_mask[y][x] or rim_inner[y][x]:
                continue

            # Check if silhouette outline of basket body
            is_edge = False
            for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= ox < 32 and 0 <= oy < 32) or not (body_mask[oy][ox] or rim_outer[oy][ox]):
                    is_edge = True
                    break

            nx_norm = (x - cx) / 13.4
            if is_edge:
                px[x, y] = cedar[0] if (nx_norm < -0.15 and y < 26) else wood[0]
                continue

            # Front rim curve reference for curved horizontal weave rows
            u = max(-0.999, min(0.999, (x - cx) / 13.5))
            y_rim_ref = 13.5 + 6.8 * math.sqrt(1.0 - u * u)
            u_bot = max(-0.999, min(0.999, (x - cx) / 10.6))
            y_bot_ref = 22.7 + 5.6 * math.sqrt(1.0 - u_bot * u_bot)

            depth = max(0.0, y - y_rim_ref)
            course = int(math.floor(depth / 2.0))
            in_course = int(round(depth)) % 2
            stitch = (x + (course % 2) * 2) % 4

            if nx_norm < -0.45:
                base = 5
            elif nx_norm < 0.05:
                base = 4
            elif nx_norm < 0.45:
                base = 3
            else:
                base = 2

            shade = base
            if depth < 1.25:
                # Subtle cast shadow directly under rolled rim
                shade -= 2
            elif y > y_bot_ref - 1.6:
                shade -= 1

            if stitch == 3:
                shade -= 1
            elif in_course == 0 and stitch in (0, 1) and depth >= 1.25:
                shade += 1
            elif in_course == 1 and stitch == 2:
                shade -= 1

            if shade <= 0:
                px[x, y] = wood[1]
            else:
                px[x, y] = cedar[min(6, shade)]

    # 4. Heaped green pea pods mound inside the basket
    pod_buf = [[None] * 32 for _ in range(32)]

    def inside_mound_clip(x, y):
        if x < 4 or x > 27 or y < 2:
            return False
        if y > 13:
            # Stay within basket opening behind front rim
            d2 = ((x - cx) / 12.1) ** 2 + ((y - 13.6) / 5.7) ** 2
            return d2 <= 1.0
        return True

    # Under-fill deep interior crevices so no holes appear between piled pods
    for y in range(5, 19):
        for x in range(5, 27):
            if not inside_mound_clip(x, y):
                continue
            d_dome = ((x - cx) / 10.6) ** 2 + ((y - 12.2) / 6.8) ** 2
            if d_dome <= 1.0:
                pod_buf[y][x] = fol[1] if x < 16 else fol[0]

    # Layered individual plump green pea pods at varied angles
    pods = [
        # Crown / back pods forming bumpy top silhouette
        (10.5, 6.2, 16.5, 4.3, 1.85, 0.24, False),
        (15.0, 4.5, 21.3, 6.8, 1.85, 0.04, False),
        (6.2, 9.6, 11.4, 6.2, 1.80, 0.24, False),
        (20.4, 6.8, 25.2, 10.4, 1.80, -0.16, False),
        (4.9, 12.6, 8.8, 8.8, 1.72, 0.18, False),
        (23.2, 9.4, 26.6, 13.0, 1.72, -0.24, False),
        # Upper-mid layer
        (8.4, 9.4, 14.8, 7.2, 1.85, 0.22, False),
        (14.2, 7.5, 20.2, 10.2, 1.85, 0.04, False),
        (18.8, 8.3, 24.4, 11.8, 1.80, -0.14, False),
        (5.5, 13.4, 11.2, 10.4, 1.85, 0.18, False),
        # Mid-front layer (including one diagonal split pod on upper-left slope)
        (12.4, 10.2, 18.5, 13.2, 1.90, 0.08, False),
        (18.5, 14.2, 24.6, 11.5, 1.85, -0.12, False),
        (8.4, 11.6, 14.6, 15.6, 2.10, 0.18, True),
        (14.5, 15.8, 20.8, 12.8, 1.85, -0.02, False),
        # Foreground tucked pods behind rim
        (5.8, 14.8, 11.8, 17.6, 1.80, 0.08, False),
        (19.0, 17.5, 25.0, 14.5, 1.80, -0.18, False),
        (11.8, 17.8, 18.2, 15.8, 1.82, -0.04, False),
    ]

    for x0, y0, x1, y1, r, bias, is_split in pods:
        draw_pea_pod(pod_buf, inside_mound_clip, x0, y0, x1, y1, r, bias, split=is_split)

    # Remove any single-pixel burrs on the pod dome
    for y in range(2, 20):
        for x in range(3, 29):
            if pod_buf[y][x] is not None:
                nbrs = sum(
                    1
                    for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if 0 <= ox < 32 and 0 <= oy < 32 and pod_buf[oy][ox] is not None
                )
                if nbrs <= 1:
                    pod_buf[y][x] = None

    # Composite pod heap onto image
    for y in range(2, 21):
        for x in range(3, 29):
            if pod_buf[y][x] is not None:
                px[x, y] = pod_buf[y][x]

    # 5. Front half of braided red-dyed rim (y >= 14)
    for y in range(14, 22):
        for x in range(1, 31):
            if rim_mask[y][x]:
                px[x, y] = rim_pixel_color(x, y)

    # 6. Two small foreground pods resting naturally across the side-front rim lips
    overhang_buf = [[None] * 32 for _ in range(32)]

    def overhang_clip(x, y):
        return 3 <= x <= 28 and 12 <= y <= 19 and rim_outer[y][x]

    draw_pea_pod(overhang_buf, overhang_clip, 5.2, 14.4, 9.6, 17.5, 1.62, 0.14, split=False)
    draw_pea_pod(overhang_buf, overhang_clip, 21.8, 17.2, 26.0, 14.2, 1.62, -0.14, split=False)
    for y in range(12, 20):
        for x in range(3, 29):
            if overhang_buf[y][x] is not None:
                px[x, y] = overhang_buf[y][x]

    # Enforce crisp foliage[0] outline on top pod silhouette against transparent background
    top_outline = []
    for y in range(2, 16):
        for x in range(3, 29):
            if pod_buf[y][x] is not None and not rim_mask[y][x]:
                for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= ox < 32 and 0 <= oy < 32) or px[ox, oy][3] == 0:
                        top_outline.append((x, y))
                        break
    for x, y in top_outline:
        px[x, y] = fol[0]

    # 7. Loose round yellow peas scattered on top of the green pods and inside the diagonal split pod
    loose_peas = [
        # Two peas nestled inside the diagonal split pod
        (9, 12, 0, False),
        (12, 14, 0, False),
        # Asymmetric clusters of loose round yellow peas across top of the heap
        (13, 6, 0, True),
        (16, 5, 0, False),
        (16, 8, 0, True),
        (8, 9, 0, False),
        (6, 13, 0, False),
        (17, 11, 0, False),
        (15, 14, 0, True),
        (20, 8, -1, False),
        (22, 11, -1, False),
        (19, 14, -1, False),
    ]
    for lx, ly, shift, is_plump in loose_peas:
        draw_yellow_pea(px, lx, ly, shade_shift=shift, plump=is_plump)

    return img


def validate_sprite(img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"Expected 32x32 RGBA image, got {img.size} {img.mode}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = generate_sprite()
    validate_sprite(sprite)

    out_path = os.path.join(out_dir, "fa-oasis-pigeon-pea-basket.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()