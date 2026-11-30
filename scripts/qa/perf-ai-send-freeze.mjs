// 조수 «보내기» 순간 멈춤 실측 — 실제 편집기·실제 입력창/보내기 경로, 모델 서버(/v1/agent/run)만 대본이다.
//   unshare -rn bash -c 'ip link set lo up; (npm run dev:worktree -- --port 9931 &); sleep 25; \
//     QA_BASE_URL=http://127.0.0.1:9931 LABEL=before MAPS=6 node scripts/qa/perf-ai-send-freeze.mjs'
// 재는 것(verify-shots/perf-ai-send-freeze/<LABEL>.json · <LABEL>-profile.txt):
//   클릭 → 요청 도착 구간과 그 뒤 1.2초의 Long Task·LoAF 스크립트 귀속·rAF 최대 간격, CDP 프로파일 상위 함수·가장 긴 바쁜 구간.
import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "node:fs";

const base = process.env.QA_BASE_URL ?? "http://127.0.0.1:9931";
const label = process.env.LABEL ?? "run";
const MAPS = Number(process.env.MAPS ?? 6);
const [VW, VH] = (process.env.VILLAGE ?? "96x80").split("x").map(Number);
const SENDS = Number(process.env.SENDS ?? 2);
const out = "verify-shots/perf-ai-send-freeze";
mkdirSync(out, { recursive: true });

