import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, expect, it } from "vitest";
import { ensureOnDemandAsset, ONDEMAND_MANIFEST_FILE, onDemandAssetFor, parseOnDemandManifest } from "../electron/main/assetsOnDemand";
import { planOnDemand } from "../scripts/desktop-ondemand-assets.mjs";
import { verifyCheckoutFiles, verifyDistCoverage } from "../scripts/verify-desktop-dist.mjs";

const roots: string[] = [];
afterEach(() => {
  for (const root of roots.splice(0)) rmSync(root, { recursive: true, force: true });
});
function tempRoot(): string {
  const root = mkdtempSync(join(tmpdir(), "ondemand-"));
  roots.push(root);
  return root;
}
const sha = (bytes: Uint8Array) => createHash("sha256").update(bytes).digest("hex");
const blob = (bytes: Uint8Array) => createHash("sha1").update(`blob ${bytes.length}\0`).update(bytes).digest("hex");
const BASE = "https://raw.githubusercontent.com/MovieHolic-Plex/OpenRPGMaker/abc123/public/";

it("accepts only an https manifest with sized, hashed entries", () => {
  const files = { "assets/a.png": [3, "0".repeat(64)] };
  expect(parseOnDemandManifest({ base: BASE, files })).not.toBeNull();
  expect(parseOnDemandManifest({ base: "http://example.com/x/", files })).toBeNull();
  expect(parseOnDemandManifest({ base: BASE, files: { "assets/a.png": [3, "nothex"] } })).toBeNull();
});

it("maps a percent-encoded app path to the commit-pinned public URL and ignores unlisted paths", () => {
  const manifest = parseOnDemandManifest({ base: BASE, files: { "assets/shared/portraits/a b/bust-base.png": [3, "1".repeat(64)] } });
  expect(onDemandAssetFor(manifest, "assets/shared/portraits/a%20b/bust-base.png")?.url).toBe(`${BASE}assets/shared/portraits/a%20b/bust-base.png`);
  expect(onDemandAssetFor(manifest, "assets/shared/portraits/other.png")).toBeUndefined();
  expect(onDemandAssetFor(manifest, "constructor")).toBeUndefined();
});

it("downloads a listed file once, stores it under its hash and rejects bytes that do not match", async () => {
  const renderer = tempRoot();
  const cache = join(tempRoot(), "cache");
  const good = new Uint8Array([1, 2, 3, 4]);
  writeFileSync(join(renderer, ONDEMAND_MANIFEST_FILE), JSON.stringify({
    base: BASE,
    files: { "assets/region-references/a.oprn.json": [4, sha(good)], "assets/region-references/b.oprn.json": [4, sha(good)] },
  }));
  const asked: string[] = [];
  const serve = (bytes: Uint8Array): typeof fetch => async (input) => {
    asked.push(String(input));
    return new Response(bytes.slice().buffer);
  };
  const path = await ensureOnDemandAsset(renderer, "assets/region-references/a.oprn.json", cache, serve(good));
  expect(path).toBe(join(cache, `${sha(good)}.json`));
  expect([...readFileSync(path!)]).toEqual([...good]);
  expect(asked).toEqual([`${BASE}assets/region-references/a.oprn.json`]);
  expect(await ensureOnDemandAsset(renderer, "assets/region-references/a.oprn.json", cache, serve(good))).toBe(path);
  expect(asked).toHaveLength(1);

  const otherCache = join(tempRoot(), "cache");
  expect(await ensureOnDemandAsset(renderer, "assets/region-references/b.oprn.json", otherCache, serve(new Uint8Array([9, 9, 9, 9])))).toBeNull();
  expect(await ensureOnDemandAsset(renderer, "assets/unlisted.png", otherCache, serve(good))).toBeNull();
});

it("keeps demo-used portrait folders and files that differ from the commit, moves the rest", () => {
  const dist = tempRoot();
  const write = (rel: string, bytes: Uint8Array) => {
    mkdirSync(join(dist, rel, ".."), { recursive: true });
    writeFileSync(join(dist, rel), bytes);
    return bytes;
  };
  const used = write("assets/shared/portraits/people1-boy/bust-happy.png", new Uint8Array([1]));
  const usedCustom = write("assets/shared/portraits/people1-boy/full-worry.png", new Uint8Array([1, 2]));
  const unusedCustom = write("assets/shared/portraits/people1-boy/full-sleepy.png", new Uint8Array([1, 3]));
  const free = write("assets/shared/portraits/people2-lion/bust-base.png", new Uint8Array([2]));
  write("assets/shared/portraits/people3-cat/bust-base.png", new Uint8Array([3]));
  const place = write("assets/region-references/gungnae.oprn.json", new Uint8Array([4]));
  const usedPlace = write("assets/region-references/beodeul.oprn.json", new Uint8Array([4, 5]));
  write("assets/region-references/gungnae.png", new Uint8Array([5]));
  const blobs = new Map([
    ["assets/shared/portraits/people1-boy/bust-happy.png", blob(used)],
    ["assets/shared/portraits/people1-boy/full-worry.png", blob(usedCustom)],
    ["assets/shared/portraits/people1-boy/full-sleepy.png", blob(unusedCustom)],
    ["assets/shared/portraits/people2-lion/bust-base.png", blob(free)],
    ["assets/shared/portraits/people3-cat/bust-base.png", blob(new Uint8Array([99]))],
    ["assets/region-references/gungnae.oprn.json", blob(place)],
    ["assets/region-references/beodeul.oprn.json", blob(usedPlace)],
  ]);
  const plan = planOnDemand({
    distDir: dist,
    blobs,
    demos: '{"faceResourceId":"shared-people1-boy-expressions-02","portraitId":"shared-people1-boy-expressions-bust-worry","ref":"assets/region-references/beodeul.oprn.json","faces":[{"assetId":"shared-people2-lion-expressions-00"}]}',
  });
  expect(plan.moved.map((item: { rel: string }) => item.rel).sort()).toEqual([
    "assets/region-references/gungnae.oprn.json",
    "assets/shared/portraits/people1-boy/full-sleepy.png",
    "assets/shared/portraits/people2-lion/bust-base.png",
  ]);
  expect(plan.kept.demo.sort()).toEqual([
    "assets/region-references/beodeul.oprn.json",
    "assets/shared/portraits/people1-boy/bust-happy.png",
    "assets/shared/portraits/people1-boy/full-worry.png",
  ]);
  expect(plan.kept.untracked).toEqual(["assets/shared/portraits/people3-cat/bust-base.png"]);
  expect(plan.missing).toEqual([]);
});

