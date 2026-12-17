// Real OpenRPGMaker Editor Authoring + SQLite Reload + Test Play 10-Second MP4 Video Recorder.
// Launches `scripts/oprn-serve.mjs` on a project folder, drives real Editor UI workflows in Chromium,
// records full video, splits into 10-second H.264 MP4 clips with SHA-256 manifest (video-vqa compatible).
//
// Usage:
//   node scripts/qa/adversarial-game-vqa/record-editor-vqa.mjs --project-dir <dir> --out <qa/editor-video> [--segment-sec 10]
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { execFileSync, spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import { chromium } from 'playwright';

const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : fallback;
};
const projectDir = resolve(opt('project-dir') ?? '');
const outDir = resolve(opt('out') ?? '');
const segmentSec = Math.max(5, Math.min(30, Number(opt('segment-sec', '10')) || 10));

if (!opt('project-dir') || !opt('out')) {
  throw Error('Usage: node scripts/qa/adversarial-game-vqa/record-editor-vqa.mjs --project-dir <dir> --out <qa/editor-video> [--segment-sec 10]');
}

const sha256File = (p) => createHash('sha256').update(readFileSync(p)).digest('hex');

const freePort = () => new Promise((done, fail) => {
  const s = createServer();
  s.once('error', fail);
  s.listen(0, '127.0.0.1', () => {
    const port = s.address().port;
    s.close(() => done(port));
  });
});

async function startEditorHost(dir) {
  const port = await freePort();
  const child = spawn(process.execPath, [
    'scripts/oprn-serve.mjs',
    '--project-dir', dir,
    '--host', '127.0.0.1',
    '--port', String(port),
  ], {
    cwd: process.cwd(),
    stdio: ['ignore', 'pipe', 'pipe'],
    detached: true,
  });
  let log = '';
  const append = (d) => { log += d.toString(); };
  child.stdout.on('data', append);
  child.stderr.on('data', append);
  const url = await new Promise((done, fail) => {
    const timer = setTimeout(() => fail(Error(`Editor host startup timeout: ${log.slice(-500)}`)), 60000);
    child.on('error', (e) => { clearTimeout(timer); fail(e); });
    child.on('exit', (code) => { clearTimeout(timer); fail(Error(`Editor host exited ${code}: ${log.slice(-500)}`)); });
    child.stdout.on('data', () => {
      if (log.includes('OPRN 로컬 편집기:')) {
        clearTimeout(timer);
        done(`http://127.0.0.1:${port}`);
      }
    });
  });
  return {
    url,
    async close() {
      try { process.kill(-child.pid, 'SIGTERM'); } catch {}
      await new Promise((r) => setTimeout(r, 400));
      try { process.kill(-child.pid, 'SIGKILL'); } catch {}
    },
  };
}

mkdirSync(outDir, { recursive: true });
const rawDir = resolve(outDir, '_raw');
rmSync(rawDir, { recursive: true, force: true });
mkdirSync(rawDir, { recursive: true });

