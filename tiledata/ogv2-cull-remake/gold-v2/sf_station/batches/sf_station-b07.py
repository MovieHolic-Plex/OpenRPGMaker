#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for sf_station-b07 (1 item — finale of sf_station).

Item:
- sf-vent-stack (16x32): 배기 굴뚝(받침 상자 위 짧고 굵은 원통 + 어두운 입구) / 선체 배기구.

Hand-authored with a non-boxy stepped silhouette (wide flared 3/4 elliptical
exhaust lip, deep dark cylindrical bore, short & stout brushed-metal barrel
with curved hazard band and side pressure-relief valve pod, unobstructed 6px-deep
3/4 pedestal top deck, recessed damper louvers & telemetry LEDs, bolted anchor
feet, and bottom-right grounded contact shadow) using 100% locked hunter-gate.json
palette colors (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b07_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, c)


def build_sf_vent_stack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """sf-vent-stack (16x32): 배기 굴뚝(받침 상자 위 짧고 굵은 원통 + 어두운 입구)."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ink, kuro, steel = R["ink"], R["kuro"], R["steel"]
    cw, wh = R["coolwhite"], R["white"]
    org, teal = R["orange"], R["teal"]

    # ------------------------------------------------------------------
    # 1. Grounded bottom-right contact shadow (stepped around anchor feet)
    # ------------------------------------------------------------------
    hline(img, 2, 5, 31, ink[0])
    hline(img, 10, 14, 31, ink[0])
    hline(img, 6, 9, 30, ink[0])
    vline(img, 15, 26, 30, ink[0])

    # ------------------------------------------------------------------
    # 2. Pedestal Box (받침 상자) — 3/4 Top Deck (y=15..20) + Front Body (y=21..30)
    # ------------------------------------------------------------------
    # Back chamfered edge of pedestal top plane (y=15, x=2..13)
    hline(img, 2, 13, 15, steel[1])

    # Unobstructed 6px-deep 3/4 top deck of pedestal box (y=16..19, x=1..14)
    for y in range(16, 20):
        px(img, 1, y, steel[1])
        px(img, 14, y, kuro[0])
        hline(img, 2, 9, y, cw[4] if y == 19 else cw[3])
        hline(img, 10, 13, y, cw[3] if y == 19 else cw[2])
    # Upper-left sunlit shoulder catchlight & corner deck rivets
    px(img, 2, 16, cw[4])
    px(img, 2, 17, cw[4])
    px(img, 2, 19, steel[4])
    px(img, 13, 19, steel[3])
    # Cast shadow of the cylinder collar onto right pedestal top deck
    px(img, 12, 17, steel[3])
    px(img, 13, 17, steel[3])
    px(img, 11, 18, steel[3])
    px(img, 12, 18, steel[3])

    # Crisp 1px front bevel edge of pedestal top plane (y=20) & overhang shadow (y=21)
    px(img, 1, 20, steel[2])
    hline(img, 2, 9, 20, wh[5])
    hline(img, 10, 13, 20, cw[4])
    px(img, 14, 20, kuro[0])

    px(img, 1, 21, steel[1])
    hline(img, 2, 13, 21, kuro[1])
    px(img, 14, 21, kuro[0])

    # Pedestal front armored body (y=22..28, x=1..14)
    for y in range(22, 29):
        px(img, 1, y, steel[1])
        px(img, 2, y, cw[3] if y < 27 else steel[4])
        hline(img, 3, 12, y, steel[4] if y == 22 else steel[3])
        px(img, 13, y, steel[2])
        px(img, 14, y, kuro[0])

    # Recessed intake damper louver bay (x=3..8, y=23..27)
    fill(img, 3, 23, 8, 27, kuro[1])
    hline(img, 4, 8, 24, ink[0])
    hline(img, 4, 8, 25, steel[4])
    hline(img, 4, 8, 26, ink[0])
    hline(img, 3, 8, 27, steel[2])

    # Vertical divider rib (x=9) + telemetry / pressure gauge module (x=10..12, y=23..27)
    vline(img, 9, 23, 27, steel[4])
    fill(img, 10, 23, 12, 27, kuro[1])
    px(img, 11, 24, teal[5])  # active airflow telemetry LED
    px(img, 10, 24, teal[3])
    px(img, 11, 26, org[4])   # thermal status indicator
    px(img, 12, 26, org[2])

    # Heavy lower chassis trim (y=28) + stepped deck anchor feet (y=29..30)
    hline(img, 2, 8, 28, steel[3])
    hline(img, 9, 13, 28, steel[2])

    px(img, 1, 29, steel[1])
    hline(img, 2, 4, 29, cw[3])
    px(img, 5, 29, steel[2])
    hline(img, 6, 9, 29, kuro[1])  # recessed under-arch bevel
    px(img, 10, 29, steel[2])
    hline(img, 11, 13, 29, steel[4])
    px(img, 14, 29, kuro[0])

    px(img, 1, 30, kuro[0])
    hline(img, 2, 4, 30, steel[2])
    px(img, 5, 30, kuro[0])
    px(img, 10, 30, kuro[1])
    hline(img, 11, 13, 30, steel[1])
    px(img, 14, 30, kuro[0])

    # ------------------------------------------------------------------
    # 3. Short, Thick Exhaust Cylinder (짧고 굵은 원통, x=3..12, y=10..18)
    # ------------------------------------------------------------------
    col_ramp = {
        3: steel[1],
        4: cw[3],
        5: cw[5],
        6: cw[5],
        7: cw[4],
        8: cw[4],
        9: cw[2],
        10: steel[3],
        11: steel[2],
        12: kuro[0],
    }
    for y in range(10, 17):
        for x, c in col_ramp.items():
            px(img, x, y, c)
    # Upper-left cylindrical specular gleam
    vline(img, 5, 11, 15, wh[5])

    # Curved orange thermal hazard band wrapping the stout cylinder (y=12..13)
    px(img, 3, 12, org[0])
    px(img, 4, 12, org[3])
    px(img, 11, 12, org[1])
    px(img, 12, 12, kuro[0])

    px(img, 4, 13, org[2])
    px(img, 5, 13, org[5])
    px(img, 6, 13, org[4])
    px(img, 7, 13, org[4])
    px(img, 8, 13, org[3])
    px(img, 9, 13, org[2])
    px(img, 10, 13, org[1])
    px(img, 11, 13, org[0])

    # Subtle recessed seam ring under hazard band (y=14)
    px(img, 4, 14, steel[3])
    hline(img, 5, 8, 14, cw[2])
    px(img, 9, 14, steel[3])
    px(img, 10, 14, steel[2])
    px(img, 11, 14, steel[1])

    # Side pressure-relief valve manifold ear (x=1..2, y=11..14) — cleanly above pedestal deck
    px(img, 2, 11, steel[2])
    px(img, 1, 12, steel[1])
    px(img, 2, 12, cw[4])
    px(img, 3, 12, steel[3])  # manifold coupling into cylinder wall
    px(img, 1, 13, steel[1])
    px(img, 2, 13, steel[4])
    px(img, 3, 13, steel[2])
    px(img, 2, 14, steel[1])

    # Matching compact right clamp lug (x=13, y=12..13) for balanced sci-fi hardware silhouette
    px(img, 13, 12, steel[2])
    px(img, 13, 13, kuro[0])

    # Curved bolted base collar seating the cylinder onto the pedestal top deck (y=16..18)
    px(img, 3, 16, steel[2])
    px(img, 12, 16, kuro[0])

    px(img, 4, 17, steel[2])
    px(img, 5, 17, cw[5])
    px(img, 6, 17, steel[3])  # collar bolt
    px(img, 7, 17, cw[4])
    px(img, 8, 17, cw[3])
    px(img, 9, 17, steel[2])  # collar bolt
    px(img, 10, 17, steel[3])
    px(img, 11, 17, kuro[0])

    # Curved front gasket ring on pedestal top deck (y=18, leaving y=19..20 deck cleanly in front)
    hline(img, 5, 8, 18, steel[1])
    hline(img, 9, 10, 18, kuro[1])

    # ------------------------------------------------------------------
    # 4. Wide Flared 3/4 Elliptical Exhaust Rim & Deep Dark Bore (어두운 입구, y=3..10)
    # ------------------------------------------------------------------
    # y=3: back outer edge of elliptical mouth
    hline(img, 5, 7, 3, steel[2])
    hline(img, 8, 10, 3, steel[1])

    # y=4: back sunlit rim lip
    px(img, 3, 4, steel[2])
    px(img, 4, 4, cw[4])
    hline(img, 5, 8, 4, cw[5])
    hline(img, 9, 10, 4, cw[3])
    px(img, 11, 4, steel[3])
    px(img, 12, 4, steel[1])

    # y=5..8: flared 12px-wide collar (x=2..13) framing deep dark exhaust opening
    # y=5: upper inner metallic throat + deep dark exhaust bore
    px(img, 2, 5, steel[2])
    px(img, 3, 5, wh[5])
    px(img, 4, 5, kuro[2])   # inner back-left flue wall
    px(img, 5, 5, kuro[1])
    hline(img, 6, 10, 5, ink[0])
    px(img, 11, 5, kuro[0])
    px(img, 12, 5, cw[3])
    px(img, 13, 5, kuro[0])

    # y=6: widest dark exhaust opening (x=4..11 = 8px wide dark bore!)
    px(img, 2, 6, steel[2])
    px(img, 3, 6, cw[5])
    px(img, 4, 6, kuro[1])
    hline(img, 5, 11, 6, ink[0])
    px(img, 12, 6, cw[3])
    px(img, 13, 6, kuro[0])

    # y=7: deep dark exhaust mouth with recessed internal damper vane hint
    px(img, 2, 7, steel[1])
    px(img, 3, 7, cw[4])
    hline(img, 4, 11, 7, ink[0])
    px(img, 7, 7, kuro[1])   # deep internal exhaust baffle hub
    px(img, 8, 7, kuro[1])
    px(img, 12, 7, steel[4])
    px(img, 13, 7, kuro[0])

    # y=8: front inner rim curvature closing the dark bore
    px(img, 2, 8, steel[1])
    px(img, 3, 8, cw[4])
    px(img, 4, 8, cw[5])
    hline(img, 5, 10, 8, ink[0])
    px(img, 11, 8, cw[3])
    px(img, 12, 8, steel[3])
    px(img, 13, 8, kuro[0])

    # y=9: bright sunlit 3/4 front lip of elliptical rim + outer collar underside
    px(img, 2, 9, kuro[1])
    px(img, 3, 9, cw[3])
    hline(img, 4, 7, 9, wh[5])
    hline(img, 8, 10, 9, cw[4])
    px(img, 11, 9, cw[2])
    px(img, 12, 9, steel[2])
    px(img, 13, 9, kuro[0])

    # y=10: curved front collar thickness & cast shadow under flared top lip
    px(img, 3, 10, steel[1])
    px(img, 4, 10, steel[4])
    hline(img, 5, 8, 10, cw[3])
    hline(img, 9, 10, 10, steel[3])
    px(img, 11, 10, steel[1])
    px(img, 12, 10, kuro[0])

    px(img, 4, 11, steel[2])
    hline(img, 5, 10, 11, kuro[1])
    px(img, 11, 11, kuro[0])

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    sprite = build_sf_vent_stack(ramps)
    out_path = OUT_DIR / "sf-vent-stack.png"
    sprite.save(out_path)
    print(f"Wrote {out_path} ({sprite.width}x{sprite.height})")


if __name__ == "__main__":
    main()
