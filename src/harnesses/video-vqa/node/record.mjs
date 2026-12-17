// 10-Second Chunked Gameplay MP4 Video Capture & SHA-256 Manifest Builder for Direct-MP4 VQA.
// Usage: node src/harnesses/video-vqa/node/record.mjs --project-dir <dir> --live <live.json> --out <dir> [--segment-sec 10] [--unlock-battle]
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createServer } from 'node:http';
import { resolve } from 'node:path';
import { chromium } from 'playwright';
import { startPackagedPlayerQaServer } from '../../../../scripts/lib/packagedPlayerQaServer.mjs';

const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : fallback;
};
const hasFlag = (name) => argv.includes(`--${name}`);

const projectDir = resolve(opt('project-dir') ?? '');
const livePath = resolve(opt('live') ?? '');
const outDir = resolve(opt('out') ?? '');
const segmentSec = Math.max(5, Math.min(30, Number(opt('segment-sec', '10')) || 10));
const unlockBattle = !hasFlag('no-unlock-battle');
const keepStrips = hasFlag('with-strips');

if (!opt('project-dir') || !opt('live') || !opt('out')) {
  throw Error('Usage: node src/harnesses/video-vqa/node/record.mjs --project-dir <dir> --live <live.json> --out <dir> [--segment-sec 10] [--no-unlock-battle] [--with-strips]');
}

const sha256File = (filePath) => createHash('sha256').update(readFileSync(filePath)).digest('hex');

mkdirSync(outDir, { recursive: true });
const rawDir = resolve(outDir, '_raw');
rmSync(rawDir, { recursive: true, force: true });
mkdirSync(rawDir, { recursive: true });

const project = JSON.parse(readFileSync(livePath, 'utf8'));

// Prune unused bundled tilesets when serving /__runtime-qa/project.json so Packaged Player
// doesn't parse 200+ MB of dead tilesets (55 unused bundles -> ~7 MB active payload, <2s boot!).
function pruneUnusedTilesets(proj) {
  if (!proj || typeof proj !== 'object' || !proj.tilesets || typeof proj.tilesets !== 'object') {
    return { pruned: proj, totalTilesets: 0, keptTilesets: 0 };
  }
  const keep = new Set();
  for (const map of Object.values(proj.maps ?? {})) {
    if (map?.tilesetId) keep.add(map.tilesetId);
  }
  if (keep.size === 0) {
    const first = Object.keys(proj.tilesets)[0];
    if (first) keep.add(first);
  }
  // Follow referenceSourceTilesetId / baseTilesetId chains if any kept tileset references another
  let grew = true;
  while (grew) {
    grew = false;
    for (const id of [...keep]) {
      const ts = proj.tilesets[id];
      for (const ref of [ts?.referenceSourceTilesetId, ts?.baseTilesetId]) {
        if (typeof ref === 'string' && ref && proj.tilesets[ref] && !keep.has(ref)) {
          keep.add(ref);
          grew = true;
        }
      }
    }
  }
  const nextTilesets = {};
  for (const id of keep) {
    if (proj.tilesets[id]) nextTilesets[id] = proj.tilesets[id];
  }
  const totalTilesets = Object.keys(proj.tilesets).length;
  return {
    pruned: { ...proj, tilesets: nextTilesets },
    totalTilesets,
    keptTilesets: Object.keys(nextTilesets).length,
  };
}

const { pruned: servedProject, totalTilesets, keptTilesets } = pruneUnusedTilesets(project);
const servedProjectBytes = Buffer.from(JSON.stringify(servedProject), 'utf8');
const inner = await startPackagedPlayerQaServer({ worktreeDir: resolve('.'), projectFile: livePath });

const uploadedById = new Map(Object.values(project?.assets?.uploaded ?? {}).filter(a => a && a.id).map(a => [a.id, a]));
const front = createServer((req, res) => {
  (async () => {
    const pathname = new URL(req.url ?? '/', 'http://127.0.0.1').pathname;
    if (pathname === '/favicon.ico') { res.writeHead(204).end(); return; }
    if (pathname === '/__runtime-qa/loading.json' || pathname === '/loading.json') {
      res.writeHead(200, { 'content-type': 'application/json' }).end('{}'); return;
    }
    if (pathname === '/__runtime-qa/preload-files.json' || pathname === '/preload-files.json') {
      res.writeHead(200, { 'content-type': 'application/json' }).end('[]'); return;
    }
    if (pathname === '/__runtime-qa/project.json') {
      res.writeHead(200, { 'content-type': 'application/json' }).end(servedProjectBytes); return;
    }
    const assetMatch = pathname.match(/^\/(?:api\/assets|assets\/uploaded)\/([^/]+)$/);
    if (assetMatch) {
      const rawId = decodeURIComponent(assetMatch[1]);
      const asset = uploadedById.get(rawId) ?? uploadedById.get(rawId.replace(/\.[a-z0-9]+$/i, ''));
      const ref = asset?.ref;
      if (ref) {
        const p = resolve(projectDir, 'assets', `${ref.sha256}.${ref.extension}`);
        if (existsSync(p)) {
          res.writeHead(200, { 'content-type': ref.mime ?? 'application/octet-stream' }).end(readFileSync(p));
          return;
        }
      }
    }
    const upstream = await fetch(inner.url + req.url);
    res.writeHead(upstream.status, { 'content-type': upstream.headers.get('content-type') ?? 'application/octet-stream' });
    res.end(Buffer.from(await upstream.arrayBuffer()));
  })().catch(() => res.writeHead(500).end());
});
await new Promise(done => front.listen(0, '127.0.0.1', done));
const baseUrl = `http://127.0.0.1:${front.address().port}`;
const boot = { projectUrl: `${baseUrl}/__runtime-qa/project.json`, saveNamespace: `video-vqa:${project.meta?.title ?? 'game'}`, qaInstrumentation: true };

