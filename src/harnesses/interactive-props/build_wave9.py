#!/usr/bin/env python3
"""Wave 9: 24 Real-Source Fantasy Kingdom, Dungeon, Oasis, Pirate & Gothic Animated Props."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import animator as A
import taxonomy as TAX
from build_wave1 import save_and_audit


# ---------------------------------------------------------------------------
# Custom source-preserving 5-frame animators for Wave 9 fantasy props
# ---------------------------------------------------------------------------


def animate_boss_ornate_chest(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-ornate-boss-key-chest.png` (32x32 -> 32x36 with pad_top=4):
    Frame 0 = exact original PNG at (0, 4).
    Frames 1..4 = golden boss key-lock unlatches & ornate crimson-gold lid hinges wide open,
    revealing royal gold coins, rubies, sapphires, and rising boss-loot sparkles!
    """
    frames = A.animate_hinged_lid_padded(
        src_path,
        lid_box=(4, 5, 29, 15),
        seam_y=16,
        pad_top=4,
        loot_style="gold",
        flip_lid=True,
    )
    # Enrich frames 2..4 with royal rubies/sapphires & boss aura gleam inside the open cavity
    jewels = [
        (11, 18, (238, 64, 88, 255)),
        (12, 18, (255, 138, 156, 255)),
        (16, 17, (96, 214, 255, 255)),
        (17, 17, (186, 244, 255, 255)),
        (21, 18, (108, 232, 148, 255)),
        (14, 19, (255, 224, 102, 255)),
        (19, 19, (255, 224, 102, 255)),
    ]
    for fi in (2, 3, 4):
        fr = frames[fi]
        for jx, jy, jc in jewels:
            fr.putpixel((jx, jy), jc)
    # Extra golden crown sparkle rays on peak frame 3 & soft shimmer on frame 4
    for dx, dy, col in [
        (16, 12, (255, 252, 214, 255)),
        (12, 14, (255, 236, 142, 235)),
        (21, 13, (255, 236, 142, 235)),
        (9, 16, (255, 218, 108, 210)),
        (24, 15, (255, 218, 108, 210)),
    ]:
        frames[3].putpixel((dx, dy), col)
    frames[4].putpixel((13, 15), (255, 246, 196, 230))
    frames[4].putpixel((20, 16), (255, 246, 196, 230))
    return frames