const browser = await chromium.launch({ headless: true, args: ["--disable-dev-shm-usage", "--disable-background-networking", "--disable-features=NetworkChangeNotifier", "--js-flags=--max-old-space-size=6144"] });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
const errors = [];
page.on("pageerror", (e) => errors.push(String(e.message).slice(0, 300)));
page.on("console", (m) => { if (m.text().startsWith("[perf]") || m.type() === "error") console.log("[page]", m.text().slice(0, 300)); });
await page.addInitScript(() => {
  localStorage.setItem("oprn:editor-ui-mode", "standard");
  for (const k of ["oprn:editor-welcome-dismissed", "oprn:standard-welcome-seen", "oprn:coachmarks-basic-v1"]) localStorage.setItem(k, "1");
  const P = window.__perf = { on: false, t0: 0, long: [], loaf: [], gaps: [] };
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (P.on) P.long.push([Math.round(e.startTime - P.t0), +e.duration.toFixed(1)]); }).observe({ type: "longtask" }); } catch {}
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) if (P.on) P.loaf.push({ at: Math.round(e.startTime - P.t0), dur: +e.duration.toFixed(1), block: +(e.blockingDuration ?? 0).toFixed(1),
        scripts: (e.scripts ?? []).map((s) => ({ d: +s.duration.toFixed(1), url: String(s.sourceURL).replace(/^.*\/src\//, "src/").replace(/\?.*$/, ""), fn: s.sourceFunctionName, pos: s.sourceCharPosition, type: s.invokerType, inv: String(s.invoker).slice(0, 80) })) });
    }).observe({ type: "long-animation-frame" });
  } catch {}
  let last = 0;
  const tick = (t) => { if (P.on && last) P.gaps.push([Math.round(last - P.t0), +(t - last).toFixed(1)]); last = t; requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
});
await page.route("**/*", async (route) => {
  const req = route.request(), url = new URL(req.url());
  if (url.pathname.endsWith("/auth/status")) return route.fulfill({ json: { connected: true, authKind: "oauth" } });
  if (url.pathname.endsWith("/chat/completions") && req.method() === "POST") {
    const content = { mode: "modify", space: "none", facility: null, targetMapId: null, useSelection: false, clarify: null, clarifyOptions: [], needsPlan: false, resetsContext: false, tools: [], summary: "바닥 수정" };
    return route.fulfill({ json: { choices: [{ finish_reason: "stop", message: { role: "assistant", content: JSON.stringify(content) } }] } });
  }
  return url.origin === new URL(base).origin || ["image", "font"].includes(req.resourceType()) ? route.continue() : route.abort();
});

const t0boot = Date.now();
await page.goto(base + "/?blankProject=1", { waitUntil: "domcontentloaded", timeout: 240000 });
await page.getByTestId("edit-canvas").waitFor({ timeout: 420000 });
await page.waitForFunction(() => typeof window.__oprnEditorTool === "function", undefined, { timeout: 120000 });
const bootMs = Date.now() - t0boot;
const project = await page.evaluate(async ([n, w, h]) => {
  let mapId = null;
  for (let i = 0; i < n; i += 1) {
    const res = window.__oprnEditorTool("author_beodeul_town", { name: "perf village " + (i + 1), theme: "river", width: w, height: h, seed: 11 + i });
    if (!res.ok) return { ok: false, summary: String(res.summary).slice(0, 300) };
    mapId ??= res.data.mapId;
  }
  const { editorState } = await import("/src/editor/editorState.ts");
  editorState.set({ currentMapId: mapId });
  const { store } = await import("/src/project/store.ts");
  const p = store.getCurrent();
  return { ok: true, mapId, maps: Object.keys(p.maps).length, tilesets: Object.keys(p.tilesets).length, jsonMB: +(JSON.stringify(p).length / 1e6).toFixed(1) };
}, [MAPS, VW, VH]);
if (!project.ok) throw new Error("project build failed: " + project.summary);
console.log("[perf] project", JSON.stringify(project), "boot ms", bootMs);
await page.evaluate(async () => { const c = await import("/src/ai/llmClient.ts"); c.saveAiConfig({ ...c.defaultAiConfig(), piApply: "auto", piTeam: false }); });
const input = page.getByTestId("ai-input");
if (!(await input.isVisible().catch(() => false))) {
  await page.evaluate(() => document.querySelector("[data-testid=ai-collapsed-restore]")?.click());
  await input.waitFor({ state: "visible", timeout: 30000 });
}
await page.waitForTimeout(5000);

await page.evaluate(([mapId, edit]) => { window.__perfMapId = mapId; window.__perfEdit = edit; }, [project.mapId, process.env.EDIT !== "0"]);
// 대본: 요청이 오면 그 시각을 적고, 1.5초 뒤 바뀐 것 없이 끝낸다.
await page.evaluate(async () => {
  const { store } = await import("/src/project/store.ts");
  const P = window.__perf; const realFetch = window.fetch; const enc = new TextEncoder();
  window.fetch = async (input, init) => {
    const url = typeof input === "string" ? input : input.url;
    if (url.includes("/v1/agent/checkpoint")) return new Response(JSON.stringify({ ok: true }));
    if (!url.includes("/v1/agent/run")) return realFetch(input, init);
    P.requestAt ??= performance.now() - P.t0;
    P.requests = (P.requests ?? 0) + 1;
    // 실제 호스트처럼 실행 번호 헤더를 돌려준다(없으면 클라이언트가 옛 호스트로 보고 전체 프로젝트를 다시 보낸다).
    // 몸통 전체를 글로 풀지 않는다(수십 MB) — 흘려 읽으며 길이와 끝 4000자만 쥔다. runId 는 몸통 끝에 붙는다.
    const raw = init.body instanceof ArrayBuffer ? new Blob([init.body]).stream() : new Response(init.body).body;
    const stream = new Headers(init.headers ?? {}).get("Content-Encoding") === "gzip" ? raw.pipeThrough(new DecompressionStream("gzip")) : raw;
    const reader = stream.pipeThrough(new TextDecoderStream()).getReader();
    let tail = "", total = 0;
    for (;;) { const { done, value } = await reader.read(); if (done) break; total += value.length; tail = (tail + value).slice(-4000); }
    (P.bodies ??= []).push(total);
    const runId = tail.match(/"runId":"([^"]+)"/)?.[1];
    const reqProject = store.getCurrent();
    return new Response(new ReadableStream({ async start(c) {
      const w = (e) => c.enqueue(enc.encode(JSON.stringify(e) + "\n"));
      w({ type: "start", provider: "x", model: "y", toolCount: 1 });
      w({ type: "turn", index: 1 });
      await new Promise((r) => setTimeout(r, 1500));
      w({ type: "assistant", text: "확인했어요." });
      // 실제 실행처럼 집 맵 몇 칸을 바꿔 끝낸다(EDIT=0 이면 바뀐 것 없이).
      const mapId = window.__perfMapId; const map = reqProject.maps[mapId];
      const edit = window.__perfEdit && map;
      const lowerTiles = edit ? map.lowerTiles.slice() : null;
      if (lowerTiles) for (let i = 0; i < 30; i += 1) lowerTiles[(P.round ?? 0) * 97 + i * 3] = 6 + ((i + (P.round ?? 0)) % 5);
      P.round = (P.round ?? 0) + 1;
      const project = edit ? { ...reqProject, maps: { ...reqProject.maps, [mapId]: { ...map, lowerTiles } } } : reqProject;
      w({ type: "done", project: { ...project, tilesets: {}, database: {}, assets: { sprites: {}, uploaded: {} } }, unchangedKeys: ["tilesets", "database", "assets"], changedKeys: edit ? ["maps." + mapId] : [], stats: { ms: 1500, turns: 1, toolCalls: edit ? 1 : 0, toolErrors: 0 } });
      c.close(); P.done = true;
    } }), { headers: { "Content-Type": "application/x-ndjson", ...(runId ? { "X-Oprn-Run-Id": runId } : {}) } });
  };
});

async function startProfile() { const cdp = await page.context().newCDPSession(page); await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", { interval: 500 }); await cdp.send("Profiler.start"); return cdp; }
async function stopProfile(cdp, name) {
  const { profile } = await cdp.send("Profiler.stop");
  const byId = new Map(profile.nodes.map((n) => [n.id, n]));
  const parent = new Map();
  for (const n of profile.nodes) for (const c of n.children ?? []) parent.set(c, n.id);
  const keyOf = (n) => (n.callFrame.functionName || "(anon)") + " " + n.callFrame.url.replace(/^.*\/src\//, "src/").replace(/^.*\/node_modules\//, "nm/").replace(/\?.*$/, "") + ":" + (n.callFrame.lineNumber + 1);
  const self = new Map(), total = new Map();
  profile.samples.forEach((id, i) => {
    const dt = (profile.timeDeltas[i] ?? 0) / 1000; const n = byId.get(id);
    self.set(keyOf(n), (self.get(keyOf(n)) ?? 0) + dt);
    const seen = new Set();
    for (let cur = id; cur !== undefined; cur = parent.get(cur)) { const k = keyOf(byId.get(cur)); if (!seen.has(k)) { seen.add(k); total.set(k, (total.get(k) ?? 0) + dt); } }
  });
  const top = (m, n) => [...m].filter(([k]) => !/^\((idle|program|root)\)/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => v.toFixed(0).padStart(7) + "ms " + k);
  const intervals = []; let cur = null; let tAcc = 0;
  profile.samples.forEach((id, i) => {
    const dt = (profile.timeDeltas[i] ?? 0) / 1000; tAcc += dt;
    if (/^\((idle|program)\)/.test(byId.get(id).callFrame.functionName)) { if (cur) { intervals.push(cur); cur = null; } return; }
    if (!cur) cur = { start: tAcc - dt, end: tAcc, self: new Map(), stacks: new Map() };
    cur.end = tAcc; const k = keyOf(byId.get(id)); cur.self.set(k, (cur.self.get(k) ?? 0) + dt);
    const chain = []; for (let c = id, d = 0; c !== undefined && d < 14; c = parent.get(c), d += 1) chain.push(keyOf(byId.get(c)).replace(/ src\//, " "));
    for (let d = 0; d < chain.length; d += 1) { const kk = chain[d]; cur.stacks.set(kk, (cur.stacks.get(kk) ?? 0) + dt); }
  });
  if (cur) intervals.push(cur);
  const longest = intervals.sort((a, b) => (b.end - b.start) - (a.end - a.start)).slice(0, 5).map((iv) => `${(iv.end - iv.start).toFixed(0)}ms @${iv.start.toFixed(0)}ms\n  self: ` + [...iv.self].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${v.toFixed(0)} ${k}`).join(" | ") + "\n  incl: " + [...iv.stacks].sort((a, b) => b[1] - a[1]).slice(0, 40).map(([k, v]) => `${v.toFixed(0)} ${k}`).join("\n        "));
  writeFileSync(`${out}/${label}-${name}-profile.txt`, `LONGEST BUSY INTERVALS\n${longest.join("\n\n")}\n\nSELF\n${top(self, 40).join("\n")}\n\nTOTAL\n${top(total, 80).join("\n")}\n`);
}

const q = (arr, p) => { if (!arr.length) return 0; const s = [...arr].sort((a, b) => a - b); return +s[Math.min(s.length - 1, Math.floor(s.length * p))].toFixed(1); };
const results = { label, base, bootMs, project, sends: [], errors };
// 기준선: 아무것도 안 할 때 rAF 간격(헤드리스가 손상 없는 프레임을 건너뛰는지 가린다).
await page.evaluate(() => { const P = window.__perf; P.gaps = []; P.long = []; P.on = true; P.t0 = performance.now(); });
await page.waitForTimeout(3000);
results.idle = await page.evaluate(() => { const P = window.__perf; P.on = false; return { gapsOver100: P.gaps.filter((g) => g[1] > 100), long: P.long }; });
console.log("[perf] idle", JSON.stringify(results.idle));
for (let s = 0; s < SENDS; s += 1) {
  await page.evaluate(() => { const P = window.__perf; P.long = []; P.loaf = []; P.gaps = []; P.requestAt = undefined; P.done = false; });
  const text = s === 0 ? "왼쪽 위 바닥을 조금 바꿔줘" : "길 옆에 나무 몇 그루 심어줘";
  const cdp = await startProfile();
  if (process.env.TYPE === "1") {
    // 사람처럼: 입력창을 누르고 한 글자씩 친 뒤(약 6초) 보낸다. 측정은 누른 순간부터다 — 입력 중 미리 하기(warm)도 담는다.
    await page.evaluate(() => { const P = window.__perf; P.on = true; P.t0 = performance.now(); });
    await input.click();
    await input.pressSequentially(text, { delay: 400 });
    await page.waitForTimeout(1500);
    await page.evaluate(() => { window.__perf.sendAt = performance.now() - window.__perf.t0; document.querySelector('[data-testid="ai-send"]').click(); });
  } else {
    await input.fill(text);
    await page.evaluate(() => { const P = window.__perf; P.on = true; P.t0 = performance.now(); document.querySelector('[data-testid="ai-send"]').click(); });
  }
  await page.waitForFunction(() => window.__perf.requestAt !== undefined, undefined, { timeout: 120000 });
  await page.waitForTimeout(1200);
  // UNTIL_DONE=1: 실행이 끝나 결과를 적용하는 구간까지 프로파일에 담는다.
  if (process.env.UNTIL_DONE === "1") { await page.waitForFunction(() => window.__perf.done, undefined, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(2500); }
  await stopProfile(cdp, "send" + (s + 1));
  await page.waitForFunction(() => window.__perf.done, undefined, { timeout: 60000 }).catch(() => {});
  await page.waitForFunction(() => !window.__oprnAiBridge?.status?.().turnBusy, undefined, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(800);
  const r = await page.evaluate(() => { const P = window.__perf; P.on = false; const o = { sendAt: Math.round(P.sendAt ?? 0), requestAt: Math.round(P.requestAt), requests: P.requests, bodies: P.bodies, long: P.long, loaf: P.loaf, gaps: P.gaps }; P.requests = 0; P.bodies = []; return o; });
  const pre = r.long.filter((l) => l[0] <= r.requestAt + 1200);
  const byScript = new Map();
  for (const f of r.loaf.filter((f) => f.at <= r.requestAt + 1200)) for (const x of f.scripts) { const k = `${x.url}:${x.fn || "(anon)"} [${x.type}] ${x.inv}`; byScript.set(k, (byScript.get(k) ?? 0) + x.d); }
  const summary = {
    sendAtMs: r.sendAt, requestAtMs: r.requestAt, requests: r.requests, bodyChars: r.bodies,
    longTasks: pre, longSumMs: +pre.reduce((a, l) => a + l[1], 0).toFixed(1), longMaxMs: q(pre.map((l) => l[1]), 1),
    rafGapMaxMs: q(r.gaps.filter((g) => g[0] <= r.requestAt + 1200).map((g) => g[1]), 1),
    loafTop: [...byScript].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([k, v]) => `${v.toFixed(0)}ms ${k}`),
    afterLong: r.long.filter((l) => l[0] > r.requestAt + 1200),
    gapsOver100: r.gaps.filter((g) => g[1] > 100),
  };
  results.sends.push(summary);
  console.log("[perf] send", s + 1, JSON.stringify(summary));
}
writeFileSync(`${out}/${label}.json`, JSON.stringify(results, null, 2));
console.log("[perf] wrote", `${out}/${label}.json`, "errors", errors.length);
await browser.close();
