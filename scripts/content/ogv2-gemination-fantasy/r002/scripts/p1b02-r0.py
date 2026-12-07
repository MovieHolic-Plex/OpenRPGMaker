import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_DICT = {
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_and_save(img, out_dir, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: Invalid RGB {(r, g, b)} at ({x}, {y})")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")

def draw_crampons():
    # fa-trail-crampons: 16x16 px
    # Two iron crampons lie teeth-up with tan instep straps curled across their open centers
    # and triangular spikes along the near edge.
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    S = PAL["steel"]
    C = PAL["cedar"]
    K = PAL["kuro"]
    INK = PAL["ink"]

    # Grid string map for crisp 16x16 composition
    # Legend:
    # . = transparent
    # h = contact shadow (ink[0])
    # 0..6 = steel[0..6]
    # a..f = cedar[0..5] (tan straps)
    # y = yellow[4] (brass buckle highlight)
    Y = PAL["yellow"]

    grid = [
        "..050.050.......", # y=0: Left crampon upward rear teeth
        ".034303420......", # y=1: Left crampon top steel rim & tooth bases
        ".0410b0130.050..", # y=2: Left open center + strap top; Right crampon rear tooth
        ".03cdefd2003430.", # y=3: Left curled tan strap across center; Right top rim
        ".02ba0450041b20.", # y=4: Left strap buckle & inner tooth; Right open center
        ".0343343203cde0.", # y=5: Left front crossbar; Right curled tan strap
        ".0640253002dc10.", # y=6: Left near-edge triangular spike tops; Right strap curve
        ".05200420034320.", # y=7: Left triangular spike points; Right front crossbar
        "..00h000h0640530", # y=8: Left spike tips & shadow; Right near-edge spike tops
        "...hhhhh.0520420", # y=9: Contact shadow under left; Right triangular spike points
        "..050.050.00h00.", # y=10: Lower-left overlap or second row of spikes/straps
        "................", # placeholder to replace with full 16x16 utilization
    ]

    # Let's craft a fuller 16x16 map where the two crampons fill rows 1..14 cleanly!
    # Left crampon at (x=1..8, y=1..11), Right crampon at (x=7..14, y=4..14)
    full_grid = [
        "................", # 0
        "..060..050......", # 1: Left crampon rear teeth pointing up
        ".0454003430.....", # 2: Left crampon top rim (top plane)
        ".0410ba1030.....", # 3: Left open center + strap anchor
        ".03cdefdc20060..", # 4: Left tan strap curled across open center; Right rear tooth
        ".02badca1204530.", # 5: Left strap lower curl; Right crampon top rim
        ".04544433041030.", # 6: Left front steel bar (top plane); Right open center
        ".0323221203cde20", # 7: Left front face depth; Right curled tan instep strap
        ".0640540302bad10", # 8: Left triangular spikes along near edge (wide bases); Right strap
        "..05004000454320", # 9: Left triangular spike tips; Right front steel bar
        "...0h.0h.0322120", # 10: Left spike tips + contact shadow; Right front face depth
        "...hhh..06405400", # 11: Contact shadow; Right near-edge triangular spike bases
        "........0520420.", # 12: Right triangular spike middle
        ".........0h.0h..", # 13: Right triangular spike tips + contact shadow
        ".........hhhhh..", # 14: Contact shadow under right crampon
        "................", # 15
    ]

    char_map = {
        '.': (0, 0, 0, 0),
        'h': INK[0],
        '0': S[0],
        '1': S[1],
        '2': S[2],
        '3': S[3],
        '4': S[4],
        '5': S[5],
        '6': S[6],
        'a': C[0],
        'b': C[1],
        'c': C[2],
        'd': C[3],
        'e': C[4],
        'f': C[5],
        'y': Y[4],
    }

    for y in range(16):
        row = full_grid[y]
        for x in range(16):
            ch = row[x]
            if ch != '.':
                px[x, y] = char_map[ch]

    # Add brass buckle highlight and extra tooth definition
    px[5, 4] = Y[4]
    px[11, 7] = Y[4]

    return img

def draw_hammock():
    # fa-trail-hammock: 48x32 px
    # A cream rope hammock sags between two low forked stakes,
    # with a blue pillow in the hollow and a deep scallop of netting along the near side.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    W = PAL["wood"]
    C = PAL["cream"]
    B = PAL["blue"]
    S = PAL["steel"]
    INK = PAL["ink"]
    SOIL = PAL["soil"]

    def set_px(x, y, col):
        if 0 <= x < 48 and 0 <= y < 32:
            px[x, y] = col

    # 1. Soft contact shadow on the ground beneath stakes and sagging hammock belly
    # Ground shadow under left stake (x=2..8, y=24..27)
    for y in range(24, 28):
        for x in range(2, 9):
            if (x - 5)**2 + ((y - 25.5)*1.5)**2 <= 10:
                set_px(x, y, INK[0])
    # Ground shadow under right stake (x=39..45, y=24..27)
    for y in range(24, 28):
        for x in range(39, 46):
            if (x - 42)**2 + ((y - 25.5)*1.5)**2 <= 10:
                set_px(x, y, INK[0])
    # Ground shadow under hammock sag (x=10..37, y=26..30)
    for y in range(26, 31):
        for x in range(10, 38):
            dx = (x - 23.5) / 14.0
            dy = (y - 28.0) / 2.3
            if dx*dx + dy*dy <= 1.0:
                set_px(x, y, INK[1] if dy < 0 else INK[0])

    # 2. Far-side support ropes & spreader cords (behind pillow/stakes)
    # Left clew lines from x=6, y=10 to x=12, y=12..16
    def draw_line(x0, y0, x1, y1, col):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            set_px(x, y, col)

    # Left Suspension Clew (gathered ropes from left fork at (5,10) to hammock edge at x=11)
    draw_line(6, 10, 11, 10, C[0])
    draw_line(6, 11, 11, 11, C[4])
    draw_line(6, 11, 11, 13, C[3])
    draw_line(6, 12, 11, 15, C[2])
    draw_line(6, 12, 11, 17, C[0])

    # Right Suspension Clew (gathered ropes from right fork at (42,10) to hammock edge at x=36)
    draw_line(41, 10, 36, 10, C[0])
    draw_line(41, 11, 36, 11, C[4])
    draw_line(41, 11, 36, 13, C[3])
    draw_line(41, 12, 36, 15, C[2])
    draw_line(41, 12, 36, 17, C[0])

    # 3. Hammock Main Top Plane (the saggy hollow bed between x=11 and x=36)
    # Catenary curve for far edge (top rim) and near edge (front rim of bed)
    for x in range(11, 37):
        u = (x - 23.5) / 12.5  # -1.0 to 1.0
        sag = 1.0 - u * u      # 0 at ends, 1.0 at center (x=23.5)
        y_far = int(round(10.0 + 3.2 * sag))   # 10 at ends, 13 at center
        y_near = int(round(16.0 + 4.8 * sag))  # 16 at ends, 21 at center

        # Top outline of far rim
        set_px(x, y_far - 1, C[0])

        for y in range(y_far, y_near + 1):
            # Inside the top plane of the woven cream rope bed
            rel_y = (y - y_far) / max(1, (y_near - y_far))
            # Woven diamond/diagonal texture inside the hollow
            diag = (x + y) % 2
            if y == y_far:
                # Far rim highlight lit from top-left
                col = C[6] if x < 26 else C[5]
            elif y == y_near:
                # Near rim thick braided border cord
                col = C[5] if x < 25 else C[4]
            else:
                # Hollow interior: slightly shaded in deep center, lighter toward left/top
                if rel_y < 0.35:
                    col = C[3] if diag == 0 else C[2]
                elif rel_y < 0.75:
                    col = C[4] if diag == 0 else C[3]
                else:
                    col = C[5] if diag == 0 else C[4]
                if x > 28:
                    # Shade right side slightly darker for top-left lighting
                    idx = max(1, C.index(col) - 1)
                    col = C[idx]
            set_px(x, y, col)

        # Dark line right under the near braided rim to separate top plane from front scallop netting
        set_px(x, y_near + 1, C[0])

    # 4. Blue Pillow resting inside the left-center hollow of the hammock (x=13..22, y=11..18)
    # Drawn in 3/4 view with top plane + front bolster edge
    pillow_pts = []
    for y in range(11, 19):
        for x in range(13, 23):
            # Tilted rounded pillow shape following the hammock slope
            cx = 17.5
            cy = 14.3 + (x - 17.5) * 0.18
            dx = (x - cx) / 4.6
            dy = (y - cy) / 3.2
            dist = dx*dx + dy*dy
            if dist <= 1.0:
                if dist > 0.72:
                    set_px(x, y, B[0])  # Dark blue outline
                else:
                    # Top-left lighting on pillow
                    if dy < -0.25 and dx < 0.25:
                        set_px(x, y, B[5])  # Highlight
                    elif dy < 0.2 and dx < 0.45:
                        set_px(x, y, B[4])  # Mid-light top plane
                    elif dy < 0.55:
                        set_px(x, y, B[3])  # Mid blue
                    else:
                        set_px(x, y, B[2])  # Front-bottom shaded face of pillow
    # Add a soft crease and specular highlight on the pillow
    set_px(15, 13, B[5])
    set_px(16, 13, B[5])
    set_px(17, 14, B[5])
    set_px(16, 15, B[2])
    set_px(17, 15, B[2])
    # Contact shadow of pillow on the cream hammock bed
    for x in range(14, 23):
        set_px(x, 18 if x > 16 else 17, C[1])

    # 5. Deep Scallop of Netting along the near side (front face showing depth and rope lattice)
    # Hangs down from y_near + 1 to y_scallop, with 3 graceful festoon waves + diamond mesh
    for x in range(11, 37):
        u = (x - 23.5) / 12.5
        sag = 1.0 - u * u
        y_near = int(round(16.0 + 4.8 * sag))
        # Main deep scallop envelope plus small festoon wave
        wave = 0.8 * math.sin((x - 11) * math.pi / 4.16)
        depth = int(round(3.0 + 4.5 * sag + max(0.0, wave)))
        y_bot = min(28, y_near + 1 + depth)

        for y in range(y_near + 2, y_bot + 1):
            if y == y_bot:
                # Bottom scalloped fringe outline & tassels
                set_px(x, y, C[0])
                if (x % 2 == 0) and y + 1 < 29:
                    set_px(x, y + 1, C[1])
            elif y == y_bot - 1:
                # Heavy braided bottom border of the scallop
                set_px(x, y, C[3] if x < 26 else C[2])
            else:
                # Diamond rope netting on the front face
                mesh = (x + y) % 2
                if mesh == 0:
                    # Rope strands of the netting (lit on left, shaded on right)
                    col = C[4] if x < 22 else (C[3] if x < 30 else C[2])
                    set_px(x, y, col)
                else:
                    # Dark interstitial diamond holes / shadow depth behind the front netting
                    set_px(x, y, C[0] if (x + y) % 4 == 1 else C[1])

    # Wooden spreader bars or gathered rope knots at x=10..11 and x=36..37
    for dy in range(-1, 3):
        set_px(10, 14 + dy, C[0])
        set_px(11, 14 + dy, C[4] if dy < 1 else C[2])
        set_px(36, 14 + dy, C[3] if dy < 1 else C[1])
        set_px(37, 14 + dy, C[0])

    # 6. Two Low Forked Wooden Stakes (left at x=2..8, right at x=39..45)
    def draw_forked_stake(cx, is_left):
        # Stake trunk rises from y=25 up to y=12, then forks into a Y-branch at y=6..12
        # Main vertical trunk (x = cx-2 .. cx+2, y = 12..25)
        for y in range(12, 26):
            for dx in range(-2, 3):
                x = cx + dx
                if y == 25:
                    set_px(x, y, W[0])  # Bottom outline in ground
                elif dx == -2 or dx == 2:
                    set_px(x, y, W[0])  # Side dark wood outlines
                elif dx == -1:
                    set_px(x, y, W[5] if (y % 4 != 0) else W[4])  # Top-left bark highlight
                elif dx == 0:
                    set_px(x, y, W[4] if (y % 3 != 0) else W[3])  # Mid wood grain
                elif dx == 1:
                    set_px(x, y, W[2] if (y % 4 != 0) else W[1])  # Shaded right side

        # Left prong of Y-fork (angles up-left from y=12 to y=7)
        for i in range(6):
            y = 12 - i
            px_c = cx - 1 - (i // 2)
            set_px(px_c - 1, y, W[0])
            set_px(px_c, y, W[5] if i < 4 else W[6])
            set_px(px_c + 1, y, W[3])
            set_px(px_c + 2, y, W[0])
        # Top flat cut plane of left prong (3/4 top-down cut wood face)
        top_lx = cx - 3
        set_px(top_lx - 1, 6, W[0])
        set_px(top_lx, 6, W[6])
        set_px(top_lx + 1, 6, W[5])
        set_px(top_lx + 2, 6, W[0])
        set_px(top_lx, 5, W[0])
        set_px(top_lx + 1, 5, W[0])

        # Right prong of Y-fork (angles up-right from y=12 to y=8)
        for i in range(5):
            y = 12 - i
            px_c = cx + 1 + (i // 2)
            set_px(px_c - 1, y, W[0])
            set_px(px_c, y, W[4])
            set_px(px_c + 1, y, W[2])
            set_px(px_c + 2, y, W[0])
        # Top flat cut plane of right prong
        top_rx = cx + 3
        set_px(top_rx - 1, 7, W[0])
        set_px(top_rx, 7, W[6])
        set_px(top_rx + 1, 7, W[5])
        set_px(top_rx + 2, 7, W[0])
        set_px(top_rx, 6, W[0])
        set_px(top_rx + 1, 6, W[0])

        # Thick cream rope lashing wrapped snugly around the crotch of the fork (y=10..13)
        for y in range(10, 14):
            for dx in range(-2, 3):
                x = cx + dx
                if dx == -2 or dx == 2:
                    set_px(x, y, C[0])
                elif y == 10:
                    set_px(x, y, C[5] if dx <= 0 else C[3])
                elif y == 11:
                    set_px(x, y, C[4] if dx <= 0 else C[2])
                elif y == 12:
                    set_px(x, y, C[5] if dx <= 0 else C[3])
                else:
                    set_px(x, y, C[0])

    draw_forked_stake(5, True)
    draw_forked_stake(42, False)

    return img

def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]

    random.seed(42)

    crampons_img = draw_crampons()
    validate_and_save(crampons_img, out_dir, "fa-trail-crampons")

    hammock_img = draw_hammock()
    validate_and_save(hammock_img, out_dir, "fa-trail-hammock")

if __name__ == "__main__":
    main()