def animate_mimic_chomp(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-mimic-toothed-chest-open.png` (32x32 -> 32x35 with pad_top=3):
    Frame 0 = exact original PNG at (0, 3).
    F1 = predatory rear-back: upper fanged lid lifts +2px, glowing yellow mimic eyes ignite in dark maw!
    F2 = SNAP CHOMP: upper fanged jaw slams down onto lower teeth with impact clash sparks & 1px jolt!
    F3 = ferocious lunge: jaws spring wide open, real pink-purple tongue lashes outward with droplets!
    F4 = menacing open maw poised with glowing abyssal eyes & quivering tongue!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    pad_top = 3
    w, h = sw, sh + pad_top
    oy = pad_top

    # Extract real sprite sub-parts:
    # Upper lid + top white fangs: x=3..28, y=2..14
    upper_jaw = src.crop((3, 2, 29, 15))
    # Lower chest body + bottom fangs + lashing tongue: x=0..32, y=15..32
    lower_body = src.crop((0, 15, sw, sh))
    # Tongue tip region for lashing motion: x=14..29, y=16..30
    tongue_crop = src.crop((14, 16, 30, 31))

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, oy)

    # F1: Rear back wide (-2px up), glowing yellow eyes awaken inside dark throat
    f1 = A.make_canvas(w, h)
    A.paste_over(f1, lower_body, 0, oy + 15)
    for y in range(oy + 11, oy + 17):
        for x in range(7, 24):
            f1.putpixel((x, y), (34, 16, 26, 255) if (x + y) % 2 == 0 else (24, 12, 20, 255))
    A.paste_over(f1, upper_jaw, 3, oy + 0)
    for ex, ey in ((11, oy + 13), (18, oy + 13)):
        f1.putpixel((ex, ey), (255, 232, 72, 255))
        f1.putpixel((ex + 1, ey), (232, 92, 42, 255))

    # F2: Violent CHOMP! Upper jaw slams down +4px over maw, teeth clash sparks, 1px body shake
    f2 = A.make_canvas(w, h)
    A.paste_over(f2, lower_body, 1, oy + 15)
    A.paste_over(f2, upper_jaw, 4, oy + 6)
    for sx, sy, sc in [
        (9, oy + 16, (255, 252, 224, 255)),
        (8, oy + 15, (255, 224, 132, 235)),
        (15, oy + 17, (255, 252, 224, 255)),
        (22, oy + 16, (255, 234, 148, 240)),
        (23, oy + 15, (255, 252, 224, 255)),
    ]:
        f2.putpixel((sx, sy), sc)

    # F3: Second snap wide open + tongue lashes +1px down-right + glowing crimson-gold eyes & spittle
    f3 = A.make_canvas(w, h)
    A.paste_over(f3, lower_body, 0, oy + 15)
    for y in range(oy + 12, oy + 17):
        for x in range(7, 24):
            f3.putpixel((x, y), (38, 16, 28, 255))
    A.paste_over(f3, tongue_crop, 15, oy + 16)
    A.paste_over(f3, upper_jaw, 3, oy + 1)
    for ex, ey in ((11, oy + 14), (18, oy + 14)):
        f3.putpixel((ex, ey), (255, 244, 112, 255))
        f3.putpixel((ex, ey + 1), (238, 68, 62, 255))
    for dx, dy in ((28, oy + 26), (30, oy + 29), (25, oy + 31)):
        if 0 <= dx < w and 0 <= dy < h:
            f3.putpixel((dx, dy), (242, 164, 198, 220))

    # F4: Settled threatening open mimic (jaw 1px higher than F0, glowing eyes inside maw)
    f4 = A.make_canvas(w, h)
    A.paste_over(f4, src, 0, oy)
    A.paste_over(f4, upper_jaw, 3, oy + 1)
    for ex, ey in ((11, oy + 14), (18, oy + 14)):
        f4.putpixel((ex, ey), (246, 198, 64, 255))

    return [f0, f1, f2, f3, f4]


def animate_mithril_gear_vault(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-dwarven-mithril-gear-vault.png` (48x48):
    F0 = exact original PNG.
    F1 = central golden-mithril gear wheel (center 24,25, r=8) rotates -45°, cyan runes awaken.
    F2 = gear wheel rotates -90°, locking bolts retract with bright mithril-cyan sparks.
    F3 = heavy vault door leaf (x=10..37, y=13..39) swings inward 38° on left hinge, golden hoard glints.
    F4 = vault door swings wide open inward (72°), revealing dwarven treasury chamber & glowing mithril aura!
    """
    src = A.load_rgba(src_path)
    w, h = src.size
    cx, cy, r = 24, 25, 8
    gear_patch = src.crop((cx - r, cy - r, cx + r + 1, cy + r + 1))
    door_box = (11, 13, 36, 38)
    door_img = src.crop((door_box[0], door_box[1], door_box[2] + 1, door_box[3] + 1))
    tones = A.sample_palette_tones(src, door_box)

    f0 = src.copy()

    # F1: Gear turns 45° + cyan mithril runes light up on frame pillars
    f1 = src.copy()
    A.paste_over(f1, gear_patch.rotate(-45, resample=Image.NEAREST), cx - r, cy - r)
    for rx, ry in ((12, 25), (35, 25), (24, 14), (24, 36)):
        f1.putpixel((rx, ry), (124, 238, 255, 255))

    # F2: Gear turns 90° + bolts release with crisp golden-cyan sparks
    f2 = src.copy()
    A.paste_over(f2, gear_patch.rotate(-90, resample=Image.NEAREST), cx - r, cy - r)
    for rx, ry in ((11, 20), (11, 30), (36, 20), (36, 30), (24, 13), (24, 37)):
        f2.putpixel((rx, ry), (196, 252, 255, 255))
    for rx, ry in ((15, 17), (32, 17), (15, 33), (32, 33)):
        f2.putpixel((rx, ry), (255, 232, 128, 255))

    def paint_vault_chamber(im: Image.Image, glow_boost: float) -> None:
        x0, y0, x1, y1 = door_box
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dist = math.hypot(x - cx, y - cy)
                if dist > 13.2:
                    continue
                if dist > 11.6:
                    c = (36, 44, 62, 255)
                elif y >= 31:
                    # Dwarven gold coins & mithril ingots stacked on vault floor
                    if (x + y) % 3 == 0:
                        c = A.scale_rgb((242, 202, 86, 255), glow_boost)
                    elif (x * 2 + y) % 5 == 0:
                        c = A.scale_rgb((118, 224, 248, 255), glow_boost)
                    else:
                        c = (156, 118, 48, 255)
                else:
                    c = (22, 26, 38, 255) if (x + y) % 4 != 0 else (30, 38, 54, 255)
                im.putpixel((x, y), c)

    # F3: Heavy door swings 40° inward on left hinge
    f3 = src.copy()
    paint_vault_chamber(f3, 0.95)
    A.project_real_door_inward(f3, door_img, door_box[0], door_box[1], "left", 40.0, tones, top_clip_y=door_box[1])

    # F4: Heavy door swings 74° wide open inward, treasury sparkles
    f4 = src.copy()
    paint_vault_chamber(f4, 1.08)
    A.project_real_door_inward(f4, door_img, door_box[0], door_box[1], "left", 74.0, tones, top_clip_y=door_box[1])
    for sx, sy, sc in [
        (26, 32, (255, 252, 214, 255)),
        (30, 34, (178, 248, 255, 255)),
        (23, 28, (132, 236, 255, 220)),
    ]:
        f4.putpixel((sx, sy), sc)

    return [f0, f1, f2, f3, f4]


def animate_colored_brazier_loop(
    src_path: str,
    flame_bottom_y: int,
    core_rgb: tuple[int, int, int],
    spark_rgb: tuple[int, int, int],
    rim_rgb: tuple[int, int, int],
) -> list[Image.Image]:
    """
    Source-preserving 5-frame brazier loop (`loopFromFrame=1`):
    Frame 0 = exact original PNG (`src.copy()`).
    Frames 1..4 = dynamic wind-swept real flame waves, core brightness surge, bowl rim glow,
    and ascending soul/hellfire embers!
    """
    src = A.load_rgba(src_path)
    pad_top = 2
    sw, sh = src.size
    w, h = sw, sh + pad_top
    oy = pad_top

    # Separate iron bowl base (y >= flame_bottom_y) and upper flame pixels
    flame_layer = A.make_canvas(sw, sh)
    bowl_base = src.copy()
    for y in range(0, flame_bottom_y + 1):
        for x in range(sw):
            c = src.getpixel((x, y))
            if c[3] == 0:
                continue
            r, g, b, _ = c
            is_fire = (y < flame_bottom_y - 1) or (max(r, g, b) > 105)
            if is_fire:
                flame_layer.putpixel((x, y), c)
                if y < flame_bottom_y - 1:
                    bowl_base.putpixel((x, y), (0, 0, 0, 0))
                else:
                    bowl_base.putpixel((x, y), (38, 36, 46, 255))

    fl_box = flame_layer.getbbox() or (2, 1, sw - 2, flame_bottom_y + 1)
    fl_crop = flame_layer.crop(fl_box)
    fw_c, fh_c = fl_crop.size

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, oy)

    frames = [f0]
    # 4 distinct active loop states (Frames 1..4)
    configs = [
        # (shear_dir, height_delta, flip_h, rim_strength, sparks)
        (-1, 1, False, 0.20, [(6, 2), (10, 4)]),
        (0, 2, True, 0.34, [(8, 1), (4, 5), (12, 3)]),
        (1, 1, False, 0.26, [(9, 2), (5, 3), (11, 6)]),
        (0, 0, True, 0.16, [(7, 1), (11, 2)]),
    ]
    for fi, (shear, dh, flip_h, rim_t, sparks) in enumerate(configs, start=1):
        fr = A.make_canvas(w, h)
        A.paste_over(fr, bowl_base, 0, oy)
        fl_work = fl_crop.transpose(Image.FLIP_LEFT_RIGHT) if flip_h else fl_crop.copy()
        nh = max(4, fh_c + dh)
        fl_scaled = fl_work.resize((fw_c, nh), Image.NEAREST)
        # Apply subtle upper-tongue wave shear while keeping base anchored in bowl!
        warped = A.make_canvas(w, h)
        base_y = oy + fl_box[3] - nh
        for yy in range(nh):
            top_frac = 1.0 - (yy / max(1, nh - 1))
            dx = int(round(shear * top_frac))
            for xx in range(fw_c):
                c = fl_scaled.getpixel((xx, yy))
                if c[3] == 0:
                    continue
                px = A.clamp(fl_box[0] + xx + dx, 0, w - 1)
                py = A.clamp(base_y + yy, 0, h - 1)
                if 0.25 < top_frac < 0.65 and (xx + yy + fi) % 4 == 0:
                    c = A.tint_rgb(c, core_rgb, 0.32)
                warped.putpixel((px, py), c)
        A.paste_over(fr, warped, 0, 0)
        # Rim glow on upper iron bowl edge
        for x in range(2, w - 2):
            for ry in (oy + flame_bottom_y, oy + flame_bottom_y + 1):
                if 0 <= ry < h:
                    cur = fr.getpixel((x, ry))
                    if cur[3] >= 180:
                        fr.putpixel((x, ry), A.tint_rgb(cur, rim_rgb, rim_t))
        # Ascending sparks
        for sx, sy in sparks:
            if 0 <= sx < w and 0 <= sy < h and fr.getpixel((sx, sy))[3] < 80:
                fr.putpixel((sx, sy), (*spark_rgb, 235))
        frames.append(fr)

    return frames


def animate_arcane_teleport_pad(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-arcane-teleport-circle-cyan.png` (48x48):
    Frame 0 = exact original PNG.
    Frames 1..4 (`loopFromFrame=1`) = rotating rune node illumination along outer & inner magic rings,
    pulsing cyan-white core resonance, and ascending arcane teleportation light motes!
    """
    src = A.load_rgba(src_path)
    w, h = src.size
    cx, cy = 24, 24

    frames: list[Image.Image] = [src.copy()]
    for fi in range(1, 5):
        fr = src.copy()
        phase = (fi - 1) * (math.pi / 4.0)
        core_boost = [0.0, 0.28, 0.52, 0.68, 0.40][fi]
        # Pulse central core & inner star lines
        for y in range(6, 43):
            for x in range(6, 43):
                c = fr.getpixel((x, y))
                if c[3] < 128:
                    continue
                dist = math.hypot(x - cx, y - cy)
                if dist <= 6.5:
                    fr.putpixel((x, y), A.tint_rgb(c, (224, 255, 255), core_boost * (1.0 - dist / 9.0)))
                elif 14.5 <= dist <= 19.5 and (c[2] > c[0] + 20 or c[1] > 165):
                    ang = math.atan2(y - cy, x - cx)
                    wave = 0.5 + 0.5 * math.cos(4.0 * (ang - phase))
                    if wave > 0.62:
                        fr.putpixel((x, y), A.tint_rgb(c, (210, 255, 255), 0.48 * wave))

        # 8 orbiting bright rune nodes around outer ring (r=17) + 4 vertical mana beams/motes
        for k in range(8):
            ang = phase + k * (math.pi / 4.0)
            rx = int(round(cx + math.cos(ang) * 16.8))
            ry = int(round(cy + math.sin(ang) * 16.8))
            if 0 <= rx < w and 0 <= ry < h:
                fr.putpixel((rx, ry), (235, 255, 255, 255))
        # Ascending teleport light particles
        for k in range(6):
            ang = phase * 1.5 + k * (math.pi / 3.0)
            mx = int(round(cx + math.cos(ang) * (8 + (k % 2) * 5)))
            my = int(round(cy + math.sin(ang) * 7 - fi * 2 - (k % 3)))
            if 1 <= mx < w - 1 and 1 <= my < h - 1:
                fr.putpixel((mx, my), (164, 250, 255, 230))
                if my + 1 < h and fr.getpixel((mx, my + 1))[3] < 90:
                    fr.putpixel((mx, my + 1), (96, 212, 248, 165))
        frames.append(fr)
    return frames


def animate_save_goddess_fount(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-save-goddess-crystal-fount.png` (32x48):
    Frame 0 = exact original PNG.
    Frames 1..4 (`loopFromFrame=1`) = crystal core & golden wings shimmer with holy cyan-gold light,
    sacred water basin ripples, and ascending save-blessing star sparkles!
    """
    src = A.load_rgba(src_path)
    w, h = src.size
    frames: list[Image.Image] = [src.copy()]
    star_sets = [
        [(10, 6), (21, 7), (15, 3)],
        [(8, 5), (23, 5), (16, 2), (12, 22)],
        [(9, 3), (22, 4), (14, 1), (19, 21)],
        [(11, 5), (20, 6), (17, 3)],
    ]
    for fi in range(1, 5):
        fr = src.copy()
        pulse = [0.0, 0.26, 0.48, 0.62, 0.34][fi]
        # Shimmer crystal (x=11..20, y=5..17) & holy pedestal basin (x=6..25, y=38..44)
        for y in range(4, 45):
            for x in range(4, 28):
                c = fr.getpixel((x, y))
                if c[3] < 128:
                    continue
                if 11 <= x <= 20 and 5 <= y <= 17 and (c[2] > c[0] or c[1] > 180):
                    fr.putpixel((x, y), A.tint_rgb(c, (228, 255, 255), pulse))
                elif 5 <= x <= 26 and 10 <= y <= 21 and c[0] > 180 and (x + y + fi) % 3 == 0:
                    fr.putpixel((x, y), A.tint_rgb(c, (255, 248, 196), 0.36))
                elif 7 <= x <= 24 and 39 <= y <= 44 and (x + fi * 2) % 4 == 0:
                    fr.putpixel((x, y), A.tint_rgb(c, (196, 250, 255), 0.42))
        # Ascending save sparkles
        for sx, sy in star_sets[fi - 1]:
            if 0 <= sx < w and 0 <= sy < h:
                fr.putpixel((sx, sy), (242, 255, 255, 255))
                for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = sx + ddx, sy + ddy
                    if 0 <= nx < w and 0 <= ny < h and fr.getpixel((nx, ny))[3] < 90:
                        fr.putpixel((nx, ny), (138, 238, 255, 175))
        frames.append(fr)
    return frames


def animate_gear_lever_switch(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-gear-lever-mechanism-box.png` (32x32):
    Frame 0 = exact original PNG (red-knobbed lever tilted right).
    Frames 1..4 = lever swings smoothly across the top slot from right (+42°) -> +12° -> -18° -> -42° left,
    while the 3 interlocking golden gears inside the box rotate and emit metallic latch sparks!
    """
    src = A.load_rgba(src_path)
    w, h = src.size

    # Real 5x5 red lever ball knob at (21..25, 2..6)
    knob = src.crop((21, 2, 26, 7))
    # Clean base with upper-right protruding lever arm (x=15..27, y=1..8) cleared to transparent
    base = src.copy()
    for y in range(1, 9):
        for x in range(15, 28):
            if y < 8 or x >= 19:
                base.putpixel((x, y), (0, 0, 0, 0))

    # Three golden gear centers inside housing: (11, 17), (17, 17), (23, 16)
    gears = [(11, 17, 3), (17, 17, 3), (23, 16, 3)]
    gear_patches = [src.crop((gx - gr, gy - gr, gx + gr + 1, gy + gr + 1)) for gx, gy, gr in gears]

    frames: list[Image.Image] = [src.copy()]
    # Lever angles in degrees from vertical (pivot at (15, 9))
    angles_deg = [16.0, -10.0, -32.0, -46.0]
    pivot_x, pivot_y = 15, 9
    arm_len = 8.2

    for fi, ang_d in enumerate(angles_deg, start=1):
        fr = base.copy()
        # Rotate interlocking golden gears (alternating directions!)
        for gi, ((gx, gy, gr), gpatch) in enumerate(zip(gears, gear_patches)):
            sign = -1 if gi % 2 == 0 else 1
            rot = gpatch.rotate(sign * 30 * fi, resample=Image.NEAREST)
            A.paste_over(fr, rot, gx - gr, gy - gr)

        # Draw steel lever shaft from pivot (15, 9) to tip
        rad = math.radians(ang_d)
        tip_x = pivot_x + math.sin(rad) * arm_len
        tip_y = pivot_y - math.cos(rad) * arm_len
        for step in range(10):
            t = step / 9.0
            sx = int(round(pivot_x + (tip_x - pivot_x) * t))
            sy = int(round(pivot_y + (tip_y - pivot_y) * t))
            if 0 <= sx < w and 0 <= sy < h:
                fr.putpixel((sx, sy), (212, 220, 232, 255))
                if sx + 1 < w:
                    fr.putpixel((sx + 1, sy), (112, 120, 136, 255))
        # Paste real red ball knob centered at lever tip
        A.paste_over(fr, knob, int(round(tip_x)) - 2, int(round(tip_y)) - 2)

        # Crisp gear engagement spark on mid-throw frames 2 & 3
        if fi in (2, 3):
            sx = 14 if fi == 2 else 20
            fr.putpixel((sx, 14), (255, 248, 196, 255))
            fr.putpixel((sx + 1, 13), (255, 214, 102, 230))
        frames.append(fr)

    return frames


def animate_floor_spike_trap(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-retracted-floor-spike-trap.png` (32x32 -> 32x36 with pad_top=4):
    Frame 0 = exact original PNG at (0, 4).
    F1 = metallic trigger click & 1px grate jolt, spike tips glint in the 9 ports (x=8,15,23; y=11,18,25).
    F2 = rapid upward thrust (6px steel spikes + trigger sparks)!
    F3 = peak full extension (9px razor-sharp shaded steel spikes + crimson hazard glint)!
    F4 = locked lethal extended spikes (8px settled steel blades)!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    pad_top = 4
    w, h = sw, sh + pad_top
    oy = pad_top

    ports = [(x, y) for y in (11, 18, 25) for x in (8, 15, 23)]

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, oy)

    def draw_spikes(im: Image.Image, spike_h: int, spark: bool = False, crimson_tip: bool = False) -> None:
        for px, py_src in ports:
            by = oy + py_src
            for dy in range(spike_h):
                yy = by - dy
                if not (0 <= yy < h):
                    continue
                if dy >= spike_h - 2:
                    # Razor tip (1px wide)
                    col = (248, 252, 255, 255) if dy == spike_h - 1 else (210, 220, 234, 255)
                    if crimson_tip and dy == spike_h - 1 and (px + py_src) % 2 == 1:
                        col = (244, 78, 88, 255)
                    im.putpixel((px, yy), col)
                else:
                    # Tapered 2px-3px steel shaft with light left edge & dark right edge
                    im.putpixel((px - 1, yy), (196, 206, 222, 255))
                    im.putpixel((px, yy), (142, 152, 170, 255))
                    if dy <= 2:
                        im.putpixel((px + 1, yy), (72, 78, 94, 255))
            if spark and py_src == 11:
                if 0 <= by - spike_h < h:
                    im.putpixel((px + 1, by - spike_h + 1), (255, 240, 168, 230))

    # F1: Trigger rattle + 2px emerging steel tips
    f1 = A.make_canvas(w, h)
    A.paste_over(f1, src, 1, oy)
    draw_spikes(f1, 2, spark=True)

    # F2: Shooting upward (6px) + metallic sparks
    f2 = A.make_canvas(w, h)
    A.paste_over(f2, src, 0, oy)
    draw_spikes(f2, 6, spark=True)

    # F3: Maximum lethal thrust (9px) + gleaming tips
    f3 = A.make_canvas(w, h)
    A.paste_over(f3, src, 0, oy)
    draw_spikes(f3, 9, spark=False, crimson_tip=True)

    # F4: Settled extended spikes (8px)
    f4 = A.make_canvas(w, h)
    A.paste_over(f4, src, 0, oy)
    draw_spikes(f4, 8, spark=False, crimson_tip=False)

    return [f0, f1, f2, f3, f4]


def animate_poison_spore_burst(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-dng-poison-spore-pod-nest.png` (32x32 -> 36x36):
    Frame 0 = exact original PNG centered at (2, 4).
    F1 = fleshy pod swells taut (+2px width) with glowing toxic emerald-cyan fissures!
    F2 = violent rupture! Real magenta husk petals peel outward as bright toxic spore jet erupts!
    F3 = billowing emerald-violet poison gas cloud expanding over torn pod base!
    F4 = ruptured open pod husk nestled in dungeon vines with lingering toxic spore motes!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    ox, oy = 2, 4
    w, h = sw + 4, sh + 4

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, ox, oy)

    # F1: Pod swells horizontally & toxic lime-cyan bioluminescent veins crack open
    f1 = A.make_canvas(w, h)
    swollen = src.crop((5, 8, 27, 28)).resize((24, 20), Image.NEAREST)
    A.paste_over(f1, src, ox, oy)
    A.paste_over(f1, swollen, ox + 4, oy + 8)
    for px, py in [(16, 14), (17, 15), (18, 16), (15, 16), (19, 14), (14, 18), (20, 18)]:
        f1.putpixel((px, py), (138, 255, 178, 255))

    # Extract lower vine nest + torn pod rim (y=18..31) & left/right husk flaps
    lower_nest = src.crop((0, 18, sw, sh))
    flap_l = src.crop((6, 10, 16, 20)).rotate(28, resample=Image.NEAREST, expand=True)
    flap_r = src.crop((16, 10, 26, 20)).rotate(-28, resample=Image.NEAREST, expand=True)

    def paint_ruptured_base(im: Image.Image, flap_spread: int) -> None:
        A.paste_over(im, lower_nest, ox, oy + 18)
        A.paste_over(im, flap_l, max(0, ox + 3 - flap_spread), oy + 12)
        A.paste_over(im, flap_r, min(w - flap_r.width, ox + 17 + flap_spread), oy + 12)
        # Dark toxic cavity inside ruptured sac
        for y in range(oy + 16, oy + 22):
            for x in range(ox + 10, ox + 22):
                if (x - (ox + 16)) ** 2 / 36.0 + (y - (oy + 19)) ** 2 / 9.0 <= 1.0:
                    im.putpixel((x, y), (48, 24, 46, 255) if (x + y) % 2 == 0 else (38, 72, 54, 255))

    # F2: Explosive spore geyser shooting upward!
    f2 = A.make_canvas(w, h)
    paint_ruptured_base(f2, 2)
    spore_jet = [
        (18, 18, 5, (118, 246, 154, 240)),
        (17, 13, 6, (156, 255, 182, 235)),
        (19, 9, 5, (92, 224, 168, 215)),
        (14, 11, 3, (182, 112, 228, 205)),
        (22, 11, 3, (182, 112, 228, 205)),
    ]
    for cx_p, cy_p, rad, col in spore_jet:
        for yy in range(max(0, cy_p - rad), min(h, cy_p + rad + 1)):
            for xx in range(max(0, cx_p - rad), min(w, cx_p + rad + 1)):
                if (xx - cx_p) ** 2 + (yy - cy_p) ** 2 <= rad * rad and (xx + yy) % 2 == 0:
                    f2.putpixel((xx, yy), col)

    # F3: Wide billowing poison mist cloud + flying spore droplets
    f3 = A.make_canvas(w, h)
    paint_ruptured_base(f3, 3)
    puffs = [
        (12, 10, 5, (104, 228, 148, 185)),
        (24, 10, 5, (104, 228, 148, 185)),
        (18, 6, 6, (142, 248, 176, 195)),
        (9, 15, 4, (164, 98, 214, 165)),
        (27, 15, 4, (164, 98, 214, 165)),
    ]
    for cx_p, cy_p, rad, col in puffs:
        for yy in range(max(0, cy_p - rad), min(h, cy_p + rad + 1)):
            for xx in range(max(0, cx_p - rad), min(w, cx_p + rad + 1)):
                if (xx - cx_p) ** 2 + (yy - cy_p) ** 2 <= rad * rad and (xx * 5 + yy * 3) % 4 != 0:
                    if f3.getpixel((xx, yy))[3] < 180:
                        f3.putpixel((xx, yy), col)

    # F4: Deflated ruptured pod husk remaining on dungeon floor with lingering green spore motes
    f4 = A.make_canvas(w, h)
    paint_ruptured_base(f4, 3)
    for sx, sy, sa in [(11, 9, 170), (18, 5, 160), (25, 8, 170), (15, 12, 195), (21, 13, 195), (8, 13, 140), (28, 12, 140)]:
        f4.putpixel((sx, sy), (134, 244, 168, sa))

    return [f0, f1, f2, f3, f4]


def animate_bubbling_cauldron(src_path: str) -> list[Image.Image]:
    """
    `abi-ogv2-bubbling-ruby-cauldron.png` (32x32 -> 32x36 with pad_top=4):
    Frame 0 = exact original PNG at (0, 4).
    Frames 1..4 (`loopFromFrame=1`) = ruby elixir bubbles swell & pop across rim (x=10..22, y=7..12),
    crimson-pink alchemy steam curls upward, and hearth coals underneath flicker warm orange!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    pad_top = 4
    w, h = sw, sh + pad_top
    oy = pad_top

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, oy)
    frames = [f0]

    bubble_sets = [
        [(12, 9), (16, 8), (20, 10)],
        [(11, 8), (15, 9), (19, 8), (14, 7)],
        [(13, 9), (17, 8), (21, 9), (16, 6)],
        [(12, 10), (18, 9), (15, 8)],
    ]
    vapor_sets = [
        [(13, 5, 195), (17, 3, 160), (15, 1, 120)],
        [(12, 4, 200), (16, 2, 175), (19, 4, 165), (14, 0, 115)],
        [(14, 3, 210), (18, 1, 170), (11, 2, 145), (16, 0, 130)],
        [(15, 4, 190), (13, 2, 155), (18, 3, 150)],
    ]

    for fi in range(1, 5):
        fr = f0.copy()
        # Shimmer ruby potion surface (x=10..21, y=oy+8..oy+11)
        for y in range(oy + 8, oy + 12):
            for x in range(10, 22):
                c = fr.getpixel((x, y))
                if c[3] >= 128 and c[0] > 120 and (x + y + fi) % 3 == 0:
                    fr.putpixel((x, y), A.tint_rgb(c, (255, 148, 172), 0.38))
        # Swelling & popping ruby bubbles
        for bx, by in bubble_sets[fi - 1]:
            fr.putpixel((bx, oy + by), (255, 196, 210, 255))
            fr.putpixel((bx + 1, oy + by), (232, 64, 92, 255))
        # Flickering fire logs under cauldron (x=10..22, y=oy+25..oy+30)
        for y in range(oy + 25, oy + 31):
            for x in range(10, 23):
                c = fr.getpixel((x, y))
                if c[3] >= 150 and c[0] > 140 and (x + fi) % 2 == 0:
                    fr.putpixel((x, y), A.tint_rgb(c, (255, 226, 112), 0.35))
        # Rising crimson-pink potion vapor wisps
        for vx, vy, va in vapor_sets[fi - 1]:
            if 0 <= vx < w and 0 <= vy < h:
                fr.putpixel((vx, vy), (255, 168, 196, va))
                if vx + 1 < w and fr.getpixel((vx + 1, vy))[3] < 90:
                    fr.putpixel((vx + 1, vy), (236, 112, 156, int(va * 0.7)))
        frames.append(fr)
    return frames


def animate_enclosed_hearth_loop(
    src_path: str,
    fire_box: tuple[int, int, int, int],
    chimney_xy: tuple[int, int] | None = None,
    ember_box: tuple[int, int, int, int] | None = None,
    sparks_out: bool = False,
) -> list[Image.Image]:
    """
    Source-preserving 5-frame loop (`loopFromFrame=1`) for enclosed hearths, blast furnaces, and stone ovens!
    Frame 0 = exact original PNG (`src.copy()`).
    Frames 1..4 = real flame pixels wave, flip, and pulse white-gold inside `fire_box`,
    warm amber light dances on the stone/brick frame, optional sparks & chimney smoke rise!
    """
    src = A.load_rgba(src_path)
    w, h = src.size
    fx0, fy0, fx1, fy1 = fire_box
    fw_b = fx1 - fx0 + 1
    fh_b = fy1 - fy0 + 1
    fire_patch = src.crop((fx0, fy0, fx1 + 1, fy1 + 1))

    frames: list[Image.Image] = [src.copy()]
    for fi in range(1, 5):
        fr = src.copy()
        # Transform warm flame pixels inside fire_box while preserving dark brick/iron outline pixels
        flipped = fire_patch.transpose(Image.FLIP_LEFT_RIGHT) if fi in (2, 4) else fire_patch
        dy_wave = -1 if fi in (2, 3) else 0
        for yy in range(fh_b):
            for xx in range(fw_b):
                orig = fire_patch.getpixel((xx, yy))
                if orig[3] < 128:
                    continue
                is_hot = orig[0] > 145 and (orig[0] - orig[2]) > 35
                if not is_hot:
                    continue
                sy = A.clamp(yy - dy_wave, 0, fh_b - 1)
                sx = A.clamp(xx + ((1 if fi == 1 else -1 if fi == 3 else 0) if yy < fh_b // 2 else 0), 0, fw_b - 1)
                sample = flipped.getpixel((sx, sy))
                if sample[0] > 130:
                    boost = 0.28 if (xx + yy + fi) % 3 == 0 else 0.12
                    target = (255, 244, 168) if fi in (2, 3) else (255, 182, 78)
                    fr.putpixel((fx0 + xx, fy0 + yy), A.tint_rgb(sample, target, boost))

        # Warm bounce glow on hearth/furnace rim around fire_box
        rim_t = [0.0, 0.16, 0.28, 0.22, 0.12][fi]
        for y in range(max(0, fy0 - 2), min(h, fy1 + 3)):
            for x in range(max(0, fx0 - 2), min(w, fx1 + 3)):
                if fx0 <= x <= fx1 and fy0 <= y <= fy1:
                    continue
                c = fr.getpixel((x, y))
                if c[3] >= 180:
                    fr.putpixel((x, y), A.tint_rgb(c, (255, 192, 96), rim_t))

        # Optional lower ash/ember pit pulse
        if ember_box:
            ex0, ey0, ex1, ey1 = ember_box
            for y in range(ey0, ey1 + 1):
                for x in range(ex0, ex1 + 1):
                    c = fr.getpixel((x, y))
                    if c[3] >= 150 and (x + y + fi) % 2 == 0:
                        fr.putpixel((x, y), A.tint_rgb(c, (255, 136, 46), 0.42))

        # Optional flying forge sparks
        if sparks_out:
            cx_f = (fx0 + fx1) // 2
            for k, (sdx, sdy) in enumerate([(-4, -1), (3, -2), (-1, 1), (5, 0), (-6, 2)]):
                px = cx_f + sdx + (fi % 2) * (1 if sdx >= 0 else -1)
                py = fy0 + 2 + sdy - fi + (k % 2)
                if 0 <= px < w and 0 <= py < h:
                    fr.putpixel((px, py), (255, 236, 132, 245))

        # Optional chimney smoke puffs
        if chimney_xy:
            chx, chy = chimney_xy
            for k in range(3):
                px = chx + ((fi + k) % 3) - 1
                py = chy - k * 2 - (fi % 2)
                if 0 <= px < w and 0 <= py < h and fr.getpixel((px, py))[3] < 100:
                    fr.putpixel((px, py), (222, 226, 234, 175 - k * 40))

        frames.append(fr)
    return frames


def animate_cathedral_reliquary(src_path: str) -> list[Image.Image]:
    """
    `abi-ogv2-reliquary-glass-shrine.png` (32x32 -> 40x34):
    Frame 0 = exact original PNG centered at (4, 0).
    Frames 1..4 = twin gilded glass reliquary doors (left x=6..15, right x=16..25, y=10..19)
    swing open outward along 3/4 arcs while the sacred golden chalice relic inside radiates holy light!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    pad_x, pad_bot = 4, 2
    w, h = sw + pad_x * 2, sh + pad_bot
    ox = pad_x

    left_box = (6, 10, 15, 19)
    right_box = (16, 10, 25, 19)
    door_l = src.crop((left_box[0], left_box[1], left_box[2] + 1, left_box[3] + 1))
    door_r = src.crop((right_box[0], right_box[1], right_box[2] + 1, right_box[3] + 1))
    # Preserve inner relic chalice centerpiece (x=12..19, y=11..19) from real sprite!
    relic_crop = src.crop((12, 11, 20, 20))
    tones = A.sample_palette_tones(src, (6, 10, 25, 22))

    angles = [0.0, 36.0, 84.0, 122.0, 144.0]
    frames: list[Image.Image] = []
    for fi, ang in enumerate(angles):
        fr = A.make_canvas(w, h)
        A.paste_over(fr, src, ox, 0)
        if fi == 0:
            frames.append(fr)
            continue
        # Paint deep velvet-and-gold cathedral shrine niche behind open doors
        for y in range(10, 20):
            for x in range(ox + 7, ox + 25):
                if y == 10 or x == ox + 7 or x == ox + 24:
                    c = (58, 42, 34, 255)
                else:
                    c = (78, 28, 38, 255) if (x + y) % 2 == 0 else (62, 22, 32, 255)
                fr.putpixel((x, y), c)
        # Paste real golden chalice relic inside niche + radiant holy halo
        A.paste_over(fr, relic_crop, ox + 12, 11)
        if fi >= 2:
            for hx, hy, hc in [
                (ox + 15, 11, (255, 252, 214, 255)),
                (ox + 16, 11, (255, 252, 214, 255)),
                (ox + 13, 13, (255, 236, 142, 230)),
                (ox + 18, 13, (255, 236, 142, 230)),
            ]:
                fr.putpixel((hx, hy), hc)
        # Swing both gilded doors open
        A.project_real_door(fr, door_l, ox + left_box[0], left_box[1], "left", ang, tones)
        A.project_real_door(fr, door_r, ox + right_box[2], right_box[1], "right", ang, tones)
        frames.append(fr)
    return frames


def animate_desert_magic_lamp(src_path: str) -> list[Image.Image]:
    """
    `de-ogv2-frankincense-gold-burner.png` (16x32 -> 20x36):
    Frame 0 = exact original PNG centered at (2, 4).
    Frames 1..4 (`loopFromFrame=1`) = golden filigree slots glow warm turquoise-amber,
    while swirling genie-cyan & mystic violet smoke curls and sparkles upward!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    ox, oy = 2, 4
    w, h = sw + 4, sh + 4

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, ox, oy)
    frames = [f0]

    smoke_trails = [
        [(10, 9, (124, 242, 255, 230)), (9, 7, (168, 228, 255, 200)), (11, 5, (198, 156, 255, 175)), (10, 3, (255, 238, 152, 210))],
        [(9, 9, (124, 242, 255, 240)), (11, 7, (152, 248, 255, 215)), (9, 5, (192, 148, 255, 190)), (11, 2, (168, 236, 255, 155)), (8, 4, (255, 242, 168, 225))],
        [(10, 8, (148, 250, 255, 245)), (8, 6, (176, 152, 255, 210)), (10, 4, (132, 242, 255, 195)), (12, 2, (206, 168, 255, 155)), (9, 1, (255, 248, 186, 220))],
        [(11, 9, (124, 242, 255, 225)), (10, 6, (168, 232, 255, 195)), (8, 4, (198, 156, 255, 170)), (10, 2, (132, 242, 255, 135)), (12, 5, (255, 236, 148, 205))],
    ]
    for fi in range(1, 5):
        fr = f0.copy()
        # Illuminate brass burner lattice body (x=ox+4..ox+12, y=oy+12..oy+20)
        pulse = [0.0, 0.28, 0.46, 0.56, 0.34][fi]
        for y in range(oy + 12, oy + 21):
            for x in range(ox + 4, ox + 13):
                c = fr.getpixel((x, y))
                if c[3] >= 150 and (x + y + fi) % 2 == 0:
                    target = (138, 248, 255) if (y % 2 == 0) else (255, 224, 118)
                    fr.putpixel((x, y), A.tint_rgb(c, target, pulse))
        # Clear faint static smoke above oy+9 and draw swirling magical genie smoke
        for y in range(0, oy + 9):
            for x in range(0, w):
                if y < oy + 8:
                    fr.putpixel((x, y), (0, 0, 0, 0))
        for sx, sy, sc in smoke_trails[fi - 1]:
            fr.putpixel((sx, sy), sc)
            if sx + 1 < w and sc[0] < 240:
                fr.putpixel((sx + 1, sy), (sc[0], sc[1], sc[2], max(95, sc[3] - 65)))
        frames.append(fr)
    return frames


def animate_pirate_sunken_chest(src_path: str) -> list[Image.Image]:
    """
    `pi-ogv2-overflowing-doubloon-chest-pile.png` (48x32 -> 48x36 with pad_top=4):
    Frame 0 = exact original PNG at (0, 4).
    Frames 1..4 = iron-banded sunken galleon chest lid (x=11..30, y=6..12) hinges wide open upward,
    revealing gleaming emeralds, pearls, and cascading doubloon sparkles across the treasure hoard!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    pad_top = 4
    w, h = sw, sh + pad_top
    oy = pad_top

    lid_crop = src.crop((11, 6, 31, 13))  # 20x7 arched pirate lid
    lower_hoard = src.crop((0, 12, sw, sh))

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, oy)

    frames = [f0]
    # Progressive lid lift & foreshortening: (up_shift, new_h, flip_underside)
    steps = [
        (2, 7, False),
        (4, 6, True),
        (6, 5, True),
        (5, 6, True),
    ]
    sparkle_sets = [
        [(18, 15), (25, 16)],
        [(15, 14), (22, 13), (33, 25)],
        [(14, 12), (20, 11), (26, 13), (10, 24), (37, 23)],
        [(17, 13), (24, 14), (30, 26)],
    ]
    for fi, (up_dy, nh, flip_u) in enumerate(steps, start=1):
        fr = A.make_canvas(w, h)
        A.paste_over(fr, lower_hoard, 0, oy + 12)
        # Preserve side elements above y=12 outside x=11..30
        A.paste_over(fr, src.crop((0, 0, 11, 12)), 0, oy)
        A.paste_over(fr, src.crop((31, 0, sw, 12)), 31, oy)

        # Fill exposed sunken chest mouth with rich doubloons, sea-emeralds & coral-rubies
        top_mouth = oy + 12 - up_dy + 1
        for y in range(top_mouth, oy + 15):
            for x in range(12, 30):
                if x == 12 or x == 29 or y == top_mouth:
                    c = (68, 46, 34, 255)
                elif (x + y) % 5 == 0:
                    c = (86, 232, 168, 255)  # sea-emerald
                elif (x * 3 + y) % 7 == 0:
                    c = (238, 78, 96, 255)  # coral-ruby
                else:
                    c = (248, 208, 82, 255) if (x + y) % 2 == 0 else (198, 148, 44, 255)
                fr.putpixel((x, y), c)

        lid_sc = lid_crop.resize((20, nh), Image.NEAREST)
        if flip_u:
            lid_sc = lid_sc.transpose(Image.FLIP_TOP_BOTTOM)
        A.paste_over(fr, lid_sc, 11, max(0, top_mouth - nh + 1))

        for sx, sy in sparkle_sets[fi - 1]:
            if 0 <= sx < w and 0 <= oy + sy - 2 < h:
                fr.putpixel((sx, oy + sy - 2), (255, 252, 214, 255))
        frames.append(fr)

    return frames


def animate_pirate_deck_cannon(src_path: str) -> list[Image.Image]:
    """
    `pi-ogv2-heavy-naval-cannon-carriage.png` (32x32 -> 40x32 with pad_left=8):
    Muzzle faces LEFT (x=2..4, y=9..15); breech & fuse are on RIGHT (x=23..25, y=7..9).
    Frame 0 = exact original PNG at (8, 0).
    F1 = touchhole fuse sizzles bright orange-white at breech!
    F2 = BOOM! Cannon barrel recoils +2px right as blazing muzzle flash & iron shot erupt left!
    F3 = barrel rolls +1px back toward battery while billowing gunsmoke & embers expand!
    F4 = cannon settled back in battery with lingering white-grey powder smoke drifting!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    ox = 8
    w, h = sw + ox, sh

    # Extract iron cannon barrel (x=2..25, y=9..15) so it can recoil cleanly on the wooden carriage!
    barrel = src.crop((2, 9, 26, 16))
    carriage_base = src.copy()
    for y in range(7, 16):
        for x in range(2, 26):
            if y < 15 or x < 6:
                carriage_base.putpixel((x, y), (0, 0, 0, 0))

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, ox, 0)

    # F1: Fuse sizzles & sparks violently at right breech (ox+24, 8)
    f1 = f0.copy()
    for dx, dy, col in [
        (0, 0, (255, 252, 218, 255)),
        (-1, -1, (255, 198, 76, 245)),
        (1, -1, (255, 152, 48, 235)),
        (0, -2, (255, 236, 134, 225)),
        (2, 0, (238, 92, 38, 215)),
    ]:
        f1.putpixel((ox + 24 + dx, 8 + dy), col)

    # F2: Heavy recoil (+2px right) + roaring leftward muzzle blast + flying cannonball!
    f2 = A.make_canvas(w, h)
    A.paste_over(f2, carriage_base, ox + 1, 0)
    A.paste_over(f2, barrel, ox + 2 + 2, 9)
    # Muzzle flash cone at x=3..ox+4, y=8..16
    for y in range(8, 17):
        for x in range(3, ox + 5):
            dy_c = abs(y - 12)
            span = (x - 2) // 2 + 1
            if dy_c <= span:
                if x >= ox + 1 and dy_c <= 1:
                    col = (255, 252, 220, 255)
                elif dy_c <= 1:
                    col = (255, 214, 86, 250)
                else:
                    col = (242, 112, 42, 230)
                f2.putpixel((x, y), col)
    # Iron cannonball streaking out at left edge (x=1..2, y=11..13)
    for bx in (1, 2):
        for by in (11, 12):
            f2.putpixel((bx, by), (62, 68, 82, 255) if bx == 2 else (138, 148, 166, 255))

    # F3: Barrel recovers (+1px) + billowing gunsmoke rings & glowing embers
    f3 = A.make_canvas(w, h)
    A.paste_over(f3, carriage_base, ox, 0)
    A.paste_over(f3, barrel, ox + 2 + 1, 9)
    smoke_f3 = [
        (5, 11, 4, (226, 230, 238, 210)),
        (2, 9, 3, (196, 202, 214, 185)),
        (7, 14, 3, (172, 178, 192, 175)),
    ]
    for cx_s, cy_s, rad, col in smoke_f3:
        for yy in range(max(0, cy_s - rad), min(h, cy_s + rad + 1)):
            for xx in range(max(0, cx_s - rad), min(w, cx_s + rad + 1)):
                if (xx - cx_s) ** 2 + (yy - cy_s) ** 2 <= rad * rad:
                    f3.putpixel((xx, yy), col)
    f3.putpixel((4, 12), (255, 168, 64, 235))
    f3.putpixel((6, 10), (255, 212, 98, 220))

    # F4: Settled cannon + drifting thin powder smoke wisps
    f4 = f0.copy()
    for sx, sy, sa in [(4, 7, 165), (5, 6, 145), (2, 8, 130), (7, 8, 150), (3, 5, 105), (9, 9, 135)]:
        f4.putpixel((sx, sy), (214, 220, 230, sa))

    return [f0, f1, f2, f3, f4]


def animate_gothic_vampire_coffin(src_path: str) -> list[Image.Image]:
    """
    `gm-ogv2-vampire-rose-coffin-open.png` (32x48 -> 38x48 with pad_right=6):
    Left (x=4..18, y=6..45) is the crimson-tufted velvet coffin body;
    Right (x=19..29, y=8..45) is the heavy silver-cross gothic coffin lid.
    Frame 0 = exact original PNG at (0, 0).
    Frames 1..4 = heavy silver-cross coffin lid slides aside to the right (+2, +4, +5, +6px),
    exposing the full gothic rim & awakening crimson mist + vampire eyes inside!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    w, h = sw + 6, sh

    lid_slab = src.crop((19, 8, 30, 46))  # 11x38 real gothic cross lid
    body_only = src.copy()
    for y in range(8, 46):
        for x in range(19, 30):
            body_only.putpixel((x, y), (0, 0, 0, 0))
    # Restore right wooden coffin rim at x=18..19 where lid overlapped
    for y in range(9, 44):
        c_left = src.getpixel((5, y))
        if c_left[3] >= 128:
            body_only.putpixel((18, y), A.scale_rgb(c_left, 0.85))
            body_only.putpixel((19, y), (42, 30, 38, 255))

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, 0, 0)

    frames = [f0]
    shifts = [2, 4, 6, 6]
    for fi, dx in enumerate(shifts, start=1):
        fr = A.make_canvas(w, h)
        A.paste_over(fr, body_only, 0, 0)
        A.paste_over(fr, lid_slab, 19 + dx, 8 + (1 if fi >= 3 else 0))
        # Eerie crimson-violet mist & vampire eye gleam inside velvet interior on open frames
        if fi >= 2:
            fr.putpixel((10, 14), (255, 62, 84, 255))
            fr.putpixel((13, 14), (255, 62, 84, 255))
        mist_pts = [
            [(9, 20), (14, 26)],
            [(8, 18), (15, 23), (11, 30)],
            [(7, 16), (16, 21), (10, 28), (14, 34)],
            [(9, 17), (15, 24), (12, 31)],
        ][fi - 1]
        for mx, my in mist_pts:
            fr.putpixel((mx, my), (218, 72, 118, 190))
        frames.append(fr)

    return frames


def animate_gothic_cursed_clock(src_path: str) -> list[Image.Image]:
    """
    `gm-ogv2-silver-candelabra-floor-tall.png` (16x48 -> 22x48 with pad_x=3):
    Frame 0 = exact original PNG centered at (3, 0).
    Frames 1..4 (`loopFromFrame=1`) = cursed midnight toll! Five candle flames flare crimson-violet,
    a suspended crimson pendulum weight along the silver shaft (y=21..33) swings left/right,
    and midnight chime arcs radiate from the crown!
    """
    src = A.load_rgba(src_path)
    sw, sh = src.size
    ox = 3
    w, h = sw + ox * 2, sh

    f0 = A.make_canvas(w, h)
    A.paste_over(f0, src, ox, 0)

    frames = [f0]
    swings = [-2, 0, 2, 0]
    curse_colors = [
        (238, 74, 118),
        (196, 98, 255),
        (255, 88, 128),
        (168, 118, 255),
    ]
    for fi in range(1, 5):
        fr = f0.copy()
        cc = curse_colors[fi - 1]
        # Tint the 5 candle flames (y=3..11) with eerie midnight crimson-violet flare
        for y in range(2, 12):
            for x in range(ox, ox + sw):
                c = fr.getpixel((x, y))
                if c[3] >= 128 and c[0] > 165 and c[1] > 90:
                    fr.putpixel((x, y), A.tint_rgb(c, cc, 0.65))
                    if y >= 3 and (x + fi) % 2 == 0 and fr.getpixel((x, y - 1))[3] < 80:
                        fr.putpixel((x, y - 1), (*cc, 220))

        # Swing cursed silver-crimson pendulum bob from node (ox+8, 21) down to y=31
        sw_dx = swings[fi - 1]
        piv_x, piv_y = ox + 8, 21
        bob_x, bob_y = piv_x + sw_dx, 30
        for step in range(9):
            t = step / 8.0
            rx = int(round(piv_x + (bob_x - piv_x) * t))
            ry = int(round(piv_y + (bob_y - piv_y) * t))
            fr.putpixel((rx, ry), (198, 208, 226, 255))
        for ddx, ddy, bcol in [
            (0, 0, (255, 92, 124, 255)),
            (-1, 0, (186, 42, 72, 255)),
            (1, 0, (186, 42, 72, 255)),
            (0, 1, (224, 188, 238, 255)),
        ]:
            fr.putpixel((bob_x + ddx, bob_y + ddy), bcol)

        # Midnight chime wave arcs on peak swing frames 1 & 3
        if fi in (1, 3):
            for sgn in (-1, 1):
                for dy in (-2, 0, 2):
                    px, py = ox + 8 + sgn * 8, 12 + dy
                    if 0 <= px < w and 0 <= py < h:
                        fr.putpixel((px, py), (*cc, 195))
        frames.append(fr)

    return frames


def animate_camp_tripod_stewpot(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-out-campfire-tripod-stewpot.png` (32x32 -> 32x36 with pad_top=4):
    Frame 0 = exact original PNG at (0, 4).
    Frames 1..4 (`loopFromFrame=1`) = crackling campfire flames dance below (y=20..28),
    golden stew bubbles at pot rim (y=11..13), and savory white steam curls upward!
    """
    frames = A.animate_steam_pot_from_source(
        src_path,
        vent_xy=(15, 8),
        steam_rgb=(238, 242, 248),
        pad_top=4,
        ember_box=(9, 20, 22, 28),
    )
    # Add lively golden stew bubbles & campfire sparks on frames 1..4
    for fi in range(1, 5):
        fr = frames[fi]
        bx = 13 + (fi % 3) * 2
        fr.putpixel((bx, 15), (255, 226, 118, 255))
        fr.putpixel((bx + 1, 15), (228, 164, 62, 255))
        # Campfire flame flicker & rising spark
        sx = 11 + ((fi * 3) % 9)
        sy = 23 - (fi % 2)
        fr.putpixel((sx, sy), (255, 238, 134, 245))
    return frames


def animate_griffin_fountain(src_path: str) -> list[Image.Image]:
    """
    `bd-v8-out-hero-griffin-fountain.png` (64x64):
    Frame 0 = exact original PNG.
    Frames 1..4 (`loopFromFrame=1`) = cascading water curtains shimmer downward,
    concentric turquoise-white ripples expand across the octagonal plaza basin,
    and sparkling spray droplets arc from the golden griffin spout!
    """
    src = A.load_rgba(src_path)
    w, h = src.size
    frames: list[Image.Image] = [src.copy()]

    spray_arcs = [
        [(22, 16), (41, 16), (26, 13), (37, 13)],
        [(20, 18), (43, 18), (24, 14), (39, 14), (32, 9)],
        [(19, 20), (44, 20), (23, 15), (40, 15), (31, 8)],
        [(21, 17), (42, 17), (25, 14), (38, 14)],
    ]

    for fi in range(1, 5):
        fr = src.copy()
        # Animate falling water curtains (x=20..43, y=18..36) & basin water ripples (x=13..50, y=32..45)
        for y in range(18, 46):
            for x in range(13, 51):
                c = fr.getpixel((x, y))
                if c[3] < 150:
                    continue
                r, g, b, _ = c
                is_water = (b > r + 22) or (r > 195 and g > 215 and b > 225)
                if not is_water:
                    continue
                if y <= 34:
                    # Downward cascading waterfall phase
                    if (y - fi * 2 + x) % 4 == 0:
                        fr.putpixel((x, y), A.tint_rgb(c, (245, 254, 255), 0.52))
                    elif (y - fi * 2 + x) % 4 == 2:
                        fr.putpixel((x, y), A.tint_rgb(c, (88, 178, 224), 0.30))
                else:
                    # Expanding elliptical surface ripple in octagonal basin
                    dist = math.hypot((x - 32) * 0.75, (y - 39) * 1.45)
                    ring = int(round(dist - fi * 1.8)) % 5
                    if ring == 0:
                        fr.putpixel((x, y), A.tint_rgb(c, (236, 252, 255), 0.48))
                    elif ring == 2:
                        fr.putpixel((x, y), A.tint_rgb(c, (72, 158, 208), 0.25))

        # Sparkling fountain spray droplets
        for sx, sy in spray_arcs[fi - 1]:
            if 0 <= sx < w and 0 <= sy < h:
                fr.putpixel((sx, sy), (240, 252, 255, 245))
        frames.append(fr)

    return frames


# ---------------------------------------------------------------------------
# Wave 9 Master Item Definitions (24 Real-Source 5-Frame Fantasy Strips)
# ---------------------------------------------------------------------------


def build_wave9() -> list[dict]:
    items = [
        # 1. Boss ornate chest
        dict(
            id="f9-boss-ornate-chest",
            name="황금 보스 열쇠 상자 개폐",
            era="dungeon",
            world="dungeon",
            category="container",
            zone="indoor",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["loot", "puzzle-clue"],
            motion="hinge-lid",
            playback="toggle",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=110,
            se="chest_heavy",
            tags=["보스상자", "황금상자", "열쇠상자", "보물상자", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-ornate-boss-key-chest.png",
            frames_img=animate_boss_ornate_chest(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-ornate-boss-key-chest.png")
            ),
        ),
        # 2. Mimic chomp chest
        dict(
            id="f9-mimic-chomp-chest",
            name="물어뜯는 미믹 상자 작동",
            era="dungeon",
            world="dungeon",
            category="gimmick",
            zone="indoor",
            mount="floor",
            genres=["adventure", "horror", "puzzle-escape"],
            roles=["hazard-trap", "loot"],
            motion="hinge-lid",
            playback="oneshot",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.92,
            frameMs=105,
            se="monster_bite",
            tags=["미믹", "보물상자함정", "몬스터상자", "이빨", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-mimic-toothed-chest-open.png",
            frames_img=animate_mimic_chomp(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-mimic-toothed-chest-open.png")
            ),
        ),
        # 3. Dwarven mithril gear vault
        dict(
            id="f9-mithril-gear-vault",
            name="드워프 미스릴 톱니 금고문",
            era="dungeon",
            world="dungeon",
            category="door-pass",
            zone="indoor",
            mount="doorway",
            genres=["adventure", "puzzle-escape"],
            roles=["passage", "loot", "puzzle-clue"],
            motion="swing-single",
            playback="toggle",
            footprint=[3, 3],
            anchorX=0.5,
            anchorY=0.95,
            frameMs=125,
            se="vault_wheel",
            tags=["드워프", "미스릴", "금고문", "톱니문", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-dwarven-mithril-gear-vault.png",
            frames_img=animate_mithril_gear_vault(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-dwarven-mithril-gear-vault.png")
            ),
        ),
        # 4. Soul blue brazier
        dict(
            id="f9-soul-blue-brazier",
            name="푸른 영혼 불꽃 무쇠 화로",
            era="dungeon",
            world="dungeon",
            category="light-fire",
            zone="both",
            mount="floor",
            genres=["adventure", "horror", "puzzle-escape"],
            roles=["ambient-light", "puzzle-clue"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[1, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=110,
            se="fire_ignite",
            tags=["푸른불꽃", "영혼불", "화로", "던전", "조명"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-iron-brazier-soul-blue.png",
            frames_img=animate_colored_brazier_loop(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-iron-brazier-soul-blue.png"),
                flame_bottom_y=15,
                core_rgb=(220, 252, 255),
                spark_rgb=(132, 238, 255),
                rim_rgb=(96, 212, 255),
            ),
        ),
        # 5. Hellfire red brazier
        dict(
            id="f9-hellfire-red-brazier",
            name="심연 홍련 불꽃 무쇠 화로",
            era="dungeon",
            world="dungeon",
            category="light-fire",
            zone="both",
            mount="floor",
            genres=["adventure", "horror"],
            roles=["ambient-light", "hazard-trap"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[1, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=105,
            se="fire_ignite",
            tags=["홍련", "지옥불", "화로", "불꽃", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-iron-brazier-hellfire-red.png",
            frames_img=animate_colored_brazier_loop(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-iron-brazier-hellfire-red.png"),
                flame_bottom_y=15,
                core_rgb=(255, 244, 178),
                spark_rgb=(255, 168, 68),
                rim_rgb=(255, 118, 52),
            ),
        ),
        # 6. Arcane teleport pad
        dict(
            id="f9-arcane-teleport-pad",
            name="청록 비전 전이 마법진",
            era="dungeon",
            world="dungeon",
            category="gimmick",
            zone="both",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["passage", "puzzle-clue", "ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[3, 3],
            anchorX=0.5,
            anchorY=0.55,
            frameMs=115,
            se="magic_chime",
            tags=["마법진", "텔레포트", "전이진", "비전", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-arcane-teleport-circle-cyan.png",
            frames_img=animate_arcane_teleport_pad(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-arcane-teleport-circle-cyan.png")
            ),
        ),
        # 7. Save goddess crystal fount
        dict(
            id="f9-save-goddess-fount",
            name="여신 세이브 수정 성수대",
            era="dungeon",
            world="dungeon",
            category="water-env",
            zone="both",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["ambient-light", "puzzle-clue"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[2, 3],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=120,
            se="magic_chime",
            tags=["세이브포인트", "여신상", "성수대", "수정", "축복"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-save-goddess-crystal-fount.png",
            frames_img=animate_save_goddess_fount(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-save-goddess-crystal-fount.png")
            ),
        ),
        # 8. Gear lever mechanism switch
        dict(
            id="f9-gear-lever-switch",
            name="던전 태엽 기어 레버 장치",
            era="dungeon",
            world="dungeon",
            category="machine",
            zone="indoor",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["puzzle-clue"],
            motion="toggle-switch",
            playback="toggle",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.92,
            frameMs=105,
            se="metal_latch",
            tags=["레버", "기어", "스위치", "태엽장치", "퍼즐"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-gear-lever-mechanism-box.png",
            frames_img=animate_gear_lever_switch(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-gear-lever-mechanism-box.png")
            ),
        ),
        # 9. Retracted floor spike trap
        dict(
            id="f9-floor-spike-trap",
            name="바닥 철창 가시 함정 돌출",
            era="dungeon",
            world="dungeon",
            category="gimmick",
            zone="indoor",
            mount="floor",
            genres=["adventure", "horror", "puzzle-escape"],
            roles=["hazard-trap"],
            motion="toggle-switch",
            playback="oneshot",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.88,
            frameMs=95,
            se="metal_grate",
            tags=["가시함정", "바닥함정", "스파이크", "트랩", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-retracted-floor-spike-trap.png",
            frames_img=animate_floor_spike_trap(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-retracted-floor-spike-trap.png")
            ),
        ),
        # 10. Poison spore pod burst
        dict(
            id="f9-poison-spore-burst",
            name="맹독 포자 주머니 파열",
            era="dungeon",
            world="dungeon",
            category="breakable",
            zone="both",
            mount="floor",
            genres=["adventure", "life-survival"],
            roles=["hazard-trap", "loot"],
            motion="smash-break",
            playback="break",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.90,
            frameMs=110,
            se="pot_smash",
            tags=["독포자", "포자주머니", "독안개", "파열", "던전"],
            sourcePng="tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-poison-spore-pod-nest.png",
            frames_img=animate_poison_spore_burst(
                str(ROOT / "tiledata/fantasy-ogv2-280/track4-dungeon/pieces/bd-v8-dng-poison-spore-pod-nest.png")
            ),
        ),
        # 11. Alchemy ruby cauldron
        dict(
            id="f9-alchemy-ruby-cauldron",
            name="연금술 루비 비약 가마솥",
            era="fantasy",
            world="fantasy",
            category="light-fire",
            zone="indoor",
            mount="floor",
            genres=["adventure", "life-survival", "puzzle-escape"],
            roles=["ambient-light", "puzzle-clue"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=115,
            se="water_splash",
            tags=["연금술", "가마솥", "루비포션", "비약", "마법공방"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-bubbling-ruby-cauldron.png",
            frames_img=animate_bubbling_cauldron(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-bubbling-ruby-cauldron.png")
            ),
        ),
        # 12. Royal marble hearth fire
        dict(
            id="f9-royal-hearth-fire",
            name="왕실 대리석 벽난로 장작불",
            era="fantasy",
            world="fantasy",
            category="light-fire",
            zone="indoor",
            mount="wall",
            genres=["adventure", "romance-daily"],
            roles=["ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[3, 3],
            anchorX=0.5,
            anchorY=0.95,
            frameMs=115,
            se="fire_ignite",
            tags=["왕실벽난로", "대리석벽난로", "장작불", "궁전", "실내"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-palace-hearth-mantelpiece.png",
            frames_img=animate_enclosed_hearth_loop(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-palace-hearth-mantelpiece.png"),
                fire_box=(16, 28, 31, 42),
                sparks_out=False,
            ),
        ),
        # 13. Blacksmith blast furnace
        dict(
            id="f9-smith-blast-furnace",
            name="대장간 벽돌 화덕 용광로",
            era="fantasy",
            world="fantasy",
            category="light-fire",
            zone="indoor",
            mount="floor",
            genres=["adventure", "life-survival"],
            roles=["ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[3, 3],
            anchorX=0.5,
            anchorY=0.95,
            frameMs=105,
            se="fire_ignite",
            tags=["대장간", "용광로", "화덕", "불티", "단조"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-smith-brick-forge-hood.png",
            frames_img=animate_enclosed_hearth_loop(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-smith-brick-forge-hood.png"),
                fire_box=(14, 24, 33, 32),
                ember_box=(20, 38, 27, 44),
                sparks_out=True,
            ),
        ),
        # 14. Kingdom padlock treasure coffer
        dict(
            id="f9-padlock-chest-duo",
            name="왕국 자물쇠 보물상자 열기",
            era="fantasy",
            world="fantasy",
            category="container",
            zone="indoor",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["loot"],
            motion="hinge-lid",
            playback="toggle",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=105,
            se="chest_open",
            tags=["자물쇠상자", "왕국보물상자", "금화상자", "보관함", "판타지"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-gilded-treasure-coffer.png",
            frames_img=A.animate_hinged_lid_padded(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-gilded-treasure-coffer.png"),
                lid_box=(4, 6, 27, 15),
                seam_y=16,
                pad_top=4,
                loot_style="gold",
                flip_lid=True,
            ),
        ),
        # 15. Cathedral reliquary glass shrine
        dict(
            id="f9-cathedral-reliquary",
            name="대성당 성유물 보관장 개폐",
            era="fantasy",
            world="fantasy",
            category="container",
            zone="indoor",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["loot", "puzzle-clue"],
            motion="swing-double",
            playback="toggle",
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=115,
            se="magic_chime",
            tags=["대성당", "성유물", "성배", "보관장", "양문"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-reliquary-glass-shrine.png",
            frames_img=animate_cathedral_reliquary(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-reliquary-glass-shrine.png")
            ),
        ),
        # 16. Bakery stone dome oven
        dict(
            id="f9-bakery-dome-oven",
            name="아치형 빵집 돌가마 불길",
            era="fantasy",
            world="fantasy",
            category="light-fire",
            zone="indoor",
            mount="floor",
            genres=["adventure", "life-survival", "romance-daily"],
            roles=["ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[3, 3],
            anchorX=0.5,
            anchorY=0.95,
            frameMs=115,
            se="fire_ignite",
            tags=["빵가마", "돌가마", "화덕", "베이커리", "연기"],
            sourcePng="tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-bakery-stone-dome-oven.png",
            frames_img=animate_enclosed_hearth_loop(
                str(ROOT / "tiledata/fantasy-ogv2-280/track1-interior/pieces/abi-ogv2-bakery-stone-dome-oven.png"),
                fire_box=(16, 21, 29, 29),
                chimney_xy=(24, 3),
                sparks_out=False,
            ),
        ),
        # 17. Oasis palace ivory-inlay wardrobe
        dict(
            id="f9-desert-ivory-wardrobe",
            name="오아시스 궁전 자개 상감 옷장",
            era="fantasy",
            world="desert",
            category="container",
            zone="indoor",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["loot", "hide"],
            motion="swing-double",
            playback="toggle",
            footprint=[2, 3],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=115,
            se="wood_creak",
            tags=["사막", "오아시스궁전", "옷장", "상감", "은신"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-desert/pieces/de-ogv2-palace-ivory-inlay-wardrobe.png",
            frames_img=A.animate_double_door_from_source(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-desert/pieces/de-ogv2-palace-ivory-inlay-wardrobe.png"),
                left_box=(6, 13, 15, 39),
                right_box=(16, 13, 25, 39),
                cavity_box=(7, 14, 24, 38),
                pad_x=6,
                pad_y_bot=3,
                contents="clothes",
                shelves=[31],
            ),
        ),
        # 18. Desert brass magic lamp / incense pedestal
        dict(
            id="f9-desert-magic-lamp-pedestal",
            name="사막 황동 요술 향로 램프",
            era="fantasy",
            world="desert",
            category="light-fire",
            zone="both",
            mount="floor",
            genres=["adventure", "puzzle-escape"],
            roles=["ambient-light", "puzzle-clue"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[1, 2],
            anchorX=0.5,
            anchorY=0.94,
            frameMs=115,
            se="magic_chime",
            tags=["사막", "요술램프", "황동향로", "신비연기", "오아시스"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-desert/pieces/de-ogv2-frankincense-gold-burner.png",
            frames_img=animate_desert_magic_lamp(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-desert/pieces/de-ogv2-frankincense-gold-burner.png")
            ),
        ),
        # 19. Pirate sunken doubloon chest
        dict(
            id="f9-pirate-sunken-chest",
            name="난파선 인양 금화 보물상자",
            era="fantasy",
            world="pirate",
            category="container",
            zone="both",
            mount="floor",
            genres=["adventure"],
            roles=["loot"],
            motion="hinge-lid",
            playback="toggle",
            footprint=[3, 2],
            anchorX=0.5,
            anchorY=0.92,
            frameMs=110,
            se="chest_heavy",
            tags=["해적", "난파선", "보물상자", "금화더미", "더블룬"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-pirate/pieces/pi-ogv2-overflowing-doubloon-chest-pile.png",
            frames_img=animate_pirate_sunken_chest(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-pirate/pieces/pi-ogv2-overflowing-doubloon-chest-pile.png")
            ),
        ),
        # 20. Pirate heavy naval deck cannon
        dict(
            id="f9-pirate-deck-cannon",
            name="해적 청동 함포 포구 발사",
            era="fantasy",
            world="pirate",
            category="machine",
            zone="outdoor",
            mount="floor",
            genres=["adventure"],
            roles=["hazard-trap", "puzzle-clue"],
            motion="toggle-switch",
            playback="oneshot",
            footprint=[2, 2],
            anchorX=0.55,
            anchorY=0.92,
            frameMs=100,
            se="cannon_boom",
            tags=["해적", "함포", "대포", "포격", "갑판"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-pirate/pieces/pi-ogv2-heavy-naval-cannon-carriage.png",
            frames_img=animate_pirate_deck_cannon(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-pirate/pieces/pi-ogv2-heavy-naval-cannon-carriage.png")
            ),
        ),
        # 21. Gothic velvet vampire coffin
        dict(
            id="f9-gothic-vampire-coffin",
            name="고딕 벨벳 뱀파이어 관 열기",
            era="fantasy",
            world="fantasy",
            category="container",
            zone="indoor",
            mount="floor",
            genres=["horror", "adventure", "puzzle-escape"],
            roles=["loot", "hide", "puzzle-clue"],
            motion="lid-aside",
            playback="toggle",
            footprint=[2, 3],
            anchorX=0.45,
            anchorY=0.94,
            frameMs=120,
            se="stone_scrape",
            tags=["고딕", "뱀파이어", "관", "벨벳", "은신"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-gothic/pieces/gm-ogv2-vampire-rose-coffin-open.png",
            frames_img=animate_gothic_vampire_coffin(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-gothic/pieces/gm-ogv2-vampire-rose-coffin-open.png")
            ),
        ),
        # 22. Gothic cursed midnight candelabra-clock stand
        dict(
            id="f9-gothic-cursed-clock",
            name="고딕 저주 자정 촛대 시계탑",
            era="fantasy",
            world="fantasy",
            category="machine",
            zone="indoor",
            mount="floor",
            genres=["horror", "puzzle-escape", "adventure"],
            roles=["puzzle-clue", "ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[1, 3],
            anchorX=0.5,
            anchorY=0.95,
            frameMs=120,
            se="clock_chime",
            tags=["고딕", "자정", "추스윙", "저주촛대", "발광"],
            sourcePng="tiledata/fantasy-ogv2-280/track3-gothic/pieces/gm-ogv2-silver-candelabra-floor-tall.png",
            frames_img=animate_gothic_cursed_clock(
                str(ROOT / "tiledata/fantasy-ogv2-280/track3-gothic/pieces/gm-ogv2-silver-candelabra-floor-tall.png")
            ),
        ),
        # 23. Adventurer camp tripod stewpot
        dict(
            id="f9-camp-tripod-stewpot",
            name="야영지 삼각대 스튜 모닥불",
            era="fantasy",
            world="fantasy",
            category="light-fire",
            zone="outdoor",
            mount="floor",
            genres=["adventure", "life-survival"],
            roles=["ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[2, 2],
            anchorX=0.5,
            anchorY=0.92,
            frameMs=115,
            se="fire_ignite",
            tags=["야영지", "모닥불", "삼각대솥", "스튜", "캠프"],
            sourcePng="tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-campfire-tripod-stewpot.png",
            frames_img=animate_camp_tripod_stewpot(
                str(ROOT / "tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-campfire-tripod-stewpot.png")
            ),
        ),
        # 24. Royal plaza griffin fountain
        dict(
            id="f9-plaza-griffin-fountain",
            name="왕도 광장 그리핀 대분수",
            era="fantasy",
            world="fantasy",
            category="water-env",
            zone="outdoor",
            mount="floor",
            genres=["adventure", "romance-daily", "life-survival"],
            roles=["ambient-light"],
            motion="activate-loop",
            playback="loopAfterOpen",
            loopFromFrame=1,
            footprint=[4, 4],
            anchorX=0.5,
            anchorY=0.92,
            frameMs=120,
            se="water_splash",
            tags=["왕도", "광장", "그리핀분수", "분수대", "수면파문"],
            sourcePng="tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-hero-griffin-fountain.png",
            frames_img=animate_griffin_fountain(
                str(ROOT / "tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-hero-griffin-fountain.png")
            ),
        ),
    ]

    for it in items:
        it["wave"] = "wave9-fantasy-kingdom"
        it["frames"] = len(it["frames_img"])
        it["frameWidth"], it["frameHeight"] = it["frames_img"][0].size
        TAX.enrich_taxonomy(it)
    return items


if __name__ == "__main__":
    import harness as H

    gate_strip = getattr(H, "gate_strip", H.check_strip_gate)
    wave_tag = "wave9-fantasy-kingdom"
    built = build_wave9()
    assert len(built) == 24, f"Expected 24 items, got {len(built)}"
    save_and_audit(built, wave_tag)

    out_dir = ROOT / "qa-runs/harnesses/interactive-props" / wave_tag
    seed_meta = H.load_seed()
    allowed_eras = set(seed_meta["eras"])
    allowed_motions = set(seed_meta["motions"])
    allowed_playbacks = set(seed_meta["playbacks"])

    passed = 0
    for it in built:
        iid = it["id"]
        rec = TAX.enrich_taxonomy({k: v for k, v in it.items() if k != "frames_img"})
        assert rec["era"] in allowed_eras, f"{iid}: bad era {rec['era']}"
        assert rec["world"] in TAX.WORLDS, f"{iid}: bad world {rec['world']}"
        assert rec["category"] in TAX.CATEGORIES, f"{iid}: bad category {rec['category']}"
        assert rec["zone"] in TAX.ZONES, f"{iid}: bad zone {rec['zone']}"
        assert rec["mount"] in TAX.MOUNTS, f"{iid}: bad mount {rec['mount']}"
        assert rec["genres"] and all(g in TAX.GENRES for g in rec["genres"]), f"{iid}: bad genres {rec['genres']}"
        assert rec["roles"] and all(r in TAX.ROLES for r in rec["roles"]), f"{iid}: bad roles {rec['roles']}"
        assert rec["motion"] in allowed_motions, f"{iid}: bad motion {rec['motion']}"
        assert rec["playback"] in allowed_playbacks, f"{iid}: bad playback {rec['playback']}"
        assert (ROOT / rec["sourcePng"]).exists(), f"{iid}: missing sourcePng {rec['sourcePng']}"

        strip_path = out_dir / f"{iid}.png"
        errs, warns = gate_strip(rec, strip_path)
        assert not errs, f"{iid} failed gate_strip: {errs}"
        if warns:
            print(f"  WARN {iid}: {warns}")
        passed += 1

    print(f"GATE SELF-TEST OK: {passed}/{len(built)} strips passed gate_strip with 0 errors.")
