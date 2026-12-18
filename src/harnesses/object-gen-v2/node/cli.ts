import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { isAbsolute, join, relative, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "../../../..");
const SUBREPO = join(ROOT, "harness/object-gen-v2");
const DEFAULT_PALETTE = join(SUBREPO, "palettes/fable-city.json");

const GENRE_PALETTES = [
  "hunter-gate",
  "gothic-manor",
  "occult-zombie",
  "murim-wuxia",
  "farm-valley",
  "wasteland-ruins",
  "sky-island",
  "prehistoric",
  "snow-north",
  "sengoku-edo",
  "pirate-isles",
] as const;

const VALUE_FLAGS = new Set([
  "--palette",
  "--chipset",
  "--out",
  "--out-dir",
  "--out-root",
  "--pack",
  "--kind",
  "--topology",
  "--charset",
  "--scale",
  "--urban-class",
  "--max-oklab-dl",
  "--max-adj-dl",
  "--vqa-dir",
  "--phase",
  "--title",
  "--refs-dir",
  "--hero",
]);

function extractStageTarget(args: string[]): string | undefined {
  for (let i = 0; i < args.length; i++) {
    const a = args[i]!;
    if (VALUE_FLAGS.has(a)) {
      i++;
      continue;
    }
    if (a.startsWith("-")) continue;
    return a;
  }
  return undefined;
}

function resolveGenrePalette(args: string[]): string {
  const target = extractStageTarget(args);
  if (!target) return DEFAULT_PALETTE;
  const absTarget = isAbsolute(target) ? resolve(target) : resolve(ROOT, target);
  const relTarget = relative(ROOT, absTarget).replaceAll("\\", "/");
  if (relTarget.startsWith("..")) return DEFAULT_PALETTE;
  const segments = relTarget.split("/").filter(Boolean);
  for (const seg of segments) {
    for (const g of GENRE_PALETTES) {
      if (seg === g || seg === g.replace("-", "_") || seg.startsWith(`${g}-`)) {
        const candidate = join(SUBREPO, "palettes", `${g}.json`);
        if (existsSync(candidate)) return candidate;
      }
    }
  }
  return DEFAULT_PALETTE;
}

function runPy(args: string[]): number {
  const res = spawnSync("python3", ["-m", "objectgen_v2.cli", ...args], {
    cwd: ROOT,
    stdio: "inherit",
    env: { ...process.env, PYTHONPATH: SUBREPO },
  });
  return res.status ?? 1;
}