function findPrimaryNpc(proj, mapId) {
  const map = proj?.maps?.[mapId];
  if (!map) return null;
  const candidates = (map.events ?? []).filter(ev => {
    const p0 = ev.pages?.[0];
    if (!p0) return false;
    const trig = p0.trigger?.kind ?? p0.trigger;
    if (trig !== 'action') return false;
    const body = JSON.stringify(p0.commands ?? []);
    return body.includes('"kind":"text"') && !body.includes('"kind":"transfer"');
  });
  const visible = candidates.filter(ev => ev.pages?.[0]?.graphic?.transparent !== true && Boolean(ev.pages?.[0]?.graphic?.sprite || ev.pages?.[0]?.graphic?.appearanceId));
  return visible[0] ?? candidates[0] ?? null;
}

function findShopEvent(proj, mapId) {
  const map = proj?.maps?.[mapId];
  if (!map) return null;
  return (map.events ?? []).find(ev =>
    (ev.pages ?? []).some(p => {
      const s = JSON.stringify(p.commands ?? []);
      return s.includes('"kind":"shop"') || s.includes('"kind":"shopProcessing"');
    })
  ) ?? null;
}

function findOtherMap(proj, mapId) {
  const ids = Object.keys(proj?.maps ?? {}).filter(id => id !== mapId && id !== 'map_blank_start');
  return ids[0] ?? Object.keys(proj?.maps ?? {}).find(id => id !== mapId) ?? null;
}

function hasBattleCommand(node) {
  if (!node || typeof node !== 'object') return false;
  if (Array.isArray(node)) return node.some(hasBattleCommand);
  if (node.kind === 'battleProcessing' || node.kind === 'battle') return true;
  return Object.values(node).some(hasBattleCommand);
}

function findBattleEvent(proj, bossHit = null) {
  let nonBossUngated = null;
  let nonBossGated = null;
  let bossFallback = null;
  for (const [mId, map] of Object.entries(proj.maps ?? {})) {
    for (const ev of map.events ?? []) {
      const isBoss = Boolean(bossHit && bossHit.mapId === mId && bossHit.event?.id === ev.id);
      const pages = ev.pages ?? [];
      const ungatedPage = pages.find(p => (p.conditions?.length ?? 0) === 0 && hasBattleCommand(p.commands));
      if (ungatedPage) {
        if (!isBoss && !nonBossUngated) nonBossUngated = { mapId: mId, event: ev, page: ungatedPage, gated: false };
        else if (isBoss && !bossFallback) bossFallback = { mapId: mId, event: ev, page: ungatedPage, gated: false };
      } else {
        const gatedPage = pages.find(p => hasBattleCommand(p.commands));
        if (gatedPage) {
          if (!isBoss && !nonBossGated) nonBossGated = { mapId: mId, event: ev, page: gatedPage, gated: true };
          else if (isBoss && !bossFallback) bossFallback = { mapId: mId, event: ev, page: gatedPage, gated: true };
        }
      }
    }
  }
  return nonBossUngated ?? nonBossGated ?? bossFallback;
}

function extractSwitchConditions(conditions) {
  const switches = [];
  const variables = [];
  const items = [];
  const walk = (node) => {
    if (!node || typeof node !== 'object') return;
    if (Array.isArray(node)) { node.forEach(walk); return; }
    if (node.kind === 'switch' && typeof node.switchId === 'string') {
      switches.push({ switchId: node.switchId, value: node.value !== false });
    } else if (node.kind === 'variable' && typeof node.variableId === 'string' && typeof node.value === 'number') {
      const val = node.op === '>' ? node.value + 1 : node.op === '<' ? node.value - 1 : node.value;
      variables.push({ variableId: node.variableId, value: val });
    } else if (node.kind === 'item' && typeof node.itemId === 'string') {
      items.push({ itemId: node.itemId, count: Math.max(1, Number(node.minCount ?? node.count ?? 1)) });
    }
    if (Array.isArray(node.conditions)) walk(node.conditions);
    if (node.condition) walk(node.condition);
  };
  walk(conditions);
  return { switches, variables, items };
}

