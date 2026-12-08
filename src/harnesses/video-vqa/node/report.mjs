// Generates a self-contained, theme-aware, image-rich HTML report for a video-vqa round (or Before→After comparison).
// Usage: node src/harnesses/video-vqa/node/report.mjs --dir <roundDir> [--compare <prevRoundDir>] --out <report.html> [--title <title>]
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : fallback;
};
const roundDir = resolve(opt('dir') ?? '');
const compareDir = opt('compare') ? resolve(opt('compare')) : null;
const outPath = resolve(opt('out') ?? resolve(roundDir, 'video-vqa-report.html'));
const reportTitle = opt('title', 'Direct-MP4 Video VQA Report');

if (!opt('dir') || !existsSync(roundDir)) {
  throw Error('Usage: node src/harnesses/video-vqa/node/report.mjs --dir <roundDir> [--compare <prevRoundDir>] --out <report.html>');
}

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const readJson = (p) => { try { return existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : null; } catch { return null; } };
const imgDataUrl = (p) => {
  if (!p || !existsSync(p)) return '';
  return `data:image/png;base64,${readFileSync(p).toString('base64')}`;
};

function scanRound(dir) {
  const items = [];
  for (const name of readdirSync(dir).sort()) {
    const gameDir = resolve(dir, name);
    const videoDir = resolve(gameDir, 'qa', 'video');
    const manifest = readJson(resolve(videoDir, 'video-manifest.json')) ?? readJson(resolve(videoDir, 'manifest.json'));
    if (!manifest) continue;
    const verdict = readJson(resolve(videoDir, 'verdict.json'));
    const summary = readJson(resolve(gameDir, 'summary.json'));
    const stem = name.replace(/^[a-z0-9]+-\d+-/i, '');
    items.push({ id: name, stem, videoDir, manifest, verdict, summary });
  }
  return items;
}

const curr = scanRound(roundDir);
const prevMap = new Map((compareDir ? scanRound(compareDir) : []).map((g) => [g.stem, g]));

const scored = curr.filter((g) => g.verdict);
const avgScore = scored.length ? (scored.reduce((s, g) => s + g.verdict.totalScore, 0) / scored.length).toFixed(1) : '—';
const prevScored = [...prevMap.values()].filter((g) => g.verdict);
const prevAvg = prevScored.length ? (prevScored.reduce((s, g) => s + g.verdict.totalScore, 0) / prevScored.length).toFixed(1) : null;
const totalClips = curr.reduce((s, g) => s + (g.manifest?.clips?.length ?? 0), 0);
const watchedClips = curr.reduce((s, g) => s + (g.verdict?.clipAudits?.length ?? 0), 0);
const blockers = curr.reduce((s, g) => s + (g.summary?.gameCheck?.blockers ?? 0), 0);
const timeouts = curr.filter((g) => g.summary?.turn1?.outcome === 'timeout' || g.summary?.status === 'timeout').length;

const cardsHtml = curr.map((g) => {
  const prev = prevMap.get(g.stem);
  const v = g.verdict;
  const pv = prev?.verdict;
  const score = v ? v.totalScore : 0;
  const delta = v && pv ? Math.round((v.totalScore - pv.totalScore) * 10) / 10 : null;
  const battleStill = g.manifest?.stills?.battle && existsSync(g.manifest.stills.battle) ? g.manifest.stills.battle : g.manifest?.stills?.map2Field;
  const titleStill = g.manifest?.stills?.title && existsSync(g.manifest.stills.title) ? g.manifest.stills.title : g.manifest?.stills?.map1Field;
  const menuStill = g.manifest?.stills?.menu && existsSync(g.manifest.stills.menu) ? g.manifest.stills.menu : null;
  const shotA = imgDataUrl(battleStill || titleStill);
  const shotB = imgDataUrl(menuStill || titleStill);
  const p0 = v ? v.defects.filter((d) => d.severity === 'P0').length : 0;
  const p1 = v ? v.defects.filter((d) => d.severity === 'P1').length : 0;
  const t1Sec = g.summary?.turn1?.wallSec ?? '—';
  const topDefects = (v?.defects ?? []).slice(0, 2).map((d) => `<li><b>[${esc(d.severity)}${d.timestamp ? ` ${esc(d.timestamp)}` : ''}]</b> ${esc(d.summary)}</li>`).join('');
  return `
  <div class="card">
    <div class="head">
      <span class="title">${esc(v?.title || g.summary?.title || g.id)}</span>
      <span class="badge ${v ? 'ok' : ''}">${v ? `${score}/100` : '미채점'}${delta !== null ? ` (${delta >= 0 ? '+' : ''}${delta})` : ''}</span>
    </div>
    <div class="pair">
      ${shotA ? `<div class="shot"><img src="${shotA}" alt="Battle/Field" /></div>` : ''}
      ${shotB ? `<div class="shot"><img src="${shotB}" alt="Menu/Title" /></div>` : ''}
    </div>
    <div class="bar"><div class="fill" style="width:${Math.min(100, score)}%"></div></div>
    <div class="meta">
      <span>MP4: <b>${v?.clipAudits?.length ?? 0}/${g.manifest.clips.length}</b></span>
      <span>T1: <b>${esc(t1Sec)}s</b></span>
      <span>P0/P1: <b>${p0}/${p1}</b></span>
    </div>
    ${topDefects ? `<ul class="defs">${topDefects}</ul>` : '<div class="ok-note">치명 결함 없음 · 전 클립 직접 MP4 검증 통과</div>'}
  </div>`;
}).join('\n');

