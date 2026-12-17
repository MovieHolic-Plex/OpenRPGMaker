// Multi-turn whole-game session driver for the editor assistant.
//
// Why: genre-run allows one original prompt plus at most two repairs per case. Building a whole game
// takes many follow-up requests, the way a non-expert user would type them. This driver keeps ONE
// owned project host and ONE editor page alive, and feeds the real `ai-input` box one request at a
// time from an inbox folder. The operator (outer agent) only types requests or clicks the assistant's
// own question cards. It never calls editor tools or edits content.
//
// Usage:
//   node src/harnesses/assistant-capability/node/wholeGameSession.mjs --project-dir <dir> --out <session dir> [--v2] [--turn-timeout-ms N] [--store-url <store> [--store-ask-first]]
//     [--ai-config <json>] [--snapshots] [--no-live] [--host-log] [--deadline-ms <epoch>]   (실행 중 상한은 <out>/deadline 파일로도 준다)
// Control files (written by the operator into <out>/inbox/, processed in name order):
//   NNN.txt    -> a natural-language request typed into ai-input and sent
//   NNN.click  -> one data-testid (first line) of a visible assistant card button to click
//   NNN.reload -> save, close the browser context, reopen a fresh context and record persistence
//   NNN.stop   -> save, reload-check, write live.json and exit
// Output per step: <out>/turns/NNN.json (+ NNN.png), <out>/state.json, <out>/transcript.md.
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync, appendFileSync, renameSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { isDeepStrictEqual } from 'node:util';
import { spawnSync } from 'node:child_process';
import { firefox } from 'playwright';
import { stored, writeRuntimeProject, newEditor, startHost, assistantReports } from './editorDriver.mjs';
import { readOAuthClientsFromPiAi } from '../../../../scripts/lib/oauthClients.mjs';
import { installStoreBridge } from './storeBridgeShim.mjs';

// Same environment repair as genre-run: the host bundle in /tmp cannot locate pi-ai itself.
{
  const clients = readOAuthClientsFromPiAi();
  for (const [key, value] of [['OPRN_ANTIGRAVITY_CLIENT_ID', clients.antigravityClientId],
    ['OPRN_ANTIGRAVITY_CLIENT_SECRET', clients.antigravityClientSecret], ['OPRN_CODEX_CLIENT_ID', clients.codexClientId]]) {
    if (value && !process.env[key]) process.env[key] = value;
  }
}

