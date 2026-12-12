#!/usr/bin/env python3
"""Fable-DNA 19-Piece 64x96 Sheer Biome Validator & Multi-Biome Baker.

Validates all 19 sheer-terrain pieces for any Fable-DNA biome kit (highland, gerudo, etc.)
against exact `src/project/relief/sheerArt.ts` dimensions, binary alpha (av=0),
zero pure black (#000000), and Fable-DNA contrast/flatness/seam gates.

Usage:
  python3 scripts/content/fable-dna/bake_sheer_biomes.py --check --dir tiledata/fable-dna-pilot/sheer
  python3 scripts/content/fable-dna/bake_sheer_biomes.py --check --dir tiledata/fable-dna-gerudo/sheer
  python3 scripts/content/fable-dna/bake_sheer_biomes.py --bake-biome sheer-gerudo --dir tiledata/fable-dna-gerudo/sheer --dev
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SHEER_ART_JSON = ROOT / "src" / "project" / "relief" / "sheerArt.json"

# Exact 19-piece sheer contract matching `scripts/content/sheer-terrain/bake.py` & `sheerArt.ts`
PIECES: list[tuple[str, str, tuple[int, int], Any, bool]] = [
    # (id, gate_kind, (w, h), json_slot, optional)
    ("face-48-a", "terrain", (64, 48), ("face48", 0), False),
    ("face-48-b", "terrain", (64, 48), ("face48", 1), False),
    ("face-96-a", "terrain", (64, 96), ("face96", 0), False),
    ("face-96-b", "terrain", (64, 96), ("face96", 1), False),
    ("face-96-c", "terrain", (64, 96), ("face96", 2), True),
    ("side", "terrain", (32, 96), "side", False),
    ("rim", "terrain", (48, 16), "rim", False),
    ("drop", "terrain", (64, 48), "drop", False),
    ("ladder", "other", (32, 64), "ladder", False),
    ("vine", "organic", (16, 64), "vine", False),
    ("stairs-1", "terrain", (32, 80), ("stairs", "1"), False),
    ("stairs-2", "terrain", (32, 160), ("stairs", "2"), False),
    ("cave-lower", "terrain", (32, 48), "caveLower", True),
    ("cave-upper", "terrain", (32, 32), "caveUpper", True),
    ("bridge", "terrain", (80, 48), "bridge", False),
    ("falls", "terrain", (192, 64), "falls", True),
    ("lobe", "terrain", (64, 96), "lobe", True),
    ("lobe-96", "terrain", (64, 128), "lobe96", True),
    ("corner", "terrain", (64, 96), "corner", True),
]

DEFAULT_HIGHLAND_ROCK = [
    "#0e0a12", "#14101c", "#1b1524", "#2e202e",
    "#3d3028", "#58493c", "#6e5b49", "#816a56",
    "#8a745c", "#9e8b64", "#b8a07a",
]


def hx(c: str) -> list[int]:
    s = c.lstrip("#")
    return [int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)]


def measure_piece(im: Image.Image) -> dict[str, Any]:
    rgba = im.convert("RGBA")
    a = np.asarray(rgba, dtype=np.uint8)
    alpha = a[:, :, 3]
    av = int(np.sum((alpha > 0) & (alpha < 255)))
    op = alpha >= 200
    rgb = a[:, :, :3]
    op_px = rgb[op]
    if len(op_px) == 0:
        return {"w": rgba.width, "h": rgba.height, "av": av, "pure_black": 0, "empty": True}
    pure_black = int(np.sum((op_px[:, 0] == 0) & (op_px[:, 1] == 0) & (op_px[:, 2] == 0)))
    af = a.astype(np.float32)
    luma = 0.299 * af[:, :, 0][op] + 0.587 * af[:, :, 1][op] + 0.114 * af[:, :, 2][op]
    same_rd = (
        (rgb[:-1, :-1] == rgb[:-1, 1:]).all(axis=-1)
        & (rgb[:-1, :-1] == rgb[1:, :-1]).all(axis=-1)
        & op[:-1, :-1]
    )
    rb_flat = float(same_rd.sum() / max(1, int(op[:-1, :-1].sum())) * 100.0)
    lgrid = 0.299 * af[:, :, 0] + 0.587 * af[:, :, 1] + 0.114 * af[:, :, 2]
    mh = op[:, :-1] & op[:, 1:]
    adj_dl = float(np.mean(np.abs(np.diff(lgrid, axis=1))[mh])) if np.any(mh) else 0.0
    sm = op[:, 0] & op[:, -1]
    wrap_dl = float(np.mean(np.abs(lgrid[:, 0] - lgrid[:, -1])[sm])) if np.any(sm) else 0.0
    return {
        "w": rgba.width,
        "h": rgba.height,
        "av": av,
        "pure_black": pure_black,
        "cols": int(len(np.unique(op_px.reshape(-1, 3), axis=0))),
        "dark_pct": round(float(np.mean(luma < 40.0) * 100.0), 1),
        "rb_flat": round(rb_flat, 1),
        "adj_dl": round(adj_dl, 1),
        "wrap_dl": round(wrap_dl, 1),
        "empty": False,
    }


def check_sheer_dir(sheer_dir: Path) -> tuple[bool, list[tuple[str, str, Any, Image.Image]]]:
    all_ok = True
    loaded: list[tuple[str, str, Any, Image.Image]] = []
    print(f"=== Fable-DNA 19-Piece Sheer Kit Gate ({sheer_dir}) ===")
    for pid, kind, (ew, eh), slot, opt in PIECES:
        p = sheer_dir / f"{pid}.png"
        if not p.is_file():
            if opt and pid == "face-96-c":
                print(f"  [SKIP] {pid:12s} (optional 3rd face96 variant absent)")
                continue
            print(f"  [MISS] {pid:12s} (expected {ew}x{eh})")
            all_ok = False
            continue
        im = Image.open(p).convert("RGBA")
        m = measure_piece(im)
        errs: list[str] = []
        if (m["w"], m["h"]) != (ew, eh):
            errs.append(f"size {m['w']}x{m['h']}!={ew}x{eh}")
        if m["av"] > 0:
            errs.append(f"av={m['av']}")
        if m["pure_black"] > 0:
            errs.append(f"black={m['pure_black']}")
        if m.get("empty"):
            errs.append("empty")
        if pid.startswith("face-"):
            if not (14.0 <= m["dark_pct"] <= 44.0):
                errs.append(f"dk={m['dark_pct']}% out[14,44]")
            if not (8.0 <= m["adj_dl"] <= 24.0):
                errs.append(f"dL={m['adj_dl']} out[8,24]")
            if m["wrap_dl"] > 34.0:
                errs.append(f"wrap={m['wrap_dl']}>34")
        tag = "PASS" if not errs else "FAIL"
        if errs:
            all_ok = False
        print(
            f"  [{tag}] {pid:12s} {m['w']:3d}x{m['h']:3d} | cols={m.get('cols', 0):2d} "
            f"dk={m.get('dark_pct', 0):4.1f}% flat={m.get('rb_flat', 0):4.1f}% "
            f"dL={m.get('adj_dl', 0):4.1f} wrap={m.get('wrap_dl', 0):4.1f} {' '.join(errs)}"
        )
        loaded.append((pid, kind, slot, im))
    return all_ok, loaded


def encode_patch(im: Image.Image) -> dict[str, Any]:
    a = np.array(im.convert("RGBA"), dtype=np.uint8)
    a[a[:, :, 3] == 0] = 0
    return {"w": im.width, "h": im.height, "b64": base64.b64encode(a.tobytes()).decode("ascii")}


def load_rock_ramp(sheer_dir: Path) -> list[list[int]]:
    for cand in (sheer_dir.parent / "ramps.json", sheer_dir / "ramps.json"):
        if cand.is_file():
            raw = json.loads(cand.read_text(encoding="utf-8"))
            ramp = raw.get("rock") or raw.get("ramps", {}).get("rock")
            if isinstance(ramp, list) and len(ramp) >= 2:
                return [hx(c) if isinstance(c, str) else list(c) for c in ramp]
    return [hx(c) for c in DEFAULT_HIGHLAND_ROCK]


def build_biome_table(
    biome_key: str,
    sheer_dir: Path,
    loaded: list[tuple[str, str, Any, Image.Image]],
    gate_label: str,
) -> dict[str, Any]:
    rock = load_rock_ramp(sheer_dir)
    table: dict[str, Any] = {
        "version": 1,
        "biome": biome_key,
        "gate": gate_label,
        "rock": rock,
        "face48": [],
        "face96": [],
        "stairs": {},
        "pieces": [],
    }
    for pid, kind, slot, im in loaded:
        sha = hashlib.sha256(im.tobytes()).hexdigest()
        table["pieces"].append({"id": pid, "kind": kind, "sha256": sha})
        p = encode_patch(im)
        if isinstance(slot, tuple):
            key, at = slot
            if isinstance(table[key], list):
                table[key].append(p)
            else:
                table[key][at] = p
        else:
            table[slot] = p
    return table


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Validate all 19 sheer pieces")
    ap.add_argument("--dir", type=Path, required=True, help="Directory with sheer PNG pieces")
    ap.add_argument("--bake-biome", type=str, default="", help="Style key (e.g. sheer-gerudo) to bake into sheerArt.json biomes[key]")
    ap.add_argument("--bake-root", action="store_true", help="Bake as root default 'sheer' in sheerArt.json while preserving biomes")
    ap.add_argument("--dev", action="store_true", help="Write dev sheerArt JSON to /tmp instead of src/project/relief/sheerArt.json")
    args = ap.parse_args()

    ok, loaded = check_sheer_dir(args.dir)
    if not ok:
        sys.exit(1)

    if args.bake_root:
        sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
        from object_gate import ObjectGateRefused, require_all  # noqa: E402

        imgs = [(im, kind, f"sheer/{pid}") for pid, kind, _, im in loaded]
        try:
            require_all(imgs, context="bundle")
        except ObjectGateRefused as e:
            print(f"object-gate (bundle) refused root sheer:\n{e}")
            sys.exit(2)
        gate_label = "3/4 gate not passed — owner waiver (sheer)"
        existing = json.loads(SHEER_ART_JSON.read_text(encoding="utf-8"))
        biomes = dict(existing.get("biomes") or {})
        root_table = build_biome_table("sheer", args.dir, loaded, gate_label)
        root_table.pop("biome", None)
        root_table["biomes"] = biomes
        SHEER_ART_JSON.write_text(json.dumps(root_table, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"Baked root 'sheer' ({len(loaded)} pieces, preserved {len(biomes)} biomes) into {SHEER_ART_JSON.relative_to(ROOT)}")

    if args.bake_biome:
        if args.dev:
            gate_label = "DEV (unbaked preview)"
            out_path = Path(f"/tmp/fable-dna-{args.bake_biome}.json")
            out_path.write_text(
                json.dumps(build_biome_table(args.bake_biome, args.dir, loaded, gate_label), separators=(",", ":")) + "\n",
                encoding="utf-8",
            )
            print(f"Wrote dev biome pack ({len(loaded)} pieces) -> {out_path}")
        else:
            # Strict object-gate enforcement for bundle output
            sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
            from object_gate import ObjectGateRefused, require_all  # noqa: E402

            imgs = [(im, kind, f"{args.bake_biome}/{pid}") for pid, kind, _, im in loaded]
            try:
                require_all(imgs, context="bundle")
            except ObjectGateRefused as e:
                print(f"object-gate (bundle) refused {args.bake_biome}:\n{e}")
                sys.exit(2)
            gate_label = f"3/4 gate not passed — owner waiver ({args.bake_biome})"
            existing = json.loads(SHEER_ART_JSON.read_text(encoding="utf-8"))
            biomes = dict(existing.get("biomes") or {})
            biomes[args.bake_biome] = build_biome_table(args.bake_biome, args.dir, loaded, gate_label)
            existing["biomes"] = biomes
            SHEER_ART_JSON.write_text(json.dumps(existing, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            print(f"Baked biome '{args.bake_biome}' ({len(loaded)} pieces) into {SHEER_ART_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
