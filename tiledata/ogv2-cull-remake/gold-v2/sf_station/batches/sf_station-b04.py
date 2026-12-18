#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch sf_station-b04 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000).
Craft rule: ZERO shared box templates — every item is individually hand-authored via bespoke pixel grids.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b04_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name} {h}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


def render_grid(rows: list[str], cmap: dict[str, tuple[int, int, int, int] | None], w: int, h: int) -> Image.Image:
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} expected width {w}, got {len(row)}: {row!r}"
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            col = cmap[ch]
            if col is not None:
                px[x, y] = col
    return img


def make_cmap(p: dict[str, list[tuple[int, int, int, int]]]) -> dict[str, tuple[int, int, int, int] | None]:
    return {
        ".": None,
        # Dark outlines & deep shadows (zero #000000)
        "k": p["ink"][0],        # #0e1724 deepest outline / grounded contact shadow
        "d": p["steel"][0],      # #151f2a dark alloy outline
        "D": p["steel"][1],      # #29333e dark alloy recess / overhang eave
        "a": p["asphalt"][1],    # #232b35 dark panel recess
        "A": p["asphalt"][2],    # #333b45 dark slate
        # Steel / brushed alloy ramp
        "s": p["steel"][2],      # #424c58 mid-dark steel
        "S": p["steel"][3],      # #5f6a75 mid steel
        "m": p["steel"][4],      # #808b96 light-mid steel
        "M": p["steel"][5],      # #a3aeba bright brushed steel
        "P": p["steel"][6],      # #c7d2dd specular platinum edge
        # Sterile white & coolwhite hull ramp
        "u": p["coolwhite"][0],  # #5a6676 shadowed coolwhite
        "v": p["coolwhite"][1],  # #7e8a99 mid-dark coolwhite
        "c": p["coolwhite"][2],  # #a2adbb mid coolwhite
        "C": p["coolwhite"][3],  # #c1cbd7 light coolwhite
        "w": p["white"][4],      # #dbe2ec soft white plane
        "W": p["white"][5],      # #e9eff8 bright white top plane
        "H": p["white"][6],      # #f7faff crisp specular white lip
        # Tile / blue-steel & medical blue blanket
        "n": p["navy"][0],       # #0e1030 deep display screen void
        "N": p["navy"][1],       # #181c4c dark screen bg
        "b": p["tile"][2],       # #3e5070 blue-steel shadow
        "B": p["tile"][3],       # #546a88 blue-steel mid
        "l": p["tile"][4],       # #7088a0 blue-steel light
        "q": p["blue"][2],       # #2c4c90 deep medical blue fold
        "Q": p["blue"][3],       # #4470b0 mid medical blue blanket
        "y": p["blue"][4],       # #6c98cc pale-blue blanket main
        "Y": p["blue"][5],       # #a0c0e0 pale-blue blanket highlight
        # Glass ramp
        "g": p["glass"][1],      # #162a4a dark glass interior
        "G": p["glass"][2],      # #224868 mid-dark tinted glass
        "j": p["glass"][4],      # #5490a8 glass sheen
        "J": p["glass"][5],      # #86b8c8 bright glass reflection
        "I": p["glass"][6],      # #c4e0e4 ice-cyan specular glint
        # Teal / Cyan sci-fi glow
        "e": p["teal"][1],       # #144a50 dark cyan shadow
        "t": p["teal"][2],       # #20706c dark-mid cyan
        "T": p["teal"][3],       # #3c9888 mid cyan
        "z": p["teal"][4],       # #6cbca0 bright cyan
        "Z": p["teal"][5],       # #a4dcc0 glowing cyan peak
        # Green medical / bio indicators
        "f": p["green"][2],      # #247048 dark green
        "F": p["green"][3],      # #3c9858 mid green
        "x": p["green"][4],      # #68bc74 bright green cross/LED
        "X": p["green"][5],      # #a0dca0 glowing green peak
        # Amber / Orange hazard & valves
        "o": p["orange"][2],     # #a85420 dark orange-bronze
        "O": p["orange"][3],     # #d07a2c mid amber-orange
        "r": p["orange"][4],     # #e8a448 bright amber
        "R": p["orange"][5],     # #f6cc7c glowing warm gold
        # Red / Pink neon & vial caps
        "p": p["red"][2],        # #8c2848 crimson cap/LED
        "E": p["red"][4],        # #d06b76 bright coral-red
        "i": p["pink"][3],       # #c47088 neon magenta mid
        "V": p["pink"][4],       # #e09aa8 neon pink bright
        "L": p["pink"][5],       # #f4c8cc neon pink core
    }


