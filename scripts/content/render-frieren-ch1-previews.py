#!/usr/bin/env python3
"""Render real composited 2x screenshots of all 3 Frieren Chapter 1 Prototype maps.

Uses the exact serialized `frieren-ch1-prototype.project.json`, its embedded chipset,
its real panorama backgrounds (`oprn-pano-sky-day`, `oprn-pano-night`, `oprn-pano-cloud-sea`),
Frieren & Fern 24x32 sprites, Archdemon boss sprite, and simulated meteor/petals overlays.
"""
import base64
import io
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PROTO_DIR = ROOT / "qa-runs/frieren-pilot/prototype"
PROJECT_JSON = PROTO_DIR / "frieren-ch1-prototype.project.json"
PANO_DIR = ROOT / "public/assets/panoramas"


def decode_data_url(data_url: str) -> Image.Image:
    _, b64 = data_url.split(",", 1)
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")


def crop_charset_frame(sheet: Image.Image, char_idx: int, direction_row: int = 2, pat: int = 1) -> Image.Image:
    # RM2000 288x256 sheet: 4 chars across (72px each), 2 rows of chars (128px each)
    cx = (char_idx % 4) * 72
    cy = (char_idx // 4) * 128
    fx = cx + pat * 24
    fy = cy + direction_row * 32
    return sheet.crop((fx, fy, fx + 24, fy + 32))


def draw_meteor_overlay(im: Image.Image) -> None:
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # 12 glowing diagonal meteor streaks across the night canyon sky
    meteors = [
        (48, 12, 34), (112, 6, 44), (186, 18, 38), (242, 8, 48),
        (310, 14, 42), (370, 6, 36), (78, 36, 28), (156, 40, 32),
        (276, 34, 40), (344, 44, 30), (24, 52, 26), (218, 50, 34),
    ]
    for mx, my, length in meteors:
        x0, y0 = mx, my
        x1, y1 = mx - length, my + int(length * 0.52)
        d.line([(x0, y0), (x1, y1)], fill=(140, 200, 255, 110), width=3)
        d.line([(x0, y0), (x1, y1)], fill=(230, 245, 255, 220), width=1)
        d.ellipse([x1 - 2, y1 - 2, x1 + 2, y1 + 2], fill=(255, 255, 255, 255))
    im.alpha_composite(overlay)


def draw_petals_overlay(im: Image.Image, count: int = 38) -> None:
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    w, h = im.size
    for i in range(count):
        px = (i * 53 + 17) % (w - 8) + 4
        py = (i * 37 + 11) % (h - 8) + 4
        col = (158, 204, 255, 210) if i % 2 == 0 else (218, 232, 255, 225)
        d.polygon([(px, py - 2), (px + 3, py), (px, py + 2), (px - 2, py)], fill=col)
    im.alpha_composite(overlay)


def render_map(proj: dict, map_id: str, chipset: Image.Image, party_sheet: Image.Image, archdemon: Image.Image, actors: list[tuple[int, int, int, int]], weather: str | None = None, boss_pos: tuple[int, int] | None = None) -> Path:
    m = proj["maps"][map_id]
    w, h, ts = m["width"], m["height"], m["tileSize"]
    cols = chipset.width // ts
    canvas = Image.new("RGBA", (w * ts, h * ts), (20, 26, 40, 255))

    # 1) Panorama background
    bg_id = (m.get("background") or {}).get("imageId")
    if bg_id:
        pano_path = PANO_DIR / f"{bg_id}.png"
        if pano_path.exists():
            pano = Image.open(pano_path).convert("RGBA")
            # Cover scale
            scale = max(canvas.width / pano.width, canvas.height / pano.height)
            rw, rh = max(1, int(round(pano.width * scale))), max(1, int(round(pano.height * scale)))
            pano_scaled = pano.resize((rw, rh), Image.Resampling.NEAREST)
            canvas.alpha_composite(pano_scaled, (0, 0))
            # For night canyon, also composite star layers!
            if bg_id == "oprn-pano-night":
                for star_name in ["oprn-pano-night-stars-far.png", "oprn-pano-night-stars-near.png"]:
                    sp = PANO_DIR / star_name
                    if sp.exists():
                        st = Image.open(sp).convert("RGBA").resize((rw, rh), Image.Resampling.NEAREST)
                        canvas.alpha_composite(st, (0, 0))

    # 2) Tile layers: lowerTiles -> lowerOverlayTiles -> upperTiles
    for layer_key in ["lowerTiles", "lowerOverlayTiles", "upperTiles"]:
        layer = m.get(layer_key)
        if not layer:
            continue
        for y in range(h):
            for x in range(w):
                tid = layer[y * w + x]
                if tid is None or tid < 0:
                    continue
                if layer_key == "lowerTiles" and tid == 0:
                    continue  # Transparent sky void reveals panorama!
                sx, sy = (tid % cols) * ts, (tid // cols) * ts
                tile_im = chipset.crop((sx, sy, sx + ts, sy + ts))
                canvas.alpha_composite(tile_im, (x * ts, y * ts))

    # 3) Actors (Frieren + Fern)
    for char_idx, dir_row, tx, ty in actors:
        spr = crop_charset_frame(party_sheet, char_idx, dir_row, 1)
        px = tx * ts + (ts - 24) // 2
        py = (ty + 1) * ts - 32
        canvas.alpha_composite(spr, (px, py))

    # 4) Optional Boss Demon Sprite (first frame 128x128 scaled to 40x40 on altar)
    if boss_pos is not None:
        bx, by = boss_pos
        boss_cell = archdemon.crop((0, 0, 128, 128)).resize((42, 42), Image.Resampling.NEAREST)
        canvas.alpha_composite(boss_cell, (bx * ts - 13, by * ts - 28))

    # 5) Weather overlay
    if weather == "meteor":
        draw_meteor_overlay(canvas)
    elif weather == "petals":
        draw_petals_overlay(canvas)

    # Save 2x nearest screenshot
    out_path = PROTO_DIR / f"preview_{map_id}_x2.png"
    canvas.resize((canvas.width * 2, canvas.height * 2), Image.Resampling.NEAREST).save(out_path, "PNG")
    return out_path


def main():
    proj = json.loads(PROJECT_JSON.read_text(encoding="utf-8"))
    chipset = decode_data_url(proj["assets"]["uploaded"]["asset_frieren_ch1_chipset"]["dataUrl"])
    party_sheet = decode_data_url(proj["assets"]["uploaded"]["frieren_party_charset"]["dataUrl"])
    archdemon = Image.open(ROOT / "public/assets/generated/pixel-enemies/archdemon.png").convert("RGBA")

    p1 = render_map(
        proj, "map_himmel_plaza", chipset, party_sheet, archdemon,
        actors=[(0, 0, 11, 10), (1, 0, 12, 11)],  # Frieren & Fern looking up at Himmel Statue
        weather="petals",
    )
    p2 = render_map(
        proj, "map_meteor_canyon", chipset, party_sheet, archdemon,
        actors=[(0, 0, 12, 8), (1, 0, 13, 8)],  # Both gazing north at Half-Century Meteor Shower
        weather="meteor",
    )
    p3 = render_map(
        proj, "map_bluemoon_hill", chipset, party_sheet, archdemon,
        actors=[(0, 1, 10, 11), (1, 1, 9, 12)],  # Facing Demon Vanguard Licht on the Altar!
        weather="petals",
        boss_pos=(15, 9),
    )
    print("Rendered:", p1, p2, p3)


if __name__ == "__main__":
    main()
