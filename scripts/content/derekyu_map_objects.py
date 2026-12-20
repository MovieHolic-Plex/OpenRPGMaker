#!/usr/bin/env python3
"""OpenRPGMaker Clean-Slate GBA 3/4 Top-Down Map Object Overhaul for Astra Horizon.

Replaces programmer-art placeholder props in `public/assets/monster-kit/monster-{coast,rooms,overworld,gyms}.png`
with cohesive, razor-sharp 1:1 GBA Pokemon Emerald / Stardew Valley 3/4 top-down pixel art:
  - 16x16 tiny props: exact hand-crafted 1:1 Derek Yu pixel matrices (zero downscaling, #2C223A 1px ink!)
  - 16x32 / 32x16 / 32x32 / 48x32 / 32x48 / 48x48 / 48x80 props: true low-res native-grid pixel art
    with crisp 1px dark indigo-plum outline (#2C223A), warm top-left sunlight, soft bottom contact shadow,
    and zero stray specks — pasted cleanly into their exclusive structureKit tile slots.

Usage:
  python3 scripts/content/derekyu_map_objects.py build --concurrency 5
  python3 scripts/content/derekyu_map_objects.py apply
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/main/char-gen-v3")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chargen_v3 import bust64 as B  # type: ignore
from chargen_v3 import portraits as P  # type: ignore
import derekyu_pixel_craft as D  # type: ignore

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path("/tmp/derekyu-clean-slate/map-objects")

# ─────────────────────────────────────────────────────────────────────────────
# 1. Exact Hand-Crafted 16x16 GBA Derek Yu Pixel-Art Matrices (TRUE 1:1!)
#    Unified GBA outline ink #2C223A, top-left warm sunlight, soft bottom shadow
# ─────────────────────────────────────────────────────────────────────────────
PAL16: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    "s": (28, 22, 42, 76),      # grounded soft contact shadow
    "k": (44, 34, 58, 255),     # crisp GBA dark indigo-plum outline
    # Warm wood ramp
    "w": (232, 184, 118, 255),  # sunlit wood highlight
    "W": (192, 134, 74, 255),   # mid wood
    "d": (132, 82, 46, 255),    # shadow wood
    "D": (86, 52, 34, 255),     # deep wood seam
    # Metal / stone / ceramic ramp
    "h": (248, 248, 242, 255),  # crisp white highlight
    "g": (204, 212, 224, 255),  # light silver/stone
    "G": (146, 158, 178, 255),  # mid silver/stone
    "m": (92, 102, 126, 255),   # dark metal/stone
    # Red / coral ramp
    "r": (244, 112, 92, 255),   # coral highlight
    "R": (214, 62, 58, 255),    # red mid
    "v": (148, 38, 48, 255),    # dark red shadow
    # Blue / azure ramp
    "b": (124, 204, 248, 255),  # sky highlight
    "B": (62, 138, 224, 255),   # cobalt mid
    "n": (42, 82, 156, 255),    # deep blue shadow
    # Yellow / gold / sand ramp
    "y": (252, 232, 124, 255),  # bright gold
    "Y": (228, 178, 62, 255),   # warm amber
    "o": (176, 118, 42, 255),   # ochre shadow
    # Green / emerald ramp
    "e": (152, 228, 116, 255),  # sunlit leaf
    "E": (82, 174, 86, 255),    # mid emerald
    "f": (46, 114, 66, 255),    # dark green
    # Terracotta / cloth
    "t": (218, 128, 92, 255),
    "T": (168, 84, 58, 255),
    "p": (118, 52, 46, 255),
}


def _mat16(rows: list[str]) -> Image.Image:
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), f"Bad 16x16 matrix: {[len(r) for r in rows]}"
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            im.putpixel((x, y), PAL16[ch])
    return im


HAND_16X16: dict[str, list[str]] = {
    "beachball": [
        "................",
        "................",
        ".....kkkkkk.....",
        "...kkrhhbbBkk...",
        "..krrhhhbBBnnk..",
        "..kRRhhbbbbnBk..",
        ".kRRYyhhbBBBBnk.",
        ".kRRyyhhBBBBBnk.",
        ".kRRYYhhgBBBnnk.",
        ".kvRYYggGBBnnnk.",
        "..kvYYgggGnnnk..",
        "..kvooGGGGnnk...",
        "...kkoGGGGkk....",
        "....skkkkks.....",
        ".....sssss......",
        "................",
    ],
    "bucket": [
        "................",
        ".....kkkkkk.....",
        "....kgGGGGgk....",
        "...kbbhhhhbbk...",
        "..kbbByyyYBBnk..",
        "..kBkkYYYYkkBk..",
        "..kBbbbbbbBBnk..",
        "..kBbbBBBBBBnk..",
        "..kBbbBBBBnnnk..",
        "...kBBBBBnnnk...",
        "...kBBBBBnnnk...",
        "...kBnnnBnnnk...",
        "....kknnnnkk....",
        "....skkkkkks....",
        ".....ssssss.....",
        "................",
    ],
    "swimring": [
        "................",
        "................",
        "....kkkkkkkk....",
        "..kkhhrRRrhhkk..",
        ".khhrRRvvRRrhhk.",
        ".khrRkk..kkRrhk.",
        ".kRRk..ss..kRRk.",
        ".kRRk.ssss.kRRk.",
        ".kvRk..ss..kRvk.",
        ".khhvkk..kkvhhk.",
        ".kggvvvRRvvvggk.",
        "..kkGGvvvvGGkk..",
        "....kkkkkkkk....",
        "....ssssssss....",
        "................",
        "................",
    ],
    "crate": [
        "................",
        "..kkkkkkkkkkkk..",
        ".kwwwwwwwwwwwWk.",
        ".kwWWWWWWWWWWdk.",
        ".kWkkkkkkkkkkdk.",
        ".kWkwWWWWWWdkdk.",
        ".kWkwWWwwWWdkdk.",
        ".kWkwWwwWWWdkdk.",
        ".kWkwWWWWWddkdk.",
        ".kWkwWWWWdddkdk.",
        ".kWkwWWWddddkdk.",
        ".kWkkkkkkkkkkdk.",
        ".kddDDDDDDDDddk.",
        "..kkkkkkkkkkkk..",
        "..ssssssssssss..",
        "................",
    ],
    "barrel": [
        "................",
        "....kkkkkkkk....",
        "..kkwwwwwwwwkk..",
        ".kwwWWWWWWWWddk.",
        ".kggGGGGGGGGmmk.",
        ".kWwWWWWWWWdDdk.",
        ".kWwWWwWWWWdDdk.",
        ".kWwWWwWWWWdDdk.",
        ".kWwWWWWWWWdDdk.",
        ".kggGGGGGGGGmmk.",
        ".kWdWWWWWWWdDdk.",
        ".kddDDDDDDDDddk.",
        "..kkDDDDDDDDkk..",
        "...skkkkkkkks...",
        "....ssssssss....",
        "................",
    ],
    "basket_fish": [
        "................",
        "................",
        "....kkk..kkk....",
        "...khbbkkbhgk...",
        "..kbbhGbbhGGgk..",
        "..kwwGGGGGGWWk..",
        ".kwwWWWWWWWWddk.",
        ".kWDwDWwDWwDWdk.",
        ".kWWWDWWWDWWWdk.",
        "..kWDwDWwDWwdk..",
        "..kWWWDWWWDWdk..",
        "...kddddddddk...",
        "...skkkkkkkks...",
        "....ssssssss....",
        "................",
        "................",
    ],
    "basket_fruit": [
        "................",
        "................",
        "....kkkeeekk....",
        "...krRyeEyrRk...",
        "..krRRYeeRRvRk..",
        "..kwwRRYYRRWWk..",
        ".kwwWWWWWWWWddk.",
        ".kWDwDWwDWwDWdk.",
        ".kWWWDWWWDWWWdk.",
        "..kWDwDWwDWwdk..",
        "..kWWWDWWWDWdk..",
        "...kddddddddk...",
        "...skkkkkkkks...",
        "....ssssssss....",
        "................",
        "................",
    ],
    "jar_a": [
        "................",
        ".....kkkkkk.....",
        "....kttTTppk....",
        ".....kTTppk.....",
        "...kkttTTTppk...",
        "..kttTTTTTTppk..",
        "..kttTTTTTTppk..",
        "..kTTTTTTTTppk..",
        "..kTTTTTTTpppk..",
        "..kTTppppppppk..",
        "...kTTppppppk...",
        "....kppppppk....",
        "....skkkkkks....",
        ".....ssssss.....",
        "................",
        "................",
    ],
    "jar_c": [
        "................",
        "......kkkk......",
        ".....kyYYok.....",
        "....kkRRRRkk....",
        "...kyyYYYYook...",
        "..kyyYYYYYYook..",
        "..kyYYYYYYYook..",
        "..kyYYYYYYYook..",
        "..kYYYYYYYYook..",
        "..kYYYYoooookk..",
        "..kYYooooooook..",
        "...kooooooook...",
        "...skkkkkkkks...",
        "....ssssssss....",
        "................",
        "................",
    ],
    "sign": [
        "................",
        "..kkkkkkkkkkkk..",
        ".kwwwwwwwwwwwWk.",
        ".kwWWWWWWWWWWdk.",
        ".kwWddddddddWdk.",
        ".kwWWWWWWWWWWdk.",
        ".kwWddddddWWWdk.",
        ".kddddddddddddk.",
        "..kkkkkWWkkkkk..",
        "......kWdk......",
        "......kWdk......",
        "......kWdk......",
        ".....skddks.....",
        ".....ssssss.....",
        "................",
        "................",
    ],
    "h_clock": [
        "................",
        "................",
        "....kkkkkkkk....",
        "...kwwWWWWddk...",
        "..kwkhhhhhhkdk..",
        "..kWkhghkhhkdk..",
        "..kWkhghkhhkdk..",
        "..kWkhhhkkkWdk..",
        "..kWkhghghhkdk..",
        "..kWkgghgggkdk..",
        "...kdkkkkkkddk..",
        "....kkkkkkkk....",
        ".....ssssss.....",
        "................",
        "................",
        "................",
    ],
    "h_bin": [
        "................",
        "................",
        "....kkkkkkkk....",
        "...khhggggGGk...",
        "...kggGGGGmmk...",
        "...kkkkkkkkkk...",
        "...kgGGgGGmmk...",
        "...kgGGgGGmmk...",
        "...kgGGgGGmmk...",
        "...kgGGgGGmmk...",
        "...kGGmmmmmmk...",
        "....kmmmmmmk....",
        "....skkkkkks....",
        ".....ssssss.....",
        "................",
        "................",
    ],
    "h_chair_l": [
        "................",
        "................",
        "....kkkkkkkk....",
        "...kwwwwwwwWk...",
        "...kWddddddWk...",
        "...kwwwwwwwWk...",
        "...kwyyyyYYWk...",
        "...kwyyyyYYWk...",
        "...kwYYYYooWk...",
        "...kddddddddk...",
        "...kWdk..kWdk...",
        "...kddk..kddk...",
        "...skks..skks...",
        "....ss....ss....",
        "................",
        "................",
    ],
    "h_chair_r": [
        "................",
        "................",
        "....kkkkkkkk....",
        "...kwwwwwwwWk...",
        "...kWddddddWk...",
        "...kwwwwwwwWk...",
        "...kwyyyyYYWk...",
        "...kwyyyyYYWk...",
        "...kwYYYYooWk...",
        "...kddddddddk...",
        "...kWdk..kWdk...",
        "...kddk..kddk...",
        "...skks..skks...",
        "....ss....ss....",
        "................",
        "................",
    ],
    "h_console": [
        "................",
        "................",
        "................",
        "....kkkkkkkk....",
        "...khhggggGGk...",
        "...kgBBBBGGmk...",
        "...kgGmmGGrmk...",
        "...kggGGGGmmk...",
        "...kGGmmmmmmk...",
        "....kkk..kkk....",
        "...kmk....kmk...",
        "..kmmkk..kmmkk..",
        "..skkk....kkks..",
        "................",
        "................",
        "................",
    ],
    "h_poster": [
        "................",
        "...kkkkkkkkkk...",
        "..khhgggggggGk..",
        "..kgbbbbbbybGk..",
        "..kgbbbbbyybGk..",
        "..kgbEEbbbbbGk..",
        "..kgEEEEbEEbGk..",
        "..kgeEEEEEeEGk..",
        "..kgfffEEfffGk..",
        "..kgGGggggGGGk..",
        "...kkkkkkkkkk...",
        "....ssssssss....",
        "................",
        "................",
        "................",
        "................",
    ],
    "lab_chair": [
        "................",
        "....kkkkkkkk....",
        "...keeeeeeEEk...",
        "...keEEEEEEfk...",
        "...kEffffffEk...",
        "...kkkkkkkkkk...",
        "..kgeeeeeeEEgk..",
        "..kgEEEEEEEfgk..",
        "..kgmffffffmgk..",
        "...kkmmmmmmkk...",
        "......kGGk......",
        "....kkGmmGkk....",
        "...kmmk..kmmk...",
        "....ss....ss....",
        "................",
        "................",
    ],
    "c_sofa_b": [
        "................",
        "..kkkkkkkkkkkk..",
        ".kbbbbbbbbbbBBk.",
        ".kbBBBBBBBBBBnk.",
        ".kBkkkkkkkkkkBk.",
        ".kBkbBBBBBBnkBk.",
        ".kBkbbbbBBBnkBk.",
        ".kBkBBBBBBBnkBk.",
        ".kBkBBBBnnnnkBk.",
        ".kBkkkkkkkkkkBk.",
        ".knnnnnnnnnnnnk.",
        "..kddk....kddk..",
        "..skks....skks..",
        "................",
        "................",
        "................",
    ],
    "c_sofa_y": [
        "................",
        "..kkkkkkkkkkkk..",
        ".kyyyyyyyyyyYYk.",
        ".kyYYYYYYYYYYok.",
        ".kYkkkkkkkkkkYk.",
        ".kYkyYYYYYYokYk.",
        ".kYkyyyyYYYokYk.",
        ".kYkYYYYYYYokYk.",
        ".kYkYYYYooookYk.",
        ".kYkkkkkkkkkkYk.",
        ".kooooooooooook.",
        "..kddk....kddk..",
        "..skks....skks..",
        "................",
        "................",
        "................",
    ],
    "m_box": [
        "................",
        "..kkkkkkkkkkkk..",
        ".kwwwwwwwwwwwWk.",
        ".kwWWWWWWWWWWdk.",
        ".kWWWWggWWWWddk.",
        ".kWWkkggkkWWddk.",
        ".kWWWWWWWWWWddk.",
        ".kWWddWWWWWWddk.",
        ".kWWddWWWWWWddk.",
        ".kWWWWWWWWWWddk.",
        ".kddddddddddddk.",
        "..kkkkkkkkkkkk..",
        "..ssssssssssss..",
        "................",
        "................",
        "................",
    ],
    "jar_b": [
        "................",
        "................",
        ".....kkkkkk.....",
        "....kbbBBnnk....",
        ".....kkBBkk.....",
        "....kbbBBBnk....",
        "...kbbbBBBBnk...",
        "...kbbBBBBnnk...",
        "...kbBBBBBnnk...",
        "...kBBBBnnnnk...",
        "....kBBnnnnk....",
        ".....knnnnk.....",
        ".....skkkks.....",
        "......ssss......",
        "................",
        "................",
    ],
    "planter": [
        "................",
        "....kk..kk......",
        "...keEkkEeEkk...",
        "..keeEryEeeEfk..",
        "..kEEyrrEryEfk..",
        "..kffEEEEEffkk..",
        ".kkkkkkkkkkkkkk.",
        ".kwwwwwwwwwwwWk.",
        ".kwWWWWWWWWWWdk.",
        ".kWWdWWWWWWdWdk.",
        ".kWWWWWWWWWWWdk.",
        ".kddddddddddddk.",
        "..kkkkkkkkkkkk..",
        "..ssssssssssss..",
        "................",
        "................",
    ],
    "sandrock": [
        "................",
        "................",
        "................",
        ".....kkkkkk.....",
        "...kkhhggggkk...",
        "..khhggggGGGGk..",
        ".khggggGGGGmmmk.",
        ".kgggGGGGmmmmmk.",
        ".kGGGGGmmmmmmmk.",
        "..kGGmmmmmmmmk..",
        "...kkmmmmmmkk...",
        "....skkkkkks....",
        ".....ssssss.....",
        "................",
        "................",
        "................",
    ],
    "bollard": [
        "................",
        "................",
        ".....kkkkkk.....",
        "....khhgggGk....",
        "...khhggggGGk...",
        "....kkGGGGkk....",
        ".....kgGGmk.....",
        ".....kgGGmk.....",
        ".....kGGmmk.....",
        "....kGGmmmmk....",
        "...kGGmmmmmmk...",
        "...skkkkkkkks...",
        "....ssssssss....",
        "................",
        "................",
        "................",
    ],
    "buoy": [
        "................",
        "......kkkk......",
        ".....khhggk.....",
        "....krrrrRRk....",
        "...krrrRRRRvk...",
        "...khhggggGGk...",
        "...khhggggGGk...",
        "...krrrRRRRvk...",
        "...krrRRRRvvk...",
        "....kRRRRvvk....",
        "....kbbbbBBk....",
        ".....kkkkkk.....",
        "......ssss......",
        "................",
        "................",
        "................",
    ],
}

# ─────────────────────────────────────────────────────────────────────────────
# 2. Medium & Large Map Objects (TRUE 1:1 Native Grid GBA 3/4 Top-Down Props!)
# ─────────────────────────────────────────────────────────────────────────────
PROP_RULES = (
    "STRICT GBA POKEMON EMERALD / MINISH CAP / STARDEW VALLEY 3/4 TOP-DOWN RPG MAP OBJECT PIXEL ART: "
    "VIEWPOINT: Classic 3/4 top-down JRPG overworld/interior perspective (both top surface and front face clearly visible, straight horizontal/vertical alignment — NEVER isometric diagonal, NEVER flat 2D side-view!). "
    "PIXEL PRECISION: Draw at TRUE chunky native pixel resolution matching the exact requested WxH art-pixel size (each art pixel is a big solid square block, ZERO fine high-res micro-details, ZERO anti-aliasing, ZERO blur, ZERO stray floating black pixels!). "
    "OUTLINE & LIGHTING: Crisp continuous 1px dark indigo-plum outline (#2C223A, ZERO pure #000000 black) touching the flat #FF00FF magenta background directly, warm sunlight from TOP-LEFT, cool shaded undersides, rich 12-to-16 color GBA palette. "
    "STRICTLY FORBIDDEN: ZERO dark sticker halo, ZERO outer glow, ZERO floor tiles, ZERO room walls, ZERO text, ZERO drop-shadow aura bleeding into magenta — 100% pure flat #FF00FF magenta background!"
)

LARGE_PROPS: list[dict[str, Any]] = [
    # monster-coast (13 medium/large harbor & beach props)
    {"ts": "monster-coast", "name": "parasol_red", "w": 32, "h": 32, "brief": "32x32 3/4 top-down red-and-cream striped coastal beach umbrella parasol with wooden center knob and visible pole beneath"},
    {"ts": "monster-coast", "name": "parasol_blue", "w": 32, "h": 32, "brief": "32x32 3/4 top-down cerulean-blue-and-cream striped coastal beach umbrella parasol with wooden center knob and visible pole beneath"},
    {"ts": "monster-coast", "name": "deckchair", "w": 16, "h": 32, "brief": "16x32 vertical 3/4 top-down wooden beach lounger chair with crisp white-and-cobalt striped cushion and raised headrest"},
    {"ts": "monster-coast", "name": "airmat_teal", "w": 16, "h": 32, "brief": "16x32 vertical 3/4 top-down ribbed seafoam-teal inflatable beach air mattress with puffy top pillow section"},
    {"ts": "monster-coast", "name": "towel_red", "w": 16, "h": 32, "brief": "16x32 vertical 3/4 top-down woven coral-red-and-cream striped beach towel laid flat with crisp cream fringed edges and soft cloth fold"},
    {"ts": "monster-coast", "name": "palm", "w": 32, "h": 48, "brief": "32x48 lush 3/4 top-down tropical coastal palm tree with gently curving warm brown segmented trunk, rich layered emerald-and-lime fronds, and two coconuts"},
    {"ts": "monster-coast", "name": "statue", "w": 16, "h": 32, "brief": "16x32 carved pale ivory-marble seaside town monument statue of a noble little winged dragon/fox perched on a crisp stepped stone pedestal"},
    {"ts": "monster-coast", "name": "bench", "w": 32, "h": 16, "brief": "32x16 horizontal 3/4 top-down warm honey-oak harbor park bench with crisp wooden backrest slats and dark iron armrests/legs"},
    {"ts": "monster-coast", "name": "lamp", "w": 16, "h": 32, "brief": "16x32 classic seaside harbor iron streetlamp post with glowing warm golden glass lantern top and sculpted base"},
    {"ts": "monster-coast", "name": "fountain", "w": 48, "h": 48, "brief": "48x48 ornate circular carved stone harbor plaza fountain filled with sparkling turquoise pixel water and a bright central water spout"},
    {"ts": "monster-coast", "name": "lighthouse", "w": 48, "h": 80, "brief": "48x80 iconic red-and-white striped coastal harbor lighthouse tower with stone base, arched wooden door, tiny windows, and glowing golden glass lantern dome"},
    {"ts": "monster-coast", "name": "rowboat", "w": 32, "h": 16, "brief": "32x16 horizontal 3/4 top-down cozy wooden fishing rowboat with pointed bow on left, plank bench seats, and curved gunwales"},
    {"ts": "monster-coast", "name": "net_rack", "w": 32, "h": 32, "brief": "32x32 3/4 top-down wooden harbor timber frame draped with a draped woven sea-teal fishing net and two red-and-white wooden floats"},

    # monster-rooms (9 lab props)
    {"ts": "monster-rooms", "name": "lab_bigmachine", "w": 48, "h": 48, "brief": "48x48 sleek GBA Pokemon Professor lab energy-analysis chamber: clean curved sapphire-glass dome with crisp white specular highlight over a rounded ivory-and-teal scientific pedestal with blinking amber/cyan status lights (ZERO floating specks!)"},
    {"ts": "monster-rooms", "name": "lab_balltable", "w": 48, "h": 32, "brief": "48x32 iconic GBA Pokemon Lab starter-capsule display table: sleek white-and-teal research table holding THREE crisp round red-and-white Pokeballs neatly arranged in a row on a padded emerald display tray"},
    {"ts": "monster-rooms", "name": "lab_server", "w": 16, "h": 32, "brief": "16x32 vertical GBA research lab data server cabinet: clean light-steel tower with dark display bays and tiny green/cyan/amber LED indicator bars"},
    {"ts": "monster-rooms", "name": "lab_machine", "w": 32, "h": 32, "brief": "32x32 GBA research lab workstation console with glowing cyan waveform CRT monitor, specimen scanner pad, and tidy metallic drawers"},
    {"ts": "monster-rooms", "name": "lab_desk", "w": 32, "h": 32, "brief": "32x32 warm oak professor desk topped with a crisp retro computer monitor, brass microscope, and open cream research notebook"},
    {"ts": "monster-rooms", "name": "lab_chart", "w": 32, "h": 32, "brief": "32x32 pair of neat framed scientific wall posters for a Pokemon lab: left poster showing coastal island map, right poster showing colorful bar chart"},
    {"ts": "monster-rooms", "name": "lab_shelf", "w": 32, "h": 32, "brief": "32x32 crisp GBA laboratory white-steel bookcase packed with neat colorful monster encyclopedias (red, blue, green, gold spines)"},
    {"ts": "monster-rooms", "name": "lab_shelf_free", "w": 32, "h": 32, "brief": "32x32 crisp GBA laboratory freestanding double-tier steel bookshelf packed with colorful research binders and specimen jars"},
    {"ts": "monster-rooms", "name": "plant2", "w": 16, "h": 32, "brief": "16x32 lush GBA indoor potted ficus/palm tree in a clean glazed white-and-terracotta ceramic pot with sunlit emerald leaves"},

    # monster-overworld (15 home, center & mart props)
    {"ts": "monster-overworld", "name": "h_table", "w": 32, "h": 32, "brief": "32x32 cozy GBA RPG warm honey-oak dining table with a soft cream linen table runner down the center and a tiny ceramic vase with two flowers (NO checkerboard!)"},
    {"ts": "monster-overworld", "name": "h_kitchen", "w": 48, "h": 32, "brief": "48x32 cozy GBA home wooden kitchen counter unit: cream countertop with polished steel sink on left, two-burner stovetop with little copper kettle on right, warm oak cabinets below"},
    {"ts": "monster-overworld", "name": "h_cupboard", "w": 16, "h": 32, "brief": "16x32 tall warm oak kitchen china cabinet with glass-paned upper doors showing tidy cream plates and lower drawers"},
    {"ts": "monster-overworld", "name": "h_tv", "w": 16, "h": 32, "brief": "16x32 cozy retro GBA CRT television set with glowing sky-blue screen sitting on a tidy wooden TV stand"},
    {"ts": "monster-overworld", "name": "h_bed", "w": 32, "h": 32, "brief": "32x32 cozy GBA RPG trainer bedroom wooden single bed with fluffy white pillow, folded sky-blue duvet quilt, and warm oak headboard"},
    {"ts": "monster-overworld", "name": "h_desk", "w": 32, "h": 32, "brief": "32x32 cozy trainer bedroom wooden study desk with retro CRT computer monitor, tiny keyboard, and yellow desk lamp"},
    {"ts": "monster-overworld", "name": "h_wardrobe", "w": 16, "h": 32, "brief": "16x32 tall warm oak bedroom double-door wardrobe closet with subtle wood paneling and tiny brass knobs"},
    {"ts": "monster-overworld", "name": "c_healer", "w": 32, "h": 32, "brief": "32x32 iconic GBA Pokemon Center monster recovery machine: glossy white-and-teal medical unit with glowing aqua dome top, 6 neat circular capture-orb cradles, and coral-red cross emblem"},
    {"ts": "monster-overworld", "name": "c_pc", "w": 16, "h": 32, "brief": "16x32 sleek Pokemon Center upright storage PC kiosk terminal with glowing cyan screen and white-and-slate casing"},
    {"ts": "monster-overworld", "name": "c_screen", "w": 32, "h": 32, "brief": "32x32 wall-mounted Pokemon Center wide coastal archipelago digital map monitor with crisp dark bezel and glowing aqua islands"},
    {"ts": "monster-overworld", "name": "c_table", "w": 32, "h": 32, "brief": "32x32 sleek modern Pokemon Center lobby lounge glass-and-silver coffee table with tidy magazine stack"},
    {"ts": "monster-overworld", "name": "m_gondola", "w": 32, "h": 32, "brief": "32x32 crisp GBA Friendly Mart retail shelf gondola stocked neatly with colorful red potions, blue Pokeballs, and yellow item boxes"},
    {"ts": "monster-overworld", "name": "m_fridge", "w": 16, "h": 32, "brief": "16x32 upright Friendly Mart glass-door beverage cooler stocked with tidy rows of sparkling blue, coral, and lemon drink bottles"},
    {"ts": "monster-overworld", "name": "m_freezer", "w": 32, "h": 32, "brief": "32x32 Friendly Mart horizontal glass-top ice cream & snack display chest freezer with neat colorful frozen treats inside"},
    {"ts": "monster-overworld", "name": "plant2", "w": 16, "h": 32, "brief": "16x32 lush GBA indoor potted ficus/palm tree in a clean glazed white-and-terracotta ceramic pot with sunlit emerald leaves"},

    # monster-gyms (2 gym props)
    {"ts": "monster-gyms", "name": "g_statue", "w": 16, "h": 32, "brief": "16x32 iconic GBA Pokemon Gym entrance stone statue of a proud stylized creature emblem on a carved marble plinth with gold leaf plaque"},
    {"ts": "monster-gyms", "name": "gyp_emb_grass", "w": 32, "h": 32, "brief": "32x32 ornate GBA Grass Gym circular golden-and-emerald botanical leaf crest medallion for mounting on a gym wall"},
]


def _fit_prop_exact(nat: Image.Image, tw: int, th: int) -> Image.Image:
    """Fit recovered native prop cleanly into exact (tw, th) pixel canvas with bottom-aligned placement."""
    im = nat.convert("RGBA")
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    crop = im.crop(bb)
    cw, ch = crop.size
    # Leave 1px breathing room on wide edges unless snug
    max_w = max(1, tw - (2 if tw >= 32 else 0))
    max_h = max(1, th - (2 if th >= 32 else 0))
    scale = min(1.0, max_w / cw, max_h / ch)
    if scale < 0.999:
        # Use nearest if very close to 1.0, or clean BOX+alpha-threshold if >1.25x larger
        if scale >= 0.78:
            crop = crop.resize((max(1, round(cw * scale)), max(1, round(ch * scale))), Image.NEAREST)
        else:
            # Preserve solid crisp edges by downscaling RGB with BOX on premultiplied-free canvas
            nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
            crop = crop.resize((nw, nh), Image.Resampling.BOX)
            ca = np.array(crop)
            ca[ca[..., 3] < 128] = (0, 0, 0, 0)
            ca[ca[..., 3] >= 128, 3] = 255
            crop = Image.fromarray(ca, "RGBA")
    nw, nh = crop.size
    out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    x0 = (tw - nw) // 2
    y0 = th - nh - (1 if th - nh >= 2 else 0)
    out.paste(crop, (x0, max(0, y0)), crop)
    out = D.derekyu_polish_64(out, max_colors=16, apply_selout=False)
    return out


def build_props(concurrency: int = 5, force: bool = False, only: list[str] | None = None) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    # 1. Save all exact hand-crafted 16x16 props immediately
    hand_dir = CACHE / "hand16"
    hand_dir.mkdir(parents=True, exist_ok=True)
    for nm, mat in HAND_16X16.items():
        _mat16(mat).save(hand_dir / f"{nm}.png", optimize=True)
    print(f"Built {len(HAND_16X16)} exact 1:1 16x16 hand-crafted props.", flush=True)

    # 2. Generate all medium/large props via true low-res native-grid pipeline
    jobs = [j for j in LARGE_PROPS if (not only or j["name"] in only or f"{j['ts']}/{j['name']}" in only)]
    out_dir = CACHE / "large"
    out_dir.mkdir(parents=True, exist_ok=True)

    def do_one(job: dict[str, Any]):
        t0 = time.time()
        key = f"{job['ts']}__{job['name']}"
        tw, th = job["w"], job["h"]
        raw_p = out_dir / f"raw_{key}.png"
        out_p = out_dir / f"{key}.png"
        target_max = max(tw, th)
        best_nat: Image.Image | None = None
        best_span = 9999
        for attempt in range(2):
            extra = "" if attempt == 0 else f" RETRY: Draw MUCH CHUNKIER pixels — strictly {tw}x{th} art pixels max!"
            prompt = (
                f"Create a single brand-new original GBA 3/4 top-down RPG map prop sprite ({tw}x{th} native art pixels): {job['brief']}. "
                f"CANVAS & SCALE: Centered single object on 100% flat pure magenta #FF00FF background, drawn at EXACT chunky {tw}x{th} art-pixel simplicity so every pixel block is big, bold, and crystal clear. "
                f"{PROP_RULES}{extra}"
            )
            if force or attempt > 0 or not raw_p.exists():
                raw_p.write_bytes(P._generate_with_retry(f"prop-{key}-a{attempt}", prompt, [], "1024x1024"))
            nat = D.recover_grid_clean(Image.open(raw_p).convert("RGB"))
            bb = nat.getbbox()
            span = max(bb[2] - bb[0], bb[3] - bb[1]) if bb else 999
            if span < best_span:
                best_span = span
                best_nat = nat
            if span <= max(target_max + 24, 64):
                break
        assert best_nat is not None
        prop = _fit_prop_exact(best_nat, tw, th)
        prop.save(out_p, optimize=True)
        print(f"[prop:{key:34s}] {time.time()-t0:5.1f}s | target={tw}x{th} nat_span={best_span}px", flush=True)
        return key

    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futs = {ex.submit(do_one, j): j["name"] for j in jobs}
        for fut in as_completed(futs):
            fut.result()

    # Build zoomed QA preview of ALL built props!
    all_imgs: list[tuple[str, Image.Image]] = []
    for nm in HAND_16X16:
        all_imgs.append((f"16:{nm}", Image.open(hand_dir / f"{nm}.png").convert("RGBA")))
    for j in LARGE_PROPS:
        p = out_dir / f"{j['ts']}__{j['name']}.png"
        if p.exists():
            all_imgs.append((f"{j['ts'].split('-')[1]}:{j['name']}", Image.open(p).convert("RGBA")))
    cols = 6
    cell = 136
    rows = (len(all_imgs) + cols - 1) // cols
    qa = Image.new("RGBA", (cols * cell + 16, rows * (cell + 20) + 16), (34, 42, 54, 255))
    draw = ImageDraw.Draw(qa)
    for idx, (lbl, im) in enumerate(all_imgs):
        r, c = divmod(idx, cols)
        x0, y0 = 8 + c * cell, 8 + r * (cell + 20)
        draw.text((x0 + 2, y0), lbl[:19], fill=(235, 242, 255, 255))
        sc = min(4, max(1, 112 // max(im.width, im.height)))
        zm = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        qa.alpha_composite(zm, (x0 + (cell - zm.width) // 2, y0 + 18 + (cell - 16 - zm.height) // 2))
    qa_p = CACHE / "objects_after_qa.png"
    qa.save(qa_p)
    print(f"BUILT ALL PROPS -> QA sheet: {qa_p}", flush=True)


def _make_anim_frame(cell: Image.Image, frame_idx: int, total_frames: int) -> Image.Image:
    """Create a crisp GBA shimmer/LED pulse frame for animated tiles (no shape jitter, zero halo)."""
    if frame_idx == 0:
        return cell
    arr = np.array(cell).copy()
    a = arr[..., 3] > 0
    r = arr[..., 0].astype(np.int32)
    g = arr[..., 1].astype(np.int32)
    b = arr[..., 2].astype(np.int32)
    # Pulse only bright accent pixels (water/screen cyan or gold/red indicator LEDs)
    bright_cyan = a & (b > 170) & (g > 140) & (r < 190)
    bright_warm = a & (r > 200) & (g > 150) & (b < 140)
    mask = bright_cyan | bright_warm
    if not mask.any():
        return cell
    phase = np.sin(2.0 * np.pi * frame_idx / max(total_frames, 2))
    delta = int(round(phase * 18))
    if delta == 0:
        return cell
    for ch in range(3):
        vals = arr[..., ch].astype(np.int32)
        vals[mask] = np.clip(vals[mask] + delta, 0, 255)
        arr[..., ch] = vals.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _recolor_hue(im: Image.Image, mode: str) -> Image.Image:
    """Clean palette hue-swap for color-variant props (parasol_green, towel_blue, airmat_pink)."""
    arr = np.array(im.convert("RGBA")).copy()
    a = arr[..., 3] > 0
    r = arr[..., 0].astype(np.int32)
    g = arr[..., 1].astype(np.int32)
    b = arr[..., 2].astype(np.int32)
    if mode == "red_to_green":
        # Swap strong red/coral pixels to crisp GBA emerald/mint while preserving cream/wood/outline
        m = a & (r > g + 35) & (r > b + 35)
        nr = np.clip((g * 0.8 + b * 0.25).astype(np.int32), 0, 255)
        ng = np.clip((r * 0.92 + 12).astype(np.int32), 0, 255)
        nb = np.clip((b * 0.9 + 18).astype(np.int32), 0, 255)
        arr[..., 0][m] = nr[m].astype(np.uint8)
        arr[..., 1][m] = ng[m].astype(np.uint8)
        arr[..., 2][m] = nb[m].astype(np.uint8)
    elif mode == "red_to_blue":
        m = a & (r > g + 25) & (r > b + 20)
        nr = np.clip((b * 0.85).astype(np.int32), 0, 255)
        ng = np.clip((g * 1.15 + 22).astype(np.int32), 0, 255)
        nb = np.clip((r * 1.02 + 14).astype(np.int32), 0, 255)
        arr[..., 0][m] = nr[m].astype(np.uint8)
        arr[..., 1][m] = ng[m].astype(np.uint8)
        arr[..., 2][m] = nb[m].astype(np.uint8)
    elif mode == "teal_to_pink":
        m = a & ((g > r + 20) | (b > r + 20)) & (g + b > 160)
        nr = np.clip((np.maximum(g, b) * 1.04 + 14).astype(np.int32), 0, 255)
        ng = np.clip((r * 1.1 + 36).astype(np.int32), 0, 255)
        nb = np.clip((b * 0.82 + 24).astype(np.int32), 0, 255)
        arr[..., 0][m] = nr[m].astype(np.uint8)
        arr[..., 1][m] = ng[m].astype(np.uint8)
        arr[..., 2][m] = nb[m].astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


KOREAN_PROP_ALIASES: dict[str, str] = {
    "해변 파란 줄무늬 비치타월(신형)": "towel_blue",
    "해변 빨간 줄무늬 비치타월(신형)": "towel_red",
    "몬스터 회복 장치": "c_healer",
    "몬스터 센터 전광판 모니터(신형)": "c_screen",
    "몬스터 센터 파란 소파(신형)": "c_sofa_b",
    "몬스터 센터 노란 소파(신형)": "c_sofa_y",
    "몬스터 상점 음료 냉장고(신형)": "m_fridge",
    "몬스터 상점 상품 진열대(신형)": "m_gondola",
    "주인공 방 나무 침대(신형)": "h_bed",
    "주인공 방 쓰레기통(신형)": "h_bin",
    "주인공 방 가정용 게임기(신형)": "h_console",
    "주인공 방 컴퓨터 책상(신형)": "h_desk",
    "주인공 집 부엌 조리대(신형)": "h_kitchen",
    "주인공 방 벽면 지도 포스터(신형)": "h_poster",
    "주인공 집 원목 옷장(신형)": "h_wardrobe",
    "연구소 회전 의자(신형)": "lab_chair",
    "연구소 몬스터 분석 장치(신형)": "lab_machine",
    "연구소 대형 서버 랙(신형)": "lab_server",
    "연구소 자료 책장(신형)": "lab_shelf",
    "연구소 독립 실험 선반(신형)": "lab_shelf_free",
}


def apply_props() -> None:
    """Paste all built props cleanly into their exact exclusive tile slots across ALL monster-kit tilesets + sync animationStrips."""
    hand_dir = CACHE / "hand16"
    large_dir = CACHE / "large"
    hand_dir.mkdir(parents=True, exist_ok=True)
    # Always ensure latest HAND_16X16 matrices are baked to hand_dir
    for nm, mat in HAND_16X16.items():
        _mat16(mat).save(hand_dir / f"{nm}.png", optimize=True)

    # Build global name -> Image map (preferring tileset-specific override if any)
    global_props: dict[str, Image.Image] = {}
    ts_specific: dict[tuple[str, str], Image.Image] = {}

    for nm in HAND_16X16:
        p = hand_dir / f"{nm}.png"
        if p.exists():
            global_props[nm] = Image.open(p).convert("RGBA")

    for j in LARGE_PROPS:
        p = large_dir / f"{j['ts']}__{j['name']}.png"
        if p.exists():
            im = Image.open(p).convert("RGBA")
            ts_specific[(j["ts"], j["name"])] = im
            global_props.setdefault(j["name"], im)

    # Derive crisp color-variant props from our verified originals
    if "parasol_red" in global_props:
        global_props["parasol_green"] = _recolor_hue(global_props["parasol_red"], "red_to_green")
    if "towel_red" in global_props:
        global_props["towel_blue"] = _recolor_hue(global_props["towel_red"], "red_to_blue")
    if "airmat_teal" in global_props:
        global_props["airmat_pink"] = _recolor_hue(global_props["airmat_teal"], "teal_to_pink")

    ALL_TILESETS = ["monster-coast", "monster-rooms", "monster-overworld", "monster-gyms", "monster-wild"]

    for ts_key in ALL_TILESETS:
        json_p = ROOT / f"src/assets/monsterKit/{ts_key}.json"
        png_p = ROOT / f"public/assets/monster-kit/{ts_key}.png"
        j = json.loads(json_p.read_text(encoding="utf-8"))
        tpr = j["tilesPerRow"]
        sheet = Image.open(png_p).convert("RGBA")
        anim_by_base = {s["baseTile"]: s for s in j.get("animationStrips", []) if "baseTile" in s and "tailTile" in s}

        def paste_tile(tid: int, cell: Image.Image) -> int:
            tx, ty = (tid % tpr) * 16, (tid // tpr) * 16
            sheet.paste(cell, (tx, ty))
            synced = 0
            strip = anim_by_base.get(tid)
            if strip is not None:
                tail = strip["tailTile"]
                n_frames = int(strip.get("frames", 1))
                for fi in range(1, n_frames):
                    ftid = tail + (fi - 1)
                    fx, fy = (ftid % tpr) * 16, (ftid // tpr) * 16
                    if fy + 16 <= sheet.height and fx + 16 <= sheet.width:
                        sheet.paste(_make_anim_frame(cell, fi, n_frames), (fx, fy))
                        synced += 1
            return synced

        patched = 0
        anim_synced = 0
        for k in j.get("structureKits", []):
            nm = k["name"]
            lookup = KOREAN_PROP_ALIASES.get(nm, nm)
            prop_im = ts_specific.get((ts_key, lookup)) or global_props.get(lookup)
            if prop_im is None:
                continue
            w, h = k["width"], k["height"]
            if prop_im.size != (w * 16, h * 16):
                print(f"  SKIP size mismatch {ts_key}/{nm}: prop={prop_im.size} kit={(w*16, h*16)}")
                continue
            for ry, row in enumerate(k["rows"]):
                lo_arr = row.get("tiles") or []
                up_arr = row.get("upperTiles") or []
                for cx in range(w):
                    cell = prop_im.crop((cx * 16, ry * 16, (cx + 1) * 16, (ry + 1) * 16))
                    up_tid = up_arr[cx] if cx < len(up_arr) else -1
                    lo_tid = lo_arr[cx] if cx < len(lo_arr) else -1
                    if up_tid >= 0:
                        anim_synced += paste_tile(up_tid, cell)
                    elif lo_tid >= 0:
                        tx, ty = (lo_tid % tpr) * 16, (lo_tid // tpr) * 16
                        orig = sheet.crop((tx, ty, tx + 16, ty + 16))
                        oa = np.array(orig)
                        ca = np.array(cell)
                        # If original lower tile was fully opaque and our cell has transparent border pixels,
                        # fill transparent border with dark interior/base shade (no void gaps on lower layer!)
                        if (oa[..., 3] == 255).all() and (ca[..., 3] == 0).any():
                            print(f"  NOTE lower-layer gap fill: {ts_key}/{nm} cell({cx},{ry}) tid={lo_tid} trans={int((ca[...,3]==0).sum())}px")
                            # Match exact lab floor tile (#E6EEF6) for lab props, sandy harbor stone for coast
                            bg_col = (230, 238, 246, 255) if (ts_key == "monster-rooms" and nm.startswith("lab_")) else ((234, 228, 211, 255) if ts_key == "monster-rooms" else (216, 206, 178, 255))
                            bg = Image.new("RGBA", (16, 16), bg_col)
                            bg.alpha_composite(cell)
                            cell = bg
                        anim_synced += paste_tile(lo_tid, cell)
            patched += 1
        if patched:
            sheet.save(png_p, optimize=True)
            print(f"APPLIED {patched:2d} upgraded props ({anim_synced:3d} anim frames synced) -> {png_p.relative_to(ROOT)}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_b = sub.add_parser("build")
    p_b.add_argument("--concurrency", type=int, default=5)
    p_b.add_argument("--force", action="store_true")
    p_b.add_argument("--only", nargs="*")
    sub.add_parser("apply")
    args = ap.parse_args()
    if args.cmd == "build":
        build_props(concurrency=args.concurrency, force=args.force, only=args.only)
    elif args.cmd == "apply":
        apply_props()


if __name__ == "__main__":
    main()
