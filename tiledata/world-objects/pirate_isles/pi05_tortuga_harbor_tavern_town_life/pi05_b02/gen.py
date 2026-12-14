#!/usr/bin/env python3
"""PI05 pi05_b02 generator — Cannonball Forge Hearth, Moored Harbor Rowboat Dinghy, Tavern Sign & Sharkjaw Net Rack."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    brass_lantern_34,
    cleanup_and_selout,
    coral_plinth,
    flame_cluster_34,
    grounded_shadow,
    new_canvas,
    rope_coil_34,
    rum_barrel_34,
    ship_wheel_34,
    tex_brick,
    tex_cluster,
    tex_plank,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _draw_cannonball(c, cx: int, cy: int, r: int = 2, *, hot: bool = False) -> None:
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                if hot:
                    mat, t = ("orange", 5) if (dx <= 0 and dy <= 0) else ("aka", 6 if dy <= 0 else 4)
                else:
                    if dx <= -1 and dy <= -1:
                        mat, t = "steel", 6
                    elif dx <= 0 and dy <= 0:
                        mat, t = "steel", 4
                    elif dy <= 0 or dx <= 0:
                        mat, t = "kuro", 4
                    else:
                        mat, t = "kuro", 2
                c.P(cx + dx, cy + dy, mat, t)


def draw_cannonball_forge_hearth() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 3, 43, 42, 3)
    # Heavy red-terracotta brick & coral-stone foundry forge body (left + center)
    c.box3(4, 20, 28, 7, 17, "brick", tt=5, ft=3, seed=101)
    c.F(5, 27, 26, 15, lambda wx, wy, lx, ly: tex_brick(wx, wy, "brick", 3, course=4, blen=7, s=11))
    # Coral-stone corner quoins & cast-iron hearth apron lip
    for qy in range(27, 42, 4):
        c.R(4, qy, 3, 2, "stone", 4)
        c.R(29, qy, 3, 2, "stone", 3)
    c.HL(8, 26, 20, "kuro", 5)
    # Riveted cast-iron trapezoidal chimney hood rising at back-center
    for dy in range(16):
        py = 4 + dy
        hw = 12 + int(round(dy * 0.65))
        hx = 18 - hw // 2
        for dx in range(hw):
            px = hx + dx
            nx = (dx - hw * 0.5) / max(1.0, hw * 0.5)
            t = 5 if nx < -0.25 else (4 if nx < 0.25 else 2)
            if dy in (0, 7, 15):
                t = min(6, t + 1)
            c.P(px, py, "kuro", t)
            if dy in (7, 14) and dx % 4 == 2:
                c.P(px, py, "steel", 6)  # iron rivets
    c.box3(12, 2, 12, 2, 3, "steel", tt=5, ft=3, seed=105)
    # Side wrought-iron jib rack on upper right holding foundry tongs & casting ladle (anchors cell (2,0)!)
    c.HL(25, 7, 17, "steel", 5)
    c.line(25, 11, 31, 7, "kuro", 4)
    c.VL(34, 8, 7, "steel", 4)  # hanging iron ladle
    c.R(33, 14, 3, 2, "kuro", 5)
    c.VL(39, 8, 6, "cha", 5)    # hanging brass caliper/tongs
    # Warm rising forge smoke curl at top
    c.P(16, 1, "coolwhite", 5)
    c.P(19, 0, "coolwhite", 4)
    # Deep arched foundry firebox mouth + roaring coal bed
    for dy in range(11):
        py = 26 + dy
        aw = 14 if dy >= 3 else (11 if dy == 2 else 7)
        ax = 18 - aw // 2
        c.HL(ax, py, aw, "darkwood", 1)
    c.HL(12, 35, 12, "red", 4)
    c.HL(13, 36, 10, "aka", 6)
    flame_cluster_34(c, 18, 35, 6, 9, seed=109)
    # White-hot freshly cast cannonball gripped in iron tongs on hearth apron
    _draw_cannonball(c, 12, 24, r=2, hot=True)
    c.line(6, 23, 10, 24, "steel", 5)
    # Right side: timber-and-leather forge bellows + iron shot-garland pyramid of cannonballs
    c.box3(33, 18, 11, 5, 8, "wood", tt=5, ft=3, seed=113)
    c.HL(34, 20, 9, "cha", 6)
    c.tube(30, 34, 24, "steel", t=4, th=2)  # iron blast pipe
    c.post(42, 12, 19, "darkwood", w=2, t=4)  # bellows lever
    # Timber shot-garland tray + gleaming 3D pyramid of 6 cast-iron cannonballs at front-right
    c.box3(32, 38, 14, 3, 4, "cedar", tt=4, ft=3, seed=117)
    for bx, by in ((35, 36), (39, 36), (43, 36), (37, 33), (41, 33), (39, 30)):
        _draw_cannonball(c, bx, by, r=2, hot=False)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-cannonball-forge-hearth.png")


def draw_moored_harbor_rowboat_dinghy() -> None:
    c = new_canvas(3, 2, PALETTE)
    # Shimmering turquoise-and-azure harbor ripples cradling the moored hull
    water_ellipse_34(c, 24.0, 20.5, 22.2, 9.4, deep_mat="blue", ripple_mat="teal", foam=True, seed=121)
    # Clinker-built 3/4 wooden harbor rowboat dinghy (pointed bow on left x=5, flat transom stern on right x=42)
    for y in range(7, 25):
        v = (y - 15.0) / 8.5
        arch = math.sqrt(max(0.10, 1.0 - v * v * 0.78))
        x_left = int(round(24 - 19.0 * arch))
        x_right = int(round(24 + 17.5 * min(1.0, arch + 0.12)))  # broader squared transom stern
        for px in range(x_left, x_right + 1):
            nx = (px - 24.0) / 19.0
            is_gunwale = px <= x_left + 1 or px >= x_right - 1 or y in (7, 8)
            if y >= 18:
                # Exterior clinker hull planks above turquoise waterline
                _, t = tex_plank(px, y, "wood", 5 if nx < 0.0 else 3, pitch=2, s=127)
                if y == 24:
                    c.P(px, y, "darkwood", 2)  # tarred waterline strake
                elif y == 18:
                    c.P(px, y, "cedar", 5 if nx < 0.2 else 4)  # bright rub-rail
                else:
                    c.P(px, y, "wood", max(1, min(6, t)))
            elif is_gunwale:
                c.P(px, y, "cedar", 6 if (y <= 10 and nx < 0.2) else 4)
            else:
                # Open 3/4 boat interior: ribbed floorboards + two cedar thwarts (bench seats)
                is_thwart = px in (17, 18, 19, 29, 30, 31)
                is_thwart_shadow = px in (20, 32)
                if is_thwart:
                    c.P(px, y, "cedar", 5 if y < 14 else 4)
                elif is_thwart_shadow:
                    c.P(px, y, "darkwood", 2)
                else:
                    rib = (px % 4 == 0)
                    c.P(px, y, "floorwood", 2 if rib else (4 if y < 13 else 3))
    # Small stowed spiced-rum keg in stern + coiled hemp bow line at bow
    rum_barrel_34(c, 37, 8, 3, 6, wood_mat="maple", head_mat="cedar", hoop_mat="kuro", top_ry=2, seed=131)
    rope_coil_34(c, 11, 13, 3, 2, mat="straw", seed=133)
    # Pair of stowed cedar oars resting across the thwarts with wide paddle blades
    c.line(13, 11, 35, 14, "cedar", 6)
    c.line(14, 15, 36, 12, "cha", 6)
    c.R(33, 13, 5, 2, "cedar", 5)  # oar blade 1
    c.R(34, 11, 5, 2, "cha", 7)    # oar blade 2
    # Mooring painter rope dipping from bow iron ring into turquoise water
    c.P(6, 13, "steel", 5)
    c.line(6, 14, 2, 20, "straw", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-moored-harbor-rowboat-dinghy.png")


def draw_tavern_wheel_lantern_sign() -> None:
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 3, 43, 25, 3)
    # Weathered coral-stone plinth + small tavern rum keg chock at right base
    coral_plinth(c, 4, 36, 13, 3, 7, mat="stone", seed=141)
    rum_barrel_34(c, 22, 34, 4, 8, wood_mat="maple", head_mat="cedar", hoop_mat="kuro", top_ry=2, seed=143)
    # Salvaged ship-timber gallows post + carved top cross-arm
    c.post(7, 5, 37, "darkwood", w=4, t=4)
    c.HL(7, 4, 4, "cha", 6)
    c.P(8, 3, "cha", 7)
    c.tube(5, 28, 7, "wood", t=5, th=3)
    c.P(28, 7, "cha", 6)
    c.line(11, 14, 17, 10, "cedar", 4)
    # Spoked wooden ship's helm wheel mounted prominently on upper post & brace
    ship_wheel_34(c, 13, 18, 6, wood_mat="cedar", rim_mat="cha", hub_mat="yellow")
    # Hanging chain + swaying glowing brass rum-lantern on right overhang
    c.VL(24, 10, 3, "steel", 4)
    brass_lantern_34(c, 24, 14, 4, 9, glow_mat="orange", frame_mat="cha")
    # Suspended carved wooden tavern signboard with golden frothy rum-mug crest
    c.VL(16, 24, 2, "steel", 5)
    c.VL(24, 24, 2, "steel", 5)
    c.box3(14, 26, 13, 2, 6, "cedar", tt=5, ft=3, seed=149)
    c.R(19, 28, 3, 3, "yellow", 5)
    c.HL(19, 27, 3, "white", 6)
    c.P(22, 29, "cha", 6)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-tavern-wheel-lantern-sign.png")


def draw_sharkjaw_fishing_net_rack() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 3, 28, 42, 3)
    # Timber dockside A-frame drying rack (heavy trestle posts + ridge beam + lower bar)
    coral_plinth(c, 4, 24, 8, 2, 4, mat="stone", seed=151)
    coral_plinth(c, 36, 24, 8, 2, 4, mat="stone", seed=153)
    c.post(6, 5, 25, "wood", w=4, t=4)
    c.post(38, 5, 25, "wood", w=4, t=3)
    c.tube(4, 44, 6, "cedar", t=5, th=3)
    c.tube(9, 39, 22, "darkwood", t=3, th=2)
    # Rope lashings at beam joints
    for lx in (7, 8, 39, 40):
        c.VL(lx, 6, 3, "straw", 5)
    # Draped knotted hemp fishing net with catenary sag across the rack
    for x in range(10, 38):
        sag = int(round(2.2 * math.sin((x - 10) / 27.0 * math.pi)))
        for y in range(9, 23 + sag):
            if (x + y) % 3 == 0 or (x - y) % 4 == 0:
                c.P(x, y, "straw" if y < 16 else "soil", 4 if (x + y) % 2 == 0 else 3)
    # Turquoise & emerald blown sea-glass floats lashed along the net
    for fx, fy, fm in ((12, 11, "glass"), (15, 21, "teal"), (33, 12, "teal"), (35, 20, "glass")):
        for dy in range(-2, 2):
            for dx in range(-2, 2):
                if abs(dx) + abs(dy) <= 3:
                    c.P(fx + dx, fy + dy, fm, 5 if (dx <= 0 and dy <= 0) else 3)
        c.P(fx - 1, fy - 1, "coolwhite", 5)
    # Dark wooden trophy plaque behind jaw so the bleached white shark teeth pop cleanly!
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            if (dx / 6.2) ** 2 + (dy / 5.4) ** 2 <= 0.92:
                c.P(24 + dx, 13 + dy, "darkwood", 2 if dy >= 0 else 3)
    # Centerpiece 2px-thick bleached white great-shark jawbone trophy bristling with serrated teeth!
    for angle_i in range(36):
        ang = angle_i * (2.0 * math.pi / 36.0)
        upper = math.sin(ang) < 0
        for r_off, tone in ((0.0, 6 if upper else 5), (-0.9, 5 if upper else 4)):
            jx = int(round(24.0 + (6.2 + r_off) * math.cos(ang)))
            jy = int(round(13.0 + (5.5 + r_off) * math.sin(ang)))
            c.P(jx, jy, "white" if upper else "cream", tone)
        if angle_i % 3 == 0:
            tx = int(round(24.0 + 4.1 * math.cos(ang)))
            ty = int(round(13.0 + 3.6 * math.sin(ang)))
            c.P(tx, ty, "white", 6)
    # Hanging dried silver-blue harbor fish on right side of beam
    for hx in (32, 36):
        c.VL(hx, 8, 2, "straw", 4)
        c.VL(hx, 10, 4, "kawara", 6)
        c.P(hx + 1, 11, "blue", 4)
        c.P(hx, 14, "kawara", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "pi-pi05-sharkjaw-fishing-net-rack.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_cannonball_forge_hearth()
    draw_moored_harbor_rowboat_dinghy()
    draw_tavern_wheel_lantern_sign()
    draw_sharkjaw_fishing_net_rack()
    print(f"[pi05_b02] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
