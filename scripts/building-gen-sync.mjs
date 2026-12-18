#!/usr/bin/env node
// building-gen 서브레포 사본 동기화 — 이 저장소 harness/building-gen/ ↔ 개별 저장소 MovieHolic-Plex/building-gen.
//
//   npm run building-gen:sync -- status [--repo <building-gen 체크아웃>]
//   npm run building-gen:sync -- export [--worktree] [--push]
//   npm run building-gen:sync -- import
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, relative, resolve } from "node:path";

const PREFIX = "harness/building-gen/";
const argv = process.argv.slice(2);
const cmd = argv.find((a) => !a.startsWith("-")) ?? "status";
const opt = (name) => {
  const i = argv.indexOf(`--${name}`);
  return i < 0 ? undefined : (argv[i + 1] ?? "");
};
const flag = (name) => argv.includes(`--${name}`);

function defaultExternalRepo() {
  const candidates = [
    process.env.BUILDING_GEN_REPO,
    resolve(homedir(), "building-gen"),
    resolve(homedir(), "z-project", "building-gen"),
  ].filter(Boolean);
  return candidates.find((p) => existsSync(resolve(p, ".git"))) ?? resolve(homedir(), "building-gen");
}

const mono = execFileSync("git", ["rev-parse", "--show-toplevel"], { encoding: "utf8" }).trim();
const sub = join(mono, PREFIX);
const ext = resolve(opt("repo") ?? defaultExternalRepo());

function walkFiles(dir, base = dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir)) {
    if (name === ".git" || name === "__pycache__" || name === ".pytest_cache" || name.endsWith(".pyc")) continue;
    const full = join(dir, name);
    const st = statSync(full);
    if (st.isDirectory()) walkFiles(full, base, out);
    else out.push(relative(base, full).replaceAll("\\", "/"));
  }
  return out.sort();
}

if (cmd === "status") {
  const subFiles = walkFiles(sub);
  if (!existsSync(join(ext, ".git"))) {
    console.log(`monorepo copy: ${sub} (${subFiles.length} files) · standalone checkout not initialized yet at ${ext}`);
    process.exit(0);
  }
  const extFiles = walkFiles(ext);
  let diffs = 0;
  const all = new Set([...subFiles, ...extFiles]);
  for (const rel of all) {
    const a = existsSync(join(sub, rel)) ? readFileSync(join(sub, rel)) : null;
    const b = existsSync(join(ext, rel)) ? readFileSync(join(ext, rel)) : null;
    if (!a || !b || !a.equals(b)) diffs++;
  }
  console.log(`monorepo=${subFiles.length} files, external(${ext})=${extFiles.length} files, byte_diffs=${diffs}`);
  process.exit(0);
}

if (cmd === "export") {
  mkdirSync(ext, { recursive: true });
  for (const rel of walkFiles(ext)) rmSync(join(ext, rel), { force: true });
  for (const rel of walkFiles(sub)) {
    const dst = join(ext, rel);
    mkdirSync(dirname(dst), { recursive: true });
    writeFileSync(dst, readFileSync(join(sub, rel)));
  }
  console.log(`exported ${walkFiles(sub).length} files -> ${ext}${flag("push") ? " (ready to commit/push)" : ""}`);
  process.exit(0);
}

if (cmd === "import") {
  if (!existsSync(ext)) {
    console.error(`external repo missing: ${ext}`);
    process.exit(1);
  }
  for (const rel of walkFiles(sub)) rmSync(join(sub, rel), { force: true });
  for (const rel of walkFiles(ext)) {
    const dst = join(sub, rel);
    mkdirSync(dirname(dst), { recursive: true });
    writeFileSync(dst, readFileSync(join(ext, rel)));
  }
  console.log(`imported ${walkFiles(ext).length} files <- ${ext}`);
  process.exit(0);
}

console.error(`unknown command: ${cmd} (status|export|import)`);
process.exit(1);
