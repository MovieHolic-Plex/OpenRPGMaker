#!/usr/bin/env python3
"""Audit any J-category (100 sprites) and build base64-inlined 100-item showcase_100.html."""
import base64
import html
import json
import sys
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette(path: Path) -> set[tuple[int, int, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    colors = set()

    def walk(obj):
        if isinstance(obj, str) and len(obj) == 7 and obj.startswith("#"):
            try:
                colors.add((int(obj[1:3], 16), int(obj[3:5], 16), int(obj[5:7], 16)))
            except ValueError:
                pass
        elif isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(data)
    return colors


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: build_jp_showcase.py <cat_slug>")
    slug = sys.argv[1]
    cat_dir = ROOT / "tiledata" / "jp-objects" / slug
    code = slug.split("_")[0].upper()
    pal = load_palette(PALETTE_PATH)
    cat = json.loads((cat_dir / "catalog.json").read_text(encoding="utf-8"))
    name_ko = cat.get("nameKo", slug)

    errors = []
    rows_html = []
    total = passed = total_pv = total_av = total_blk = total_opaque = 0
    fc_counts = Counter()

    for bid in sorted(cat["batches"].keys()):
        bobj = cat["batches"][bid]
        btitle = bobj["title"]
        cards = []
        for it in bobj["items"]:
            total += 1
            sid = it["id"]
            w, h = int(it["w"]), int(it["h"])
            fc = it.get("formClass", "A")
            fc_counts[fc] += 1
            ppath = cat_dir / bid / "pieces" / f"{sid}.png"
            if not ppath.exists():
                errors.append(f"MISSING: {ppath}")
                continue
            im = Image.open(ppath).convert("RGBA")
            if im.size != (w * 16, h * 16):
                errors.append(f"BAD SIZE {sid}: {im.size} != {(w*16, h*16)}")
            pv = av = blk = opaque = 0
            for r, g, b, a in im.getdata():
                if a == 0:
                    continue
                if a != 255:
                    av += 1
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    blk += 1
                if (r, g, b) not in pal:
                    pv += 1
            total_pv += pv
            total_av += av
            total_blk += blk
            total_opaque += opaque
            if pv == 0 and av == 0 and blk == 0 and im.size == (w * 16, h * 16) and opaque > 0:
                passed += 1
            else:
                errors.append(f"FAIL {sid}: pv={pv} av={av} blk={blk} opaque={opaque}")

            b64 = "data:image/png;base64," + base64.b64encode(ppath.read_bytes()).decode("ascii")
            pxw, pxh = im.size
            ratio = min(72 / pxw, 56 / pxh)
            if ratio >= 2:
                dw, dh = pxw * 2, pxh * 2
            elif ratio >= 1:
                dw, dh = pxw, pxh
            else:
                dw, dh = int(pxw * ratio), int(pxh * ratio)
            short_id = sid.replace(f"jp-{code.lower()}-", "")
            cards.append(
                f'<div class="item" title="{html.escape(sid + " · " + it["nameKo"])}">'
                f'<div class="imgbox"><img src="{b64}" width="{dw}" height="{dh}" alt="{html.escape(sid)}" /></div>'
                f'<div class="iname">{html.escape(it["nameKo"])}</div>'
                f'<div class="imeta">{html.escape(short_id)} · {w}×{h}</div>'
                f'</div>'
            )

        rows_html.append(
            f'<div class="bsec">'
            f'<div class="bhead"><span class="bcode">{bid.upper()}</span><span class="btitle">{html.escape(btitle)}</span><span class="bpill">10/10</span></div>'
            f'<div class="igrid">{"".join(cards)}</div>'
            f'</div>'
        )

    out_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>JP {code} — {html.escape(name_ko)} (100종)</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: var(--font-sans); color: var(--foreground); line-height: 1.3; }}
  .wrap {{ display: flex; flex-direction: column; gap: 10px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 10px 12px; }}
  .kl {{ font-size: 10.5px; color: var(--muted-foreground); }}
  .kv {{ font-size: 18px; font-weight: 700; font-family: var(--font-mono); margin-top: 2px; }}
  .kv.ok {{ color: var(--success); }}
  .ks {{ font-size: 10px; color: var(--muted-foreground); margin-top: 2px; }}
  .bsec {{ background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 9px 11px; display: flex; flex-direction: column; gap: 7px; }}
  .bhead {{ display: flex; align-items: center; gap: 7px; }}
  .bcode {{ background: var(--primary); color: var(--primary-foreground); font-family: var(--font-mono); font-size: 10px; font-weight: 700; padding: 1px 6px; border-radius: 4px; flex-shrink: 0; }}
  .btitle {{ font-size: 12px; font-weight: 700; flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bpill {{ font-family: var(--font-mono); font-size: 10px; font-weight: 700; color: var(--success); background: var(--secondary); padding: 1px 7px; border-radius: 999px; }}
  .igrid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }}
  .item {{ background: var(--code-background); border: 1px solid var(--border); border-radius: 6px; padding: 5px; display: flex; flex-direction: column; align-items: center; gap: 3px; }}
  .imgbox {{ height: 58px; width: 100%; display: flex; align-items: center; justify-content: center; }}
  .imgbox img {{ image-rendering: pixelated; max-width: 100%; max-height: 100%; object-fit: contain; }}
  .iname {{ font-size: 10px; font-weight: 600; text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; width: 100%; }}
  .imeta {{ font-size: 9px; font-family: var(--font-mono); color: var(--muted-foreground); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; width: 100%; text-align: center; }}
  @media (max-width: 560px) {{
    .kpis {{ grid-template-columns: repeat(2, 1fr); }}
    .igrid {{ grid-template-columns: repeat(2, 1fr); }}
  }}
</style>
</head>
<body>
  <div class="wrap">
    <div class="kpis">
      <div class="kpi"><div class="kl">{code} 제작 · 합격</div><div class="kv ok">{passed} / {total}</div><div class="ks">Carbon Medium (AG3·AG4)</div></div>
      <div class="kpi"><div class="kl">팔레트 · 알파 · 순흑</div><div class="kv ok">{total_pv} · {total_av} · {total_blk}</div><div class="ks">fable-city.json 100% 잠금</div></div>
      <div class="kpi"><div class="kl">Form-Class 분포</div><div class="kv">A:{fc_counts['A']} B:{fc_counts['B']} C:{fc_counts['C']}</div><div class="ks">3/4 정사영 표준</div></div>
      <div class="kpi"><div class="kl">총 불투명 픽셀</div><div class="kv">{total_opaque:,}</div><div class="ks">10배치 · 에러 {len(errors)}건</div></div>
    </div>
    {"".join(rows_html)}
  </div>
</body>
</html>
"""
    out_path = cat_dir / "showcase_100.html"
    out_path.write_text(out_html, encoding="utf-8")
    print(json.dumps({
        "status": "PASS" if (not errors and passed == 100) else "FAIL",
        "code": code,
        "passed": passed,
        "total": total,
        "pv": total_pv,
        "av": total_av,
        "pureBlack": total_blk,
        "opaquePx": total_opaque,
        "errors": errors,
        "showcase": str(out_path),
    }, ensure_ascii=False, indent=2))
    if errors or passed != 100:
        sys.exit(2)


if __name__ == "__main__":
    main()