it("flags git-tracked on-demand assets missing from dist so sparse-checkout leakage cannot silently produce an empty manifest", () => {
  const dist = tempRoot();
  const blobs = new Map([
    ["assets/shared/portraits/people1-boy/bust-base.png", "a".repeat(40)],
    ["assets/region-references/beodeul.oprn.json", "b".repeat(40)],
    ["assets/region-references/beodeul.png", "c".repeat(40)],
  ]);
  const plan = planOnDemand({ distDir: dist, blobs, demos: "" });
  expect(plan.moved).toEqual([]);
  expect(plan.missing).toEqual([
    "assets/region-references/beodeul.oprn.json",
    "assets/shared/portraits/people1-boy/bust-base.png",
  ]);
});

it("verifyCheckoutFiles and verifyDistCoverage catch missing public/ assets and accept full dist + ondemand coverage", () => {
  const repo = tempRoot();
  const writeFile = (root: string, rel: string, content: string | Uint8Array = "ok") => {
    mkdirSync(join(root, rel, ".."), { recursive: true });
    writeFileSync(join(root, rel), content);
  };
  const trackedPublic = [
    "assets/beodeul-city/chipset.png",
    "assets/shared/portraits/hero/bust-base.png",
    "assets/region-references/beodeul.oprn.json",
  ];
  writeFile(repo, "tiledata/gen-kits.lock.json", "{}");
  writeFile(repo, "tiledata/worldmap-kit.lock.json", "{}");
  writeFile(repo, "harness-data/game-concepts/seed.json", "{}");
  for (const rel of trackedPublic) writeFile(repo, `public/${rel}`, "png");

  expect(verifyCheckoutFiles({ repoRoot: repo, trackedPublicFiles: trackedPublic })).toMatchObject({
    ok: true,
    trackedCount: 3,
    missingPublic: [],
    missingRequired: [],
  });

  // Missing public/ files on checkout (e.g., stale sparse-checkout) fails immediately.
  rmSync(join(repo, "public/assets/beodeul-city/chipset.png"));
  const badCheckout = verifyCheckoutFiles({ repoRoot: repo, trackedPublicFiles: trackedPublic });
  expect(badCheckout.ok).toBe(false);
  expect(badCheckout.missingPublic).toEqual(["public/assets/beodeul-city/chipset.png"]);

  // Full dist + ondemand manifest + electron artifacts passes.
  const dist = join(repo, "dist");
  const electron = join(repo, "dist-electron");
  writeFile(dist, "index.html", "<html></html>");
  writeFile(dist, "start-screen.html", "<html></html>");
  writeFile(dist, "demos/chrono-bell.project.json", "{}");
  writeFile(dist, "assets/beodeul-city/chipset.png", "png");
  writeFile(
    dist,
    "ondemand-assets.json",
    JSON.stringify({
      base: BASE,
      files: {
        "assets/shared/portraits/hero/bust-base.png": [3, "1".repeat(64)],
        "assets/region-references/beodeul.oprn.json": [3, "2".repeat(64)],
      },
    }),
  );
  for (const rel of ["main.cjs", "app.cjs", "preload.cjs", "project-core.cjs", "ai-worker.mjs", "worker-data/sample.json"]) {
    writeFile(electron, rel, "x");
  }
  expect(verifyDistCoverage({ distDir: dist, electronDir: electron, trackedPublicFiles: trackedPublic })).toMatchObject({
    ok: true,
    trackedCount: 3,
    inDistCount: 1,
    onDemandCount: 2,
    missingPublic: [],
    errors: [],
  });

  // Dropping the chipset PNG simulates the 0-PNG 359MB release regression and fails.
  rmSync(join(dist, "assets/beodeul-city/chipset.png"));
  const badDist = verifyDistCoverage({ distDir: dist, electronDir: electron, trackedPublicFiles: trackedPublic });
  expect(badDist.ok).toBe(false);
  expect(badDist.missingPublic).toEqual(["assets/beodeul-city/chipset.png"]);
  expect(badDist.errors.some((msg: string) => msg.includes("PNG"))).toBe(true);
});
