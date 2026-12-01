/**
 * Generate & pixelize 320x180 -> 640x360 side-view battle backdrops via Codex (`openai-codex` / `codex-image-default`)
 * and `battleBackdropCore.ts` (`pixelizeBackdrop` + `backdropMachineChecks`), saving outputs into an isolated worker folder.
 *
 * Usage:
 *   ./node_modules/.bin/vite-node --script scripts/content/ogv2-beodeul-v7/codex_backdrop_helper.mts <spec.json> <outDir>
 */
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import jpeg from "jpeg-js";
import { PNG } from "pngjs";
import { createOhMyPiAdapters } from "../../lib/ohMyPiPiAi.mjs";
import {
  BACKDROP_STORE_SCALE,
  backdropMachineChecks,
  backdropPrompt,
  hexToRgb,
  pixelizeBackdrop,
  scaleNearest,
  type BackdropFacts,
  type Rgba,
} from "../../../src/editor/battleBackdropCore";

export interface BackdropSpecItem {
  key: string;
  ko: string;
  en: string;
  indoor: boolean;
  timeOfDay: "day" | "dusk" | "night";
  light: string;
  placeWords: string[];
  paletteHex: string[];
  note: string;
  candidates?: number;
}

function decodeImageBytes(bytes: Buffer): Rgba {
  if (bytes[0] === 0x89 && bytes[1] === 0x50) {
    const png = PNG.sync.read(bytes);
    return { width: png.width, height: png.height, data: new Uint8Array(png.data) };
  }
  const jpg = jpeg.decode(bytes, { useTArray: true, formatAsRGBA: true });
  return { width: jpg.width, height: jpg.height, data: new Uint8Array(jpg.data) };
}

function writePng(file: string, img: Rgba): void {
  const png = new PNG({ width: img.width, height: img.height });
  png.data = Buffer.from(img.data);
  fs.writeFileSync(file, PNG.sync.write(png));
}

function sha256(buf: Buffer | Uint8Array | string): string {
  return createHash("sha256").update(buf).digest("hex");
}

async function main(): Promise<void> {
  const specFile = path.resolve(process.argv[2]!);
  const outDir = path.resolve(process.argv[3]!);
  fs.mkdirSync(outDir, { recursive: true });

  const items = JSON.parse(fs.readFileSync(specFile, "utf8")) as BackdropSpecItem[];
  const adapters = createOhMyPiAdapters();
  const letters = "ABCDEF";

  for (const item of items) {
    const itemDir = path.join(outDir, item.key);
    fs.mkdirSync(itemDir, { recursive: true });
    const summaryPath = path.join(itemDir, "summary.json");
    if (fs.existsSync(summaryPath)) {
      const prev = JSON.parse(fs.readFileSync(summaryPath, "utf8"));
      if (prev.passedCount >= 1) {
        console.log(`[codex-backdrop] skip already-passed ${item.key}`);
        continue;
      }
    }

    const facts: BackdropFacts = {
      mapId: `map_${item.key.replace(/-/g, "_")}`,
      mapName: item.ko,
      tilesetName: "버들항 v7",
      indoor: item.indoor,
      timeOfDay: item.timeOfDay,
      timeCertain: true,
      light: item.light,
      evidence: ["spec"],
      placeWords: item.placeWords,
      captureLuma: item.timeOfDay === "night" ? 0.24 : item.timeOfDay === "dusk" ? 0.42 : 0.52,
      palette: item.paletteHex,
      note: item.note,
    };

    const palRgb = item.paletteHex.map((h) => hexToRgb(h)!).filter(Boolean);
    const nCands = item.candidates ?? 2;
    const candRecords: unknown[] = [];
    let passedCount = 0;

    for (let i = 0; i < nCands; i += 1) {
      const letter = letters[i]!;
      const basePrompt = backdropPrompt(facts, i);
      const fullPrompt = `${basePrompt}\nCrisp 16-bit 2D JRPG side-view pixel-art battle background (320x180 grid aesthetic), ZERO characters, ZERO creatures, ZERO text/UI, clean uncluttered ground plane in bottom 45% for battlers to stand on.`;
      fs.writeFileSync(path.join(itemDir, `prompt-${letter}.txt`), fullPrompt, "utf8");

      let rawBytes: Buffer | null = null;
      for (let attempt = 0; attempt < 3; attempt += 1) {
        try {
          const res = await adapters.generateImage("openai-codex", {
            prompt: fullPrompt,
            model: "codex-image-default",
          });
          rawBytes = Buffer.from(res.base64, "base64");
          break;
        } catch (err) {
          console.error(`[codex-backdrop] ${item.key} ${letter} attempt ${attempt + 1} err:`, String(err).slice(0, 160));
          if (attempt === 2) throw err;
          await new Promise((r) => setTimeout(r, 4000 * (attempt + 1)));
        }
      }

      const rawPath = path.join(itemDir, `raw-${letter}.png`);
      fs.writeFileSync(rawPath, rawBytes!);
      const rawImg = decodeImageBytes(rawBytes!);
      const px = pixelizeBackdrop(rawImg, palRgb);
      const stored = scaleNearest(px.native, BACKDROP_STORE_SCALE);
      writePng(path.join(itemDir, `native-${letter}.png`), px.native);
      writePng(path.join(itemDir, `stored-${letter}.png`), stored);

      const machine = backdropMachineChecks(px.native, facts);
      const allOk = Object.values(machine).every((m) => m.ok);
      if (allOk) passedCount += 1;

      candRecords.push({
        letter,
        promptSha256: sha256(fullPrompt),
        rawSha256: sha256(rawBytes!),
        nativePixelSha256: sha256(px.native.data),
        storedPixelSha256: sha256(stored.data),
        colors: px.colors,
        palette: px.palette,
        extras: px.extras,
        machine,
        allMachineOk: allOk,
      });
      console.log(
        `[codex-backdrop] ${item.key} ${letter}: ${px.native.width}x${px.native.height} colors=${px.colors} machine=${Object.entries(machine).map(([k, v]) => `${k}:${v.ok ? "ok" : "X"}`).join(" ")}`,
      );
    }

    fs.writeFileSync(
      summaryPath,
      JSON.stringify({ item, facts, passedCount, candidates: candRecords }, null, 2),
      "utf8",
    );
  }
  process.exit(0);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
