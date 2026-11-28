import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "../../../..");
const SUBREPO = join(ROOT, "harness/object-gen-v2");
const DEFAULT_PALETTE = join(SUBREPO, "palettes/fable-city.json");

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
    console.log(`[object-gen-v2] subrepo=${SUBREPO}`);
    console.log(`  권장 모델: gemini-4-carbon (thought_level: medium) — 다른 모델에서는 평면 fillRect 퇴행 위험`);
    console.log(`  잠금 팔레트(${palettes.length}): ${palettes.join(", ")}`);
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
    return runPy(["init-batch", ...(hasPal ? rest : [...rest, "--palette", DEFAULT_PALETTE])]);
  }

  if (stage === "verify") {
    const hasPal = hasPaletteArg(rest);
    const hasNoBlack = rest.includes("--no-pure-black");
    return runPy([
      "verify",
      ...rest,
      ...(hasPal ? [] : ["--palette", DEFAULT_PALETTE]),
      ...(hasNoBlack ? [] : ["--no-pure-black"]),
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
import hashlib, json, os
from pathlib import Path
from PIL import Image
from objectgen_v2.palette import pixel_sha256

root = Path(${JSON.stringify(ROOT)})
seed_p = root / "harness-data/object-gen-v2/seed.json"
seed = json.loads(seed_p.read_text(encoding="utf-8"))

# Map sprite stem -> generator script relative path
script_of = {}
for sc_dir in sorted((root / "scripts/content").glob("*")):
    if not sc_dir.is_dir() or sc_dir.name in ("dungeon-pilot", "fable-vs-carbon"):
        continue
    for py in sorted(sc_dir.rglob("*.py")):
        txt = py.read_text(encoding="utf-8", errors="ignore")
        rel_py = str(py.relative_to(root))
        for b in seed["batches"]:
            pdir = root / b["piecesDir"]
            if pdir.is_dir():
                for png in pdir.glob("*.png"):
                    if f"{png.name}" in txt or f'"{png.stem}"' in txt or f"'{png.stem}'" in txt:
                        script_of.setdefault(f"{b['id']}:{png.stem}", rel_py)

batches_out = []
total_items = 0
for b in seed["batches"]:
    spec_p = root / b["spec"]
    spec = json.loads(spec_p.read_text(encoding="utf-8"))
    pack_mf_p = root / b["packDir"] / "manifest.json"
    pack_mf = json.loads(pack_mf_p.read_text(encoding="utf-8")) if pack_mf_p.exists() else {}
    pack_blob_of = {}
    for entry in pack_mf.get("items", []):
        if isinstance(entry, dict) and entry.get("id"):
            pack_blob_of[entry["id"]] = entry.get("image") or entry.get("sha256") or entry.get("blob")
    spec_by_id = {it["id"]: it for it in spec.get("items", []) if isinstance(it, dict) and "id" in it}
    pdir = root / b["piecesDir"]
    entries = []
    for png in sorted(pdir.glob("*.png")):
        stem = png.stem
        im = Image.open(png).convert("RGBA")
        f_sha = hashlib.sha256(png.read_bytes()).hexdigest()
        p_sha = pixel_sha256(png)
        s_it = spec_by_id.get(stem, {})
        entries.append({
            "id": stem,
            "png": str(png.relative_to(root)),
            "width": im.width,
            "height": im.height,
            "pixelSha256": p_sha,
            "fileSha256": f_sha,
            "generatorScript": script_of.get(f"{b['id']}:{stem}"),
            "promptBrief": s_it.get("description") or s_it.get("name") or stem,
            "packRef": pack_blob_of.get(stem),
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

  console.error(`알 수 없는 단계: ${stage} (허용: status | init-batch | verify | sheet | pack | ledger | test | sync)`);
  return 2;
}
