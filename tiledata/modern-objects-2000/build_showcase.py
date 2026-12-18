import base64, glob, json, os, sys

root = "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/tiledata/modern-objects-2000"
cat_slug = sys.argv[1]
subtitle = sys.argv[2] if len(sys.argv) > 2 else ""

cat_dir = os.path.join(root, cat_slug)
cat = json.load(open(os.path.join(cat_dir, "catalog.json")))
all_pngs = glob.glob(os.path.join(root, "c*", "c*_b*", "pieces", "*.png"))
total_done = len(all_pngs)
pct = round(total_done / 2000 * 100, 1)
cats_done = sum(
    1 for d in glob.glob(os.path.join(root, "c*_*"))
    if os.path.isdir(d) and len(glob.glob(os.path.join(d, "c*_b*", "pieces", "*.png"))) >= 100
)

cards_html = []
cat_count = 0
for bkey, bdata in sorted(cat["batches"].items()):
    for item in bdata["items"]:
        p = os.path.join(cat_dir, bkey, "pieces", f"{item['id']}.png")
        if not os.path.exists(p):
            continue
        cat_count += 1
        b64 = base64.b64encode(open(p, "rb").read()).decode("ascii")
        cards_html.append(
            f'<div class="tile">'
            f'<div class="img-wrap"><img src="data:image/png;base64,{b64}" alt="{item["nameKo"]}" /></div>'
            f'<div class="meta"><span class="ko">{item["nameKo"]}</span>'
            f'<span class="sz">{item["w"]}×{item["h"]} · {item["formClass"]}</span></div>'
            f'</div>'
        )

cat_code = cat_slug.split("_")[0].upper()
html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; font-family: var(--font-sans); color: var(--foreground); }}
  .wrap {{ display: flex; flex-direction: column; gap: 10px; }}
  .head {{ display: grid; grid-template-columns: 1fr auto; gap: 10px; align-items: center; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 12px 14px; }}
  .title {{ font-size: 14px; font-weight: 700; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .badge {{ font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 999px; background: var(--accent-surface, var(--secondary)); color: var(--accent-foreground, var(--foreground)); }}
  .badge.ok {{ background: var(--success); color: var(--background); }}
  .sub {{ font-size: 11px; color: var(--muted-foreground); margin-top: 3px; }}
  .kpi {{ text-align: right; }}
  .kpi .num {{ font-size: 18px; font-weight: 800; color: var(--primary); line-height: 1.1; }}
  .kpi .lbl {{ font-size: 10px; color: var(--muted-foreground); }}
  .bar-bg {{ height: 7px; border-radius: 999px; background: var(--secondary); overflow: hidden; margin-top: 6px; }}
  .bar-fg {{ height: 100%; width: {pct}%; background: var(--primary); border-radius: 999px; }}
  .grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }}
  .tile {{ background: var(--card); border: 1px solid var(--border); border-radius: calc(var(--radius) - 2px); padding: 6px 5px 5px; display: flex; flex-direction: column; align-items: center; gap: 4px; }}
  .img-wrap {{ width: 100%; height: 68px; display: flex; align-items: center; justify-content: center; background: var(--code-background, var(--secondary)); border-radius: 4px; overflow: hidden; }}
  .img-wrap img {{ image-rendering: pixelated; image-rendering: crisp-edges; max-width: 96%; max-height: 62px; width: auto; height: auto; }}
  .meta {{ width: 100%; text-align: center; line-height: 1.2; }}
  .ko {{ display: block; font-size: 10px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .sz {{ display: block; font-size: 9px; color: var(--muted-foreground); font-family: var(--font-mono); }}
</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <div>
      <div class="title">
        <span>{cat_code} · {cat['nameKo']} 100종 완주</span>
        <span class="badge ok">{cat_count}/100 PASS</span>
        <span class="badge">Carbon Medium · 1-Pass</span>
      </div>
      <div class="sub">{subtitle} · pv=0 · av=0 · #000000 0px</div>
      <div class="bar-bg"><div class="bar-fg"></div></div>
    </div>
    <div class="kpi">
      <div class="num">{total_done:,} / 2,000</div>
      <div class="lbl">누적 {pct}% · {cats_done}/20 카테고리 완료</div>
    </div>
  </div>
  <div class="grid">
    {''.join(cards_html)}
  </div>
</div>
</body>
</html>
"""
out_path = os.path.join(cat_dir, "showcase_100.html")
with open(out_path, "w") as f:
    f.write(html)
print(f"Wrote {out_path} ({cat_count}/100, total_done={total_done}, cats_done={cats_done}/20)")
