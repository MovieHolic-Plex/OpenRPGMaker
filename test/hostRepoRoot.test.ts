import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";
import { afterEach, describe, expect, it } from "vitest";
import { hostRepoRoot, unguardedImportMetaReads } from "../scripts/lib/hostRepoRoot.mjs";

const REPO = fileURLToPath(new URL("..", import.meta.url));
const savedRoot = process.env.OPRN_REPO_ROOT;
afterEach(() => {
  if (savedRoot === undefined) delete process.env.OPRN_REPO_ROOT;
  else process.env.OPRN_REPO_ROOT = savedRoot;
});

describe("hostRepoRoot", () => {
  it("prefers OPRN_REPO_ROOT, then the module URL, and names the env var when neither exists", () => {
    process.env.OPRN_REPO_ROOT = "/app";
    expect(hostRepoRoot(undefined)).toBe("/app");
    delete process.env.OPRN_REPO_ROOT;
    expect(hostRepoRoot("file:///r/scripts/lib/a.mjs")).toBe(resolve("/r"));
    expect(() => hostRepoRoot(undefined)).toThrow(/OPRN_REPO_ROOT/);
  });

  // 2026-11-30: Electron 메인(CJS)에서 캐릭터 만들기가 fileURLToPath(undefined) 로 죽었다.
  it("lets a CJS-bundled workshopGen find the gen-kit lock through OPRN_REPO_ROOT", async () => {
    const dir = mkdtempSync(join(tmpdir(), "oprn-host-root-"));
    try {
      const outfile = join(dir, "workshopGen.cjs");
      await build({ entryPoints: [join(REPO, "scripts/lib/workshopGen.mjs")], bundle: true, format: "cjs", platform: "node", outfile, logLevel: "silent", external: ["node:*"] });
      // CI 체크아웃에는 tiledata 가 없을 수 있다 — 가짜 저장소 뿌리에 lock 만 둔다.
      const root = join(dir, "repo");
      mkdirSync(join(root, "tiledata"), { recursive: true });
      writeFileSync(join(root, "tiledata", "gen-kits.lock.json"), JSON.stringify({ kits: { "char-gen": { commit: "0123456789abcdef0123" } } }));
      process.env.OPRN_REPO_ROOT = root;
      const saved = { cache: process.env.OPRN_GEN_KITS_CACHE, kit: process.env.OPRN_GEN_KIT_CHAR_GEN };
      process.env.OPRN_GEN_KITS_CACHE = join(dir, "cache");
      delete process.env.OPRN_GEN_KIT_CHAR_GEN;
      let message = "";
      try {
        createRequire(import.meta.url)(outfile).genKitDir("char-gen");
      } catch (error) {
        message = error instanceof Error ? error.message : String(error);
      } finally {
        if (saved.cache === undefined) delete process.env.OPRN_GEN_KITS_CACHE;
        else process.env.OPRN_GEN_KITS_CACHE = saved.cache;
        if (saved.kit !== undefined) process.env.OPRN_GEN_KIT_CHAR_GEN = saved.kit;
      }
      expect(message).not.toMatch(/Received undefined/);
      expect(message).toMatch(/char-gen 생성기가 이 컴퓨터에 없어요/);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
});

describe("unguardedImportMetaReads", () => {
  it("flags bare reads inside functions and at top level, and allows the guarded forms", () => {
    const bundle = [
      "function repoRoot() {",
      '  return process.env.OPRN_REPO_ROOT || (0, import_node_url.fileURLToPath)(import_meta.url);',
      "}",
      "var X = (0, import_node_url.fileURLToPath)(import_meta6.url);",
      "  return hostRepoRoot(import_meta2.url);",
      "  const u = import_meta3.url ? fileURLToPath(import_meta3.url) : null;",
      "    try {",
      "      addResolved((0, import_node_module.createRequire)(import_meta4.url));",
      "var lazy = () => fileURLToPath(import_meta5.url);",
    ].join("\n");
    expect(unguardedImportMetaReads(bundle).map(({ no, topLevel }) => [no, topLevel])).toEqual([[2, false], [4, true], [9, false]]);
  });

  it("exempts only the reads the check protects, not every read on a guarded line", () => {
    const flagged = (line: string) => unguardedImportMetaReads(line).length > 0;
    expect(flagged("  return import_meta.url ? fileURLToPath(import_meta.url) : fileURLToPath(import_meta2.url);")).toBe(true);
    expect(flagged("  return import_meta2.url ? fileURLToPath(import_meta.url) : null;")).toBe(true);
    expect(flagged("  return import_meta.url ? fileURLToPath(import_meta.url) : null;")).toBe(false);
    expect(flagged("  const a = import_meta.url && fileURLToPath(import_meta.url);")).toBe(false);
    expect(flagged('  const a = typeof import_meta.url === "string" ? fileURLToPath(import_meta.url) : null;')).toBe(false);
    expect(flagged('  return typeof import_meta.url === "undefined" ? fileURLToPath(import_meta.url) : null;')).toBe(true);
    expect(flagged('  return typeof import_meta.url !== "undefined" ? fileURLToPath(import_meta.url) : null;')).toBe(false);
    expect(flagged('  const a = typeof import_meta.url === "string" && fileURLToPath(import_meta.url);')).toBe(false);
    expect(flagged('  const a = typeof import_meta.url === "undefined" && fileURLToPath(import_meta.url);')).toBe(true);
  });
});
