#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for gothic_manor-b06 (1 item).

Grand finale item (`gm-woodpile`, 32x16) for Gothic Victorian manor courtyard:
hand-crafted 3/4 top-down orthographic firewood stack with receding cylindrical
bark top planes, warm concentric end-grain growth rings, wrought-iron Gothic
cradle brackets, damp courtyard moss, an adjoining chopping stump, and an
embedded forged-steel bearded woodcutter's axe.

Uses ONLY locked palette colors from gothic-manor.json, binary alpha (0 or 255),
and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b06_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black found in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def render_grid(rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Missing legend key {ch!r} at ({x}, {y})")
            px[x, y] = legend[ch]
    return img


# ---------------------------------------------------------------------------
# 1. gm-woodpile (32x16) — 장작더미(통나무 끝 나이테)
# Two-tier stacked seasoned firewood logs (4 bottom + 3 upper) held by ornate
# wrought-iron Gothic scroll brackets on the viewer's left, buttressed on the
# right by an upright round chopping block stump with a broad 3/4 elliptical
# ringed cross-section and a forged-steel bearded axe embedded in the wood.
# ---------------------------------------------------------------------------
def make_woodpile(R: dict) -> Image.Image:
    L = {
        "z": R["ink"][0],        # #101625 grounded floor contact shadow
        "k": R["kuro"][0],       # #0e1420 deepest wrought-iron / steel outline
        "d": R["darkwood"][0],   # #120d14 deepest bark crevice & wood outline
        "b": R["darkwood"][1],   # #1f151e dark bark rim / deep wood shade
        "w": R["wood"][1],       # #2f222d dark bark furrow
        "W": R["wood"][2],       # #41313a shaded bark roll-off
        "u": R["wood"][3],       # #56434a mid cool walnut bark body
        "U": R["wood"][4],       # #6e595e lit upper bark rib
        "c": R["cedar"][3],      # #877477 moonlit bark highlight ridge
        "C": R["cedar"][4],      # #a39293 crisp upper-left bark specular fleck
        "p": R["cha"][2],        # #5a2e33 dark central pith dot & split kerf
        "r": R["cha"][3],        # #77423a dark heartwood ring / haft underside
        "R": R["cha"][4],        # #95593f mid heartwood ring
        "a": R["cha"][5],        # #b47a4c warm sapwood ring
        "A": R["cha"][6],        # #d0a068 bright moonlit sapwood ring
        "H": R["cha"][7],        # #e8c890 upper-left cut wood & wood-chip glint
        "i": R["steel"][1],      # #29323f dark forged iron / axe beard shade
        "I": R["steel"][2],      # #434c58 wrought-iron post / axe socket mid-dark
        "s": R["steel"][3],      # #606976 mid forged steel cheek
        "S": R["steel"][4],      # #818a97 lit steel blade & scroll bracket
        "L": R["steel"][5],      # #a5aeba bright moonlit steel bevel
        "E": R["steel"][6],      # #c9d2dd razor steel gleam
        "G": R["orange"][4],     # #e8a448 brass eye-wedge & iron bracket rivet
        "m": R["moss"][1],       # #334443 deep damp courtyard moss shadow
        "M": R["moss"][3],       # #69857a mid blue-green manor moss
        "v": R["moss"][4],       # #89a79a moonlit moss highlight
    }
    rows = [
        ".............................dHd",
        "......bUWb.............kkk..dHAd",
        ".....bvMcWd.bUWb......kELSkHArd.",
        ".....bMCUwddcCUWb.....kELsIard..",
        ".....bcCUWddCwUWb.....kESsik....",
        ".....bWHAWdduCUWb.....bkESibWb..",
        "...bUwHRpadbWHAWdUb..bHALspRAad.",
        "kIbcUwArRadwHpRaduWbkwHaRpprAad.",
        "ksbCubwarwdwArRadUwbIbAaRrRRaRd.",
        ".IbcUWdbbdUbwarwdUWbsdUAaaaRrWd.",
        ".ibWHAWdbWHAdbbdHAWdIbcUuWuWwbd.",
        ".IwHRpadwHpRadwHRpadibcuWwuwmwd.",
        ".iwArRadwArRadwApRadIbUuwuWMmbd.",
        ".kbwarwdbwarwdbwarwdkbUWwWvMwbd.",
        "kIzdbbdzdbwbHazdbbdzHaWbwbmwbbdz",
        ".zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz",
    ]
    return render_grid(rows, L)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    img = make_woodpile(ramps)
    assert img.size == (32, 16), f"Unexpected size: {img.size}"
    out_path = OUT_DIR / "gm-woodpile.png"
    img.save(out_path)
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
