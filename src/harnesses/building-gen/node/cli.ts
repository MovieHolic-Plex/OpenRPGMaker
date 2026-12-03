import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { isAbsolute, join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "../../../..");
const SUBREPO = join(ROOT, "harness/building-gen");
const LEGACY_CLI = resolve(import.meta.dirname, "../cli.py");
const SEED_PATH = join(ROOT, "harness-data/building-gen/seed.json");
const LEDGER_PATH = join(ROOT, "harness-data/building-gen/ledger.json");

interface BuildingGenSeedKit {
  readonly id: string;
  readonly tilesetId: string;
  readonly kitSpec: string;
  readonly palette: string;
  readonly generatorScript: string;
  readonly summary: string;
}

interface BuildingGenSeed {
  readonly kits?: readonly BuildingGenSeedKit[];
}

function runSubrepoPy(args: string[]): number {
  const res = spawnSync("python3", ["-m", "building_gen.cli", ...args], {
    cwd: ROOT,
    stdio: "inherit",
    env: { ...process.env, PYTHONPATH: SUBREPO },
  });
  return res.status ?? 1;
}

function runLegacyPy(args: string[]): number {
  const res = spawnSync("python3", [LEGACY_CLI, ...args], {
    cwd: ROOT,
    stdio: "inherit",
  });
  return res.status ?? 1;
}

function sha256File(p: string): string {
  return createHash("sha256").update(readFileSync(p)).digest("hex");
}

function runLedger(): number {
  if (!existsSync(SEED_PATH)) {
    console.error(`seed 파일이 없다: ${SEED_PATH}`);
    return 1;
  }
  const seed = JSON.parse(readFileSync(SEED_PATH, "utf8")) as BuildingGenSeed;
  const kits = seed.kits ?? [];
  const kitsOut = [];

  for (const entry of kits) {
    const absKit = isAbsolute(entry.kitSpec) ? entry.kitSpec : join(ROOT, entry.kitSpec);
    if (!existsSync(absKit)) {
      console.error(`누락된 kit.json: ${absKit}`);
      return 1;
    }
    const baseDir = resolve(absKit, "..");
    const spec = JSON.parse(readFileSync(absKit, "utf8")) as {
      kitId: string;
      partsDir?: string;
      assembledDir?: string;
      parts: Array<{ id: string; role: string; w: number; h: number; file?: string }>;
      compounds: Array<{ id: string; name: string; topology: string; tier: string; w: number; h: number }>;
    };
    const partsDir = join(baseDir, spec.partsDir ?? "parts");
    const asmDir = join(baseDir, spec.assembledDir ?? "assembled");
    const manifestPath = join(baseDir, "dist-pack/manifest.json");
    const manifest = existsSync(manifestPath)
      ? (JSON.parse(readFileSync(manifestPath, "utf8")) as {
          content?: { assets?: Record<string, { blob?: string; meta?: { frameCount?: number } }> };
        })
      : undefined;
    const firstAsset = manifest?.content?.assets ? Object.values(manifest.content.assets)[0] : undefined;

    kitsOut.push({
      id: entry.id,
      tilesetId: entry.tilesetId,
      kitSpec: entry.kitSpec,
      palette: entry.palette,
      generatorScript: entry.generatorScript,
      summary: entry.summary,
      partsCount: spec.parts.length,
      compoundsCount: spec.compounds.length,
      dedupedTileCount: firstAsset?.meta?.frameCount ?? null,
      sheetBlob: firstAsset?.blob ?? null,
      parts: spec.parts.map((p) => {
        const fp = join(partsDir, p.file ?? `${p.id}.png`);
        return {
          id: p.id,
          role: p.role,
          w: p.w,
          h: p.h,
          fileSha256: existsSync(fp) ? sha256File(fp) : null,
        };
      }),
      compounds: spec.compounds.map((c) => {
        const fp = join(asmDir, `${c.id}.png`);
        return {
          id: c.id,
          name: c.name,
          topology: c.topology,
          tier: c.tier,
          w: c.w,
          h: c.h,
          fileSha256: existsSync(fp) ? sha256File(fp) : null,
        };
      }),
    });
  }

  const doc = {
    schema: "oprn-building-gen-ledger/1",
    updatedAt: "2026-12-03",
    kitCount: kitsOut.length,
    totalParts: kitsOut.reduce((acc, k) => acc + k.partsCount, 0),
    totalCompounds: kitsOut.reduce((acc, k) => acc + k.compoundsCount, 0),
    kits: kitsOut,
  };
  writeFileSync(LEDGER_PATH, JSON.stringify(doc, null, 2) + "\n", "utf8");
  console.log(
    `[building-gen] wrote ${LEDGER_PATH} (kits=${doc.kitCount}, parts=${doc.totalParts}, compounds=${doc.totalCompounds})`,
  );
  return 0;
}

