#!/usr/bin/env python3
"""Full 2,000-object verification audit, master index.json writer, and grand completion dashboard HTML builder."""

import base64
import hashlib
import html
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
MO2K = ROOT / "tiledata" / "modern-objects-2000"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

URBAN_DIMS = {
    "car-side": {(64, 32)},
    "car-nose": {(32, 48)},
    "truck-side": {(80, 32)},
    "truck-nose": {(32, 48)},
    "bus-side": {(96, 32), (112, 48)},
    "bus-nose": {(32, 64)},
    "bike-side": {(32, 32)},
    "bike-nose": {(16, 32)},
    "tree-boulevard": {(48, 64)},
    "tree-sidewalk": {(32, 48)},
}


def load_palette(path: Path) -> set[tuple[int, int, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    colors = set()

    def add_hex(h: str):
        h = h.strip().lstrip("#")
        if len(h) == 6:
            colors.add((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))

    if isinstance(data, dict):
        if "colors" in data:
            c = data["colors"]
            if isinstance(c, list):
                for item in c:
                    if isinstance(item, str):
                        add_hex(item)
                    elif isinstance(item, dict) and "hex" in item:
                        add_hex(item["hex"])
            elif isinstance(c, dict):
                for v in c.values():
                    if isinstance(v, str):
                        add_hex(v)
                    elif isinstance(v, list):
                        for x in v:
                            if isinstance(x, str):
                                add_hex(x)
        if "ramps" in data and isinstance(data["ramps"], dict):
            for ramp in data["ramps"].values():
                if isinstance(ramp, list):
                    for x in ramp:
                        if isinstance(x, str):
                            add_hex(x)
        # Fallback: walk all strings looking like #RRGGBB
        def walk(obj):
            if isinstance(obj, str) and len(obj) == 7 and obj.startswith("#"):
                try:
                    add_hex(obj)
                except ValueError:
                    pass
            elif isinstance(obj, list):
                for e in obj:
                    walk(e)
            elif isinstance(obj, dict):
                for v in obj.values():
                    walk(v)
        walk(data)
    return colors


def png_b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def main():
    palette = load_palette(PALETTE_PATH)
    master = json.loads((MO2K / "master_plan.json").read_text(encoding="utf-8"))

    # Handle master_plan structure flexibly
    if isinstance(master, dict) and "categories" in master:
        cats_meta = master["categories"]
    elif isinstance(master, list):
        cats_meta = master
    else:
        cats_meta = []

    cat_dirs = sorted([p for p in MO2K.iterdir() if p.is_dir() and p.name.startswith("c") and (p / "catalog.json").exists()])
    if len(cat_dirs) != 20:
        print(f"ERROR: Expected 20 category dirs, found {len(cat_dirs)}", file=sys.stderr)
        sys.exit(1)

    seen_ids = set()
    entries = []
    errors = []
    form_counts = Counter()
    urban_counts = Counter()
    size_counts = Counter()
    cat_summaries = []

    total_pv = 0
    total_av = 0
    total_black = 0
    total_opaque_px = 0

    for idx, cat_dir in enumerate(cat_dirs, 1):
        cat_slug = cat_dir.name
        cat_data = json.loads((cat_dir / "catalog.json").read_text(encoding="utf-8"))
        name_ko = cat_data.get("nameKo", cat_slug)
        batches = cat_data.get("batches", {})

        cat_items = []
        cat_pass = 0
        cat_fc = Counter()

        # Check all expected pieces & stray files
        expected_files = set()
        for batch_id in sorted(batches.keys()):
            batch_obj = batches[batch_id]
            pieces_dir = cat_dir / batch_id / "pieces"
            items = batch_obj.get("items", [])
            for item in items:
                sid = item["id"]
                if sid in seen_ids:
                    errors.append(f"DUPLICATE ID: {sid}")
                seen_ids.add(sid)

                w = int(item["w"])
                h = int(item["h"])
                exp_w, exp_h = w * 16, h * 16
                fc = item.get("formClass", "A")
                uc = item.get("urbanClass")

                png_path = pieces_dir / f"{sid}.png"
                expected_files.add(png_path.resolve())
                if not png_path.exists():
                    errors.append(f"MISSING PNG: {png_path}")
                    continue

                raw_bytes = png_path.read_bytes()
                sha = hashlib.sha256(raw_bytes).hexdigest()[:16]
                im = Image.open(png_path).convert("RGBA")
                pw, ph = im.size
                if (pw, ph) != (exp_w, exp_h):
                    errors.append(f"BAD SIZE {sid}: got {pw}x{ph}, expected {exp_w}x{exp_h}")

                if uc and uc in URBAN_DIMS and (pw, ph) not in URBAN_DIMS[uc]:
                    errors.append(f"BAD URBAN DIM {sid} ({uc}): got {pw}x{ph}, allowed {URBAN_DIMS[uc]}")

                pixels = list(im.getdata())
                pv = 0
                av = 0
                blk = 0
                opaque = 0
                used_colors = set()
                for r, g, b, a in pixels:
                    if a == 0:
                        continue
                    if a != 255:
                        av += 1
                    opaque += 1
                    rgb = (r, g, b)
                    used_colors.add(rgb)
                    if rgb == (0, 0, 0):
                        blk += 1
                    if rgb not in palette:
                        pv += 1

                if opaque == 0:
                    errors.append(f"EMPTY SPRITE: {sid}")
                if pv > 0:
                    errors.append(f"PALETTE VIOLATION {sid}: pv={pv}")
                if av > 0:
                    errors.append(f"ALPHA VIOLATION {sid}: av={av}")
                if blk > 0:
                    errors.append(f"PURE BLACK {sid}: blk={blk}")

                total_pv += pv
                total_av += av
                total_black += blk
                total_opaque_px += opaque

                if pv == 0 and av == 0 and blk == 0 and (pw, ph) == (exp_w, exp_h) and opaque > 0:
                    cat_pass += 1

                form_counts[fc] += 1
                cat_fc[fc] += 1
                if uc:
                    urban_counts[uc] += 1
                size_counts[f"{w}x{h}"] += 1

                entry = {
                    "id": sid,
                    "category": cat_slug,
                    "categoryKo": name_ko,
                    "batch": batch_id,
                    "nameKo": item.get("nameKo", ""),
                    "w": w,
                    "h": h,
                    "pxW": pw,
                    "pxH": ph,
                    "formClass": fc,
                    "colors": len(used_colors),
                    "opaquePx": opaque,
                    "sha256": sha,
                    "relPath": str(png_path.relative_to(ROOT)),
                }
                if uc:
                    entry["urbanClass"] = uc
                entries.append(entry)
                cat_items.append((entry, png_path))

            if pieces_dir.exists():
                for f in pieces_dir.glob("*.png"):
                    if f.resolve() not in expected_files:
                        errors.append(f"EXTRA PNG: {f}")

        # Pick 5 visually diverse hero thumbnails from different batches (b01, b03, b05, b07, b09/b10)
        hero_picks = []
        if cat_items:
            step = max(1, len(cat_items) // 5)
            candidate_idxs = [0, 22, 44, 66, 99]
            for ci in candidate_idxs:
                if ci < len(cat_items):
                    hero_picks.append(cat_items[ci])

        cat_summaries.append({
            "num": idx,
            "slug": cat_slug,
            "code": cat_slug.split("_")[0].upper(),
            "nameKo": name_ko,
            "count": len(cat_items),
            "pass": cat_pass,
            "formCounts": dict(cat_fc),
            "heroes": hero_picks,
        })

    # Write index.json
    index_obj = {
        "schema": "modern-objects-2000/1",
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "paletteColors": len(palette),
        "model": "gemini-4-carbon (thought_level=medium)",
        "summary": {
            "categories": len(cat_summaries),
            "batches": 200,
            "totalSprites": len(entries),
            "passedSprites": sum(c["pass"] for c in cat_summaries),
            "paletteViolations": total_pv,
            "alphaViolations": total_av,
            "pureBlackPixels": total_black,
            "totalOpaquePixels": total_opaque_px,
            "formClassCounts": dict(form_counts),
            "urbanClassCounts": dict(urban_counts),
            "topFootprints": size_counts.most_common(12),
            "errorCount": len(errors),
        },
        "items": entries,
    }
    index_path = MO2K / "index.json"
    index_path.write_text(json.dumps(index_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Build grand dashboard_2000.html
    cards_html = []
    for cs in cat_summaries:
        thumbs = []
        for entry, ppath in cs["heroes"]:
            b64 = png_b64(ppath)
            # Fit cleanly inside 58x58 box with crisp integer-like pixelated scaling
            scale = 2 if max(entry["pxW"], entry["pxH"]) <= 48 else 1
            dw = min(64, entry["pxW"] * scale)
            dh = min(56, entry["pxH"] * scale)
            # Keep aspect ratio
            ratio = min(64 / entry["pxW"], 52 / entry["pxH"])
            if ratio >= 2:
                iw, ih = entry["pxW"] * 2, entry["pxH"] * 2
            elif ratio >= 1:
                iw, ih = entry["pxW"], entry["pxH"]
            else:
                iw, ih = int(entry["pxW"] * ratio), int(entry["pxH"] * ratio)
            thumbs.append(
                f'<div class="thumb" title="{html.escape(entry["id"] + " · " + entry["nameKo"])}">'
                f'<img src="{b64}" width="{iw}" height="{ih}" alt="{html.escape(entry["id"])}" />'
                f'</div>'
            )
        fc_str = " · ".join(f"{k}:{v}" for k, v in sorted(cs["formCounts"].items()))
        cards_html.append(f"""
        <div class="cat-card">
          <div class="cat-head">
            <div class="cat-title">
              <span class="cat-code">{cs['code']}</span>
              <span class="cat-name">{html.escape(cs['nameKo'])}</span>
            </div>
            <span class="pill-pass">{cs['pass']}/{cs['count']}</span>
          </div>
          <div class="thumb-row">{''.join(thumbs)}</div>
          <div class="cat-foot">
            <span>{cs['slug']}</span>
            <span>{fc_str}</span>
          </div>
        </div>""")

    total_sprites = len(entries)
    passed_sprites = sum(c["pass"] for c in cat_summaries)
    pass_pct = (passed_sprites / total_sprites * 100.0) if total_sprites else 0.0

    dash_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Modern Objects 2000 — Complete Dashboard</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: var(--font-sans);
    color: var(--foreground);
    line-height: 1.35;
  }}
  .wrap {{ display: flex; flex-direction: column; gap: 12px; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8px;
  }}
  .kpi {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
  }}
  .kpi-label {{
    font-size: 11px;
    color: var(--muted-foreground);
    letter-spacing: 0.02em;
    margin-bottom: 4px;
  }}
  .kpi-val {{
    font-size: 20px;
    font-weight: 700;
    font-family: var(--font-mono);
    color: var(--foreground);
  }}
  .kpi-val.ok {{ color: var(--success); }}
  .kpi-sub {{
    font-size: 11px;
    color: var(--muted-foreground);
    margin-top: 2px;
  }}
  .prog-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .prog-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    font-weight: 600;
  }}
  .prog-bar {{
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: var(--secondary);
    overflow: hidden;
  }}
  .prog-fill {{
    width: {pass_pct:.1f}%;
    height: 10px;
    background: var(--success);
    border-radius: 999px;
  }}
  .meta-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 11px;
    color: var(--muted-foreground);
  }}
  .chip {{
    background: var(--secondary);
    color: var(--foreground);
    padding: 2px 8px;
    border-radius: 999px;
    font-family: var(--font-mono);
    font-size: 10.5px;
  }}
  .cat-grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }}
  .cat-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }}
  .cat-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
  }}
  .cat-title {{
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
  }}
  .cat-code {{
    background: var(--primary);
    color: var(--primary-foreground);
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
    flex-shrink: 0;
  }}
  .cat-name {{
    font-size: 12.5px;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .pill-pass {{
    font-family: var(--font-mono);
    font-size: 10.5px;
    font-weight: 600;
    color: var(--success);
    background: var(--secondary);
    padding: 1px 7px;
    border-radius: 999px;
    flex-shrink: 0;
  }}
  .thumb-row {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 5px;
  }}
  .thumb {{
    height: 58px;
    border-radius: 6px;
    background: var(--code-background);
    border: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    padding: 3px;
  }}
  .thumb img {{
    image-rendering: pixelated;
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
  }}
  .cat-foot {{
    display: flex;
    justify-content: space-between;
    font-size: 10px;
    color: var(--muted-foreground);
    font-family: var(--font-mono);
  }}
  @media (max-width: 560px) {{
    .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .cat-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-label">총 제작 · 합격</div>
        <div class="kpi-val ok">{passed_sprites:,} / {total_sprites:,}</div>
        <div class="kpi-sub">1-Pass 합격률 {pass_pct:.1f}%</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">카테고리 · 배치</div>
        <div class="kpi-val">20 · 200</div>
        <div class="kpi-sub">100종 × 20테마 완주</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">팔레트 · 알파 · 순흑</div>
        <div class="kpi-val ok">{total_pv} · {total_av} · {total_black}</div>
        <div class="kpi-sub">fable-city 100% 잠금</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">총 불투명 픽셀</div>
        <div class="kpi-val">{total_opaque_px / 1_000_000:.2f}M</div>
        <div class="kpi-sub">Carbon Medium 1-Pass</div>
      </div>
    </div>

    <div class="prog-card">
      <div class="prog-top">
        <span>Modern Objects 2000 — 전 카테고리 마스터 검수 완료</span>
        <span>{passed_sprites:,} / 2,000 ({pass_pct:.1f}%)</span>
      </div>
      <div class="prog-bar"><div class="prog-fill"></div></div>
      <div class="meta-row">
        <span class="chip">Form-A: {form_counts['A']}</span>
        <span class="chip">Form-B: {form_counts['B']}</span>
        <span class="chip">Form-C: {form_counts['C']}</span>
        <span class="chip">Urban Vehicles: {sum(v for k, v in urban_counts.items() if not k.startswith('tree-'))}</span>
        <span class="chip">Urban Trees: {sum(v for k, v in urban_counts.items() if k.startswith('tree-'))}</span>
        <span class="chip">Errors: {len(errors)}</span>
      </div>
    </div>

    <div class="cat-grid">
      {''.join(cards_html)}
    </div>
  </div>
</body>
</html>
"""
    dash_path = MO2K / "dashboard_2000.html"
    dash_path.write_text(dash_html, encoding="utf-8")

    print(json.dumps({
        "status": "PASS" if (len(errors) == 0 and passed_sprites == 2000 and total_sprites == 2000) else "FAIL",
        "totalSprites": total_sprites,
        "passedSprites": passed_sprites,
        "paletteViolations": total_pv,
        "alphaViolations": total_av,
        "pureBlackPixels": total_black,
        "totalOpaquePixels": total_opaque_px,
        "formClassCounts": dict(form_counts),
        "urbanClassCounts": dict(urban_counts),
        "errors": errors[:30],
        "errorCount": len(errors),
        "indexPath": str(index_path),
        "dashboardPath": str(dash_path),
    }, ensure_ascii=False, indent=2))
    if errors or passed_sprites != 2000:
        sys.exit(2)


if __name__ == "__main__":
    main()