const argv = process.argv.slice(2);
const option = name => { const i = argv.indexOf(`--${name}`); return i >= 0 ? argv[i + 1] : undefined; };
const projectDir = resolve(option('project-dir') ?? '');
const out = resolve(option('out') ?? '');
if (!option('project-dir') || !option('out')) throw Error('wholeGameSession --project-dir <dir> --out <session dir> [--v2]');
const useV2 = argv.includes('--v2');
// --store-url <스토어>: 브라우저 편집기에 읽기 전용 스토어 다리를 붙인다(storeBridgeShim.mjs). --store-ask-first: 「넣기 전에 먼저 묻기」를 켠 사용자(기본은 조수가 묻지 않고 넣고 「넣었어요 (바꾸기)」 쪽지를 띄운다).
const storeUrl = option('store-url');
const storeAutoInstall = !argv.includes('--store-ask-first');
// --engine claude:claude-opus-5-5:medium → 조수 엔진을 로컬 CLI 로(제품 설정 「조수 엔진」 칸과 같은 저장값, src/ai/localCliEngine.ts). 비우면 제품 기본(2026-11-16 부터 Claude 계정의 Opus 5.5 medium — 그 전에는 Google 계정의 Argon).
const engineSpec = option('engine');
const assistantEngine = engineSpec ? (() => { const [cli, model, effort] = engineSpec.split(':'); return { kind: 'local-cli', cli, ...(model ? { routineModel: model, deepModel: model } : {}), effort: effort || 'medium' }; })() : undefined;
// --ai-config <json file>: AI 설정 칸(oprn:ai-config)을 이 값으로 시작한다 — 예: 모든 역할을 사용자 지정(OpenAI 호환) 엔드포인트의 한 모델로 고정.
// 없으면 제품 기본(2026-11-16 부터 Claude 계정의 Opus 5.5 medium — 그 전에는 계정 Argon). 이 줄이 빠지면 스위트의 모델별 비교가 전부 기본 모델로 조용히 돈다(2026-10-28 실측).
const aiConfigOverride = option('ai-config') ? JSON.parse(readFileSync(resolve(option('ai-config')), 'utf8')) : {};
const turnTimeoutMs = Number(option('turn-timeout-ms') ?? 45 * 60_000);
// --deadline-ms <epoch ms>: 판 전체 상한(시험 묶음용). 그 시각을 넘기면 도는 턴을 턴 상한처럼 끊고(abort) 기록한다.
const deadlineMs = Number(option('deadline-ms') ?? 0);
// <out>/deadline (epoch ms 한 줄): 실행 중에 정하는 상한 — 요청을 보낸 시각부터 재는 묶음(작은 일 10분)이 쓴다. --deadline-ms 와 같이 끊는다.
const fileDeadlineMs = () => { try { return Number(readFileSync(resolve(out, 'deadline'), 'utf8').trim()) || 0; } catch { return 0; } };
const pastDeadline = () => { const limit = deadlineMs || fileDeadlineMs(); return limit > 0 && Date.now() > limit; };
const sleep = ms => new Promise(done => setTimeout(done, ms));
const json = (file, data) => writeFileSync(file, JSON.stringify(data, null, 2));
for (const sub of ['inbox', 'done', 'turns']) mkdirSync(resolve(out, sub), { recursive: true });
const transcript = resolve(out, 'transcript.md');
if (!existsSync(transcript)) writeFileSync(transcript, `# Whole-game session transcript\n\nproject: ${projectDir}\nassistant: ${useV2 ? 'v2 (localStorage oprn:assistant-v2=1)' : 'v1 (product default)'}${engineSpec ? ` · engine ${engineSpec}` : ''}\n\n`);
const log = text => appendFileSync(transcript, text + '\n');

// Cards that need a user answer. Their text is dumped so the operator can decide like a user.
// Only these hold the turn. Object-generation / store cards stay on screen without blocking, so they are
// reported (INFO_SELECTOR) but never treated as awaiting an answer.
const CARD_SELECTOR = ['ai-decision-prompt', 'ai-tileset-change-card', 'ai-creation-choice', 'ai-pending-review', 'ai-store-music-card']
  .map(id => `[data-testid="${id}"]`).join(',');
const INFO_SELECTOR = ['ai-objectgen-card', 'ai-store-missing-card', 'ai-store-music-note'].map(id => `[data-testid="${id}"]`).join(',');

let state = { phase: 'startup', startedAt: new Date().toISOString(), turns: 0 };
const writeState = extra => { state = { ...state, ...extra, updatedAt: new Date().toISOString() }; json(resolve(out, 'state.json'), state); };
writeState({});

// --host-log: 호스트·워커의 표준출력을 <out>/host.log(0600)에 남긴다(진단용). 제공자 오류 글에 자격 정보가 섞일 수 있으니 이 파일은 저장소·공개 증거에 넣지 않는다.
if (argv.includes('--host-log') && !process.env.HARNESS_HOST_LOG) process.env.HARNESS_HOST_LOG = resolve(out, 'host.log');
const host = await startHost(projectDir, dirname(projectDir));
const browser = await firefox.launch({ firefoxUserPrefs: { 'network.notify.changed': false, 'network.notify.IPv6': false,
  'network.captive-portal-service.enabled': false, 'network.connectivity-service.enabled': false } });