const LEGACY_ONLY_VERBS = new Set([
  "parts",
  "combine",
  "vqa",
  "palette",
  "validate",
  "list",
  "draw",
  "dry",
  "gate",
  "finish",
  "review",
  "pick",
  "reject",
  "objgate",
  "village",
  "projection",
]);

export async function run(argv: string[]): Promise<number> {
  const [stage = "status", ...rest] = argv;

  if (LEGACY_ONLY_VERBS.has(stage)) {
    return runLegacyPy(argv);
  }

  if (stage === "status") {
    if (rest.length > 0 && existsSync(LEGACY_CLI)) {
      return runLegacyPy(argv);
    }
    const palettes = readdirSync(join(SUBREPO, "palettes")).filter((f) => f.endsWith(".json"));
    const seed = existsSync(SEED_PATH)
      ? (JSON.parse(readFileSync(SEED_PATH, "utf8")) as BuildingGenSeed)
      : { kits: [] };
    const kits = seed.kits ?? [];
    console.log(`[building-gen] subrepo=${SUBREPO}`);
    console.log(`  잠금 팔레트(${palettes.length}): ${palettes.join(", ")}`);
    console.log(`  등록 다중월드 조립 키트(${kits.length}): ${kits.map((k) => `${k.id}(${k.tilesetId})`).join(", ") || "(없음)"}`);
    if (existsSync(LEGACY_CLI)) {
      return runLegacyPy(["status"]);
    }
    return 0;
  }

  // Disambiguate shared verbs (`assemble`, `sheet`, `pack`) between kit.json path vs legacy building-kit theme
  if (stage === "assemble" || stage === "sheet" || stage === "pack") {
    const firstArg = rest[0] ?? "";
    if (!firstArg.endsWith(".json") && existsSync(LEGACY_CLI)) {
      return runLegacyPy(argv);
    }
    return runSubrepoPy([stage, ...rest]);
  }

  if (stage === "topologies" || stage === "init-kit" || stage === "verify") {
    return runSubrepoPy([stage, ...rest]);
  }

  if (stage === "bake") {
    const rc = runSubrepoPy(["bake", "--root", ROOT, ...rest]);
    if (rc !== 0) return rc;
    const rcLedger = runLedger();
    if (rcLedger !== 0) return rcLedger;
    for (const scriptRel of [
      "scripts/content/bake-bundled-tileset-digests.mts",
      "scripts/content/bake-fresh-bundled-tileset-views.mts",
    ]) {
      const sres = spawnSync("npx", ["vite-node", "--script", join(ROOT, scriptRel)], {
        cwd: ROOT,
        stdio: "inherit",
      });
      if ((sres.status ?? 1) !== 0) return sres.status ?? 1;
    }
    return 0;
  }

  if (stage === "ledger") {
    return runLedger();
  }

  if (stage === "test") {
    const r1 = spawnSync("python3", ["-m", "unittest", "discover", "-s", join(SUBREPO, "tests"), "-v"], {
      cwd: SUBREPO,
      stdio: "inherit",
      env: { ...process.env, PYTHONPATH: SUBREPO },
    });
    if ((r1.status ?? 1) !== 0) return r1.status ?? 1;
    if (existsSync(join(ROOT, "src/harnesses/building-gen/tests"))) {
      const r2 = spawnSync("python3", ["-m", "unittest", "discover", "-s", join(ROOT, "src/harnesses/building-gen/tests"), "-v"], {
        cwd: ROOT,
        stdio: "inherit",
      });
      return r2.status ?? 1;
    }
    return 0;
  }

  if (stage === "sync") {
    const res = spawnSync("node", [join(ROOT, "scripts/building-gen-sync.mjs"), ...rest], {
      cwd: ROOT,
      stdio: "inherit",
    });
    return res.status ?? 1;
  }

  console.error(`알 수 없는 단계: ${stage} (status|topologies|init-kit|verify|assemble|sheet|pack|bake|ledger|parts|combine|vqa|test|sync)`);
  return 1;
}
