import sys
import os
import math
import random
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                set_px(img, x, y, col)

def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette color {(r, g, b)} at ({x},{y})")


def draw_pie_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    maple = PAL["maple"]
    white = PAL["white"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oval carrier
    fill_ellipse(img, 15.5, 28.0, 12.2, 2.8, pavement[0])
    fill_ellipse(img, 15.5, 27.6, 10.5, 2.0, ink[0])

    # 2. Deep oval wicker carrier body (tapers slightly towards bottom)
    # Top plane center y = 16.0, bottom center y = 26.5
    for y in range(11, 29):
        for x in range(2, 30):
            # Compute tapered ellipse profile for basket front face + top rim
            if y <= 16:
                rx, ry, cy = 12.6, 5.2, 16.0
                d = ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2
                in_body = d <= 1.0
            else:
                t = (y - 16.0) / 11.5
                if t > 1.15:
                    continue
                rx = 12.6 - 2.2 * min(1.0, t)
                # Bottom curvature
                y_bot = 26.2 + 2.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / rx) ** 2))
                in_body = abs(x - 15.5) <= rx and y <= y_bot

            if not in_body:
                continue

            # Check if on outer boundary of basket
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny <= 16:
                    nd = ((nx - 15.5) / 12.6) ** 2 + ((ny - 16.0) / 5.2) ** 2
                    nin = nd <= 1.0
                else:
                    nt = (ny - 16.0) / 11.5
                    nrx = 12.6 - 2.2 * min(1.0, max(0.0, nt))
                    if abs(nx - 15.5) > nrx or nt > 1.15:
                        nin = False
                    else:
                        ny_bot = 26.2 + 2.2 * math.sqrt(max(0.0, 1.0 - ((nx - 15.5) / nrx) ** 2))
                        nin = ny <= ny_bot
                if not nin:
                    is_edge = True
                    break

            if is_edge:
                set_px(img, x, y, cedar[0])
            else:
                # Wicker weave texture & top-left lighting on front cylinder
                nx_norm = (x - 15.5) / 12.5
                weave = (x + y) % 2
                rib = (y % 3 == 0)
                if nx_norm < -0.45:
                    col = cedar[4] if weave == 0 else cedar[3]
                    if rib:
                        col = cedar[5]
                elif nx_norm < 0.2:
                    col = cedar[3] if weave == 0 else cedar[2]
                    if rib:
                        col = cedar[4]
                elif nx_norm < 0.65:
                    col = cedar[2] if weave == 0 else cedar[1]
                    if rib:
                        col = cedar[3]
                else:
                    col = cedar[1] if weave == 0 else cedar[0]
                if y >= 26:
                    col = cedar[1] if nx_norm < 0 else cedar[0]
                set_px(img, x, y, col)

    # 3. Basket interior dark cavity (top opening oval)
    for y in range(11, 21):
        for x in range(4, 28):
            d_outer = ((x - 15.5) / 12.3) ** 2 + ((y - 15.8) / 4.8) ** 2
            d_inner = ((x - 15.5) / 10.6) ** 2 + ((y - 15.8) / 3.6) ** 2
            if d_inner <= 1.0:
                # Interior cavity shadow before pie
                set_px(img, x, y, cedar[1] if x > 14 else cedar[0])
            elif d_outer <= 1.0:
                # Thick braided wicker rim
                braid = (x + y) % 2
                if y < 15:
                    col = straw[4] if (x < 15 and braid == 0) else cedar[4]
                else:
                    col = straw[5] if (x < 14 and braid == 0) else (cedar[5] if x < 18 else cedar[3])
                # Outer rim outline preservation
                if ((x - 15.5) / 12.3) ** 2 + ((y - 15.8) / 4.8) ** 2 > 0.86:
                    col = cedar[0]
                set_px(img, x, y, col)

    # 4. Domed lattice pie nestled inside carrier opening
    # Pie dome rises from rim level y=16 up to y=10
    for y in range(10, 19):
        for x in range(6, 26):
            # Elliptical dome projection
            dx = (x - 15.5) / 9.4
            dy = (y - 15.0) / 4.2
            # Also clip bottom of visible pie against front inner rim
            d_rim_clip = ((x - 15.5) / 10.4) ** 2 + ((y - 15.6) / 3.5) ** 2
            if y > 15 and d_rim_clip > 1.0:
                continue
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Check pie outline
                if r2 > 0.84 and y <= 15:
                    # Crimped golden pie crust edge
                    crimp = (x % 2 == 0)
                    set_px(img, x, y, orange[1] if x > 18 else (yellow[4] if crimp else orange[3]))
                else:
                    # Lattice strips (diagonal grid) over bubbling berry/cherry filling
                    u = (x + y) % 3
                    v = (x - y) % 3
                    is_lattice = (u == 0) or (v == 0)
                    if is_lattice:
                        # Golden baked pastry lattice shaded top-left to bottom-right
                        light = -dx * 0.6 - dy * 0.5
                        if light > 0.25:
                            col = yellow[5]
                        elif light > -0.05:
                            col = orange[4]
                        elif light > -0.35:
                            col = orange[3]
                        else:
                            col = orange[2]
                        # Crossing highlight
                        if u == 0 and v == 0 and light > 0.0:
                            col = yellow[5]
                        set_px(img, x, y, col)
                    else:
                        # Rich berry filling peeking through gaps
                        set_px(img, x, y, maple[3] if (x + y) % 2 == 0 else maple[1])

    # Pie crust outer dark outline along top arch so it pops cleanly against back rim
    for x in range(7, 25):
        for y in range(9, 15):
            if img.getpixel((x, y))[3] == 255:
                pass
        # Explicit crisp dark crust line along upper dome silhouette
        dx = (x - 15.5) / 9.5
        if abs(dx) <= 1.0:
            y_top = int(round(15.0 - 4.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            set_px(img, x, y_top, orange[0])

    # Re-enforce front inner & outer wicker rim in front of pie (y >= 17)
    for y in range(16, 22):
        for x in range(4, 28):
            if y < 16:
                continue
            d_outer = ((x - 15.5) / 12.4) ** 2 + ((y - 15.8) / 4.9) ** 2
            d_inner = ((x - 15.5) / 10.3) ** 2 + ((y - 15.5) / 3.4) ** 2
            if d_inner > 1.0 and d_outer <= 1.0 and y >= 16:
                braid = (x + y) % 2
                if d_outer > 0.85 or d_inner < 1.18:
                    col = cedar[0]
                elif x < 14:
                    col = straw[5] if braid == 0 else cedar[4]
                elif x < 20:
                    col = cedar[4] if braid == 0 else cedar[3]
                else:
                    col = cedar[2] if braid == 0 else cedar[1]
                set_px(img, x, y, col)

    # 5. Red checked gingham cloth folded over the near rim (front-right/center-right drape)
    # Cloth drapes from inside the near rim (y=17..19) down over the front face (y=19..26), x=12..24
    cloth_mask = set()
    for y in range(17, 27):
        for x in range(11, 25):
            # Angled folded napkin / cloth flap shape with soft triangular point
            left_bound = 12 + (y - 19) * 0.25 if y >= 19 else 12 + (19 - y) * 0.6
            right_bound = 23.5 - (y - 19) * 0.35 if y >= 19 else 23 - (19 - y) * 0.5
            bot_bound = 25.5 - abs(x - 17.5) * 0.38
            top_bound = 16.8 + abs(x - 17.5) * 0.18
            if left_bound <= x <= right_bound and top_bound <= y <= bot_bound:
                cloth_mask.add((x, y))

    for (x, y) in cloth_mask:
        is_border = any((nx, ny) not in cloth_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            set_px(img, x, y, red[0])
        else:
            # 2x2 gingham check pattern (red + cream/white + mid-red intersection)
            cx = (x // 2) % 2
            cy = (y // 2) % 2
            # Fold highlight right over the rim crest (y == 18 or 19)
            on_crest = (y in (18, 19))
            in_shadow = (x > 20 or y > 23)
            if cx == 0 and cy == 0:
                # White check square
                col = white[6] if on_crest else (white[3] if in_shadow else white[5])
            elif cx == 1 and cy == 1:
                # Deep red check square
                col = red[3] if on_crest else (red[1] if in_shadow else red[2])
            else:
                # Gingham woven mid-tone square
                col = red[4] if on_crest else (red[2] if in_shadow else red[3])
            set_px(img, x, y, col)

    # Cast a tiny shadow from cloth onto wicker immediately below/right of cloth
    for (x, y) in list(cloth_mask):
        if (x + 1, y + 1) not in cloth_mask and y >= 20:
            r, g, b, a = img.getpixel((x + 1, y + 1))
            if a == 255 and (r, g, b) != cedar[0][:3]:
                set_px(img, x + 1, y + 1, cedar[0])

    # 6. Thick arching wicker handle spanning left-to-right across the pie (x=4..27, arch apex y=3)
    handle_mask = set()
    for y in range(2, 19):
        for x in range(3, 29):
            # Arch centerline from (5, 16.5) through (15.5, 4.0) to (26, 16.5)
            dx = (x - 15.5) / 10.6
            if abs(dx) <= 1.12:
                val = max(0.0, 1.0 - (dx / 1.04) ** 2)
                y_center = 16.5 - 12.3 * math.sqrt(val)
                # Handle thickness ~3.2 px vertically/radially
                if abs(y - y_center) <= 1.75 and y <= 17:
                    handle_mask.add((x, y))

    for (x, y) in handle_mask:
        is_border = any((nx, ny) not in handle_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            set_px(img, x, y, cedar[0])
        else:
            # Twisted rope/wicker highlight along upper-left of arch
            braid = (x + y) % 2
            if x < 16 and y < 11:
                col = straw[5] if braid == 0 else cedar[5]
            elif x < 21:
                col = cedar[5] if braid == 0 else cedar[4]
            else:
                col = cedar[3] if braid == 0 else cedar[2]
            set_px(img, x, y, col)

    # Handle attachment wraps/bindings on left (x=4..6, y=15..18) and right (x=25..27, y=15..18)
    for bx_start in (4, 25):
        for y in range(15, 19):
            for x in range(bx_start, bx_start + 3):
                if x == bx_start or x == bx_start + 2 or y in (15, 18):
                    set_px(img, x, y, cedar[0])
                else:
                    set_px(img, x, y, straw[4] if bx_start == 4 else cedar[3])

    return img


def draw_tavern_dartboard():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under board base & rear folding support foot
    fill_ellipse(img, 16.5, 28.5, 11.2, 2.5, pavement[0])
    fill_ellipse(img, 18.5, 27.2, 8.5, 2.0, ink[0])

    # 2. Short rear folding wooden foot peeking out behind/right-bottom (since board leans back)
    # Visible sturdy hinged prop foot sticking back to the right-rear (x=22..29, y=20..27)
    foot_pts = [(21, 21), (28, 24), (28, 27), (25, 27), (20, 24)]
    draw = ImageDraw.Draw(img)
    draw.polygon(foot_pts, fill=wood[2], outline=wood[0])
    # Top thickness plane of the folding prop leg catching top-left light
    set_px(img, 23, 22, wood[4])
    set_px(img, 24, 23, wood[4])
    set_px(img, 25, 23, wood[4])
    set_px(img, 26, 24, wood[4])
    set_px(img, 27, 24, wood[3])
    # Little brass/steel hinge pin hint
    set_px(img, 26, 25, wood[1])
    set_px(img, 27, 25, wood[1])

    # Also a small front bottom resting chock / foot pad under the board so it sits stably
    for x in range(10, 21):
        set_px(img, x, 28, wood[0])
        set_px(img, x, 27, wood[2] if x < 16 else wood[1])

    # 3. Thick round cork dartboard leaning back in 3/4 view:
    # Because the thick round board leans back toward the top, we clearly see:
    # - Its thick curved top/side cylindrical rim (wood/cork thickness extruded up-back by ~4 px)
    # - Its slightly foreshortened circular front face tilted upward toward the viewer/ceiling
    # Front face center: (15.0, 16.8), rx = 11.2, ry = 10.2
    # Back face center (extruded up and slightly right/back for 3/4 lean): (15.8, 13.2), rx = 11.2, ry = 10.2

    fcx, fcy = 15.0, 16.8
    bcx, bcy = 15.8, 13.2
    rx, ry = 11.2, 10.2

    # Build thick cylindrical cork/wood body between back ellipse and front ellipse (swept volume)
    body_mask = set()
    steps = 16
    for s in range(steps + 1):
        t = s / steps
        cx = bcx + (fcx - bcx) * t
        cy = bcy + (fcy - bcy) * t
        for y in range(2, 30):
            for x in range(2, 30):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    body_mask.add((x, y))

    front_mask = set()
    for y in range(2, 30):
        for x in range(2, 30):
            if ((x - fcx) / rx) ** 2 + ((y - fcy) / ry) ** 2 <= 1.0:
                front_mask.add((x, y))

    # Paint the thick cork/wood top & side rim plane (visible top arch is ~4px deep = ~25% height!)
    for (x, y) in body_mask:
        if (x, y) in front_mask:
            continue
        is_outer = any((nx, ny) not in body_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer:
            set_px(img, x, y, wood[0])
        else:
            # Cork/wood rim shaded with top-left light and speckled cork grain
            ang = math.atan2(y - 15.0, x - 15.4)
            grain = ((x * 7 + y * 13) % 5 == 0)
            if x < 14 and y < 14:
                col = cedar[5] if not grain else straw[4]
            elif x < 20 and y < 13:
                col = cedar[4] if not grain else cedar[5]
            elif y < 17:
                col = cedar[3] if not grain else cedar[2]
            else:
                col = wood[2] if not grain else wood[1]
            set_px(img, x, y, col)

    # Small metal hanging bracket loop at very top center of thick rim
    for x in range(14, 18):
        set_px(img, x, 2, steel[0])
    set_px(img, 14, 3, steel[0])
    set_px(img, 15, 3, steel[5])
    set_px(img, 16, 3, steel[3])
    set_px(img, 17, 3, steel[0])

    # 4. Front face of the dartboard: outer cork bevel + broad alternating charcoal & cream wedges + red bullseye
    for (x, y) in front_mask:
        is_front_edge = any((nx, ny) not in front_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        dx = (x - fcx) / rx
        dy = (y - fcy) / ry
        r = math.sqrt(dx * dx + dy * dy)

        if is_front_edge:
            # Crisp dark outline separating front face from top thickness plane & background
            # Use wood[0] on outer silhouette, cedar[1]/wood[1] along inner top bevel edge so top plane reads clearly
            if (x, y - 1) in body_mask and (x, y - 1) not in front_mask:
                set_px(img, x, y, wood[1] if x < 17 else wood[0])
            else:
                set_px(img, x, y, wood[0])
            continue

        # Outer cork border ring around the scoring area (0.80 < r <= 1.0)
        if r > 0.80:
            grain = ((x * 3 + y * 5) % 4 == 0)
            if dx + dy < -0.3:
                col = straw[4] if not grain else cedar[4]
            elif dx + dy < 0.4:
                col = cedar[4] if not grain else straw[3]
            else:
                col = cedar[2] if not grain else wood[3]
            set_px(img, x, y, col)
            continue

        # Thin dark wire divider around outer scoring ring
        if 0.75 < r <= 0.80:
            set_px(img, x, y, kuro[1] if dx + dy > 0 else steel[3])
            continue

        # Center bullseye! Red center (inner red bull + outer darker/mid red ring)
        dist_px = math.hypot(x - fcx, (y - fcy) * (rx / ry))
        if dist_px <= 2.3:
            # Bright red center bullseye with top-left highlight pixel
            if x <= fcx and y <= fcy and dist_px <= 1.3:
                col = red[4]
            elif dist_px <= 1.6:
                col = red[3]
            else:
                col = red[1]
            set_px(img, x, y, col)
            continue
        elif dist_px <= 3.2:
            # Crisp steel/charcoal bullseye ring collar
            set_px(img, x, y, steel[4] if (dx + dy < -0.1) else kuro[1])
            continue

        # Broad alternating charcoal (kuro) and cream wedges (8 broad wedges = 45 degrees each!)
        # 8 broad wedges read cleanly and unmistakably at 32x32 without pixel noise
        angle = math.atan2(dy, dx)  # -pi .. pi
        wedge_idx = int(math.floor((angle + math.pi + math.pi / 8.0) / (math.pi / 4.0))) % 8
        is_charcoal = (wedge_idx % 2 == 0)

        # Subtle cork texture + top-left directional lighting across face
        light_val = -dx * 0.55 - dy * 0.55
        speck = ((x * 11 + y * 7) % 7 == 0)

        # Optional subtle treble/outer accent band in red/charcoal/cream or pure classic tavern wedges:
        # Keep broad alternating charcoal and cream wedges super clean, with a subtle double-ring band near rim
        in_ring = (0.60 <= r <= 0.72)

        if is_charcoal:
            if in_ring:
                col = red[2] if light_val < 0 else red[3]
            else:
                if light_val > 0.22:
                    col = kuro[3] if not speck else kuro[2]
                elif light_val > -0.2:
                    col = kuro[2] if not speck else kuro[1]
                else:
                    col = kuro[1]
        else:
            if in_ring:
                col = cedar[3] if light_val < 0 else straw[4]
            else:
                if light_val > 0.22:
                    col = cream[6] if not speck else cream[5]
                elif light_val > -0.2:
                    col = cream[5] if not speck else cream[4]
                else:
                    col = cream[3] if not speck else cream[2]

        set_px(img, x, y, col)

    return img


def draw_plate_caddy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    tile = PAL["tile"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft contact shadow under the low wooden caddy
    for y in range(27, 30):
        for x in range(4, 29):
            if (y == 29 and (x < 6 or x > 26)) or (y == 27 and (x < 5 or x > 27)):
                continue
            set_px(img, x, y, pavement[0] if y == 29 or x in (4, 28) else ink[0])

    # 2. Back wall & side walls upper rim of the low blue wooden caddy (3/4 top-down box)
    # Caddy footprint:
    # Back-top edge: x=6..25, y=13..15
    # Left side wall angles forward-down slightly or straight rectangular 3/4 box:
    # In strict 3/4 RPG orthographic top-down:
    # Back rim top surface: x=5..26, y=14..15
    # Left wall top thickness: x=4..6, y=15..20
    # Right wall top thickness: x=25..27, y=15..20
    # Front solid rail top surface: x=4..27, y=20..21
    # Front solid rail front face: x=4..27, y=22..27

    draw = ImageDraw.Draw(img)

    # Back interior cavity of the caddy (dark navy/blue recess)
    draw.rectangle([5, 14, 26, 22], fill=navy[0], outline=blue[0])
    # Back rail top plane
    for x in range(5, 27):
        set_px(img, x, 13, blue[0])
        set_px(img, x, 14, blue[4] if x < 18 else blue[3])

    # 3. Four broad white platters standing edge-up in depth order (back to front: idx 0, 1, 2, 3)
    # "Four broad white platters stand edge-up in a low blue wooden caddy with their stepped
    # semicircular rims rising above its solid front rail."
    # Back platter rises highest (stepped down or front-to-back stepped in 3/4 perspective:
    # in 3/4 top-down, platters queued from back to front step downward in Y from back (top of canvas) to front!)
    # Let's place 4 broad semicircular platters centered at x=15.5, with Y centers stepping forward:
    # Platter 0 (backmost): cy = 14, rx = 9.5, ry = 9.0  -> top apex y = 5
    # Platter 1:            cy = 16, rx = 9.5, ry = 8.8  -> top apex y = 7
    # Platter 2:            cy = 18, rx = 9.5, ry = 8.6  -> top apex y = 9
    # Platter 3 (frontmost):cy = 20, rx = 9.5, ry = 8.4  -> top apex y = 11
    # Every platter has a thick porcelain edge thickness (2px top rim visible in 3/4 view) + curved front face + inner recessed dish well!

    platters = [
        (15.5, 14.2, 9.2, 9.0),
        (15.5, 16.2, 9.4, 8.7),
        (15.5, 18.2, 9.6, 8.4),
        (15.5, 20.4, 9.8, 8.2),
    ]

    for idx, (pcx, pcy, prx, pry) in enumerate(platters):
        # Collect mask for this semicircular platter above caddy floor (y <= 22)
        p_mask = set()
        # Extrude 1.2px upward for thick porcelain platter top edge
        for y in range(3, 23):
            for x in range(5, 27):
                d_front = ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2
                d_back = ((x - pcx) / prx) ** 2 + ((y - (pcy - 1.2)) / pry) ** 2
                if d_front <= 1.0 or d_back <= 1.0:
                    p_mask.add((x, y))

        for (x, y) in p_mask:
            is_edge = any((nx, ny) not in p_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            r = math.sqrt(dx * dx + dy * dy)

            if is_edge:
                # Outline porcelain with darkest shade of coolwhite/white ramp (white[0] / coolwhite[0])
                # Slight darkest accent between overlapping platters so each stepped rim pops unmistakably!
                set_px(img, x, y, coolwhite[0] if x > 17 else white[0])
            else:
                # Check if pixel is on the top thickness edge of the platter rim
                d_front = dx * dx + dy * dy
                if d_front > 0.88 or y <= pcy - pry + 1.8:
                    # Bright porcelain rim catching top-left light
                    if dx < -0.25:
                        col = white[6]
                    elif dx < 0.35:
                        col = white[5]
                    else:
                        col = coolwhite[4]
                elif 0.52 <= r <= 0.70:
                    # Subtle inner platter lip / bevel groove on the broad porcelain face
                    col = coolwhite[3] if dx < 0 else coolwhite[2]
                else:
                    # Smooth porcelain face shaded from top-left to bottom-right
                    # Also cast slight ambient occlusion shadow near bottom where next platter sits in front
                    if dx < -0.2 and dy < -0.15:
                        col = white[6]
                    elif dx < 0.25 and dy < 0.1:
                        col = white[5]
                    elif dx < 0.55:
                        col = coolwhite[4]
                    else:
                        col = coolwhite[3]

                    # Contact shadow behind the platter in front of this one
                    if idx < 3:
                        next_cy = platters[idx + 1][1] - 1.2
                        next_ry = platters[idx + 1][3]
                        next_rx = platters[idx + 1][2]
                        nd = ((x - pcx) / (next_rx + 0.8)) ** 2 + ((y - next_cy) / (next_ry + 1.0)) ** 2
                        if nd <= 1.08:
                            col = coolwhite[2] if dx < 0 else coolwhite[1]

                set_px(img, x, y, col)

    # 4. Left and right side walls of the blue wooden caddy (wrapping around platter edges)
    # Left side wall: x=3..6, y=14..27 (steps forward from y=14 at back to y=20 at front rail)
    for y in range(14, 28):
        for x in range(3, 7):
            if y < 19 and x == 3:
                continue
            if y == 14 and x in (3, 6):
                continue
            # Outline & top slanted rim of left side cheek
            if x == 3 or (x == 4 and y < 19) or y == 27 or (y == 14):
                set_px(img, x, y, blue[0])
            elif x == 6 and y < 20:
                set_px(img, x, y, blue[0])
            elif y <= 19:
                # Sloping/stepped top edge of left side wall catching bright top-left light
                set_px(img, x, y, blue[5] if x == 4 else blue[4])
            else:
                set_px(img, x, y, blue[3])

    # Right side wall: x=25..28, y=14..27
    for y in range(14, 28):
        for x in range(25, 29):
            if y < 19 and x == 28:
                continue
            if y == 14 and x in (25, 28):
                continue
            if x == 28 or (x == 27 and y < 19) or y == 27 or (y == 14):
                set_px(img, x, y, blue[0])
            elif x == 25 and y < 20:
                set_px(img, x, y, blue[0])
            elif y <= 19:
                # Top edge of right side wall
                set_px(img, x, y, blue[4] if x == 26 else blue[3])
            else:
                set_px(img, x, y, blue[1])

    # 5. Solid front wooden rail of the low blue caddy (x=3..28, y=20..27)
    # Clearly shows a 2px top horizontal ledge (y=20..21) + 6px solid front wooden face (y=22..27)
    for y in range(20, 28):
        for x in range(3, 29):
            # Corner cutout at bottom feet so caddy has neat bracket feet at x=4..7 and x=24..27
            if y == 27 and (9 <= x <= 22):
                # Slight arched apron cutout under center of front rail!
                set_px(img, x, y, ink[0])
                continue

            # Outer outline of front rail
            if x in (3, 28) or y == 20 or y == 27 or (y == 26 and 9 <= x <= 22):
                set_px(img, x, y, blue[0])
            elif y == 21:
                # Top thickness plane of front rail catching overhead light
                if x < 14:
                    col = blue[5]
                elif x < 22:
                    col = blue[4]
                else:
                    col = blue[3]
                set_px(img, x, y, col)
            elif y == 22:
                # Crisp bevel highlight/crease between top plane and front vertical plank
                set_px(img, x, y, blue[3] if x < 18 else blue[2])
            else:
                # Solid painted blue wood front face with horizontal grain & corner joinery pegs
                grain = ((x + y * 3) % 7 == 0)
                if x in (5, 26) and y in (23, 25):
                    # Wooden dowel / joinery pin detail on corner posts
                    col = tile[5] if x == 5 else blue[1]
                elif x < 12:
                    col = blue[3] if not grain else blue[4]
                elif x < 21:
                    col = blue[2] if not grain else blue[3]
                else:
                    col = blue[1] if not grain else blue[2]

                # Recessed inset panel groove on front rail (x=8..23, y=24..25) for rich RPG furniture feel
                if 8 <= x <= 23 and y in (24, 25):
                    if y == 24:
                        col = blue[1] if x > 14 else blue[2]
                    else:
                        col = blue[3] if x < 16 else blue[2]
                set_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pie-carrier": draw_pie_carrier(),
        "fa-tavern-dartboard": draw_tavern_dartboard(),
        "fa-plate-caddy": draw_plate_caddy(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()