const errors = [];
const checks = {};
const stills = {};
const host = await startEditorHost(projectDir);
let rawVideoPath = null;

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: rawDir, size: { width: 1280, height: 720 } },
  });
  const page = await context.newPage();
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console.error: ${m.text()}`); });

  await page.addInitScript(() => {
    localStorage.setItem('oprn:editor-welcome-dismissed', '1');
    localStorage.setItem('oprn:standard-welcome-seen', '1');
    localStorage.setItem('oprn:coachmarks-basic-v1', '1');
    localStorage.setItem('oprn:hint-selection-chips-v1', '1');
  });

  const t0 = Date.now();
  await page.goto(host.url, { waitUntil: 'domcontentloaded', timeout: 120000 });
  await page.locator('[data-testid="edit-canvas"]').waitFor({ state: 'visible', timeout: 60000 });
  // Wait for editor camera / map canvas to finish initial paint
  await page.waitForFunction(() => Boolean(window.__oprnEditCamera?.()), null, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(1800);
  checks.editorBootMs = Date.now() - t0;
  await page.screenshot({ path: resolve(outDir, 'still-1-editor-boot.png') });
  stills.editorBoot = resolve(outDir, 'still-1-editor-boot.png');

  // 1. Inspect toolbar + switch layers (lower -> upper -> events) and paint on canvas
  const layerButtons = ['layer-lower', 'layer-upper', 'layer-events', 'topbar-layer-lower', 'topbar-layer-upper', 'topbar-layer-events'];
  for (const tid of layerButtons) {
    const btn = page.locator(`[data-testid="${tid}"]`).first();
    if (await btn.isVisible().catch(() => false)) {
      await btn.click().catch(() => {});
      await page.waitForTimeout(350);
    }
  }
  const canvasBox = await page.locator('[data-testid="edit-canvas"]').boundingBox();
  if (canvasBox) {
    await page.mouse.click(canvasBox.x + canvasBox.width * 0.5, canvasBox.y + canvasBox.height * 0.5);
    await page.waitForTimeout(500);
    await page.mouse.dblclick(canvasBox.x + canvasBox.width * 0.5 + 32, canvasBox.y + canvasBox.height * 0.5);
    await page.waitForTimeout(900);
  }

  // Check if Event Editor modal opened from double-click on events layer; if not, double-click an event or press Enter
  let eventModalVisible = await page.locator('[data-testid="event-editor-modal"]').isVisible().catch(() => false);
  if (!eventModalVisible) {
    // Open map event search or click an event on canvas via canvas center
    const evBtn = page.locator('[data-testid="topbar-layer-events"], [data-testid="layer-events"]').first();
    if (await evBtn.isVisible().catch(() => false)) await evBtn.click().catch(() => {});
    await page.waitForTimeout(300);
    if (canvasBox) {
      await page.mouse.dblclick(canvasBox.x + canvasBox.width * 0.45, canvasBox.y + canvasBox.height * 0.45);
      await page.waitForTimeout(900);
    }
    eventModalVisible = await page.locator('[data-testid="event-editor-modal"]').isVisible().catch(() => false);
  }
  checks.eventEditorOpened = eventModalVisible;
  if (eventModalVisible) {
    await page.screenshot({ path: resolve(outDir, 'still-2-event-editor.png') });
    stills.eventEditor = resolve(outDir, 'still-2-event-editor.png');
    await page.waitForTimeout(800);
    const saveEv = page.locator('[data-testid="event-editor-save"]').first();
    if (await saveEv.isVisible().catch(() => false)) {
      await saveEv.click().catch(() => {});
      await page.waitForTimeout(600);
    } else {
      await page.keyboard.press('Escape');
      await page.waitForTimeout(500);
    }
  }

  // 2. Open Database modal, browse tabs (actors, enemies, troops, items, system)
  const dbBtn = page.locator('[data-testid="toolbar-database"]').first();
  if (await dbBtn.isVisible().catch(() => false)) {
    await dbBtn.click();
    await page.waitForTimeout(1000);
    checks.databaseOpened = await page.locator('[data-testid="database-modal"], .database-modal').first().isVisible().catch(() => false);
    await page.screenshot({ path: resolve(outDir, 'still-3-database.png') });
    stills.database = resolve(outDir, 'still-3-database.png');
    for (const tabId of ['db-tab-enemies', 'db-tab-troops', 'db-tab-items', 'db-tab-system']) {
      const tab = page.locator(`[data-testid="${tabId}"]`).first();
      if (await tab.isVisible().catch(() => false)) {
        await tab.click().catch(() => {});
        await page.waitForTimeout(550);
      }
    }
    await page.screenshot({ path: resolve(outDir, 'still-3b-database-system.png') });
    stills.databaseSystem = resolve(outDir, 'still-3b-database-system.png');
    const closeDb = page.locator('[data-testid="database-modal-close"]').first();
    if (await closeDb.isVisible().catch(() => false)) await closeDb.click().catch(() => {});
    else await page.keyboard.press('Escape');
    await page.waitForTimeout(600);
  }

  // 3. Switch maps in Map Tree if visible
  const mapNodes = page.locator('[data-testid^="map-tree-node-"]');
  const mapCount = await mapNodes.count().catch(() => 0);
  checks.mapTreeNodes = mapCount;
  if (mapCount >= 2) {
    await mapNodes.nth(1).click().catch(() => {});
    await page.waitForTimeout(900);
    await page.screenshot({ path: resolve(outDir, 'still-4-map2-editor.png') });
    stills.editorMap2 = resolve(outDir, 'still-4-map2-editor.png');
    await mapNodes.nth(0).click().catch(() => {});
    await page.waitForTimeout(700);
  }

  // 4. Click Toolbar Save -> wait for save to finish -> Reload -> wait for EditScene canvas ready
  const saveBtn = page.locator('[data-testid="toolbar-save"]').first();
  if (await saveBtn.isVisible().catch(() => false)) {
    await saveBtn.click().catch(() => {});
    await page.waitForFunction(() => {
      const b = document.querySelector('[data-testid="toolbar-save"]');
      return b && b.getAttribute('data-autosave-kind') !== 'saving';
    }, { timeout: 15000 }).catch(() => {});
    await page.waitForTimeout(500);
    checks.saveStatus = await saveBtn.getAttribute('data-autosave-kind').catch(() => null);
  }
  await page.reload({ waitUntil: 'domcontentloaded', timeout: 120000 });
  await page.locator('[data-testid="edit-canvas"]').waitFor({ state: 'visible', timeout: 60000 });
  await page.locator('[data-testid="map-loading"]').waitFor({ state: 'detached', timeout: 30000 }).catch(() => {});
  await page.waitForTimeout(800);
  checks.reloadedCleanly = true;

  // 5. Open Test Play Modal from Editor Toolbar and play inside it!
  const playBtn = page.locator('[data-testid="mode-play"], [data-testid="toolbar-play"]').first();
  if (await playBtn.isVisible().catch(() => false)) {
    await playBtn.click({ timeout: 15000 }).catch(async () => {
      await playBtn.click({ force: true, timeout: 10000 });
    });
    await page.waitForTimeout(2600);
    checks.testPlayOpened = await page.locator('[data-testid="test-play-window-body"], [data-testid="test-play-modal"]').first().isVisible().catch(() => false);
    await page.screenshot({ path: resolve(outDir, 'still-5-test-play.png') });
    stills.testPlay = resolve(outDir, 'still-5-test-play.png');

    // Toggle skip-title off to inspect title inside Test Play if checkbox exists, or press Enter through opening/field
    for (let i = 0; i < 6; i++) {
      await page.keyboard.press('Enter');
      await page.waitForTimeout(650);
    }
    // Walk around inside Test Play
    for (const key of ['ArrowDown', 'ArrowRight', 'ArrowUp', 'ArrowLeft']) {
      await page.keyboard.down(key);
      await page.waitForTimeout(240);
      await page.keyboard.up(key);
      await page.waitForTimeout(160);
    }
    // Open ESC menu inside Test Play
    await page.keyboard.press('Escape');
    await page.waitForTimeout(900);
    await page.screenshot({ path: resolve(outDir, 'still-6-test-play-menu.png') });
    stills.testPlayMenu = resolve(outDir, 'still-6-test-play-menu.png');
    await page.keyboard.press('Escape');
    await page.waitForTimeout(600);

    // Close Test Play Modal
    const closePlay = page.locator('[data-testid="test-play-close"], .test-play-close').first();
    if (await closePlay.isVisible().catch(() => false)) {
      await closePlay.click().catch(() => {});
      await page.waitForTimeout(600);
    }
  }

  await page.waitForTimeout(700);
  const vid = page.video();
  await context.close();
  rawVideoPath = await vid?.path();
} finally {
  await browser.close();
  await host.close();
}

if (!rawVideoPath || !existsSync(rawVideoPath)) throw Error('Playwright editor video file not created');

const fullMp4 = resolve(outDir, 'full.mp4');
execFileSync('ffmpeg', [
  '-y', '-i', rawVideoPath,
  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', '-r', '24',
  fullMp4,
], { stdio: 'ignore' });

const durRaw = execFileSync('ffprobe', [
  '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', fullMp4,
], { encoding: 'utf8' }).trim();
const totalSec = Math.max(1, Math.ceil(parseFloat(durRaw) || 10));

const clips = [];
let idx = 1;
for (let start = 0; start < totalSec; start += segmentSec, idx++) {
  const end = Math.min(totalSec, start + segmentSec);
  if (end - start < 1) break;
  const tag = `${String(idx).padStart(2, '0')}-${String(start).padStart(2, '0')}s-${String(end).padStart(2, '0')}s`;
  const clipMp4 = resolve(outDir, `clip-${tag}.mp4`);
  execFileSync('ffmpeg', [
    '-y', '-ss', String(start), '-t', String(segmentSec), '-i', fullMp4,
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p',
    clipMp4,
  ], { stdio: 'ignore' });
  clips.push({
    index: idx,
    tag,
    startSec: start,
    endSec: end,
    mp4: clipMp4,
    bytes: statSync(clipMp4).size,
    sha256: sha256File(clipMp4),
  });
}

rmSync(rawDir, { recursive: true, force: true });

const manifest = {
  schema: 'video-vqa-manifest/1',
  mode: 'editor-authoring-vqa',
  recordedAt: new Date().toISOString(),
  projectDir,
  livePath: resolve(projectDir, 'project.sqlite'),
  fullMp4,
  fullMp4Sha256: sha256File(fullMp4),
  totalSec,
  segmentSec,
  clipCount: clips.length,
  clips,
  stills,
  checks,
  errors,
};
writeFileSync(resolve(outDir, 'video-manifest.json'), JSON.stringify(manifest, null, 2));
console.log(JSON.stringify(manifest, null, 2));