async function driveKey(page, key, holdMs = 220, waitMs = 120) {
  await page.keyboard.down(key);
  await page.waitForTimeout(holdMs);
  await page.keyboard.up(key);
  await page.waitForTimeout(waitMs);
}

async function handleNumberInputIfOpen(page) {
  const numOpen = await page.evaluate(() => Boolean(document.querySelector('[data-testid="runtime-input-number"]'))).catch(() => false);
  if (!numOpen) return false;
  if (!stills.keypad) {
    await page.waitForTimeout(450);
    await page.screenshot({ path: resolve(outDir, 'still-5b-keypad.png') });
    stills.keypad = resolve(outDir, 'still-5b-keypad.png');
  }
  for (const digit of ['1', '2', '3']) {
    await page.keyboard.press(digit);
    await page.waitForTimeout(160);
  }
  await page.waitForTimeout(250);
  await page.keyboard.press('Enter');
  await page.waitForTimeout(450);
  return true;
}

async function drainOverlays(page, maxSteps = 10) {
  for (let d = 0; d < maxSteps; d++) {
    if (await handleNumberInputIfOpen(page)) continue;
    const state = await page.evaluate(() => ({
      dlg: Boolean(document.querySelector('.dialogue-overlay .dialogue-box, .dialogue-overlay.choices-active, .dialogue-overlay.balloon-active')),
      modal: Boolean(document.querySelector('.runtime-shop-overlay, .runtime-commerce-overlay, [data-testid="main-menu"], [data-testid="status-menu"]')),
      opening: Boolean(document.querySelector('.cinematic-sequence')),
    })).catch(() => ({ dlg: false, modal: false, opening: false }));
    if (!state.dlg && !state.modal && !state.opening) break;
    await page.keyboard.press(state.modal ? 'Escape' : 'Enter');
    await page.waitForTimeout(320);
  }
}

