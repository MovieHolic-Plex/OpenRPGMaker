#!/usr/bin/env node
// 데스크톱 패키지에서 큰 자산을 빼고, 앱이 처음 쓸 때 받을 목록(dist/ondemand-assets.json)을 쓴다.
// electron/main/assetsOnDemand.ts 가 이 목록을 읽어 공개 저장소의 같은 커밋 public/ 에서 받는다.
//
// 빼는 것: 공용 초상(assets/shared/portraits, PNG 2,685장 254MB)과 장소 내려받기(assets/region-references/*.oprn.json).
// 남기는 것: 예제 데모(dist/demos)가 가리키는 파일(오프라인에서도 데모가 그대로 돈다), 저장소의 그 커밋 파일과
// 바이트가 다른 파일(받을 곳이 없다). 장소 미리보기 PNG 는 목록 화면이 바로 그리므로 남긴다.
//
// 쓰기: node scripts/desktop-ondemand-assets.mjs [--dist dist] [--out dist-ondemand] [--dry]
// bake:demos 다음, electron-builder 전에 돈다(.github/workflows/desktop-release.yml).
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const ONDEMAND_REPO = "MovieHolic-Plex/OpenRPGMaker";
// 대사창은 초상을 경로가 아니라 리소스 id(shared-<폴더>-expressions-<bust|full>-<표정>)로 고르고, 얼굴(…-expressions-NN)도
// 전신 베일 프리셋에서 같은 세트의 전신으로 승격한다(src/player/dialogue.ts promoteFaceToFullPortrait). 그래서 데모가
// 초상 id 나 얼굴·초상 리소스 id 로 그 세트를 쓰는지 본다. 모든 데모에 실리는 얼굴 카탈로그("assetId")는 쓰임이 아니다.
// 세트 안에서도 대사 감정이 자동으로 고르는 다섯 표정(SHARED_PORTRAIT_DIALOGUE_EXPRESSIONS)과 데모가 이름으로 부른 표정만 남긴다.
// 흉상↔전신은 프리셋이 서로 바꿔 부르므로 두 모양을 함께 남긴다. 나머지는 처음 보일 때 받는다.
const DIALOGUE_EXPRESSIONS = new Set(["base", "happy", "sad", "angry", "surprised"]);
// 데모 JSON(~60MB)을 폴더 309개·장소 72개마다 반복 스캔(총 ~23GB)하던 20초 병목을 없애고
// 단일 패스 인덱스로 한 번만 훑는다. 판정은 기존과 100% 동일하다:
// ① shared-<폴더>-expressions-(bust|full)-<표정>" 또는 "(face|portrait)*Id":"shared-<폴더>-expressions
// ② assets/region-references/...oprn.json 정확 경로 포함 여부
const PORTRAIT_EXPRESSION_RE = /shared-((?:(?!shared-)[^"/\\\n\r])+?)-expressions-(?:bust|full)-(?:([^"\n\r]*)"|)/gu;
const PORTRAIT_FIELD_RE = /"(?:face|portrait)[A-Za-z]*Id":"shared-((?:(?!shared-)[^"/\\\n\r])+?)-expressions/gu;
const REGION_REF_RE = /assets\/region-references\/[^"\\\n\r]+?\.oprn\.json/gu;

let cachedDemoIndex = null;
function indexDemoReferences(demos) {
  if (cachedDemoIndex && cachedDemoIndex.demos === demos) return cachedDemoIndex.index;
  const portraitFolders = new Map();
  const regionRefs = new Set();
  const ensureFolder = (folder) => {
    let entry = portraitFolders.get(folder);
    if (!entry) {
      entry = { used: true, named: new Set() };
      portraitFolders.set(folder, entry);
    }
    return entry;
  };
  if (typeof demos === "string" && demos.length > 0) {
    for (const match of demos.matchAll(PORTRAIT_EXPRESSION_RE)) {
      const entry = ensureFolder(match[1]);
      if (match[2] !== undefined) entry.named.add(match[2]);
    }
    for (const match of demos.matchAll(PORTRAIT_FIELD_RE)) {
      ensureFolder(match[1]);
    }
    for (const match of demos.matchAll(REGION_REF_RE)) {
      regionRefs.add(match[0]);
    }
  }
  const index = { portraitFolders, regionRefs };
  cachedDemoIndex = { demos, index };
  return index;
}

const portraitUsedByDemo = (rel, demos) => {
  const [, , , folder = "", file = ""] = rel.split("/");
  const use = indexDemoReferences(demos).portraitFolders.get(folder);
  if (!use) return false;
  const expression = file.replace(/^(?:bust|full)-/u, "").replace(/\.png$/u, "");
  return DIALOGUE_EXPRESSIONS.has(expression) || use.named.has(expression);
};
export const ONDEMAND_RULES = [
  { prefix: "assets/shared/portraits/", match: (rel) => rel.endsWith(".png"), usedByDemo: portraitUsedByDemo },
  { prefix: "assets/region-references/", match: (rel) => rel.endsWith(".oprn.json"), usedByDemo: (rel, demos) => indexDemoReferences(demos).regionRefs.has(rel) },
];

function arg(name, fallback) {
  const index = process.argv.indexOf(`--${name}`);
  return index >= 0 ? process.argv[index + 1] : fallback;
}

function git(args) {
  const result = spawnSync("git", args, { cwd: REPO_ROOT, encoding: "utf8", maxBuffer: 1 << 28 });
  if (result.status !== 0) throw new Error(`git ${args.join(" ")}: ${result.stderr.trim()}`);
  return result.stdout;
}

function walk(dir) {
  const out = [];
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(path));
    else if (entry.isFile()) out.push(path);
  }
  return out;
}