def gen_pilot_seat(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-pilot-seat (16x16): Bridge helm bucket seat with contoured backrest, cyan cushion, twin armrest lamps."""
    rows = [
        "....dddddddd....",
        "...dHHHHHHHHd...",
        "...dWWzzzzWWd...",
        "..dPMCttttCMPd..",
        "..dSsTzzzzTsSd..",
        ".dPHsTttttTsHPd.",
        ".dWHdZZZZZZdHWd.",
        ".dWHdZzzzzZdHWd.",
        ".dxZdzzzzzzdRrd.",
        ".dSSdTTTTTTdSSd.",
        "..dddeeeeeeddd..",
        ".....dSMMSd.....",
        ".....dsPHsd.....",
        "...ddSPHHPSdd...",
        "..dMSddddddSMdk.",
        "...kkkkkkkkkkkk.",
    ]
    return render_grid(rows, cmap, 16, 16)


def gen_locker(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-locker (16x32): Single crew locker with top vent cap, 5px 3/4 top plane, louvers, handle, ID lamp."""
    rows = [
        "................",
        "...dddddddddd...",
        "..dHHHHHHHHHHd..",
        ".dHWWWWWWWWWWWd.",
        ".dWCmmmmmmmmCWd.",
        ".dWWWWWWWWWWWWd.",
        ".dHHHHHHHHHHHHd.",
        ".dDDDDDDDDDDDDd.",
        ".dSmmmmmmmmmmSd.",
        ".dSdZZZZZdOrdSd.",
        ".dSdBBBBBBBBdSd.",
        ".dSdBddddddBdSd.",
        ".dSdBllllllBdSd.",
        ".dSdBddddddBdSd.",
        ".dSdBllllllBdSd.",
        ".dSdBddddddBdSd.",
        ".dSdBBBBBBBBdSd.",
        ".dSdBHWBBBdBdSd.",
        ".dSdBBBBBBxBdSd.",
        ".dSdBBBBBBPBdSd.",
        ".dSdBBBBBBdBdSd.",
        ".dSdBBBBBBBBdSd.",
        ".dSdBddddddBdSd.",
        ".dSdBllllllBdSd.",
        ".dSdBddddddBdSd.",
        ".dSdBllllllBdSd.",
        ".dSdbbbbbbbbdSd.",
        ".dSSMMMMMMMMSSd.",
        ".dSSssssssssSSd.",
        ".dSMddddddddMSdk",
        ".dSsddddddddsSdk",
        "..kkkkkkkkkkkkkk",
    ]
    return render_grid(rows, cmap, 16, 32)


def gen_locker_row(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-locker-row (32x32): Bespoke 2-bay crew locker bank with stowed EVA hard-case & dual crew doors."""
    rows = [
        "....ddddddddd...................",
        "...dRRRRRRRRRd.....ddddddd......",
        "..dROOOOPOOOORddddMMMMMMMMdddd..",
        ".dHWdooooooooWWWWWsMMMMMMsWWWWd.",
        ".dHWWddddddddWWWWWCCCCCCCCWWWWd.",
        ".dWWWWWWWWWWWWWWWWWWWWWWWWWWWWd.",
        ".dHHHHHHHHHHHHHHHHHHHHHHHHHHHHd.",
        ".dDDDDDDDDDDDDDDDDDDDDDDDDDDDDd.",
        ".dSmmmmmmmmmmmSddSmmmmmmmmmmmSd.",
        ".dSdZZZZZZdOdbSddSdrrrrrrdTdbSd.",
        ".dSdBBBBBBBBBbSddSdBBBBBBBBBbSd.",
        ".dSdBdddddddBbSddSdBdddddddBbSd.",
        ".dSdBlllllllBbSddSdBlllllllBbSd.",
        ".dSdBdddddddBbSddSdBdddddddBbSd.",
        ".dSdBlllllllBbSddSdBlllllllBbSd.",
        ".dSdBBBBBBBBBbSddSdBBBBBBBBBbSd.",
        ".dSdBzzHWWBBBbSddSdBBgJGBBBBbSd.",
        ".dSdBttBBBBdBbSddSdBBGGGBBBdBbSd",
        ".dSdBBBBBBxdBbSddSdBBBBBBpHBbSd.",
        ".dSdBBBBBBPHBbSddSdBBBBBBdMBbSd.",
        ".dSdBBBBBBdMBbSddSdBBBBBBBBBbSd.",
        ".dSdBBBBBBBBBbSddSdBBBBBBBBBbSd.",
        ".dSdBdddddddBbSddSdBdddddddBbSd.",
        ".dSdBlllllllBbSddSdBlllllllBbSd.",
        ".dSdBdddddddBbSddSdBdddddddBbSd.",
        ".dSdBlllllllBbSddSdBlllllllBbSd.",
        ".dSdbbbbbbbbbbSddSdbbbbbbbbbbSd.",
        ".dSSMMMMMMMMMMSddSMMMMMMMMMMSSd.",
        ".dSSssssssssssSddSssssssssssSSd.",
        ".dSMddddddddddSMMSddddddddddMSdk",
        ".dSskkkkkkkkkksSSskkkkkkkkkksSdk",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk",
    ]
    # Ensure row 17 has exact trailing '.' aligned at x=30!
    rows[17] = ".dSdBttBBBBdBbSddSdBBGGGBBdBbSd."
    return render_grid(rows, cmap, 32, 32)


def gen_med_cabinet(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-med-cabinet (16x32): Sterile medical cabinet with 5px top, glowing green cross lamp, glass shelves & vials."""
    rows = [
        "....ddddddd.....",
        "...dHHHHHHHd....",
        "..dHWWWWWWWWh...",
        ".dHWWWWWWWWWWd..",
        ".dWWCCCCCCCWWd..",
        ".dWWWWWWWWWWWd..",
        ".dHHHHHHHHHHHd..",
        ".duuuuuuuuuuud..",
        ".dCWWWWdWWWWCd..",
        ".dCWddxXxddWCd..",
        ".dCWdxXXXxdWCd..",
        ".dCWddxXxddWCd..",
        ".dCCCCWdWCCCCd..",
        ".dCdddddddddCd..",
        ".dCdggpggxgdCd..",
        ".dCdgIHWHFJdCd..",
        ".dCdgztWCFgdCd..",
        ".dCdJIgggggdCd..",
        ".dCdmmmmmmmdCd..",
        ".dCdgOgggggdCd..",
        ".dCdgrgZgZgdCd..",
        ".dCdgOgtgtIdCd..",
        ".dCdggggggJdCd..",
        ".dCdddddddddCd..",
        ".dCHHHHHHHHHCd..",
        ".dCWWdddddWWCd..",
        ".dCWWdMPMdWWCd..",
        ".dCCCWWWWWCCCd..",
        ".duCCCCCCCCCCud.",
        ".dCWdddddddWCdk.",
        ".dCvkkkkkkkvCdk.",
        "..kkkkkkkkkkkkk.",
    ]
    rows[2] = "..dHWWWWWWWWd..."
    return render_grid(rows, cmap, 16, 32)


def gen_lab_bench(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-lab-bench (48x16): Long sci-fi research bench with white top, mini readout, flask, beaker, test-tube rack & drawers."""
    rows = [
        "....................dd...........ddddddddddd....",
        "....dddddddd.......dJId.........dPdzdxdVdrdPd...",
        "...dHHHHHHHHd......dgJd.........dMdZdXdLdRdMd...",
        "..dHnnnnnnnnHd....dgJgd...dddd..dmdtdFdidOdmd...",
        ".dHHnXznXznnHHddddgIZZddddIIIIddSMdTdFdmdodMSWHd",
        ".dWWnnnnnnnnWWWWdgIZZZgdWdRrrRdWdSdzdxdidOdSdWWd",
        ".dWWdMMMMMMdWWWWdgZZZZgdWdORROdWddSSSSSSSSSddWWd",
        ".dWWWWddddWWWWWWWddddddWWWddddWWWWWWWWWWWWWWWWWd",
        ".dHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHd",
        ".dDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDd",
        ".dSCCCCCCCCCCCdDaaaaaaaaaaaaaaaaDdCCCCCCCCCCCCSd",
        ".dSCWdddddddZCdDaSMMMaOoraTTTTtaDdCWdddddddrrCSd",
        ".dSCCCCCCCCCCCdDaddddadddadddddaDdCCWWWWWWWOOcSd",
        ".dSCWdddddddWCdDakkkkkkkkkkkkkkaDdCCWdddddWCCcSd",
        ".dSSuuuuuuuuuSddakkkkkkkkkkkkkkaddSuuuuuuuuuuSSk",
        "..dSSdddddddSSdkkkkkkkkkkkkkkkkkkdSSddddddddSSkk",
    ]
    return render_grid(rows, cmap, 48, 16)


def gen_lab_sink_bench(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-lab-sink-bench (32x16): Lab sink workbench with pressed stainless basin, arched gooseneck faucet & doors."""
    rows = [
        "............dddd................",
        "...........dHPPMd.......dd......",
        "...........dMddsMd.....dHHd.....",
        ".........dddMdddZd....ddmmdd....",
        "..ddddddddEpMPdtzddddWWdIZdWWd..",
        ".dHWWWWdDDDDDDDDDDDDDDdIzzIWWWd.",
        ".dWWWWdDSSssssssssssSSDdttdWWWd.",
        ".dWWWWdSMMMMMddMMMMJIMSddddWWWd.",
        ".dWWWWddMMMMMMMMMMMMMMddWWWWWWd.",
        ".dHHHHHHHHHHHHHHHHHHHHHHHHHHHHd.",
        ".dDDDDDDDDDDDDDDDDDDDDDDDDDDDDd.",
        ".dSCCCCCCCCCCddCCCCCCCCCCCCCCSd.",
        ".dSCzZCCCCCCdSMdCCCCCCCCddddCSd.",
        ".dSCCCCCCCCcdSMdCCCCCCCCmmmmcSd.",
        ".dSSuuuuuuuuSddSuuuuuuuuuuuuSSdk",
        "..dSSddddddSSkkSSddddddddddSSkkk",
    ]
    return render_grid(rows, cmap, 32, 16)


def gen_med_bed(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-med-bed (32x32): Sickbay patient biobed (head at top), white mattress, pale-blue blanket, headboard vitals monitor."""
    rows = [
        "......................ddddddd...",
        ".....................dPPPPPPPd..",
        "........dddddddddddddMnnnnnnnMd.",
        "...ddddHHHHHHHHHHHHHHMnXnnXnnMd.",
        "..dJIJdWWWWWWWWWWWWWWMinXZXnrMd.",
        "..dgZzdWWCCCCCCCCCCWWMinXnXnnMd.",
        "..dgztddHHHHHHHHHHHHddnnnnnnnMd.",
        "..dMMMdBttttZZZZttttBddddMMdddd.",
        "...dSddBBBBBBBBBBBBBBdd.dMSd....",
        "......dCWWddddddddWWCd..dSSd....",
        ".....dCWWHHHHHHHHHHWWCdddSd.....",
        "....dMdWWHHHHHHHHHHWWWdMd.......",
        "....dPdWWWHHHHHHHHWWWWdPd.......",
        "....dzdWWWCCCCCCCCWWWWdzd.......",
        "....dMdWWWWWWWWWWWWWWWMd........",
        "....dPdHHHHHHHHHHHHHHHWPd.......",
        "....dMdqYYYYYYYYYYYYYYqMd.......",
        "....dPdqyyyyyyIIyyyyyyqPd.......",
        "....dMdqyyyyyIIIIyyyyyqMd.......",
        "....dPdqyyyyyyIIyyyyyyqPd.......",
        "....dzdqyyyyyyyyyyyyyyqzd.......",
        "....dMdqyyyyyyyyyyyyyyqMd.......",
        "....dddqQQQQQQQQQQQQQQqdd.......",
        "......dqqqqqqqqqqqqqqqqd........",
        "......dHHHHHHHHHHHHHHHHd........",
        "......dCCCCCCCxxCCCCCCCd........",
        ".......dSSSSSSddSSSSSSd.........",
        "........dSMMMMMMMMMMSd..........",
        ".......dSMMMddddddMMMSd.........",
        "......dSMSddddddddddSMSdk.......",
        "......dSSkkkkkkkkkkkkSSdk.......",
        ".......kkkkkkkkkkkkkkkkk........",
    ]
    # Keep row 14 exact width 32 and symmetric rail at x=24!
    rows[14] = "....dMdWWWWWWWWWWWWWWWdMd......."
    rows[15] = "....dPdHHHHHHHHHHHHHHHdPd......."
    return render_grid(rows, cmap, 32, 32)


def gen_med_scanner(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-med-scanner (32x32): Wide 6px 3/4 top gantry + octagonal ring front + glowing cyan bore + projecting bed."""
    rows = [
        "................................",
        ".....dddddddddddddddddddddd.....",
        "....dHHHHHHHHHHHHHHHHHHHHHHd....",
        "...dHWWWWWWWWWWWWWWWWWWWWWWHd...",
        "..dHWWCCCCCCCCCCCCCCCCCCCCWWHd..",
        "..dWWWCccccWWWWWWWWWWccccZWWWd..",
        "..dHHHHHHHHHHHHHHHHHHHHHHHHHHd..",
        "..duuuuuuuuuuuuuuuuuuuuuuuuuud..",
        "..dCWWWWWWWWddddddddWWWWWWWWCd..",
        "..dCWWWWWWddZZZZZZZZddWWWWWWCd..",
        "..dCWWWWWdZZIIIIIIIIZZdWWWWWCd..",
        "..dCWWWWdZIIkkkkkkkkIIZdWWWWCd..",
        "..dCWnnWdZIkknnnnnnkkIZdWdddCd..",
        "..dCWxzWdZIknnkZZknnkIZdWmmmCd..",
        "..dCWddWdZIkknnnnnnkkIZdWdddCd..",
        "..dCWWWWdZIkdHHHHHHdkIZdWWWWCd..",
        "..dCWWWWWdZIdWYYYYWdIZdWWWWWCd..",
        "..dCCCCCCdZIdZZZZZZdIZdCCCCCCd..",
        "..dCWWWWCdZZdIIIIIIZZZdCWWWWCd..",
        "..dCWWWWCCdMdWHHHHWdMdCCWWWWCd..",
        "..dCuuuuuudMdWCCCCWdMduuuuuuCd..",
        "..dSMMMMMMdMdWWWWWWdMdMMMMMMSdk.",
        "..dSssssssdMdWWWWWWdMdssssssSdk.",
        "...kkkkkkkkMdWWWWWWdMdkkkkkkkkk.",
        "..........dMdWWWWWWdMd..........",
        "..........dPdHHHHHHdPd..........",
        "..........dCCCCCCCCCCd..........",
        "...........dSMMxXMMSd...........",
        "...........dSSssssSSdk..........",
        "...........dSMddddMSdk..........",
        "............kkkkkkkkkk..........",
        "................................",
    ]
    rows[18] = "..dCWWWWCdZZdWIIIIWdZZdCWWWWCd.."
    rows[23] = "...kkkkkkkdMdWWWWWWdMdkkkkkkkkk."
    return render_grid(rows, cmap, 32, 32)


def gen_neon_sign_tower(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-neon-sign-tower (16x48): 5-row thick 3/4 top hood + neon geometric lightbox + central pylon + anchored base."""
    rows = [
        "................",
        "..dddddddddddd..",
        ".dPPPPPPPPPPPPd.",
        ".dPMMMMMMMMMMPd.",
        ".dPMsHHHHHHsMPd.",
        ".dPMMMMMMMMMMPd.",
        ".dPPPPPPPPPPPPd.",
        ".dkkkkkkkkkkkkd.",
        "..dSSSSSSSSSSd..",
        ".ddSnnnnnnnnSdd.",
        ".zSdnnnZZnnnSdZ.",
        ".zSdnZZIIZZnSdZ.",
        ".zSdnZInRnIZSdZ.",
        ".zSdnZIRHRIZSdZ.",
        ".zSdnZInRnIZSdZ.",
        ".zSdnZZIIZZnSdZ.",
        ".zSdnnnZZnnnSdZ.",
        ".ddSnnnnnnnnSdd.",
        ".zSdnVLLLLVnSdZ.",
        ".zSdnnnnnnnnSdZ.",
        ".zSdnZZZZZZnSdZ.",
        ".zSdnZnnnnZnSdZ.",
        ".zSdnZnrRnZnSdZ.",
        ".ddSnZZZZZZnSdd.",
        ".zSdnnnnnnnnSdZ.",
        ".zSdnRRnnZZnSdZ.",
        ".zSdnrOnnZInSdZ.",
        ".zSdnRRnnZZnSdZ.",
        ".zSdnnnnnnnnSdZ.",
        ".zSdnVLLLLVnSdZ.",
        ".ddSnnnnnnnnSdd.",
        "..dSSSSSSSSSSd..",
        "..dDssssssssDd..",
        "...dddsMMsddd...",
        "....dSMzMMSd....",
        ".....dMzMSd.....",
        ".....dMzMSd.....",
        ".....dMzMSd.....",
        ".....dMzMSd.....",
        "....dSMzMMSd....",
        "...dSMPMMPMSd...",
        "..dPMMMMMMMMPd..",
        ".dPMMMssssMMMPd.",
        ".dPPPPPPPPPPPPd.",
        ".dSssssssssssSd.",
        ".dSrSddddddSrSdk",
        "..dkkkkkkkkkkkkk",
        "...kkkkkkkkkkkk.",
    ]
    return render_grid(rows, cmap, 16, 48)


def gen_oxygen_tank_row(cmap: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    """sf-oxygen-tank-row (48x32): 3 symmetric 14px-wide white O2 cylinders on exact +15px pitch, 3/4 ellipse domes, curved cyan bands & skid."""
    # Exact pitch: Tank 1 = x=2..15 (center 8..9), Tank 2 = x=17..30 (center 23..24), Tank 3 = x=32..45 (center 38..39)
    # Gap 1 = x=16, Gap 2 = x=31, Left margin = x=0..1, Right margin = x=46..47 -> 2 + 14 + 1 + 14 + 1 + 14 + 2 = 48!
    rows = [
        "................................................",
        "......dddd...........dddd...........dddd........",
        ".....dRrrRd.........dRrrRd.........dRrrRd.......",
        "....ddMPPMdddddddddddMPPMdddddddddddMPPMdd......",
        "...dZIdMSdSSSSSSSSSSSdMSdSSSSSSSSSSSdMSdIZd.....",
        "....dddHHddd.......dddHHddd.......dddHHddd......",
        "....dHHHHHHWWd.....dHHHHHHWWd.....dHHHHHHWWd....",
        "...dHHHHHHHHWWd...dHHHHHHHHWWd...dHHHHHHHHWWd...",
        "..dWHHHHHHHHHWCd.dWHHHHHHHHHWCd.dWHHHHHHHHHWCd..",
        "..dvCHHHHHHHHCCd.dvCHHHHHHHHCCd.dvCHHHHHHHHCCd..",
        "..dCvvCCCCCCvvvd.dCvvCCCCCCvvvd.dCvvCCCCCCvvvd..",
        "..dCWWHHHHWWCCvd.dCWWHHHHWWCCvd.dCWWHHHHWWCCvd..",
        "..dtzWHHHHWWCted.dtzWHHHHWWCted.dtzWHHHHWWCted..",
        "..dTZzIIIIzzTTed.dTZzIIIIzzTTed.dTZzIIIIzzTTed..",
        "..dTTzIIIIzzTTed.dTTzIIIIzzTTed.dTTzIIIIzzTTed..",
        "..dddzZZZZzzTdddd.ddzZZZZzzTdddd.ddzZZZZzzTddd..",
        "..dCWWHHHHWWCCvSdCWWHHHHWWCCvSdCWWHHHHWWCCvd....",
        "..dCWWHHHHWWCCvd.dCWWHHHHWWCCvd.dCWWHHHHWWCCvd..",
        "..dCWWHHHHWWCCvd.dCWWHHHHWWCCvd.dCWWHHHHWWCCvd..",
        "..dsMWHHHHWWCsDd.dsMWHHHHWWCsDd.dsMWHHHHWWCsDd..",
        "..dSMPHPPPPMSsDd.dSMPHPPPPMSsDd.dSMPHPPPPMSsDd..",
        "..dCWWHHHHWWCCvd.dCWWHHHHWWCCvd.dCWWHHHHWWCCvd..",
        "..dCWWHHHHWWCCvd.dCWWHHHHWWCCvd.dCWWHHHHWWCCvd..",
        ".ddCWWHHHHWWCCvdddCWWHHHHWWCCvdddCWWHHHHWWCCvdd.",
        ".dMdWWHHHHWWCvdMdWWHHHHWWCvdMdWWHHHHWWCvdMd.....",
        ".dPMdCWWWWCCvdMMPdCWWWWCCvdMMPdCWWWWCCvdMMPd....",
        ".dPMMddddddddMMMPddddddddMMMPddddddddMMMPd......",
        ".dPMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMPd.",
        ".dPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPd.",
        ".dSrrSSddddSSmmmmSSSddddSSSmmmmSSddddSSrrSSSSdk.",
        ".dSOOSSkkkkSSssssSSSkkkkSSSssssSSkkkkSSOOSSSSdk.",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.",
    ]
    # Exact 15px pitch alignment on rows 15, 16, 24, 25, 26:
    rows[15] = "..dTTzZZZZzzTted.dTTzZZZZzzTted.dTTzZZZZzzTted.."
    rows[16] = "..dCWWHHHHWWCCvdSdCWWHHHHWWCCvdSdCWWHHHHWWCCvd.."
    rows[24] = ".dMdWWHHHHWWCvdMMdWWHHHHWWCvdMMdWWHHHHWWCvdMMd.."
    # Wait: let's check width of rows[24..26] so skid runs x=1..46 (46px wide, '.' at x=0 and x=47):
    # Tank1 interior at y=24: x=3..14 (12px: d + WWHHHHWWCv + d = 12px at x=3..14), Tank2: x=18..29 (12px), Tank3: x=33..44 (12px)
    # Check: '.' (0) + 'd' (1) + 'M' (2) + 'dWWHHHHWWCvd' (3..14) + 'MMM' (15..17) + 'dWWHHHHWWCvd' (18..29) + 'MMM' (30..32) + 'dWWHHHHWWCvd' (33..44) + 'M' (45) + 'd' (46) + '.' (47) = 48!
    rows[24] = ".dMdWWHHHHWWCvdMMMdWWHHHHWWCvdMMMdWWHHHHWWCvdMd."
    rows[25] = ".dPMdCWWWWCCvdMMMPMdCWWWWCCvdMMMPMdCWWWWCCvdMPd."
    rows[26] = ".dPMMddddddddMMMMPMMddddddddMMMMPMMddddddddMMPd."
    # Check row 6 width: Tank1 dome top x=4..13 (10px), Tank2 x=19..28 (10px), Tank3 x=34..43 (10px)
    # 4 + 10 + 5 + 10 + 5 + 10 + 4 = 48!
    rows[6]  = "....dHHHHHHWWd.....dHHHHHHWWd.....dHHHHHHWWd...."
    # Check row 7 width: Tank1 x=3..14 (12px), Tank2 x=18..29 (12px), Tank3 x=33..44 (12px)
    # 3 + 12 + 3 + 12 + 3 + 12 + 3 = 48!
    rows[7]  = "...dHHHHHHHHWWd...dHHHHHHHHWWd...dHHHHHHHHWWd..."
    return render_grid(rows, cmap, 48, 32)


def main() -> None:
    p = load_palette()
    cmap = make_cmap(p)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    sprites: dict[str, tuple[int, int, Image.Image]] = {
        "sf-lab-bench": (48, 16, gen_lab_bench(cmap)),
        "sf-lab-sink-bench": (32, 16, gen_lab_sink_bench(cmap)),
        "sf-locker": (16, 32, gen_locker(cmap)),
        "sf-locker-row": (32, 32, gen_locker_row(cmap)),
        "sf-med-bed": (32, 32, gen_med_bed(cmap)),
        "sf-med-cabinet": (16, 32, gen_med_cabinet(cmap)),
        "sf-med-scanner": (32, 32, gen_med_scanner(cmap)),
        "sf-neon-sign-tower": (16, 48, gen_neon_sign_tower(cmap)),
        "sf-oxygen-tank-row": (48, 32, gen_oxygen_tank_row(cmap)),
        "sf-pilot-seat": (16, 16, gen_pilot_seat(cmap)),
    }

    for item_id, (w, h, img) in sprites.items():
        assert img.size == (w, h), f"{item_id}: size {img.size} != {(w, h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