const errors = [];
const stills = {};
const mapListInit = Object.values(project?.maps ?? {});
const ratiosInit = mapListInit.filter(m => m?.width > 0 && m?.height > 0).map(m => m.width / m.height);
const logicalRes = project?.system?.playResolution ?? { width: 320, height: 240 };
const hasAtmosphere = mapListInit.some(m => Boolean(m?.defaultLighting?.ambient || m?.defaultLighting?.lights?.length || m?.weather || m?.tint || m?.fog));
const uploadedList = Object.values(project?.assets?.uploaded ?? {}).filter(Boolean);
const customTitleArt = Boolean(project?.system?.titleScreen?.backgroundResourceId && project?.assets?.uploaded?.[project.system.titleScreen.backgroundResourceId]);
const originalBgmIds = new Set([
  project?.system?.titleScreen?.musicResourceId,
  ...mapListInit.map(m => m?.bgm?.resourceId),
].filter(id => typeof id === 'string' && id.startsWith('original_bgm_')));
const customAudioCount = uploadedList.filter(a => a.kind === 'audio' || a.kind === 'bgm' || a.kind === 'se' || /audio/i.test(String(a?.ref?.mime ?? ''))).length + originalBgmIds.size;
const customImageCount = uploadedList.filter(a => a.kind !== 'audio' && a.kind !== 'bgm' && a.kind !== 'se' && !/audio/i.test(String(a?.ref?.mime ?? ''))).length;
const uploadedItemIcon = (project?.database?.items ?? []).some(it => typeof it?.iconResourceId === 'string' && Boolean(project?.assets?.uploaded?.[it.iconResourceId]));
const customAssetCategories = [
  customTitleArt ? 'title' : null,
  customAudioCount > 0 ? 'bgm' : null,
  uploadedList.some(a => /battle|backdrop/i.test(`${a.id ?? ''} ${a.name ?? ''} ${a.kind ?? ''}`)) ? 'battle-backdrop' : null,
  (uploadedItemIcon || uploadedList.some(a => /icon/i.test(`${a.id ?? ''} ${a.name ?? ''}`))) ? 'item-icon' : null,
  uploadedList.some(a => /opening/i.test(`${a.id ?? ''} ${a.name ?? ''}`)) ? 'opening-art' : null,
].filter(Boolean);
const gameplayTelemetry = {
  logicalResolution: `${logicalRes.width}x${logicalRes.height}`,
  isWidescreenHighRes: (logicalRes.width ?? 320) >= 480,
  hasAtmosphere,
  customAssets: {
    totalUploaded: uploadedList.length,
    customImageCount,
    customAudioCount,
    hasCustomTitleArt: customTitleArt,
    categories: customAssetCategories,
    stockOnlyPenalty: customAssetCategories.length < 2,
  },
  mapCount: mapListInit.length,
  mapDimensions: mapListInit.map(m => `${m.name ?? m.id}:${m.width}x${m.height}`),
  hasLargeMap: mapListInit.some(m => (m.width ?? 0) * (m.height ?? 0) >= 4000),
  aspectRatioSpread: ratiosInit.length >= 2 ? Math.round((Math.max(...ratiosInit) / Math.max(0.01, Math.min(...ratiosInit))) * 100) / 100 : 1,
  shopOpened: false,
  battleEntered: false,
  battleRoundsPlayed: 0,
  battleUsedSkill: false,
  partyHpStart: null,
  partyHpEnd: null,
  partyHpLossPct: 0,
  enemyHpStart: null,
  enemyHpEnd: null,
  enemyHpLossPct: 0,
  combatTensionVerdict: 'no-battle',
  bossEventDetected: false,
  bossCaptured: false,
  endingCaptured: false,
  servedPayloadMb: Math.round((servedProjectBytes.length / (1024 * 1024)) * 100) / 100,
  prunedTilesets: `${keptTilesets}/${totalTilesets}`,
};
let rawVideoPath = null;
let bootMs = null;
const bootStart = Date.now();

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: rawDir, size: { width: 1280, height: 720 } },
  });
  const page = await context.newPage();
  page.on('pageerror', e => errors.push(`pageerror: ${e.message}`));
  page.on('console', m => { if (m.type() === 'error') errors.push(`console.error: ${m.text()}`); });

  await page.addInitScript(b => { localStorage.clear(); window.__OPENRPG_BOOT__ = b; }, boot);
  await page.goto(`${baseUrl}/player.html`, { waitUntil: 'domcontentloaded', timeout: 120000 });
  for (let w = 0; w < 40; w++) {
    const ready = await page.evaluate(() => {
      const hasTitle = Boolean(document.querySelector('.title-screen, [data-testid="title-screen"], .title-menu'));
      const st = window.__oprnDebug?.readState?.();
      return hasTitle || Boolean(st?.currentMapId);
    }).catch(() => false);
    if (ready) { bootMs = Date.now() - bootStart; break; }
    await page.waitForTimeout(400);
  }
  await page.waitForTimeout(1100);
  await page.screenshot({ path: resolve(outDir, 'still-1-title.png') });
  stills.title = resolve(outDir, 'still-1-title.png');

  // New Game -> Opening -> Capture Opening still & watch full opening beats before advancing
  await page.keyboard.press('Enter');
  await page.waitForTimeout(1600);
  await page.screenshot({ path: resolve(outDir, 'still-1b-opening.png') });
  stills.opening = resolve(outDir, 'still-1b-opening.png');
  await page.waitForTimeout(1400);
  for (let i = 0; i < 24; i++) {
    const state = await page.evaluate(() => {
      const st = window.__oprnDebug?.readState?.();
      const opening = Boolean(document.querySelector('.cinematic-sequence'));
      const dlg = Boolean(document.querySelector('.dialogue-overlay .dialogue-box, .dialogue-overlay.choices-active, .dialogue-overlay.balloon-active'));
      const cutHint = Boolean(document.querySelector('[data-testid="cutscene-skip-hint"]:not([hidden])'));
      return { free: Boolean(st?.currentMapId) && !opening && !dlg && !cutHint, cutHint, dlg, opening };
    }).catch(() => ({ free: false, cutHint: false, dlg: false, opening: false }));
    if (state.free) break;
    if (state.opening && i < 6) {
      // Let staged opening animation / camera / beats play naturally so VQA can judge real opening direction!
      await page.waitForTimeout(1100);
      continue;
    }
    if (state.cutHint && !state.dlg && !state.opening && i >= 12) {
      // Wait/pan cutscene still running without dialogue — double-Escape skips cleanly to cutscene_end
      await page.keyboard.press('Escape');
      await page.waitForTimeout(180);
      await page.keyboard.press('Escape');
      await page.waitForTimeout(600);
    } else {
      await page.keyboard.press('Enter');
      await page.waitForTimeout(900);
    }
  }
  await page.waitForTimeout(1200);
  await page.screenshot({ path: resolve(outDir, 'still-2-field-map1.png') });
  stills.map1Field = resolve(outDir, 'still-2-field-map1.png');

  // Walk in 3 directions to capture movement, animation, camera, and lighting in video
  await driveKey(page, 'ArrowDown', 240, 120);
  await driveKey(page, 'ArrowRight', 240, 120);
  await driveKey(page, 'ArrowLeft', 240, 120);

  // Talk to primary NPC on Map 1
  const map1Id = project.startMapId;
  const npc1 = findPrimaryNpc(project, map1Id);
  if (npc1) {
    await page.evaluate(({ mapId, x, y, eventId }) => {
      const dbg = window.__oprnDebug;
      if (dbg?.teleport) try { dbg.teleport(mapId, x, y); } catch {}
      if (dbg?.runEvent) try { dbg.runEvent(eventId); } catch {}
    }, { mapId: map1Id, x: npc1.x, y: npc1.y + 1, eventId: npc1.id }).catch(() => {});
    await page.waitForTimeout(1500);
    await page.screenshot({ path: resolve(outDir, 'still-3-dialogue-map1.png') });
    stills.map1Dialogue = resolve(outDir, 'still-3-dialogue-map1.png');
    for (let k = 0; k < 4; k++) {
      await page.keyboard.press('Enter');
      await page.waitForTimeout(1000);
      const shopNow = await page.evaluate(() => Boolean(document.querySelector('.runtime-shop-overlay, .runtime-commerce-overlay'))).catch(() => false);
      if (shopNow) {
        gameplayTelemetry.shopOpened = true;
        if (!stills.shop) {
          await page.screenshot({ path: resolve(outDir, 'still-3b-shop.png') });
          stills.shop = resolve(outDir, 'still-3b-shop.png');
        }
      }
    }
  }

  // If Map 1 has a Shop NPC that wasn't already triggered by npc1, open it cleanly so Shop UI is verified on video!
  if (!gameplayTelemetry.shopOpened) {
    const shopEv = findShopEvent(project, map1Id);
    if (shopEv && (!npc1 || shopEv.id !== npc1.id)) {
      await drainOverlays(page, 6);
      const map1 = project.maps[map1Id];
      await page.evaluate(({ mapId, x, y, eventId }) => {
        const dbg = window.__oprnDebug;
        if (dbg?.teleport) try { dbg.teleport(mapId, x, y); } catch {}
        if (dbg?.runEvent) try { dbg.runEvent(eventId); } catch {}
      }, { mapId: map1Id, x: shopEv.x, y: Math.min((map1?.height ?? 14) - 2, shopEv.y + 1), eventId: shopEv.id }).catch(() => {});
      for (let k = 0; k < 6; k++) {
        await page.waitForTimeout(850);
        const shopNow = await page.evaluate(() => Boolean(document.querySelector('.runtime-shop-overlay, .runtime-commerce-overlay'))).catch(() => false);
        if (shopNow) {
          gameplayTelemetry.shopOpened = true;
          await page.waitForTimeout(600);
          await page.screenshot({ path: resolve(outDir, 'still-3b-shop.png') });
          stills.shop = resolve(outDir, 'still-3b-shop.png');
          await page.keyboard.press('Escape');
          await page.waitForTimeout(450);
          break;
        }
        await page.keyboard.press('Enter');
      }
    }
  }

  // Visit Map 2 -> Field -> ESC Menu -> NPC Dialogue
  const map2Id = findOtherMap(project, map1Id);
  if (map2Id) {
    await drainOverlays(page, 10);
    const map2 = project.maps[map2Id];
    const npc2 = findPrimaryNpc(project, map2Id);
    const tx = npc2 ? npc2.x : Math.floor((map2?.width ?? 20) / 2);
    const ty = npc2 ? Math.min((map2?.height ?? 14) - 2, npc2.y + 1) : Math.floor((map2?.height ?? 14) / 2);
    await page.evaluate(({ mapId, x, y }) => {
      const dbg = window.__oprnDebug;
      if (dbg?.teleport) try { dbg.teleport(mapId, x, y); } catch {}
    }, { mapId: map2Id, x: tx, y: ty }).catch(() => {});
    await page.waitForTimeout(1400);
    await page.screenshot({ path: resolve(outDir, 'still-4-field-map2.png') });
    stills.map2Field = resolve(outDir, 'still-4-field-map2.png');

    // ESC party menu cleanly before Map 2 dialogue/battle
    const inBattleNow = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
    if (!inBattleNow) {
      await page.keyboard.press('Escape');
      await page.waitForTimeout(900);
      const menuOpen = await page.evaluate(() => Boolean(document.querySelector('[data-testid="main-menu"], [data-testid="status-menu"]'))).catch(() => false);
      if (menuOpen) {
        await page.screenshot({ path: resolve(outDir, 'still-7-menu.png') });
        stills.menu = resolve(outDir, 'still-7-menu.png');
        await page.keyboard.press('Escape');
        await page.waitForTimeout(500);
      }
    }

    if (npc2) {
      await page.evaluate((eventId) => {
        const dbg = window.__oprnDebug;
        if (dbg?.runEvent) try { dbg.runEvent(eventId); } catch {}
      }, npc2.id).catch(() => {});
      await page.waitForTimeout(1400);
      await page.screenshot({ path: resolve(outDir, 'still-5-dialogue-map2.png') });
      stills.map2Dialogue = resolve(outDir, 'still-5-dialogue-map2.png');
      for (let k = 0; k < 4; k++) {
        if (await handleNumberInputIfOpen(page)) continue;
        await page.keyboard.press('Enter');
        await page.waitForTimeout(1000);
      }
    }
  }

  // Live Battle Capture (automatically unlocks switch/variable-gated battle pages in QA session if needed)
  await drainOverlays(page, 10);
  const inBattleAlready = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
  if (!inBattleAlready && !stills.menu) {
    await page.keyboard.press('Escape');
    await page.waitForTimeout(900);
    const menuOpen = await page.evaluate(() => Boolean(document.querySelector('[data-testid="main-menu"], [data-testid="status-menu"]'))).catch(() => false);
    if (menuOpen) {
      await page.screenshot({ path: resolve(outDir, 'still-7-menu.png') });
      stills.menu = resolve(outDir, 'still-7-menu.png');
      await page.keyboard.press('Escape');
      await page.waitForTimeout(500);
    }
  }
  const readBattleHudStats = async () => page.evaluate(() => {
    const scene = document.querySelector('[data-testid="battle-scene"]');
    if (!scene) return null;
    const parseFraction = (txt) => {
      const m = String(txt || '').match(/(\d+)\s*\/\s*(\d+)/);
      return m ? { cur: Number(m[1]), max: Number(m[2]) } : null;
    };
    let enemyCur = 0, enemyMax = 0;
    for (const el of scene.querySelectorAll('[data-testid^="battle-enemy-hp-"]')) {
      const f = parseFraction(el.textContent);
      if (f) { enemyCur += f.cur; enemyMax += f.max; }
    }
    let partyCur = 0, partyMax = 0;
    const partyRows = scene.querySelectorAll('.battle-party-row, [data-testid^="battle-party-member-"], [data-testid^="battle-actor-"]');
    for (const row of partyRows) {
      const txt = row.textContent || '';
      const m = txt.match(/HP\s*(\d+)\s*\/\s*(\d+)/i);
      if (m) { partyCur += Number(m[1]); partyMax += Number(m[2]); }
    }
    if (partyMax === 0) {
      const allText = scene.textContent || '';
      for (const m of allText.matchAll(/HP\s*(\d+)\s*\/\s*(\d+)/gi)) {
        partyCur += Number(m[1]); partyMax += Number(m[2]);
      }
    }
    return { enemyCur, enemyMax, partyCur, partyMax };
  }).catch(() => null);

  const findEndingIdInNode = (node) => {
    if (!node || typeof node !== 'object') return null;
    if (Array.isArray(node)) {
      for (const item of node) { const r = findEndingIdInNode(item); if (r) return r; }
      return null;
    }
    if (node.kind === 'triggerEnding' && typeof node.endingId === 'string') return node.endingId;
    for (const v of Object.values(node)) { const r = findEndingIdInNode(v); if (r) return r; }
    return null;
  };
  const findBossEndingEvent = (proj) => {
    for (const [mapId, map] of Object.entries(proj?.maps ?? {})) {
      for (const ev of map?.events ?? []) {
        const pages = ev.pages ?? [];
        const endingPage = pages.find(p => {
          const s = JSON.stringify(p.commands ?? []);
          return s.includes('"triggerEnding"') || s.includes('"ending"');
        });
        if (endingPage) {
          return { mapId, event: ev, page: endingPage, endingId: findEndingIdInNode(endingPage.commands) };
        }
      }
    }
    return null;
  };
  const bossHit = findBossEndingEvent(project);
  gameplayTelemetry.bossEventDetected = Boolean(bossHit);

  const battleHit = findBattleEvent(project, bossHit);
  const playBattleTurn = async () => {
    await page.waitForTimeout(900);
    gameplayTelemetry.battleEntered = true;
    await page.screenshot({ path: resolve(outDir, 'still-6-battle.png') });
    stills.battle = resolve(outDir, 'still-6-battle.png');
    const startStats = await readBattleHudStats();
    if (startStats) {
      gameplayTelemetry.partyHpStart = startStats.partyCur;
      gameplayTelemetry.enemyHpStart = startStats.enemyCur;
    }
    // Play up to 3 full combat rounds (normal attack + skill command attempt) so real damage exchange,
    // enemy counterattack, HP drain, and combat tension are captured in the MP4 and telemetry!
    for (let round = 1; round <= 3; round++) {
      const stillIn = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
      if (!stillIn) break;
      gameplayTelemetry.battleRoundsPlayed = round;
      for (let k = 0; k < 10; k++) {
        const state = await page.evaluate(() => {
          const scene = document.querySelector('[data-testid="battle-scene"]');
          if (!scene) return 'ended';
          const step = scene.getAttribute('data-battle-director-step') || '';
          const menuVisible = Boolean(scene.querySelector('.battle-command-menu:not([hidden]) button, .battle-target-list:not([hidden]) button'));
          if (step === 'command' || step === 'target' || menuVisible) return 'input';
          return 'acting';
        }).catch(() => 'ended');
        if (state === 'ended') break;
        if (state === 'acting' && k >= 2) break;
        if (round === 2 && k === 0) {
          // Try Skill submenu on round 2 to verify tactical skill usability
          const clickedSkill = await page.evaluate(() => {
            const btns = [...document.querySelectorAll('[data-testid="battle-scene"] button')];
            const skillBtn = btns.find(b => /스킬|기술|마법|Skill|Magic/i.test(b.textContent || '') && !b.disabled);
            if (skillBtn) { skillBtn.click(); return true; }
            return false;
          }).catch(() => false);
          if (clickedSkill) {
            gameplayTelemetry.battleUsedSkill = true;
            await page.waitForTimeout(450);
          }
        }
        await page.keyboard.press('Enter');
        await page.waitForTimeout(500);
      }
      await page.waitForTimeout(1600);
      if (round === 1) {
        const inB = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
        if (inB) {
          await page.screenshot({ path: resolve(outDir, 'still-6b-battle-action.png') });
          stills.battleAction = resolve(outDir, 'still-6b-battle-action.png');
        }
      }
      await page.waitForTimeout(1400);
    }
    const endStats = await readBattleHudStats();
    if (startStats && endStats) {
      gameplayTelemetry.partyHpEnd = endStats.partyCur;
      gameplayTelemetry.enemyHpEnd = endStats.enemyCur;
      if (startStats.partyMax > 0) {
        gameplayTelemetry.partyHpLossPct = Math.round(((startStats.partyCur - endStats.partyCur) / startStats.partyMax) * 1000) / 10;
      }
      if (startStats.enemyMax > 0) {
        gameplayTelemetry.enemyHpLossPct = Math.round(((startStats.enemyCur - endStats.enemyCur) / startStats.enemyMax) * 1000) / 10;
      }
      gameplayTelemetry.combatTensionVerdict =
        gameplayTelemetry.partyHpLossPct < 5 ? 'brainless-stomp'
        : gameplayTelemetry.partyHpLossPct <= 70 ? 'balanced-tension'
        : 'deadly-spike';
    }
  };

  if (inBattleAlready) {
    await playBattleTurn();
  } else if (battleHit) {
    const bMap = project.maps[battleHit.mapId];
    const bx = battleHit.event.x;
    const by = Math.min((bMap?.height ?? 14) - 2, battleHit.event.y + 1);
    const unlock = unlockBattle && battleHit.gated ? extractSwitchConditions(battleHit.page?.conditions) : { switches: [], variables: [], items: [] };
    await page.evaluate(({ mapId, x, y, eventId, unlock }) => {
      const dbg = window.__oprnDebug;
      for (const s of unlock.switches) { try { dbg?.setSwitch?.(s.switchId, s.value); } catch {} }
      for (const v of unlock.variables) { try { dbg?.setVariable?.(v.variableId, v.value); } catch {} }
      for (const it of unlock.items ?? []) { try { dbg?.giveItem?.(it.itemId, it.count); } catch {} }
      if (dbg?.teleport) try { dbg.teleport(mapId, x, y); } catch {}
      if (dbg?.runEvent) try { dbg.runEvent(eventId); } catch {}
    }, { mapId: battleHit.mapId, x: bx, y: by, eventId: battleHit.event.id, unlock }).catch(() => {});
    for (let step = 0; step < 18; step++) {
      await page.waitForTimeout(750);
      const battleOn = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
      if (battleOn) {
        await playBattleTurn();
        break;
      }
      if (await handleNumberInputIfOpen(page)) continue;
      await page.keyboard.press('Enter');
    }
  }

  // Boss Confrontation + Boss Combat + Ending Screen Verification inside full.mp4
  if (bossHit) {
    // If still in field battle, try to finish/escape cleanly or teleport straight to the Boss Chamber
    await drainOverlays(page, 6);
    const bossIsDifferent = !battleHit || battleHit.event.id !== bossHit.event.id || battleHit.mapId !== bossHit.mapId;
    const bossUnlock = extractSwitchConditions(bossHit.page?.conditions);
    const bossMap = project.maps[bossHit.mapId];
    const btx = bossHit.event.x;
    const bty = Math.min((bossMap?.height ?? 14) - 2, bossHit.event.y + 1);
    if (bossIsDifferent) {
      await page.evaluate(({ mapId, x, y, eventId, unlock }) => {
        const dbg = window.__oprnDebug;
        try { dbg?.heal?.(); } catch {}
        for (const s of unlock.switches) { try { dbg?.setSwitch?.(s.switchId, s.value); } catch {} }
        for (const v of unlock.variables) { try { dbg?.setVariable?.(v.variableId, v.value); } catch {} }
        for (const it of unlock.items ?? []) { try { dbg?.giveItem?.(it.itemId, it.count); } catch {} }
        if (dbg?.teleport) try { dbg.teleport(mapId, x, y); } catch {}
        if (dbg?.runEvent) try { dbg.runEvent(eventId); } catch {}
      }, { mapId: bossHit.mapId, x: btx, y: bty, eventId: bossHit.event.id, unlock: bossUnlock }).catch(() => {});
      await page.waitForTimeout(1400);
      for (let step = 0; step < 14; step++) {
        const uiState = await page.evaluate(() => ({
          battle: Boolean(document.querySelector('[data-testid="battle-scene"]')),
          ending: Boolean(document.querySelector('.ending-overlay, [data-testid="ending-screen"], .rm-ending-screen')),
        })).catch(() => ({ battle: false, ending: false }));
        if (uiState.ending) {
          await page.waitForTimeout(1200);
          await page.screenshot({ path: resolve(outDir, 'still-9-ending.png') });
          stills.ending = resolve(outDir, 'still-9-ending.png');
          gameplayTelemetry.endingCaptured = true;
          break;
        }
        if (uiState.battle) {
          await page.waitForTimeout(900);
          await page.screenshot({ path: resolve(outDir, 'still-8-boss.png') });
          stills.boss = resolve(outDir, 'still-8-boss.png');
          gameplayTelemetry.bossCaptured = true;
          // Play 2 quick turns of Boss Combat so boss sprite, skills, & threat are captured on MP4
          for (let r = 0; r < 2; r++) {
            const stillIn = await page.evaluate(() => Boolean(document.querySelector('[data-testid="battle-scene"]'))).catch(() => false);
            if (!stillIn) break;
            for (let k = 0; k < 6; k++) {
              await page.keyboard.press('Enter');
              await page.waitForTimeout(420);
            }
            await page.waitForTimeout(1500);
          }
          break;
        }
        if (step === 0) {
          await page.screenshot({ path: resolve(outDir, 'still-8-boss.png') });
          stills.boss = resolve(outDir, 'still-8-boss.png');
          gameplayTelemetry.bossCaptured = true;
        }
        if (await handleNumberInputIfOpen(page)) continue;
        await page.keyboard.press('Enter');
        await page.waitForTimeout(750);
      }
    } else {
      gameplayTelemetry.bossCaptured = Boolean(stills.battle);
    }

    // Verify the actual authored Ending Screen in video if Boss Battle didn't already end in 2 QA turns
    if (!gameplayTelemetry.endingCaptured) {
      const shown = await page.evaluate((endingId) => {
        const dbg = window.__oprnDebug;
        return Boolean(dbg?.showEnding?.(endingId ?? undefined));
      }, bossHit.endingId ?? project?.endings?.[0]?.id ?? null).catch(() => false);
      if (shown) {
        await page.waitForTimeout(2200);
        await page.screenshot({ path: resolve(outDir, 'still-9-ending.png') });
        stills.ending = resolve(outDir, 'still-9-ending.png');
        gameplayTelemetry.endingCaptured = true;
      }
    }
  }

  await page.waitForTimeout(700);
  const vid = page.video();
  await context.close();
  rawVideoPath = await vid?.path();
} finally {
  await browser.close();
  front.close();
  await inner.close();
}