/** git 이 그 커밋에 담은 파일의 blob id. 바이트가 같아야 공개 저장소에서 같은 파일을 받는다. */
function trackedBlobs(prefixes) {
  const blobs = new Map();
  for (const line of git(["ls-files", "-s", "--", ...prefixes.map((p) => `public/${p}`)]).split("\n")) {
    const match = /^\d+ ([0-9a-f]{40}) \d\t(.+)$/u.exec(line);
    if (match) blobs.set(match[2].replace(/^public\//u, ""), match[1]);
  }
  return blobs;
}

function blobId(bytes) {
  return createHash("sha1").update(`blob ${bytes.length}\0`).update(bytes).digest("hex");
}

function demoText(distDir) {
  const demos = join(distDir, "demos");
  if (!existsSync(demos)) return "";
  return walk(demos).filter((file) => file.endsWith(".json")).map((file) => readFileSync(file, "utf8")).join("\n");
}

export function planOnDemand({ distDir, blobs, demos }) {
  const moved = [];
  const kept = { demo: [], untracked: [] };
  const seen = new Set();
  for (const rule of ONDEMAND_RULES) {
    const dir = join(distDir, rule.prefix);
    if (!existsSync(dir)) continue;
    for (const file of walk(dir)) {
      const rel = relative(distDir, file).split("\\").join("/");
      if (!rule.match(rel)) continue;
      seen.add(rel);
      if (rule.usedByDemo(rel, demos)) { kept.demo.push(rel); continue; }
      const bytes = readFileSync(file);
      if (blobs.get(rel) !== blobId(bytes)) { kept.untracked.push(rel); continue; }
      moved.push({ rel, file, bytes: bytes.length, sha256: createHash("sha256").update(bytes).digest("hex") });
    }
  }
  const missing = [];
  for (const rel of blobs.keys()) {
    if (seen.has(rel)) continue;
    if (ONDEMAND_RULES.some((rule) => rel.startsWith(rule.prefix) && rule.match(rel))) {
      missing.push(rel);
    }
  }
  missing.sort();
  return { moved, kept, missing };
}

function main() {
  const distDir = resolve(REPO_ROOT, arg("dist", "dist"));
  const outDir = resolve(REPO_ROOT, arg("out", "dist-ondemand"));
  const dry = process.argv.includes("--dry");
  const commit = git(["rev-parse", "HEAD"]).trim();
  const onRemote = git(["branch", "-r", "--contains", commit]).trim() || git(["tag", "--points-at", commit]).trim();
  if (!onRemote) process.stderr.write(`warning: ${commit} 가 원격 브랜치·태그에 없다 — 푸시 전까지 앱이 뺀 파일을 받지 못한다\n`);
  const plan = planOnDemand({ distDir, blobs: trackedBlobs(ONDEMAND_RULES.map((r) => r.prefix)), demos: demoText(distDir) });
  if (plan.missing.length > 0) {
    const sample = plan.missing.slice(0, 10).join(", ");
    throw new Error(`ondemand: ${plan.missing.length} git-tracked public asset(s) missing from ${relative(REPO_ROOT, distDir) || "dist"} (sparse-checkout 오염 또는 copyPublicDir 누락 의심): ${sample}`);
  }
  const total = plan.moved.reduce((sum, item) => sum + item.bytes, 0);
  process.stdout.write(`ondemand: ${plan.moved.length} files ${(total / 1e6).toFixed(1)}MB out of the package; kept ${plan.kept.demo.length} demo-referenced, ${plan.kept.untracked.length} not matching ${commit.slice(0, 9)}\n`);
  if (dry) return;
  const manifest = {
    base: `https://raw.githubusercontent.com/${ONDEMAND_REPO}/${commit}/public/`,
    files: Object.fromEntries(plan.moved.map((item) => [item.rel, [item.bytes, item.sha256]])),
  };
  for (const item of plan.moved) {
    const target = join(outDir, item.rel);
    mkdirSync(dirname(target), { recursive: true });
    renameSync(item.file, target);
  }
  writeFileSync(join(distDir, "ondemand-assets.json"), `${JSON.stringify(manifest)}\n`);
  const written = statSync(join(distDir, "ondemand-assets.json")).size;
  process.stdout.write(`wrote dist/ondemand-assets.json (${written} bytes), moved files to ${relative(REPO_ROOT, outDir)}/\n`);
}

if (resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) main();