const requests = [], pageErrors = [];
let editor, page;
async function open() {
  editor = await newEditor(browser, host.url, projectDir, { ...aiConfigOverride, ...(assistantEngine ? { assistantEngine } : {}) }, { async onPage(p) {
    p.on('pageerror', error => pageErrors.push({ at: new Date().toISOString(), message: error.message.slice(0, 500) }));
    if (storeUrl) await installStoreBridge(p, storeUrl, { autoInstall: storeAutoInstall });
    // --ai-config 로 고른 모델은 실측의 고정값이다 — 자동 연결 고르기(aiAutoProvider: 한도·우선순위로 길을 바꿈)가 덮지 않게 고정(pin)으로도 적는다.
    // 2026-11-23 mvp-first-start: Claude Sonnet 고정 실측이 ChatGPT(gpt-6.2-sol)로 바뀌어 한도 오류로 끝났다.
    const pinEngine = assistantEngine ?? aiConfigOverride.assistantEngine;
    const pin = pinEngine?.kind === 'local-cli' ? `local-cli:${pinEngine.cli}` : (option('ai-config') && typeof aiConfigOverride.providerId === 'string' ? aiConfigOverride.providerId.replace(/^oh-my-pi:/u, '') : null);
    await p.addInitScript(([v2, pinned]) => {
      localStorage.setItem('oprn:editor-welcome-dismissed', '1');
      localStorage.setItem('oprn:assistant-v2', v2 ? '1' : '0');
      if (pinned) localStorage.setItem('oprn:ai-provider-pin', pinned);
    }, [useV2, pin]);
    p.on('request', request => {
      if (request.method() !== 'POST' || !/\/v1\/(agent\/run|chat\/completions)/.test(request.url())) return;
      try {
        const raw = request.postDataBuffer();
        const body = JSON.parse(raw?.[0] === 31 ? gunzipSync(raw) : raw);
        requests.push({ endpoint: new URL(request.url()).pathname, model: body.model, provider: body.provider ?? request.headers()['x-oprn-provider'],
          assistantVersion: body.assistantVersion, runId: body.runId, at: new Date().toISOString() });
      } catch { requests.push({ endpoint: new URL(request.url()).pathname, observationError: true }); }
    });
  } });
  page = editor.page;
}
async function save() {
  // 첫 MVP 뒤 편집기가 «초안 한 장»(draft-overview, 덮개)이나 그림 생성 미연결 안내 모달(ai-gate-modal)을 띄우면
  // 저장 버튼 클릭을 가로채 120초 시간 초과가 난다 — 닫고 저장을 진행한다.
  const overview = page.getByTestId('draft-overview-close');
  if (await overview.isVisible().catch(() => false)) await overview.click().catch(() => {});
  const gateModal = page.getByTestId('ai-gate-modal');
  if (await gateModal.isVisible().catch(() => false)) {
    const confirmBtn = gateModal.locator('button.primary, button:has-text("확인")').first();
    if (await confirmBtn.isVisible().catch(() => false)) await confirmBtn.click().catch(() => {});
    else await page.keyboard.press('Escape').catch(() => {});
    await page.waitForTimeout(250);
  }
  await page.getByTestId('toolbar-save').click();
  await page.waitForFunction(() => ['idle', 'saved', 'error', 'unsaved-session'].includes(
    document.querySelector('[data-testid="toolbar-save"]')?.dataset.autosaveKind), null, { timeout: 180000 });
  return page.getByTestId('toolbar-save').getAttribute('data-autosave-kind');
}
const busy = () => page.evaluate(() => Boolean(window.__oprnAiBridge?.status().turnBusy)).catch(() => true);
// 편집기 탭 → 호스트의 열린 TCP 연결 수(리눅스 ss; 없으면 null). 브라우저는 호스트 하나에 6개까지만 연다 — 여섯이 모두 쓰이는 중이면 다음 저장·적용
// 응답이 줄을 서서 턴이 말없이 멈춘다(2026-11-11: 이어 받기마다 스트림 연결이 하나씩 남던 턴 1 멈춤). 턴 기록·state.json 에 남겨 멈춤을 계측 없이 읽는다.
// 쉬는 keep-alive 연결도 세므로(페이지를 막 읽은 뒤에는 6이 흔하다) 판정은 streams.live 로 하고, 이 수는 «2분 넘게 조용한데 6» 일 때만 증거다.
const hostPort = () => new URL(host.url).port;
function hostSockets() {
  try {
    const result = spawnSync('ss', ['-Htn', 'state', 'established', `( dport = :${hostPort()} )`], { encoding: 'utf8', timeout: 2000 });
    return result.status === 0 ? result.stdout.split('\n').filter(line => line.trim()).length : null;
  } catch { return null; }
}
let socketPeak = null;
const sampleSockets = () => { const n = hostSockets(); if (n !== null) socketPeak = Math.max(socketPeak ?? 0, n); return n; };
// 실행 스트림 수: 열림(POST + 이어 받기) · 이어 받기 · 이어 받기에 밀려 끊긴 앞 가지 · 닫힘 · 오류 · 아직 읽고 있는 것(live).
// live 는 실행 하나에 1이어야 한다(턴이 끝나면 0). 이어 받을 때마다 늘면 앞 스트림이 연결을 쥔 채 남는 것이다 — 5면 호스트당 연결 상한에 닿는다.
function streamCounts(events) {
  const agent = events.filter(e => e.type === 'stream_open' && e.endpoint === 'agent');
  const count = type => events.filter(e => e.type === type).length;
  const chat = events.filter(e => e.type === 'stream_open' && e.endpoint === 'chat').length;
  const open = agent.length, superseded = count('stream_superseded'), closed = Math.max(0, count('stream_closed') - chat), errors = count('stream_error');
  return { open, resumes: agent.filter(e => e.resume).length, superseded, closed, errors, live: Math.max(0, open - superseded - closed - errors) };
}
let livePeak = 0;
async function cards(selector = CARD_SELECTOR) {
  return page.evaluate(selector => [...document.querySelectorAll(selector)].filter(node => node.offsetParent !== null).map(node => ({
    testid: node.dataset.testid, text: node.innerText.slice(0, 1500),
    buttons: [...node.querySelectorAll('button')].filter(b => !b.disabled).map(b => ({ testid: b.dataset.testid ?? null, text: b.innerText.trim().slice(0, 80) })),
  })), selector).catch(() => []);
}
async function waitSettle(mark, startedAt, graceMs = 20000) {
  // A turn is over when every agent stream (including delegated Lead workers) closed and the bridge is idle, or a card waits for an answer.
  for (;;) {
    if (Date.now() - startedAt > turnTimeoutMs || pastDeadline()) return 'timeout';
    const value = await page.evaluate(m => ({
      events: (window.__capEvents ?? []).slice(m),
      busy: Boolean(window.__oprnAiBridge?.status().turnBusy),
      activeWorkers: [...document.querySelectorAll('[data-testid="ai-lead-worker-card"]')].filter(n => n.dataset.state === 'waiting' || n.dataset.state === 'queued' || n.dataset.state === 'running').length,
    }), mark).catch(() => null);
    if (value) {
      const streams = streamCounts(value.events);
      livePeak = Math.max(livePeak, streams.live);
      const closed = value.events.some(e => ['stream_closed', 'error', 'stream_error'].includes(e.type));
      const working = value.busy || value.activeWorkers > 0 || streams.live > 0;
      if (!working && (closed || Date.now() - startedAt > graceMs)) return 'settled';
      // 답한 카드(단추가 모두 꺼진 카드)는 남아 있어도 기다리는 질문이 아니다 — 그 답의 후속 턴이 도는 중일 수 있다.
      const open = async () => (await cards()).filter(card => card.buttons.length > 0).length;
      if (await open() && working) {
        // A pending question card holds the turn. Give the operator the decision.
        await sleep(5000);
        const stillWorking = await page.evaluate(() => Boolean(window.__oprnAiBridge?.status().turnBusy) || [...document.querySelectorAll('[data-testid="ai-lead-worker-card"]')].some(n => n.dataset.state === 'waiting' || n.dataset.state === 'queued' || n.dataset.state === 'running')).catch(() => true);
        if (await open() && stillWorking) return 'awaiting-answer';
      }
      writeState({ phase: 'turn', elapsedMs: Date.now() - startedAt, events: value.events.length, activeWorkers: value.activeWorkers,
        lastTool: value.events.filter(e => e.type === 'tool_start').at(-1)?.name ?? null, streams, hostSockets: sampleSockets() });
    }
    await sleep(3000);
  }
}
async function persistenceCheck(tag) {
  const kind = await save();
  const applied = stored(projectDir);
  await editor.context.close();
  await open();
  const reloaded = stored(projectDir), loaded = editor.loads.find(load => load.sha256 === applied.sha256);
  const receipt = { tag, saveKind: kind, projectId: applied.projectId, revision: applied.revision, afterSha256: applied.sha256,
    reloadedSha256: reloaded.sha256, sameStoredDocument: applied.sha256 === reloaded.sha256, rendererLoadObserved: Boolean(loaded),
    rendererMapsAndDatabaseEqual: Boolean(loaded) && isDeepStrictEqual(applied.project.maps, loaded.maps) && isDeepStrictEqual(applied.project.database, loaded.database),
    maps: Object.values(applied.project.maps).map(m => ({ id: m.id, name: m.name, size: `${m.width}x${m.height}`, events: (m.events ?? []).length })) };
  json(resolve(out, `persistence-${tag}.json`), receipt);
  return receipt;
}