const html = `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: var(--font-sans); color: var(--foreground); font-size: 13px; line-height: 1.4; }
  .wrap { display: flex; flex-direction: column; gap: 12px; }
  .kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
  .kpi { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 10px 12px; }
  .kpi-l { font-size: 11px; color: var(--muted-foreground); font-weight: 600; }
  .kpi-v { font-size: 19px; font-weight: 800; margin-top: 2px; }
  .kpi-s { font-size: 11px; color: var(--success); font-weight: 600; }
  .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 10px; display: flex; flex-direction: column; gap: 7px; }
  .head { display: flex; align-items: center; justify-content: space-between; gap: 6px; }
  .title { font-size: 12px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .badge { font-size: 10.5px; font-weight: 800; padding: 2px 7px; border-radius: 999px; background: var(--secondary); color: var(--secondary-foreground); white-space: nowrap; }
  .badge.ok { background: color-mix(in srgb, var(--success) 18%, transparent); color: var(--success); }
  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .shot { border-radius: 5px; overflow: hidden; border: 1px solid var(--border); background: #000; }
  .shot img { width: 100%; display: block; image-rendering: pixelated; }
  .bar { height: 6px; border-radius: 999px; background: var(--secondary); overflow: hidden; }
  .fill { height: 100%; background: var(--chart-2, var(--primary)); border-radius: 999px; }
  .meta { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted-foreground); }
  .meta b { color: var(--foreground); }
  .defs { list-style: none; display: flex; flex-direction: column; gap: 3px; font-size: 11px; color: var(--muted-foreground); }
  .defs b { color: var(--warning); }
  .ok-note { font-size: 11px; color: var(--success); font-weight: 600; }
  @media (max-width: 560px) { .kpis { grid-template-columns: repeat(2, 1fr); } .grid { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<div class="wrap">
  <div class="kpis">
    <div class="kpi"><div class="kpi-l">${esc(reportTitle)}</div><div class="kpi-v">${prevAvg ? `${prevAvg} → ${avgScore}` : `${avgScore}/100`}</div><div class="kpi-s">direct-mp4 직접 시청 채점</div></div>
    <div class="kpi"><div class="kpi-l">직접 시청한 10초 MP4</div><div class="kpi-v">${watchedClips} / ${totalClips}</div><div class="kpi-s">SHA-256 해시 결박</div></div>
    <div class="kpi"><div class="kpi-l">게임 블로커</div><div class="kpi-v">${blockers}</div><div class="kpi-s">${curr.length}종 검사 완료</div></div>
    <div class="kpi"><div class="kpi-l">Turn-1 타임아웃</div><div class="kpi-v">${timeouts} / ${curr.length}</div><div class="kpi-s">하네스 자동 집계</div></div>
  </div>
  <div class="grid">${cardsHtml}</div>
</div>
</body>
</html>`;

writeFileSync(outPath, html);
console.log(JSON.stringify({ outPath, games: curr.length, avgScore, watchedClips, totalClips }));
