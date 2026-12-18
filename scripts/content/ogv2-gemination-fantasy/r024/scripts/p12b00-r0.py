import sys
import os
import math
import random
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink":["#1a1226","#2b203f","#3d2f52"],
    "concrete":["#3a3452","#544c68","#706a80","#908a94","#b0aaa6","#cdc8ba","#e6e2d0"],
    "pavement":["#2a2640","#403a56","#5a546c","#767084","#948e98","#b2aca8","#cec8bc"],
    "asphalt":["#1c1a2c","#2a2838","#3a3848","#4c4a5a","#615f6e","#787684"],
    "steel":["#1c1c2c","#30303f","#484a58","#646874","#848a92","#a8aeb0","#cdd2d0"],
    "tile":["#1e2440","#2c3858","#3e5070","#546a88","#7088a0","#92a8b8","#b8c8d0"],
    "glass":["#0e1630","#162a4a","#224868","#346a86","#5490a8","#86b8c8","#c4e0e4"],
    "white":["#6e6a84","#9490a4","#b4b0be","#d0ccd4","#e4e0e2","#f2eeea","#fcfaf4"],
    "coolwhite":["#5c6480","#8088a0","#a4acbe","#c4cad6","#dde2e8","#eef2f2"],
    "cream":["#5e4f5c","#857466","#ab9a78","#cdbd92","#e4d6a8","#f2e8c4","#faf3dc"],
    "kinari":["#6e5a6a","#94808a","#b8a49e","#d6c4b4","#ecd6c6","#f6ead8"],
    "stone":["#2b203f","#4a3a52","#6d6363","#928484","#aa9a94","#c4b8ac","#dcd4c4"],
    "flagstone":["#2a2a30","#44443e","#605f52","#7e7c68","#9c9a82","#bab8a0"],
    "wood":["#1e1420","#33202a","#4a2e2c","#633f2e","#7e5536","#9b6f44","#b88c5c"],
    "cedar":["#3b2634","#5a3b38","#7a543e","#9a7048","#b88e5c","#d2ac78","#e6c898"],
    "darkwood":["#140c14","#22141c","#331e22","#462a28","#5c3a30","#744e3c"],
    "floorwood":["#3c1e24","#5c3020","#804818","#a4662c","#c48a48","#dcb070"],
    "rooftile":["#2b203f","#562945","#7a3440","#a04a38","#c67832","#e0a04c","#ecdb95"],
    "brick":["#2e1830","#4a2236","#6b2c2b","#893437","#a8503e","#c47452","#dc9c74"],
    "soil":["#2a1a24","#44282a","#604034","#7e5c44","#9c7a5a","#b89a78"],
    "straw":["#3c3020","#5f5230","#857644","#aa9c5c","#cabe7c","#e4dca4"],
    "foliage":["#0e2024","#163428","#204c2c","#2f6a36","#4b8c3c","#73b83e","#a4d468"],
    "moss":["#232a1c","#3a4526","#566432","#768644","#98a85e","#bcc884"],
    "red":["#3a1030","#641a30","#8e2a30","#b84434","#d86a44","#ee9a6a"],
    "orange":["#4a2028","#783420","#a85420","#d07a2c","#e8a448","#f6cc7c"],
    "yellow":["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"],
    "green":["#0e2a2c","#164838","#247048","#3c9858","#68bc74","#a0dca0"],
    "blue":["#101a40","#1c3068","#2c4c90","#4470b0","#6c98cc","#a0c0e0"],
    "navy":["#0e1030","#181c4c","#262e6c","#3a468c","#5a68a8","#8690c4"],
    "teal":["#0c2a34","#144a50","#20706c","#3c9888","#6cbca0","#a4dcc0"],
    "pink":["#3c1c38","#6a3050","#984c6a","#c47088","#e09aa8","#f4c8cc"],
    "maple":["#2c1024","#4c1428","#701c2c","#942c30","#b44c3c","#d07850"],
    "lawn":["#163428","#2f6a36","#3d7b39","#4b8c3c","#5c9c3d","#73b83e"],
    "earth":["#604034","#7e5c44","#8d6b4f","#9c7a5a","#a98866","#b89a78"],
    "tarmac":["#2a2838","#3a3848","#434151","#4c4a5a","#565464","#615f6e"],
    "lane":["#6f6a7c","#7c7786","#85808d","#8d8894","#969199","#a09ba1"],
    "kawara":["#1b1a33","#2a2c4a","#3b4263","#51597c","#6a7592","#8a94a8","#adb3ba","#d2d2cc"],
    "ibushi":["#1f1c2e","#302e42","#464558","#5f5f70","#7c7d88","#9c9ca0","#bdbcb6","#dcd9cc"],
    "kuro":["#14121f","#201e30","#2f2e42","#414257","#575a6c","#727685","#949aa2","#b9bdbc"],
    "cha":["#24142a","#3d1f30","#5a2e33","#77423a","#95593f","#b47a4c","#d0a068","#e8c890"],
    "midori":["#12222c","#1c3638","#2a4e48","#3d6a5a","#588868","#7ea67e","#a8c49a","#d0dcb8"],
    "aka":["#2b1430","#4a1c34","#6e2a36","#8e3c38","#ac5640","#c87850","#e0a070","#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = set((c[0], c[1], c[2]) for v in PAL.values() for c in v)

def validate_image(img):
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")

def is_in_mitten_top(x, y):
    # Low flat horizontal mitten outline seen from above (wide rounded body, thumb sticking out below-left)
    # Main wide rounded body: x in [3, 27], y in [5, 16]
    in_body = False
    if 3 <= x <= 27 and 5 <= y <= 16:
        in_body = True
        # Round right tip (finger end of mitten)
        dx_r = max(0, x - 21)
        dy_r = abs(y - 10.5)
        if x > 21 and (dx_r / 6.2)**2 + (dy_r / 5.8)**2 > 1.0:
            in_body = False
        # Slight rounding on left wrist cuff corners
        if x == 3 and (y <= 6 or y >= 15):
            in_body = False
        if x == 4 and (y == 5 or y == 16):
            in_body = False

    # Thumb sticking out to the side (front/bottom-left side, angled outward)
    # Center line from (11, 14) down-right to (16, 19)
    in_thumb = False
    # Project onto segment P0=(11.5, 14.5) to P1=(16.5, 19.0)
    px, py = 11.5, 14.5
    qx, qy = 16.5, 19.0
    vx, vy = qx - px, qy - py
    seg_len2 = vx * vx + vy * vy
    t = ((x - px) * vx + (y - py) * vy) / seg_len2
    t_clamped = max(0.0, min(1.0, t))
    cx = px + t_clamped * vx
    cy = py + t_clamped * vy
    dist = math.hypot(x - cx, y - cy)
    # Thumb width tapers slightly toward rounded tip
    radius = 3.2 - 0.3 * t_clamped
    if dist <= radius and y >= 13:
        in_thumb = True

    # Smooth notch between thumb right edge and palm bottom edge
    if 14 <= x <= 17 and 16 <= y <= 17 and dist <= 3.6:
        in_thumb = True

    return in_body or in_thumb

def draw_mitten_snow_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pix = img.load()

    cw = PAL["coolwhite"]   # 0..5 (dark to light cool snow)
    wh = PAL["white"]       # 0..6 (pure snow highlights)
    tl = PAL["tile"]        # 0..6 (deep cool snow shadow / contact shadow)
    rd = PAL["red"]         # 0..5 (red folded blanket)
    cr = PAL["cream"]       # 0..6 (tassel / trim accents on blanket if needed, or subtle stripe)

    # Bench front extrusion height (3/4 top-down low flat snow bench: ~7 px vertical wall)
    BENCH_HEIGHT = 7

    top_mask = set()
    for y in range(32):
        for x in range(32):
            if is_in_mitten_top(x, y):
                top_mask.add((x, y))

    # Build extruded body mask (top + vertical front face)
    body_mask = set()
    front_mask = set()
    for (x, y) in top_mask:
        body_mask.add((x, y))
        for dy in range(1, BENCH_HEIGHT + 1):
            if y + dy < 32:
                body_mask.add((x, y + dy))

    for (x, y) in body_mask:
        if (x, y) not in top_mask:
            front_mask.add((x, y))

    # 1. Soft opaque contact shadow directly underneath and slightly to bottom-right
    shadow_mask = set()
    for (x, y) in body_mask:
        for sx, sy in ((x, y + 1), (x + 1, y + 1), (x + 1, y + 2), (x, y + 2)):
            if 0 <= sx < 32 and 0 <= sy < 32 and (sx, sy) not in body_mask:
                shadow_mask.add((sx, sy))

    for (x, y) in shadow_mask:
        # Deeper shadow directly under the front overhang, softer outer 1px rim
        if (x, y - 1) in body_mask or (x - 1, y - 1) in body_mask:
            pix[x, y] = tl[1]
        else:
            pix[x, y] = tl[2]

    # Helper to check neighbors in a mask
    def is_outline(x, y, mask):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                return True
        return False

    # 2. Render packed snow front face (depth, packed snow blocks/strata, right-side shading)
    for (x, y) in sorted(front_mask, key=lambda p: (p[1], p[0])):
        # Distance down from top face at this x
        top_y_at_x = max([ty for (tx, ty) in top_mask if tx == x])
        depth_y = y - top_y_at_x  # 1..BENCH_HEIGHT

        if is_outline(x, y, body_mask):
            # Darkest shade of snow ramp for outer outline
            pix[x, y] = cw[0]
            continue

        # Determine horizontal normal / facing direction for 3/4 top-left lighting
        # Left cuff wall faces left (catches some light), thumb left side catches light,
        # notch & right curved end face bottom-right (darker).
        in_notch = (16 <= x <= 20 and y >= 17 and any((x - k, y) not in body_mask for k in range(1, 3)) is False and x >= 17)
        # Check local slope of bottom edge of top_mask
        ty_left = max([ty for (tx, ty) in top_mask if tx == max(3, x - 1)] or [top_y_at_x])
        ty_right = max([ty for (tx, ty) in top_mask if tx == min(27, x + 1)] or [top_y_at_x])
        slope = ty_right - ty_left  # positive: faces left-ish; negative: faces right-ish

        if x >= 23 or (16 <= x <= 18 and top_y_at_x >= 17 and slope < 0):
            # Right-facing rounded curve of mitten or thumb right side -> shaded darker
            base = cw[1] if depth_y >= 4 else cw[2]
        elif slope > 0 or x <= 7:
            # Left-facing angled thumb edge or cuff front-left -> brighter front snow
            base = cw[3] if depth_y <= 3 else cw[2]
        else:
            # Standard front-facing packed snow wall
            if depth_y == 1:
                base = cw[4]  # crisp snow lip highlight just below top bevel
            elif depth_y <= 4:
                base = cw[3]
            elif depth_y <= 5:
                base = cw[2]
            else:
                base = cw[1]  # subtle ambient occlusion near ground snow

        # Add packed-snow brick/compaction texture lines on the front wall
        if (x + y * 2) % 7 == 0 and depth_y in (3, 5) and base == cw[3]:
            base = cw[2]
        if (x * 3 + y) % 11 == 0 and depth_y == 2 and base == cw[3]:
            base = cw[4]

        # Crevice shadow where thumb meets the main palm body (x around 16-17)
        if x == 17 and 17 <= y <= 23:
            base = cw[1]
        elif x == 18 and 17 <= y <= 22:
            base = cw[2]

        pix[x, y] = base

    # 3. Render snow bench top plane (flat wide mitten top, cuff ridge on left, gentle bevel)
    for (x, y) in top_mask:
        out_body = is_outline(x, y, body_mask)
        out_top_bottom = (x, y + 1) not in top_mask
        out_top_right = (x + 1, y) not in top_mask
        out_top_top = (x, y - 1) not in top_mask
        out_top_left = (x - 1, y) not in top_mask

        if out_body and (out_top_top or out_top_left or (out_top_right and (x, y + 1) not in body_mask)):
            # Outer top/side boundary of snow sprite: darkest snow ramp outline
            pix[x, y] = cw[0]
            continue

        # Interior of top plane + front bevel edge where top meets front wall
        if out_top_bottom or out_top_right:
            # Rounded snow bevel separating top plane from front vertical face
            if x >= 23:
                pix[x, y] = cw[3]
            else:
                pix[x, y] = wh[6]  # crisp bright top-front snow rim catchlight
        elif (x, y - 1) not in top_mask or (x - 1, y) not in top_mask:
            # Just inside top-left outline -> bright top-left light source highlight
            pix[x, y] = wh[6]
        else:
            # Flat packed snow seat surface
            pix[x, y] = cw[5]
            # Subtle snow grain / slight depression shading on seat center
            if 8 <= x <= 23 and 8 <= y <= 13:
                if (x + y) % 5 == 0:
                    pix[x, y] = wh[5]
                else:
                    pix[x, y] = cw[5]
            # Slight bright snow drift highlights near top-left
            if y <= 7 and 5 <= x <= 20:
                pix[x, y] = wh[6]

        # Carved snow cuff rib detail at wrist end (left side x = 5..7)
        if x == 6 and 6 <= y <= 15 and not out_body:
            pix[x, y] = cw[3]
        elif x == 7 and 6 <= y <= 15 and not out_body:
            pix[x, y] = wh[6]
        elif x == 5 and 7 <= y <= 14 and (y % 2 == 0):
            pix[x, y] = cw[4]

    # Also carry the carved cuff groove down onto the front face at x = 6..7
    for y in range(16, 16 + BENCH_HEIGHT):
        if (6, y) in front_mask and not is_outline(6, y, body_mask):
            pix[6, y] = cw[1] if y >= 19 else cw[2]
        if (7, y) in front_mask and not is_outline(7, y, body_mask):
            pix[7, y] = cw[3] if y <= 19 else cw[2]

    # 4. Draw red folded blanket lying flat across the mitten bench top (and draping 2px over the back/front edge slightly)
    # Rectangular folded wool blanket placed neatly on the wide palm area of the bench:
    # x in [10, 21], y in [7, 14], with a visible folded layer crease and small fringe/drape on front edge.
    blanket_top = set()
    for y in range(7, 15):
        for x in range(10, 22):
            # Slight organic cloth corner rounding on outer corners
            if (x == 10 and y == 7) or (x == 21 and y == 7):
                continue
            blanket_top.add((x, y))

    # Small front flap where the folded blanket thickness/edge rests near the front snow rim (y=15 at x=18..21, or drape over front at x=18..21)
    # Note: thumb emerges around x=10..16 at y=15..19, while x=17..21 has its front edge at y=16!
    # Let's drape the blanket neatly across the flat seat top (x=10..21, y=7..14) with a 2-layer fold step so it reads clearly as a folded red blanket!

    # Cast a tiny soft shadow of the blanket onto the snow to the right and bottom of the blanket
    for (bx, by) in blanket_top:
        for sx, sy in ((bx + 1, by), (bx, by + 1), (bx + 1, by + 1)):
            if (sx, sy) not in blanket_top and (sx, sy) in top_mask:
                if not is_outline(sx, sy, body_mask):
                    pix[sx, sy] = cw[3]

    for (x, y) in blanket_top:
        # Outline of red blanket using darkest red ramp shade rd[0]
        is_b_out = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in blanket_top:
                is_b_out = True
                break

        if is_b_out:
            # Top/left edges catch a warmer dark outline rd[1], right/bottom outer shadow edge uses darkest rd[0]
            if (x, y - 1) not in blanket_top or (x - 1, y) not in blanket_top:
                pix[x, y] = rd[1]
            else:
                pix[x, y] = rd[0]
        else:
            # Interior of folded blanket: two visible stacked folds!
            # Upper fold covers x in [11..19], y in [8..11]; lower under-fold peeks out at x=20 and y=12..13
            if y == 12:
                # Fold crease shadow line showing stacked layers of cloth
                pix[x, y] = rd[1] if x >= 15 else rd[2]
            elif y == 13:
                # Lower folded layer peeking out underneath
                pix[x, y] = rd[3] if x <= 17 else rd[2]
            elif x == 20:
                # Right side folded thickness shaded
                pix[x, y] = rd[2]
            else:
                # Top layer of folded red blanket, lit from top-left
                if y == 8 and x <= 18:
                    pix[x, y] = rd[4]  # soft warm highlight along top-left fold
                elif x == 11 and y <= 10:
                    pix[x, y] = rd[4]
                else:
                    pix[x, y] = rd[3]

                # Subtle woven wool stripe / plaid texture accent so it reads unmistakably as a cozy blanket
                if x in (13, 18):
                    pix[x, y] = rd[4] if y == 8 else rd[2]
                if y == 10 and 12 <= x <= 19 and x not in (13, 18):
                    pix[x, y] = rd[4]
                if (x in (13, 18)) and y == 10:
                    pix[x, y] = rd[5]  # bright woven intersection highlight

    # Tiny fringe tassels at the left end of the folded blanket (x=9, y=9, 11, 13) resting on the white snow
    for fy in (9, 11, 13):
        pix[9, fy] = rd[1]
        pix[8, fy] = cw[3]  # subtle snow indent next to fringe

    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprite_id = "fa-mitten-shaped-snow-seat"
    img = draw_mitten_snow_seat()

    if img.size != (32, 32):
        raise ValueError(f"Expected 32x32, got {img.size}")
    validate_image(img)

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")

if __name__ == "__main__":
    main()