export async function run(argv: string[]): Promise<number> {
  const [stage = "status", ...rest] = argv;

  if (!existsSync(join(SUBREPO, "objectgen_v2/cli.py"))) {
    console.error(`서브레포 사본이 없다: ${SUBREPO} (npm run object-gen-v2:sync -- import 확인)`);
    return 1;
  }

  if (stage === "status") {
    const refsIdx = JSON.parse(readFileSync(join(SUBREPO, "references/index.json"), "utf8")) as {
      palette: string;
      references: Array<{ id: string; category: string; w: number; h: number }>;
    };
    const palettes = readdirSync(join(SUBREPO, "palettes")).filter((f) => f.endsWith(".json") || f.endsWith(".pal"));
    const chipsetsRoot = join(SUBREPO, "chipsets");
    const chipsets = existsSync(chipsetsRoot)
      ? readdirSync(chipsetsRoot).filter((d) => existsSync(join(chipsetsRoot, d, "style-sheet.png")))
      : [];
    console.log(`[object-gen-v2 / v5] subrepo=${SUBREPO}`);
    console.log(`  권장 모델: gemini-4-carbon (thought_level: medium) — 다른 모델에서는 평면 fillRect 퇴행 위험`);
    console.log(`  글로벌 화풍 가이드: references/guides/house-craft-sheet.png + harness-data/object-gate/view34-pairs.png (비건물 전용)`);
    console.log(`  칩셋 스타일시트(${chipsets.length}): ${chipsets.length > 0 ? chipsets.join(", ") : "(없음)"}`);
    console.log(`  장르 팔레트(${palettes.length}): ${palettes.join(", ")}`);
    console.log(`  골드 레퍼런스(${refsIdx.references.length}): ${refsIdx.references.map((r) => `${r.id}(${r.category})`).join(", ")}`);
    const syncRes = spawnSync("node", [join(ROOT, "scripts/object-gen-v2-sync.mjs"), "status"], {
      cwd: ROOT,
      encoding: "utf8",
    });
    if (syncRes.stdout) process.stdout.write(syncRes.stdout.trim().split("\n").map((l) => `  [sync] ${l}`).join("\n") + "\n");
    return 0;
  }

  const hasPaletteArg = (args: string[]) => args.some((a) => a === "--palette" || a.startsWith("--palette="));

  if (stage === "init-batch") {
    const hasPal = hasPaletteArg(rest);
    return runPy(["init-batch", ...(hasPal ? rest : [...rest, "--palette", resolveGenrePalette(rest)])]);
  }

  if (stage === "verify") {
    const hasPal = hasPaletteArg(rest);
    const hasFreeOrChipset = rest.some(
      (a) => a === "--free-palette" || a === "--chipset" || a.startsWith("--chipset="),
    );
    const hasNoBlack = rest.includes("--no-pure-black");
    return runPy([
      "verify",
      ...rest,
      ...(hasPal || hasFreeOrChipset ? [] : ["--palette", resolveGenrePalette(rest)]),
      ...(hasNoBlack ? [] : ["--no-pure-black"]),
    ]);
  }

  if (stage === "build-craft-sheet") {
    return runPy(["build-craft-sheet", ...rest]);
  }

  if (stage === "chipset-sheet") {
    return runPy(["chipset-sheet", ...rest]);
  }

  if (stage === "init-task") {
    return runPy(["init-task", ...rest]);
  }

  if (stage === "verify-terrain") {
    const hasPal = hasPaletteArg(rest);
    return runPy([
      "verify-terrain",
      ...rest,
      ...(hasPal ? [] : ["--palette", resolveGenrePalette(rest)]),
    ]);
  }

  if (stage === "terrain") {
    const sub = rest[0] ?? "list";
    const subArgs = rest.slice(1);
    const needsPal = (sub === "verify" || sub === "build") && !hasPaletteArg(subArgs);
    return runPy([
      "terrain",
      sub,
      ...subArgs,
      ...(needsPal ? ["--palette", resolveGenrePalette(subArgs)] : []),
    ]);
  }

  if (stage === "sheet") {
    return runPy(["sheet", ...rest]);
  }

  if (stage === "pack") {
    return runPy(["pack", ...rest]);
  }

  if (stage === "ledger") {
    const pyScript = `
import hashlib, json, os, sys
from pathlib import Path
from PIL import Image
from objectgen_v2.palette import pixel_sha256

root = Path(${JSON.stringify(ROOT)})
seed_p = root / "harness-data/object-gen-v2/seed.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))

# 1) Validate every seeded batch upfront before collecting or writing ledger.json
for b in seed["batches"]:
    spec_p = root / b["spec"]
    pdir = root / b["piecesDir"]
    if not spec_p.is_file():
        sys.stderr.write(f"[object-gen-v2 ledger] missing spec file for {b['id']}: {b['spec']}\\n")
        raise SystemExit(1)
    if not pdir.is_dir():
        sys.stderr.write(f"[object-gen-v2 ledger] missing piecesDir for {b['id']}: {b['piecesDir']}\\n")
        raise SystemExit(1)
    spec_doc = json.loads(spec_p.read_text(encoding="utf-8"))
    expected_ids = {it["id"] for it in spec_doc.get("items", []) if isinstance(it, dict) and isinstance(it.get("id"), str)}
    found_ids = {p.stem for p in pdir.glob("*.png")}
    if not found_ids:
        sys.stderr.write(f"[object-gen-v2 ledger] empty piecesDir for {b['id']}: {b['piecesDir']}\\n")
        raise SystemExit(1)
    missing_ids = sorted(expected_ids - found_ids)
    if missing_ids:
        sys.stderr.write(f"[object-gen-v2 ledger] missing expected PNGs in {b['id']}: {missing_ids[:10]}\\n")
        raise SystemExit(1)

# 2) Map sprite stem -> actual PNG generator script (exclude pack_*/bake_*/apply_*/assemble*/render_*/build_map* scripts)
import re

NON_GEN_PREFIXES = ("pack_", "bake_", "apply_", "assemble", "build_map", "build_autotile", "autotile_", "render_", "run_all", "rebuild_", "verify_")
script_candidates = []
for sc_dir in sorted((root / "scripts/content").glob("*")):
    if not sc_dir.is_dir() or sc_dir.name in ("dungeon-pilot", "fable-vs-carbon"):
        continue
    ver_m = re.search(r"-v(\\d+)\\b", sc_dir.name)
    ver_num = int(ver_m.group(1)) if ver_m else 0
    dir_tokens = {
        tok for tok in re.split(r"[-_]", sc_dir.name)
        if tok and tok not in ("ogv2", "bundle", "wave") and not re.fullmatch(r"v\\d+", tok)
    }
    for py in sorted(sc_dir.rglob("*.py")):
        if py.name in ("bake.py", "build_all.py") or py.name.startswith(NON_GEN_PREFIXES):
            continue
        txt = py.read_text(encoding="utf-8", errors="ignore")
        writes_png = (".save(" in txt) or ("save_png" in txt) or ("Image.fromarray" in txt)
        script_candidates.append((0 if writes_png else 1, ver_num, dir_tokens, str(py.relative_to(root)), txt))

script_of = {}
for b in seed["batches"]:
    batch_tokens = {
        tok for tok in re.split(r"[-_]", b["id"])
        if tok and tok not in ("ogv2", "bundle", "wave") and not re.fullmatch(r"v\\d+", tok)
    }
    ranked = sorted(
        script_candidates,
        key=lambda t: (
            t[0],
            -len(batch_tokens & t[2]),
            -t[1],
            t[3],
        ),
    )
    pdir = root / b["piecesDir"]
    for png in sorted(pdir.glob("*.png")):
        key = f"{b['id']}:{png.stem}"
        for _rank, _ver, _dtoks, rel_py, txt in ranked:
            if (png.name in txt) or (f'"{png.stem}"' in txt) or (f"'{png.stem}'" in txt):
                script_of[key] = rel_py
                break

batches_out = []
total_items = 0
for b in seed["batches"]:
    spec_p = root / b["spec"]
    spec = json.loads(spec_p.read_text(encoding="utf-8"))
    pack_mf_p = root / b["packDir"] / "manifest.json"
    pack_mf = json.loads(pack_mf_p.read_text(encoding="utf-8")) if pack_mf_p.exists() else {}
    content = pack_mf.get("content") or {}
    assets = content.get("assets") or {}
    tilesets = content.get("tilesets") or {}
    asset_id, asset_obj = next(iter(assets.items()), (None, {}))
    sheet_blob = asset_obj.get("blob") if isinstance(asset_obj, dict) else None
    ts_id, ts_obj = next(iter(tilesets.items()), (None, {}))
    kit_ids = {
        k["id"]
        for k in (ts_obj.get("structureKits") or [])
        if isinstance(k, dict) and isinstance(k.get("id"), str)
    } if isinstance(ts_obj, dict) else set()

    spec_by_id = {it["id"]: it for it in spec.get("items", []) if isinstance(it, dict) and "id" in it}
    pdir = root / b["piecesDir"]
    entries = []
    for png in sorted(pdir.glob("*.png")):
        stem = png.stem
        im = Image.open(png).convert("RGBA")
        f_sha = hashlib.sha256(png.read_bytes()).hexdigest()
        p_sha = pixel_sha256(png)
        s_it = spec_by_id.get(stem, {})
        pack_ref = None
        if sheet_blob and asset_id and ts_id:
            pack_ref = {
                "tilesetId": ts_id,
                "assetId": asset_id,
                "sheetBlob": sheet_blob,
                "kitId": stem if stem in kit_ids else None,
            }
        entries.append({
            "id": stem,
            "png": str(png.relative_to(root)),
            "width": im.width,
            "height": im.height,
            "pixelSha256": p_sha,
            "fileSha256": f_sha,
            "generatorScript": s_it.get("generatorScript") or script_of.get(f"{b['id']}:{stem}"),
            "promptBrief": s_it.get("description") or s_it.get("name") or stem,
            "packRef": pack_ref,
        })
    total_items += len(entries)
    batches_out.append({
        "id": b["id"],
        "spec": b["spec"],
        "palette": spec.get("palette", seed.get("defaultPalette")),
        "model": spec.get("model", "gemini-4-carbon (thought_level: medium)"),
        "count": len(entries),
        "items": entries,
    })

out_p = root / "harness-data/object-gen-v2/ledger.json"
out_p.write_text(json.dumps({
    "schema": "oprn-object-gen-v2-ledger/1",
    "seed": "harness-data/object-gen-v2/seed.json",
    "palette": seed.get("defaultPalette"),
    "totalBatches": len(batches_out),
    "totalSprites": total_items,
    "batches": batches_out,
}, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print(f"[object-gen-v2] wrote ledger: {len(batches_out)} batches, {total_items} sprites -> {out_p.relative_to(root)}")
`;
    const res = spawnSync("python3", ["-c", pyScript], {
      cwd: ROOT,
      stdio: "inherit",
      env: { ...process.env, PYTHONPATH: SUBREPO },
    });
    return res.status ?? 1;
  }

  if (stage === "test") {
    const res = spawnSync("python3", ["-m", "unittest", "discover", "-s", join(SUBREPO, "tests"), "-v"], {
      cwd: SUBREPO,
      stdio: "inherit",
      env: { ...process.env, PYTHONPATH: SUBREPO },
    });
    return res.status ?? 1;
  }

  if (stage === "sync") {
    const res = spawnSync("node", [join(ROOT, "scripts/object-gen-v2-sync.mjs"), ...rest], {
      cwd: ROOT,
      stdio: "inherit",
    });
    return res.status ?? 1;
  }

  console.error(
    `알 수 없는 단계: ${stage} (허용: status | init-batch | init-task | build-craft-sheet | chipset-sheet | verify | verify-terrain | terrain | sheet | pack | ledger | test | sync)`,
  );
  return 2;
}