try {
  await open();
  writeState({ phase: 'baseline' });
  const baseKind = await save();
  const base = stored(projectDir);
  // 이 판의 게임 열쇠(프로젝트 id)가 고정된 것인지 — wholeGamePrepare --project-id 로만 고정한다(기본은 판마다 새 id). 고정한 판끼리는 마을 겉모습·종류가 같다.
  const pinnedProjectId = (() => { try { return JSON.parse(readFileSync(resolve(dirname(projectDir), 'fixture.json'), 'utf8')).pinnedProjectId === true; } catch { return null; } })();
  json(resolve(out, 'baseline.json'), { projectId: base.projectId, pinnedProjectId, revision: base.revision, sha256: base.sha256, saveKind: baseKind });
  await page.screenshot({ path: resolve(out, 'baseline.png') });
  writeState({ phase: 'idle', projectId: base.projectId, hostUrl: host.url });
  log(`baseline: projectId ${base.projectId}${pinnedProjectId ? ' (PINNED — same game key as every run with this id)' : ''}, revision ${base.revision}\n`);
  for (;;) {
    const next = readdirSync(resolve(out, 'inbox')).filter(n => /\.(txt|click|reload|stop|wait)$/.test(n)).sort()[0];
    if (!next) { await sleep(2000); continue; }
    const step = next.replace(/\.[a-z]+$/, ''), kind = next.split('.').pop();
    const body = readFileSync(resolve(out, 'inbox', next), 'utf8').trim();
    renameSync(resolve(out, 'inbox', next), resolve(out, 'done', next));
    const startedAt = Date.now(), requestMark = requests.length, errorMark = pageErrors.length;
    let sentAt = 0;
    socketPeak = null; livePeak = 0;
    if (kind === 'stop') {
      const receipt = await persistenceCheck(`final-${step}`);
      await editor.context.close();
      // --no-live: 끝의 통짜 프로젝트 JSON(live.json)을 쓰지 않는다 — 저장소(SQLite)를 직접 읽는 실행기(작은 일 묶음)용.
      if (!argv.includes('--no-live')) writeRuntimeProject(projectDir, resolve(out, 'live.json'));
      log(`\n## ${step} STOP\nfinal persistence: same=${receipt.sameStoredDocument} rendererEqual=${receipt.rendererMapsAndDatabaseEqual} rev=${receipt.revision}\n`);
      writeState({ phase: 'stopped', final: receipt });
      break;
    }
    if (kind === 'reload') {
      writeState({ phase: 'reload', step });
      const receipt = await persistenceCheck(step);
      log(`\n## ${step} RELOAD\npersistence: same=${receipt.sameStoredDocument} rendererEqual=${receipt.rendererMapsAndDatabaseEqual} rev=${receipt.revision}\n`);
      writeState({ phase: 'idle', lastStep: step });
      continue;
    }
    // .wait: keep observing the previous turn from its own event mark (a turn misread as settled).
    const mark = kind === 'wait' ? (state.lastMark ?? 0) : await page.evaluate(() => (window.__capEvents ?? []).length);
    if (kind === 'wait') {
      log(`\n## ${step} WAIT (continue observing from event ${mark})\n`);
    } else if (kind === 'txt') {
      if (await busy()) await waitSettle(mark, Date.now());
      // 열린 결정 카드(맵 소실 확인 등)는 글로 답할 수 없다 — 실행이 그 카드의 단추를 기다리며 체크포인트 적용을 30분 붙잡고,
      // 보낸 글은 그 뒤 대기열에 갇혀 턴 상한(45분)까지 0블록으로 멈췄다(2026-10-29 vm1 argon escape 003→004·jrpg 003→004).
      // 글을 보내기 전에 결정 카드를 「그만두기」로 닫는다 — 내용을 지우지 않는 쪽. 워커는 그 변경만 되돌리고 실행을 잇는다.
      const decision = page.locator('[data-testid="ai-decision-prompt"] [data-testid="ai-decision-cancel"]:not([disabled])');
      if (await decision.count()) {
        const card = (await cards()).find(c => c.testid === 'ai-decision-prompt');
        await decision.last().click();
        log(`\n## ${step} AUTO-DECLINE decision card before typed text (${new Date().toISOString()}): ${(card?.text ?? '').split('\n')[0].slice(0, 120)}\n`);
        await sleep(3000);
        if (await busy()) await waitSettle(await page.evaluate(() => (window.__capEvents ?? []).length), Date.now());
      }
      // --snapshots: the stored project before each typed turn (advisor replay needs before/after; after = next turn's before or live.json).
      if (argv.includes('--snapshots')) { try { mkdirSync(resolve(out, 'snapshots'), { recursive: true }); writeRuntimeProject(projectDir, resolve(out, 'snapshots', `${step}-before.json`)); } catch (error) { log(`snapshot failed: ${error.message}\n`); } }
      await page.getByTestId('ai-input').fill(body);
      await page.getByTestId('ai-send').click();
      sentAt = Date.now();
      log(`\n## ${step} USER (${new Date().toISOString()})\n${body}\n`);
    } else {
      // 가장 최근 카드 안의 첫 단추(앞 카드의 같은 단추는 이미 끝났다; 곡마다 「넣기」가 있는 카드에서는 맨 위 = 1순위 곡).
      const testid = body.split('\n')[0].trim();
      const inCard = page.locator(`${CARD_SELECTOR},[data-testid="ai-store-music-note"]`).last().locator(`[data-testid="${testid}"]:not([disabled])`);
      const button = (await inCard.count()) ? inCard.first() : page.locator(`[data-testid="${testid}"]:not([disabled])`).last();
      await button.click();
      log(`\n## ${step} USER CLICK (${new Date().toISOString()}) ${body.split('\n')[0]}\n`);
    }
    writeState({ phase: 'turn', step });
    // 카드 단추(예: 스토어 음악 「넣기」)는 받기가 끝난 뒤에야 후속 요청을 보낸다 — 그 턴이 시작될 때까지 더 기다린다.
    // 「바꾸기」처럼 턴을 열지 않는 단추는 오래 기다리지 않는다.
    const opensTurn = kind === 'click' && !/^ai-store-music-swap\b/u.test(body);
    const outcome = await waitSettle(mark, startedAt, opensTurn ? 5 * 60_000 : 20000);
    const settledAt = Date.now();
    // 중단·저장이 연결을 풀기 전에 잰다 — 멈춘 턴이면 이 수가 브라우저 상한(6)이다.
    const socketsAtSettle = sampleSockets();
    if (outcome === 'timeout') {
      await page.evaluate(() => window.__oprnAiBridge?.abort()).catch(() => {});
      await page.waitForFunction(() => !window.__oprnAiBridge?.status().turnBusy
        && ![...document.querySelectorAll('[data-testid="ai-lead-worker-card"]')].some(n => n.dataset.state === 'waiting' || n.dataset.state === 'queued' || n.dataset.state === 'running'),
        null, { timeout: 60000 }).catch(() => {});
    }
    const events = await page.evaluate(m => (window.__capEvents ?? []).slice(m), mark);
    const pending = [...await cards(), ...await cards(INFO_SELECTOR)];
    let saveKind = null;
    if (outcome !== 'awaiting-answer') saveKind = await save().catch(error => `save-failed: ${error.message.slice(0, 200)}`);
    const snap = stored(projectDir);
    // 편집기는 마지막 보고 하나만 말풍선으로 보인다(aiPiAgentCommand lastAssistantText). 끝맺음 관문 앞의 초안은 따로 남긴다(G32).
    const reports = assistantReports(events);
    const answer = reports.at(-1) ?? '';
    const draftReports = reports.slice(0, -1);
    const tools = events.filter(e => e.type === 'tool_end' || e.type === 'tool_start').map(e => ({ type: e.type, name: e.name, ok: e.ok, summary: typeof e.summary === 'string' ? e.summary.slice(0, 400) : undefined,
      // 모델이 받은 글 그대로(영어 거절·Fixed call·고리 메모, 최대 4000자). summary 는 화면·장부용 원문 요약이다.
      ...(typeof e.modelText === 'string' ? { modelText: e.modelText.slice(0, 4000) } : {}) }));
    const turn = { step, kind, input: body, outcome, elapsedMs: Date.now() - startedAt,
      // 보낸 순간부터 턴이 가라앉을 때까지(앞의 스냅숏·카드 닫기 시간을 뺀 값). 저장 시간은 들어 있지 않다.
      ...(sentAt ? { sentAt: new Date(sentAt).toISOString(), turnMs: settledAt - sentAt } : {}), saveKind, revision: snap.revision, sha256: snap.sha256,
      requests: requests.slice(requestMark), errors: events.filter(e => ['error', 'stream_error'].includes(e.type)).map(e => e.message),
      pageErrors: pageErrors.slice(errorMark), toolCalls: tools.filter(t => t.type === 'tool_end'), pendingCards: pending, answer, draftReports,
      done: events.filter(e => e.type === 'done').map(e => ({ stats: e.stats, usage: e.usage })),
      // 실행 스트림(streamCounts)과 탭 → 호스트 연결 수(턴 중 최대 · 가라앉은 순간). 이어 받기가 있었는데 superseded 가 그보다 적거나 livePeak 가 2를 넘으면
      // 앞 스트림이 살아 연결을 쥐고 있다 — livePeak 5 면 그 턴은 연결이 모자라 멈춘 것이다.
      streams: { ...streamCounts(events), livePeak: Math.max(livePeak, streamCounts(events).live) },
      sockets: { peak: socketPeak, atSettle: socketsAtSettle },
      // 로컬 CLI 고리는 호출마다 turn.diag · tool.size 를 낸다(한 턴 90줄) — 마지막 40줄을 그것이 채워 v2 관문·비평 줄이 기록에서 밀려났다. 그 둘은 timeline 에만 남긴다.
      statusNotes: events.filter(e => e.type === 'execution_status' && e.name !== 'turn.diag' && e.name !== 'tool.size').map(e => `${e.name}: ${String(e.summary ?? '').slice(0, 300)}`).slice(-80),
      // 턴 안의 시간표 — [보낸 뒤 ms, 종류, 이름]. 도구 호출 수가 적은데 턴이 길 때 어디서 시간이 갔는지(모델 대기·도구·끝맺음 단계) 가른다.
      // render_request·checkpoint(워커가 편집기의 답을 기다리는 요청)는 넷째 칸에 요청 id 를, client_status(편집기가 낸 checkpoint.apply · render.dropped · stream.resume)는 읽은 시각(1초 간격)을 싣는다.
      // 팀 실행의 팀원 사건은 끝 칸에 `agent:<팀원 id>` 를 붙인다 — 빌더마다 시작·끝을 갈라 간트로 그린다(team-mvp-revive).
      timeline: events.filter(e => ['tool_start', 'tool_end', 'execution_status', 'assistant', 'done', 'render_request', 'checkpoint', 'client_status'].includes(e.type) && Number.isFinite(e.at))
        .map(e => [e.at - (sentAt || startedAt), e.type, String(e.name ?? '').slice(0, 60), ...(['render_request', 'checkpoint'].includes(e.type) ? [String(e.id ?? '')] : []), ...(e.agentId ? [`agent:${e.agentId}`] : [])]),
      // 워커↔편집기 주고받기 요약 — 턴이 멈췄을 때 마지막으로 기다리던 것. 마지막 체크포인트가 마지막 checkpoint.apply 보다 뒤면 답이 안 간 것이다.
      handoffs: (() => {
        const at = e => e.at - (sentAt || startedAt), of = (type, name) => events.filter(e => e.type === type && (name === undefined || e.name === name));
        const checkpoints = of('checkpoint'), applies = of('client_status', 'checkpoint.apply'), renders = of('render_request');
        return { checkpoints: checkpoints.length, checkpointApplies: applies.length, renderRequests: renders.length,
          renderDropped: of('client_status', 'render.dropped').length, streamResumes: of('client_status', 'stream.resume').length,
          lastCheckpoint: checkpoints.length ? { id: checkpoints.at(-1).id, at: at(checkpoints.at(-1)) } : null, lastCheckpointApplyAt: applies.length ? at(applies.at(-1)) : null,
          lastRender: renders.length ? { id: renders.at(-1).id, toolName: renders.at(-1).name, at: at(renders.at(-1)) } : null };
      })(),
      advisor: events.filter(e => e.type === 'execution_status' && String(e.name).startsWith('v2.advisor')).map(e => ({ name: e.name, data: e.data })),
      // 완성 뒤 대사 윤문 고리(src/ai/piAgent/dialoguePolishHook.ts)의 실행기 기록 — 전/후 적중 수와 고친 줄 쌍.
      dialoguePolish: events.filter(e => e.type === 'execution_status' && String(e.name).startsWith('dialogue_polish')).map(e => ({ name: e.name, summary: e.summary, data: e.data })),
      toolArgs: events.filter(e => e.type === 'tool_start').map(e => ({ name: e.name, args: e.args })),
      // 모델 호출마다의 요청 크기(지시문 글자·실은 도구 수) — 도구 이름은 첫 호출 것만 남긴다. 본문은 없다.
      prompts: events.filter(e => e.type === 'prompt_inspection' && e.data?.sizes).map((e, index) => ({ at: e.at, ...e.data.sizes, toolNames: index === 0 ? e.data.sizes.toolNames : undefined })),
      // 없는 그림 기록(src/project/artGap.ts) — 턴 끝 요약이 싣는 읽어 낸 기록. 없는 그림 장부(mapVqa/artGaps.ts)가 글 대신 이것을 읽는다.
      artGaps: events.filter(e => e.type === 'execution_status' && e.name === 'v2.summary').flatMap(e => Array.isArray(e.data?.artGaps) ? e.data.artGaps : []),
      // v2 의 턴 끝 판정(할 일 장부: 열림 0 · 막힘 0 이면 완료).
      v2Final: events.filter(e => e.type === 'execution_status' && e.name === 'v2.todo.final').map(e => ({ complete: e.ok === true, summary: String(e.summary ?? '').slice(0, 300) })),
      maps: Object.values(snap.project.maps).map(m => ({ id: m.id, name: m.name, size: `${m.width}x${m.height}`, events: (m.events ?? []).length })) };
    json(resolve(out, 'turns', `${step}.json`), turn);
    // 남은 카드·쪽지가 있으면 화면에 보이게 내린다(캡처가 대화 위쪽만 찍던 것).
    if (pending.length) await page.locator(`${CARD_SELECTOR},${INFO_SELECTOR}`).last().scrollIntoViewIfNeeded({ timeout: 2000 }).catch(() => {});
    await page.screenshot({ path: resolve(out, 'turns', `${step}.png`) }).catch(() => {});
    const toolLine = turn.toolCalls.map(t => `${t.name}${t.ok === false ? '(FAIL)' : ''}`).join(', ');
    log(`### ${step} ASSISTANT — ${outcome}, ${(turn.elapsedMs / 60000).toFixed(1)} min, save=${saveKind}, rev ${snap.revision}, model ${[...new Set(turn.requests.map(r => r.model))].join('/') || '-'}\n` +
      `tools (${turn.toolCalls.length}): ${toolLine || '-'}\n` + (turn.errors.length ? `errors: ${turn.errors.join(' | ').slice(0, 800)}\n` : '') +
      (pending.length ? `PENDING CARDS: ${JSON.stringify(pending).slice(0, 1500)}\n` : '') + `\n${answer || '(no assistant text)'}\n`);
    state.turns += 1;
    writeState({ phase: outcome === 'awaiting-answer' ? 'awaiting-answer' : 'idle', lastStep: step, lastOutcome: outcome, lastMark: mark });
  }
} catch (error) {
  writeState({ phase: 'crashed', failure: String(error?.stack ?? error).slice(0, 2000) });
  log(`\nDRIVER CRASH: ${String(error?.message ?? error).slice(0, 1000)}\n`);
  try { writeRuntimeProject(projectDir, resolve(out, 'live-crash.json')); } catch {}
  process.exitCode = 1;
} finally {
  json(resolve(out, 'requests.json'), requests);
  await browser.close().catch(() => {});
  await host.close();
}
