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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {
    name: [(r, g, b, 255) for (r, g, b) in (hex_to_rgb(c) for c in cols)]
    for name, cols in PALETTE_HEX.items()
}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def pset(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def bezier_points(p0, p1, p2, r0, r1, r2, steps=64):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        br = mt * mt * r0 + 2 * mt * t * r1 + t * t * r2
        pts.append((bx, by, br))
    return pts


def mask_from_bezier(w, h, p0, p1, p2, r0, r1, r2):
    samples = bezier_points(p0, p1, p2, r0, r1, r2, steps=80)
    out = set()
    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            for bx, by, br in samples:
                if (cx - bx) ** 2 + (cy - by) ** 2 <= br * br:
                    out.add((x, y))
                    break
    return out


def mask_ellipse(w, h, cx, cy, rx, ry):
    out = set()
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                out.add((x, y))
    return out


def outer_outline_4(mask, w, h):
    out = set()
    for x, y in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in mask:
                out.add((nx, ny))
    return out


def inner_outline_4(mask, w, h):
    out = set()
    for x, y in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in mask:
                out.add((x, y))
                break
    return out


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-elven-willow-violin-case (32x32)
# ---------------------------------------------------------------------------
def case_half_width(a, lower_w, waist_w, upper_w, neck_w):
    hw = 0.0
    # Lower bout centered at a = 3.5
    if -0.8 <= a <= 7.8:
        t = (a - 3.5) / 4.3
        if abs(t) <= 1.0:
            hw = max(hw, lower_w * math.sqrt(1.0 - t * t))
    # Waist bridge centered at a = 7.6
    if 4.5 <= a <= 10.8:
        t = (a - 7.6) / 3.2
        if abs(t) <= 1.0:
            hw = max(hw, waist_w * (0.85 + 0.15 * (1.0 - t * t)))
    # Upper bout centered at a = 11.2
    if 7.6 <= a <= 14.8:
        t = (a - 11.2) / 3.6
        if abs(t) <= 1.0:
            hw = max(hw, upper_w * math.sqrt(1.0 - t * t))
    # Neck channel and scroll cap
    if 12.5 <= a <= 18.0:
        frac = (a - 12.5) / 5.5
        hw = max(hw, neck_w * (1.05 - 0.15 * frac))
    if 16.5 <= a <= 19.6:
        t = (a - 18.0) / 1.6
        if abs(t) <= 1.0:
            hw = max(hw, (neck_w + 0.25) * math.sqrt(1.0 - t * t))
    return hw


def draw_willow_violin_case():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    straw = PAL["straw"]
    moss = PAL["moss"]
    fwood = PAL["floorwood"]
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Diagonal axis (-33 deg) and perpendicular down-right axis
    ux, uy = 0.8387, -0.5446
    vx, vy = 0.5446, 0.8387
    foreshorten = 0.86

    def local_coords(x, y, tx, ty):
        dx = (x + 0.5) - tx
        dy = (y + 0.5) - ty
        a = dx * ux + dy * uy
        b = (dx * vx + dy * vy) / foreshorten
        return a, b

    # Lid on upper-left ground, fitted main tray on lower-right ground
    lid_tx, lid_ty = 4.2, 14.8
    tray_tx, tray_ty = 9.4, 22.8

    lid_top = set()
    lid_moss = set()
    tray_top = set()
    tray_moss = set()

    for y in range(h):
        for x in range(w):
            al, bl = local_coords(x, y, lid_tx, lid_ty)
            hl_out = case_half_width(al, 4.9, 3.3, 4.1, 2.4)
            hl_in = case_half_width(al - 0.3, 3.6, 2.1, 2.9, 1.4) if 0.2 <= al <= 18.6 else 0.0
            if hl_out > 0.0 and abs(bl) <= hl_out:
                lid_top.add((x, y))
                if hl_in > 0.0 and abs(bl) <= hl_in:
                    lid_moss.add((x, y))

            at, bt = local_coords(x, y, tray_tx, tray_ty)
            ht_out = case_half_width(at, 5.4, 3.8, 4.6, 2.9)
            ht_in = case_half_width(at - 0.3, 4.1, 2.6, 3.4, 1.8) if 0.2 <= at <= 18.8 else 0.0
            if ht_out > 0.0 and abs(bt) <= ht_out:
                tray_top.add((x, y))
                if ht_in > 0.0 and abs(bt) <= ht_in:
                    tray_moss.add((x, y))

    # Extrude 3/4 vertical side walls
    lid_wall = {(x, y + dy) for (x, y) in lid_top for dy in (1, 2) if 0 <= y + dy < h} - lid_top
    tray_wall = {(x, y + dy) for (x, y) in tray_top for dy in (1, 2, 3) if 0 <= y + dy < h} - tray_top

    all_case = lid_top | lid_wall | tray_top | tray_wall

    # 1. Soft opaque contact shadow on ground
    for x, y in list(lid_wall | tray_wall):
        if (x, y + 1) not in all_case and y + 1 < h:
            pset(px, w, h, x, y + 1, ink[0])
        if (x + 1, y + 1) not in all_case and x + 1 < w and y + 1 < h:
            pset(px, w, h, x + 1, y + 1, ink[0])

    # 2. Render opened lid (side wall, willow rim, moss cavity, clipped bow)
    lid_all = lid_top | lid_wall
    lid_border = inner_outline_4(lid_all, w, h)
    for x, y in lid_wall:
        col = straw[2] if (x + y) % 2 == 0 else straw[1]
        pset(px, w, h, x, y, col)

    lid_rim = lid_top - lid_moss
    for x, y in lid_rim:
        al, bl = local_coords(x, y, lid_tx, lid_ty)
        pset(px, w, h, x, y, straw[5] if bl < 0 else straw[4])

    for x, y in lid_moss:
        al, bl = local_coords(x, y, lid_tx, lid_ty)
        # Inner recess cast shadow under top-left rim
        if bl < -1.2:
            col = moss[1]
        elif bl < 0.3:
            col = moss[2]
        elif bl < 1.6:
            col = moss[3]
        else:
            col = moss[4]
        if (x, y - 1) in lid_rim or (x - 1, y) in lid_rim:
            col = moss[0]
        pset(px, w, h, x, y, col)

    # Bow nested inside the open lid
    for step in range(15):
        a_bow = 1.8 + step * 1.05
        bx = int(round(lid_tx + a_bow * ux - 0.3 * vx))
        by = int(round(lid_ty + a_bow * uy - 0.3 * vy))
        if (bx, by) in lid_moss:
            pset(px, w, h, bx, by, fwood[3] if step > 1 else dwood[2])
        if (bx + 1, by + 1) in lid_moss and 1 < step < 14:
            pset(px, w, h, bx + 1, by + 1, cream[5])

    for x, y in lid_border:
        pset(px, w, h, x, y, straw[0])

    # 3. Render main fitted willow tray (woven side wall, rim, moss lining)
    tray_all = tray_top | tray_wall
    tray_border = inner_outline_4(tray_all, w, h)

    for x, y in tray_wall:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        if at > 14.0:
            col = straw[1] if (x + y) % 2 == 0 else straw[2]
        else:
            col = straw[3] if (x + y) % 2 == 0 else straw[2]
        pset(px, w, h, x, y, col)

    tray_rim = tray_top - tray_moss
    for x, y in tray_rim:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        pset(px, w, h, x, y, straw[5] if bt < -0.2 else (straw[4] if bt < 2.2 else straw[3]))

    for x, y in tray_moss:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        col = moss[2] if bt < -0.8 else (moss[3] if bt < 1.2 else moss[4])
        if (x, y - 1) in tray_rim or (x - 1, y) in tray_rim:
            col = moss[1]
        pset(px, w, h, x, y, col)

    for x, y in tray_border:
        pset(px, w, h, x, y, straw[0])

    # Brass clasp on front wall & two brass hinges bridging lid and tray
    for hx, hy in ((13, 18), (19, 14)):
        pset(px, w, h, hx, hy, yellow[4])
        pset(px, w, h, hx + 1, hy, yellow[2])
    pset(px, w, h, 18, 23, yellow[4])
    pset(px, w, h, 18, 24, yellow[2])

    # 4. Honey-colored fiddle nested inside the moss-green lining
    fiddle_body = set()
    fiddle_neck = set()
    fiddle_scroll = set()

    for x, y in tray_moss:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        # Violin body bouts + waist
        hb = 0.0
        if 1.0 <= at <= 7.0:
            t = (at - 4.0) / 3.0
            if abs(t) <= 1.0:
                hb = max(hb, 2.75 * math.sqrt(1.0 - t * t))
        if 5.8 <= at <= 9.6:
            t = (at - 7.7) / 1.9
            if abs(t) <= 1.0:
                hb = max(hb, 1.45)
        if 8.5 <= at <= 13.0:
            t = (at - 10.75) / 2.25
            if abs(t) <= 1.0:
                hb = max(hb, 2.15 * math.sqrt(1.0 - t * t))
        if hb > 0.0 and abs(bt) <= hb:
            fiddle_body.add((x, y))
        elif 12.6 <= at <= 16.6 and abs(bt) <= 0.75:
            fiddle_neck.add((x, y))
        elif 16.4 <= at <= 18.3 and abs(bt) <= 1.1:
            fiddle_scroll.add((x, y))

    # Outline fiddle body cleanly inside moss cavity with floorwood[0]
    fiddle_outline = outer_outline_4(fiddle_body, w, h) & tray_moss
    for x, y in fiddle_outline:
        pset(px, w, h, x, y, fwood[0])

    for x, y in fiddle_body:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        # Top-left warm honey dome lighting
        if bt < -0.9:
            col = yellow[4] if (2.8 <= at <= 5.2 or 9.8 <= at <= 11.6) else fwood[5]
        elif bt < 0.5:
            col = fwood[4]
        elif bt < 1.6:
            col = fwood[3]
        else:
            col = fwood[2]
        pset(px, w, h, x, y, col)

    # Fingerboard, tailpiece, f-holes, maple bridge, scroll & pegs
    for x, y in tray_moss:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        # Tailpiece
        if 1.4 <= at <= 4.2 and abs(bt) <= 0.55:
            pset(px, w, h, x, y, dwood[1] if bt >= 0 else dwood[2])
        # Bridge across waist
        elif 7.1 <= at <= 8.0 and abs(bt) <= 0.9:
            pset(px, w, h, x, y, cream[5])
        # f-holes flanking bridge
        elif 6.5 <= at <= 8.4 and 1.05 <= abs(bt) <= 1.55 and (x, y) in fiddle_body:
            pset(px, w, h, x, y, dwood[0])
        # Extended fingerboard over upper bout + neck
        elif 9.5 <= at <= 16.6 and abs(bt) <= 0.65:
            pset(px, w, h, x, y, dwood[2] if bt < 0 else dwood[1])

    scroll_outline = outer_outline_4(fiddle_scroll, w, h) & (tray_moss - fiddle_neck)
    for x, y in scroll_outline:
        pset(px, w, h, x, y, fwood[0])
    for x, y in fiddle_scroll:
        at, bt = local_coords(x, y, tray_tx, tray_ty)
        pset(px, w, h, x, y, fwood[5] if bt <= 0 else fwood[3])

    # Strings shimmer along center line
    for a_str in (5.0, 6.2, 8.7, 11.2, 13.8):
        sx = int(round(tray_tx + a_str * ux))
        sy = int(round(tray_ty + a_str * uy))
        if (sx, sy) in tray_moss:
            pset(px, w, h, sx, sy, cream[4])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-elven-swan-statue (48x32)
# ---------------------------------------------------------------------------
def draw_swan_statue():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Contact shadow beneath dark oval plinth
    shadow_mask = mask_ellipse(w, h, 24.0, 27.6, 13.8, 3.0)
    for x, y in shadow_mask:
        pset(px, w, h, x, y, ink[0])

    # 2. Dark oval plinth (3/4 top oval plane + 4px curved front cylinder face)
    plinth_top = mask_ellipse(w, h, 24.0, 22.5, 12.0, 3.0)
    plinth_bot = mask_ellipse(w, h, 24.0, 26.2, 12.4, 3.2)
    plinth_wall = set()
    for y in range(22, 27):
        t = (y - 22) / 4.0
        rx = 12.0 + 0.4 * t
        plinth_wall |= mask_ellipse(w, h, 24.0, float(y) + 0.5, rx, 3.0)
    plinth_all = plinth_top | plinth_bot | plinth_wall
    plinth_face = plinth_all - plinth_top
    plinth_border = inner_outline_4(plinth_all, w, h)

    for x, y in plinth_face:
        dx = x - 24.0
        if dx < -6:
            col = kuro[3]
        elif dx < 2:
            col = kuro[2] if x % 3 != 0 else kuro[3]
        else:
            col = kuro[1] if x % 3 != 0 else kuro[2]
        pset(px, w, h, x, y, col)

    for x, y in plinth_top:
        dx = (x + 0.5 - 24.0) / 12.0
        dy = (y + 0.5 - 22.5) / 3.0
        rad = math.sqrt(dx * dx + dy * dy)
        if abs(x - 24.0) <= 5.0 and abs(y - 22.3) <= 1.5:
            col = kuro[1]  # Soft shadow directly beneath swan pedestal
        elif rad > 0.76 and (dx + dy) < -0.15:
            col = kuro[5]  # Top-left rim bevel highlight
        elif (dx + dy) < 0.2:
            col = kuro[4]
        else:
            col = kuro[3]
        pset(px, w, h, x, y, col)

    # Bottom lip highlight separating top plane from front face
    for x, y in plinth_top:
        if (x, y + 1) in plinth_face and (x, y) not in plinth_border:
            pset(px, w, h, x, y, kuro[4] if x < 24 else kuro[2])

    for x, y in plinth_border:
        pset(px, w, h, x, y, kuro[0])

    # 3. Silver swan statue: body, two broad spreading wings, curved neck with clear gap
    pedestal_mask = mask_ellipse(w, h, 24.0, 22.0, 3.6, 1.2)
    body_mask = (
        mask_ellipse(w, h, 24.0, 19.2, 5.2, 2.7)
        | mask_ellipse(w, h, 21.6, 19.4, 3.0, 2.3)
        | mask_ellipse(w, h, 28.8, 18.0, 2.0, 1.4)
    )

    # Left and right broad wings built from 7 layered feather blades each
    left_blades = [
        ((19.5, 17.2), (11.5, 10.5), (2.2, 3.2), 1.2, 1.3, 0.9),
        ((19.5, 17.5), (10.5, 12.2), (2.2, 6.0), 1.2, 1.3, 0.9),
        ((19.5, 17.8), (10.5, 13.8), (3.4, 9.0), 1.2, 1.3, 0.9),
        ((19.5, 18.0), (11.2, 15.2), (5.2, 12.0), 1.2, 1.2, 0.9),
        ((19.8, 18.3), (12.5, 16.6), (7.6, 14.8), 1.1, 1.2, 0.9),
        ((20.0, 18.6), (14.2, 17.8), (10.6, 17.0), 1.1, 1.1, 0.85),
        ((20.4, 18.8), (16.5, 18.6), (14.2, 18.4), 1.0, 1.0, 0.85),
    ]
    right_blades = [
        ((28.5, 17.2), (36.5, 10.5), (45.8, 3.2), 1.2, 1.3, 0.9),
        ((28.5, 17.5), (37.5, 12.2), (45.8, 6.0), 1.2, 1.3, 0.9),
        ((28.5, 17.8), (37.5, 13.8), (44.6, 9.0), 1.2, 1.3, 0.9),
        ((28.5, 18.0), (36.8, 15.2), (42.8, 12.0), 1.2, 1.2, 0.9),
        ((28.2, 18.3), (35.5, 16.6), (40.4, 14.8), 1.1, 1.2, 0.9),
        ((28.0, 18.6), (33.8, 17.8), (37.4, 17.0), 1.1, 1.1, 0.85),
        ((27.6, 18.8), (31.5, 18.6), (33.8, 18.4), 1.0, 1.0, 0.85),
    ]

    left_wing_masks = [mask_from_bezier(w, h, p0, p1, p2, r0, r1, r2) for p0, p1, p2, r0, r1, r2 in left_blades]
    right_wing_masks = [mask_from_bezier(w, h, p0, p1, p2, r0, r1, r2) for p0, p1, p2, r0, r1, r2 in right_blades]

    left_wing = set().union(*left_wing_masks)
    right_wing = set().union(*right_wing_masks)

    # Long S-curved neck arching high over an open gap above the swan's body
    neck_lower = mask_from_bezier(w, h, (25.0, 16.8), (28.0, 13.0), (26.6, 8.2), 1.25, 1.15, 1.05)
    neck_arch = mask_from_bezier(w, h, (26.6, 8.2), (24.5, 3.0), (18.8, 5.4), 1.05, 1.0, 0.95)
    head_mask = mask_ellipse(w, h, 18.4, 6.4, 1.45, 1.25)
    bill_mask = mask_from_bezier(w, h, (18.0, 7.2), (17.7, 8.8), (17.6, 10.3), 0.75, 0.65, 0.5)
    neck_all = neck_lower | neck_arch | head_mask | bill_mask

    swan_core = pedestal_mask | body_mask | left_wing | right_wing | neck_all
    swan_outline = outer_outline_4(swan_core, w, h)

    # Paint silver outline first
    for x, y in swan_outline:
        pset(px, w, h, x, y, steel[0])

    # Shade left broad wing (top-left lit silver feather tiers)
    for idx in range(len(left_wing_masks) - 1, -1, -1):
        bmask = left_wing_masks[idx]
        for x, y in bmask:
            dist_shoulder = math.hypot(x - 19.5, y - 17.5)
            if idx == 0:
                col = cwhite[5] if 5.0 < dist_shoulder < 15.0 else steel[6]
            elif dist_shoulder < 7.0:
                col = steel[5] if idx < 4 else steel[4]
            elif dist_shoulder < 13.0:
                col = steel[4] if idx % 2 == 1 else steel[5]
            else:
                col = steel[3] if idx >= 3 else steel[4]
            # Feather separation groove between tiers
            if idx > 0 and (x, y - 1) in left_wing_masks[idx - 1] and dist_shoulder > 6.5 and (x + y) % 2 == 0:
                col = steel[2]
            pset(px, w, h, x, y, col)

    # Shade right broad wing (slightly more shaded on lower-right)
    for idx in range(len(right_wing_masks) - 1, -1, -1):
        bmask = right_wing_masks[idx]
        for x, y in bmask:
            dist_shoulder = math.hypot(x - 28.5, y - 17.5)
            if idx == 0:
                col = steel[6] if dist_shoulder < 14.0 else steel[5]
            elif dist_shoulder < 7.0:
                col = steel[5] if idx < 3 else steel[4]
            elif dist_shoulder < 13.0:
                col = steel[3] if idx % 2 == 1 else steel[4]
            else:
                col = steel[2] if idx >= 3 else steel[3]
            if idx > 0 and (x, y - 1) in right_wing_masks[idx - 1] and dist_shoulder > 6.5 and (x + y) % 2 == 0:
                col = steel[1]
            pset(px, w, h, x, y, col)

    # Shade pedestal & body
    for x, y in pedestal_mask:
        pset(px, w, h, x, y, steel[3] if x < 24 else steel[2])

    for x, y in body_mask:
        dx = x - 23.5
        dy = y - 19.0
        if dy < -1.0 and dx < 2.0:
            col = cwhite[5] if -2.5 <= dx <= 0.5 else steel[6]
        elif dy < 0.4 and dx < 3.0:
            col = steel[5]
        elif dy < 1.5:
            col = steel[4] if dx < 2.5 else steel[3]
        else:
            col = steel[2]
        pset(px, w, h, x, y, col)

    # Shade curved neck, sculpted head, lore accent & bill
    for x, y in neck_all:
        if y <= 5:
            col = cwhite[5] if (x, y - 1) in swan_outline and x <= 24 else steel[6]
        elif x >= 25:
            col = steel[5] if (x - 1, y) in swan_outline else steel[3]
        else:
            col = steel[5] if (x - 1, y) in swan_outline or y <= 7 else steel[4]
        pset(px, w, h, x, y, col)

    # Swan eye/knob accent at base of silver bill
    if (18, 7) in neck_all:
        pset(px, w, h, 18, 7, steel[1])

    # Sanity check: verify unmistakable clear transparent gap beneath the curved neck
    gap_transparent = sum(
        1 for gy in range(8, 15) for gx in range(20, 25) if px[gx, gy][3] == 0
    )
    if gap_transparent < 18:
        raise RuntimeError(f"Swan neck gap too small: {gap_transparent} transparent px")

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-elven-clover-card-table (32x32)
# ---------------------------------------------------------------------------
def draw_clover_card_table():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    green = PAL["green"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Pale forked stem and three spreading feet
    fork_left = mask_from_bezier(w, h, (9.2, 16.2), (10.8, 19.8), (14.8, 21.8), 0.9, 0.85, 0.9)
    fork_right = mask_from_bezier(w, h, (21.8, 16.2), (20.2, 19.8), (16.2, 21.8), 0.9, 0.85, 0.9)

    stem_waist = {(x, y) for y in range(21, 25) for x in (15, 16)} | {(14, 22), (17, 22)}

    foot_left = mask_from_bezier(w, h, (14.8, 23.6), (9.6, 24.0), (5.8, 26.8), 0.9, 0.85, 0.9) | {(5, 27), (6, 27)}
    foot_right = mask_from_bezier(w, h, (16.2, 23.6), (21.4, 24.0), (25.2, 26.8), 0.9, 0.85, 0.9) | {(24, 27), (25, 27)}
    foot_center = mask_from_bezier(w, h, (15.5, 24.0), (15.5, 26.2), (15.5, 28.4), 0.9, 0.85, 0.95) | {(15, 28), (16, 28)}

    pedestal_core = fork_left | fork_right | stem_waist | foot_left | foot_right | foot_center
    pedestal_outline = outer_outline_4(pedestal_core, w, h)
    pedestal_all = pedestal_core | pedestal_outline

    # Ground contact shadow pads directly under each of the three spreading feet
    shadow_pads = (
        mask_ellipse(w, h, 6.2, 27.8, 3.0, 1.1)
        | mask_ellipse(w, h, 24.8, 27.8, 3.0, 1.1)
        | mask_ellipse(w, h, 15.5, 29.3, 2.8, 1.1)
    )
    for x, y in shadow_pads:
        if (x, y) not in pedestal_all:
            pset(px, w, h, x, y, ink[0])

    for x, y in pedestal_outline:
        pset(px, w, h, x, y, cream[0])

    for x, y in pedestal_core:
        if y == 22 and 14 <= x <= 17:
            col = cream[6] if x <= 15 else cream[4]  # Carved stem ring highlight
        elif (x - 1, y) in pedestal_outline or (x, y - 1) in pedestal_outline:
            col = cream[5] if x <= 16 else cream[4]
        elif (x + 1, y) in pedestal_outline or (x, y + 1) in pedestal_outline:
            col = cream[2] if x >= 16 else cream[3]
        else:
            col = cream[4] if x <= 15 else cream[3]
        # Bright toe highlights on the three spreading feet
        if (x, y) in ((5, 26), (6, 26), (15, 28), (24, 26)):
            col = cream[6] if x < 20 else cream[5]
        pset(px, w, h, x, y, col)

    # 2. Clover-shaped tabletop (three rounded lobes in 3/4 view: top plane ~42% height)
    lobe_top = mask_ellipse(w, h, 15.5, 6.4, 6.5, 3.8)
    lobe_left = mask_ellipse(w, h, 9.0, 10.2, 6.3, 3.6)
    lobe_right = mask_ellipse(w, h, 22.0, 10.2, 6.3, 3.6)
    center_join = mask_ellipse(w, h, 15.5, 9.2, 3.2, 2.0)

    clover_top = lobe_top | lobe_left | lobe_right | center_join

    # 3px sculpted pale wood front apron beneath the clover top
    apron_all = {(x, y + dy) for (x, y) in clover_top for dy in (1, 2, 3) if 0 <= y + dy < h} - clover_top
    apron_border = inner_outline_4(clover_top | apron_all, w, h) & apron_all

    for x, y in apron_all:
        if x in (15, 16):
            col = cream[1]  # Front clover cleft shadow crease
        elif x < 15:
            if x <= 6:
                col = cream[5]
            elif x <= 11:
                col = cream[4]
            else:
                col = cream[3]
        else:
            if x <= 20:
                col = cream[4]
            elif x <= 24:
                col = cream[3]
            else:
                col = cream[2]
        pset(px, w, h, x, y, col)

    for x, y in apron_border:
        pset(px, w, h, x, y, cream[0])

    # Green felt top surface with crisp green[0] outline and inlaid card-table felt trim
    felt_border = inner_outline_4(clover_top, w, h)
    felt_inner = clover_top - felt_border
    felt_ring1 = inner_outline_4(felt_inner, w, h)
    felt_core = felt_inner - felt_ring1
    felt_groove = inner_outline_4(felt_core, w, h)

    for x, y in felt_inner:
        # Directional top-left light + subtle woven felt texture
        lit = -(x - 15.5) * 0.55 - (y - 8.5) * 0.9
        if (x, y) in felt_ring1:
            if lit > 2.5:
                col = green[5] if (x + y) % 2 == 0 else green[4]
            elif lit > -1.0:
                col = green[4]
            else:
                col = green[2]
        elif (x, y) in felt_groove:
            # Tailored inset clover seam line on game table felt
            col = green[4] if lit > 0.5 else green[1]
        else:
            if lit > 2.8:
                col = green[4]
            elif lit > -1.2:
                col = green[3] if (x * 3 + y * 5) % 7 != 0 else green[2]
            else:
                col = green[2] if (x + y) % 3 != 0 else green[1]
        pset(px, w, h, x, y, col)

    for x, y in felt_border:
        pset(px, w, h, x, y, green[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-willow-violin-case", (32, 32), draw_willow_violin_case()),
        ("fa-elven-swan-statue", (48, 32), draw_swan_statue()),
        ("fa-elven-clover-card-table", (32, 32), draw_clover_card_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()