if (!rawVideoPath || !existsSync(rawVideoPath)) throw Error('Playwright video file not created');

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
  let stripPng = null;
  if (keepStrips) {
    stripPng = resolve(outDir, `strip-${tag}.png`);
    const frames = Math.min(10, Math.max(2, end - start));
    const cols = Math.min(5, frames);
    const rows = Math.ceil(frames / cols);
    execFileSync('ffmpeg', [
      '-y', '-i', clipMp4,
      '-vf', `fps=1,scale=320:-1:flags=neighbor,tile=${cols}x${rows}`,
      '-frames:v', '1',
      stripPng,
    ], { stdio: 'ignore' });
  }
  clips.push({
    index: idx,
    tag,
    startSec: start,
    endSec: end,
    mp4: clipMp4,
    bytes: statSync(clipMp4).size,
    sha256: sha256File(clipMp4),
    ...(stripPng ? { stripPng } : {}),
  });
}

rmSync(rawDir, { recursive: true, force: true });

const manifest = {
  schema: 'video-vqa-manifest/1',
  recordedAt: new Date().toISOString(),
  projectDir,
  livePath,
  liveSha256: sha256File(livePath),
  bootMs,
  fullMp4,
  fullMp4Sha256: sha256File(fullMp4),
  totalSec,
  segmentSec,
  clipCount: clips.length,
  clips,
  stills,
  gameplayTelemetry,
  errors,
};
const manifestJson = JSON.stringify(manifest, null, 2);
writeFileSync(resolve(outDir, 'video-manifest.json'), manifestJson);
writeFileSync(resolve(outDir, 'manifest.json'), manifestJson);
console.log(manifestJson);
