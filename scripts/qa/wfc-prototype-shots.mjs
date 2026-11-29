import { chromium } from "@playwright/test";
import { mkdir, writeFile } from "node:fs/promises";

const outDir = "/opt/cursor/artifacts";
await mkdir(outDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
await page.addInitScript(() => {
  localStorage.setItem("oprn:editor-welcome-dismissed", "1");
  localStorage.setItem("oprn:ai-panel-collapsed", "1");
  window.__oprnHideStartMarker = true;
});
page.on("pageerror", (error) => console.error("PAGE", error.message));
await page.goto("http://127.0.0.1:9999/?blankProject=1", { waitUntil: "domcontentloaded", timeout: 120000 });
await page.waitForFunction(() => typeof window.__oprnEditWorldToClient === "function" && typeof window.__oprnWfc?.selection === "function", null, { timeout: 120000 });
await page.waitForTimeout(1200);

async function tilePoint(tileX, tileY) {
  return page.evaluate(({ tileX, tileY }) => window.__oprnEditWorldToClient((tileX + 0.5) * 16, (tileY + 0.5) * 16), { tileX, tileY });
}

async function dragTiles(x0, y0, x1, y1) {
  const start = await tilePoint(x0, y0);
  const end = await tilePoint(x1, y1);
  await page.mouse.move(start.x, start.y);
  await page.mouse.down();
  await page.mouse.move(end.x, end.y, { steps: 16 });
  await page.mouse.up();
  return page.evaluate(() => window.__oprnWfc.selection());
}

let fills = 0;
async function hideChrome() {
  const saved = await page.evaluate(() => {
    const selection = window.__oprnWfc.selection();
    window.__oprnWfc.clearSelection();
    return selection;
  });
  await page.mouse.move(8, 8);
  await page.waitForTimeout(280);
  return saved;
}
async function restoreChrome(saved) {
  if (!saved) return;
  await page.evaluate((rect) => window.__oprnWfc.select(rect), saved);
  await page.waitForTimeout(80);
}
async function shot(name, clean = false) {
  const saved = clean ? await hideChrome() : null;
  if (!clean) {
    await page.mouse.move(8, 8);
    await page.waitForTimeout(160);
  }
  await page.screenshot({ path: `${outDir}/${name}` });
  if (clean) await restoreChrome(saved);
}
async function cropSelection(name, selection) {
  const saved = await hideChrome();
  const start = await tilePoint(selection.x, selection.y);
  const end = await tilePoint(selection.x + selection.width, selection.y + selection.height);
  const view = page.viewportSize() ?? { width: 1280, height: 800 };
  const clip = {
    x: Math.max(0, Math.floor(Math.min(start.x, end.x))),
    y: Math.max(0, Math.floor(Math.min(start.y, end.y))),
    width: Math.max(16, Math.ceil(Math.abs(end.x - start.x))),
    height: Math.max(16, Math.ceil(Math.abs(end.y - start.y))),
  };
  clip.x = Math.min(clip.x, view.width - 16);
  clip.y = Math.min(clip.y, view.height - 16);
  clip.width = Math.min(clip.width, view.width - clip.x);
  clip.height = Math.min(clip.height, view.height - clip.y);
  await page.screenshot({ path: `${outDir}/${name}`, clip });
  await restoreChrome(saved);
}
async function fill(theme, x0, y0, x1, y1) {
  await page.getByTestId("tool-wfc").click();
  const selection = await dragTiles(x0, y0, x1, y1);
  if (!selection || selection.width < 4) throw new Error(`drag ${theme} ${JSON.stringify(selection)}`);
  fills += 1;
  await page.getByTestId(`wfc-theme-${theme}`).click();
  await page.waitForFunction((count) => (window.__oprnWfcLog ?? []).length >= count, fills, { timeout: 30000 });
  await page.waitForTimeout(theme === "forest" ? 1800 : 900);
  return selection;
}
async function undo(times) {
  for (let i = 0; i < times; i += 1) await page.getByTestId("canvas-tool-undo").click();
  await page.waitForTimeout(2300);
}

await page.getByTestId("tool-wfc").click();
const prompted = await dragTiles(3, 2, 15, 12);
if (!prompted || prompted.width < 4) throw new Error(`prompt drag ${JSON.stringify(prompted)}`);
await page.waitForFunction(() => document.activeElement?.getAttribute("data-testid") === "wfc-prompt-input");
await shot("wfc-prompt.png");
await page.getByTestId("wfc-prompt-input").fill("숲");
await shot("wfc-prompt-typed.png");
fills += 1;
await page.getByTestId("wfc-prompt-input").press("Enter");
await page.waitForFunction((count) => (window.__oprnWfcLog ?? []).length >= count, fills, { timeout: 30000 });
await page.waitForTimeout(1800);
const forest = prompted;
await shot("wfc-forest-dense.png", true);
await cropSelection("wfc-forest-dense-crop.png", forest);
await shot("wfc-forest.png", true);
for (let reroll = 1; reroll <= 3; reroll += 1) {
  fills += 1;
  await page.getByTestId("wfc-reroll").click();
  await page.waitForFunction((count) => (window.__oprnWfcLog ?? []).length >= count, fills, { timeout: 30000 });
  await page.waitForTimeout(1200);
  await shot(`wfc-forest-reroll-${reroll}.png`, true);
  await cropSelection(`wfc-forest-reroll-${reroll}-crop.png`, forest);
}
await shot("wfc-reroll.png", true);

const crop = await tilePoint(forest.x + 1, forest.y + 1);
const cropEnd = await tilePoint(forest.x + 6, forest.y + 5);
await page.screenshot({
  path: `${outDir}/wfc-crop-source.png`,
  clip: {
    x: Math.max(0, Math.floor(crop.x)),
    y: Math.max(0, Math.floor(crop.y)),
    width: Math.max(8, Math.ceil(cropEnd.x - crop.x)),
    height: Math.max(8, Math.ceil(cropEnd.y - crop.y)),
  },
});

await undo(4);
await fill("village", 3, 2, 15, 12);
await shot("wfc-village.png", true);
await undo(1);
await fill("field", 3, 2, 15, 12);
await shot("wfc-field.png", true);
await undo(1);

const map = await page.evaluate(() => {
  let width = 0;
  let height = 0;
  while (window.__oprnWfc.readLower(width, 0) !== null) width += 1;
  while (window.__oprnWfc.readLower(0, height) !== null) height += 1;
  return { width, height };
});
const waterX = map.width - 4;
await page.evaluate((origin) => window.__oprnWfc.paintLower(origin, 1, 4, 10, 23152), waterX);
const beside = await fill("forest", 2, 1, waterX - 1, Math.min(map.height - 2, 11));
await shot("wfc-canal.png", true);
const canalInside = await page.evaluate((rect) => {
  let waterish = 0;
  for (let y = rect.y; y < rect.y + rect.height; y += 1) {
    for (let x = rect.x + 1; x < rect.x + rect.width; x += 1) {
      const tile = window.__oprnWfc.readLower(x, y);
      if (tile >= 23025 && tile <= 23152) waterish += 1;
    }
  }
  return waterish;
}, beside);
if (canalInside > 0) throw new Error(`canal tiles inside the forest: ${canalInside}`);

await page.evaluate(() => {
  window.__oprnWfc.resize(34, 24);
  window.__oprnWfc.zoom(1);
});
await page.waitForTimeout(600);
await page.getByTestId("tool-wfc").click();
const large = await dragTiles(1, 1, 30, 20);
if (!large || large.width < 20) throw new Error(`large drag ${JSON.stringify(large)}`);
fills += 1;
await page.getByTestId("wfc-theme-forest").click();
await page.waitForFunction((count) => (window.__oprnWfcLog ?? []).length >= count, fills, { timeout: 30000 });
await page.waitForTimeout(1800);
await shot("wfc-forest-large.png", true);
await cropSelection("wfc-forest-large-crop.png", large);
await page.evaluate(() => window.__oprnWfc.zoom(2));
await page.waitForTimeout(500);
await shot("wfc-forest-large-2x.png", true);
await cropSelection("wfc-forest-large-2x-crop.png", large);
await page.evaluate(() => window.__oprnWfc.zoom(1));
await page.waitForTimeout(300);

const switched = await page.evaluate(() => window.__oprnWfc.useTileset("jp_city"));
if (!switched) throw new Error("jp_city tileset was not on the blank project");
await page.waitForTimeout(7000);
await page.evaluate(() => {
  window.__oprnWfc.resize(28, 20);
  window.__oprnWfc.zoom(1);
});
await page.waitForTimeout(800);
await page.getByTestId("tool-wfc").click();
const jp = await dragTiles(1, 1, 24, 16);
if (!jp || jp.width < 16) throw new Error(`jp drag ${JSON.stringify(jp)}`);
fills += 1;
await page.getByTestId("wfc-theme-forest").click();
await page.waitForFunction((count) => (window.__oprnWfcLog ?? []).length >= count, fills, { timeout: 30000 });
await page.waitForTimeout(2200);
await shot("wfc-forest-jp-city.png", true);
await cropSelection("wfc-forest-jp-city-crop.png", jp);
const log = await page.evaluate(() => ({
  transport: window.__oprnWfcTransport ?? null,
  log: window.__oprnWfcLog ?? [],
}));
await writeFile(`${outDir}/wfc-log.json`, JSON.stringify({ map, beside, canalInside, ...log }, null, 2));
await browser.close();
console.log("shots ok", JSON.stringify({ canalInside, transport: log.transport, log: log.log }));
