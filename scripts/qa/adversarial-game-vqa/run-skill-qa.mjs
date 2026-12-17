#!/usr/bin/env node
// Unified single-command runner for the `editor-adversarial-video-vqa` skill.
// Runs: (1) qa-game check (static + auto-play ending reach), (2) full-map lossless PNG render,
// (3) Track A Editor 1280x720 H.264 10s MP4, (4) Track B Packaged Player 1280x720 H.264 10s MP4 + gameplayTelemetry.
// Usage: node scripts/qa/adversarial-game-vqa/run-skill-qa.mjs --project-dir <dir> --live <live.json> --out <qa-out-dir> [--segment-sec 10]
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : fallback;
};

const projectDir = resolve(opt('project-dir') ?? '');
const livePath = resolve(opt('live') ?? '');
const outDir = resolve(opt('out') ?? '');
const segmentSec = opt('segment-sec', '10');

if (!opt('project-dir') || !opt('live') || !opt('out')) {
  console.error('Usage: node scripts/qa/adversarial-game-vqa/run-skill-qa.mjs --project-dir <dir> --live <live.json> --out <out-dir> [--segment-sec 10]');
  process.exit(2);
}

mkdirSync(outDir, { recursive: true });
const run = (cmd, args, allowFail = false) => {
  console.log(`\n[skill-qa] $ ${cmd} ${args.join(' ')}`);
  try {
    execFileSync(cmd, args, { stdio: 'inherit' });
    return true;
  } catch (err) {
    if (!allowFail) throw err;
    console.warn(`[skill-qa] non-zero exit (recorded in check.json): ${err.message}`);
    return false;
  }
};

// 1. Static + Auto-Play Ending Verification
const qaCheckDir = resolve(outDir, 'qa-check');
const checkOk = run('bun', ['scripts/qa-game/check.mts', '--project', livePath, '--out', qaCheckDir], true);

// 2. Full-Map Lossless PNG Renders (for 1:1 building placement, shadow & tile-tearing inspection)
const renderDir = resolve(outDir, 'map-renders');
run('bun', ['scripts/qa-game/render.mts', '--project', livePath, '--out', renderDir]);

// 3. Track A — Editor Authoring / DB / Reload / Test-Play 10s H.264 MP4
const editorVideoDir = resolve(outDir, 'editor-video');
run('node', [
  'scripts/qa/adversarial-game-vqa/record-editor-vqa.mjs',
  '--project-dir', projectDir,
  '--out', editorVideoDir,
  '--segment-sec', segmentSec,
]);

// 4. Track B — Packaged Player Multi-Round Gameplay + Telemetry 10s H.264 MP4
const playerVideoDir = resolve(outDir, 'player-video');
run('node', [
  'src/harnesses/video-vqa/node/record.mjs',
  '--project-dir', projectDir,
  '--live', livePath,
  '--out', playerVideoDir,
  '--segment-sec', segmentSec,
]);

const pMan = existsSync(resolve(playerVideoDir, 'video-manifest.json'))
  ? JSON.parse(readFileSync(resolve(playerVideoDir, 'video-manifest.json'), 'utf8'))
  : null;
const eMan = existsSync(resolve(editorVideoDir, 'video-manifest.json'))
  ? JSON.parse(readFileSync(resolve(editorVideoDir, 'video-manifest.json'), 'utf8'))
  : null;
const checkJson = existsSync(resolve(qaCheckDir, 'check.json'))
  ? JSON.parse(readFileSync(resolve(qaCheckDir, 'check.json'), 'utf8'))
  : null;

const summary = {
  schema: 'editor-adversarial-video-vqa-run/2',
  completedAt: new Date().toISOString(),
  projectDir,
  livePath,
  qaCheckPassed: checkOk,
  blockers: checkJson?.summary?.blockers ?? checkJson?.blockers?.length ?? null,
  warnings: checkJson?.summary?.warnings ?? checkJson?.warnings?.length ?? null,
  gameplayTelemetry: pMan?.gameplayTelemetry ?? null,
  playerFullMp4: pMan?.fullMp4 ?? null,
  playerClipCount: pMan?.clipCount ?? 0,
  playerErrors: pMan?.errors ?? [],
  editorFullMp4: eMan?.fullMp4 ?? null,
  editorClipCount: eMan?.clipCount ?? 0,
  editorErrors: eMan?.errors ?? [],
  nextStep: 'Directly watch EVERY 10s clip in player-video/ and editor-video/ via read_file, inspect 1:1 map-renders/ PNGs for tile tearing/building placement, save SHA-256 verdicts, and embed full.mp4 in the final reply!',
};
writeFileSync(resolve(outDir, 'skill-qa-summary.json'), JSON.stringify(summary, null, 2));
console.log('\n[skill-qa] SUMMARY:\n' + JSON.stringify(summary, null, 2));
