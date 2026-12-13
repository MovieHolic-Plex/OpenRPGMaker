import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import test from "node:test";
import { load } from "js-yaml";
import { isAllowedRunsOn, runsOnValues } from "./check-self-hosted-workflows.mjs";

const labels = '["self-hosted","linux","x64","mdc2"]';
const targetCheck = "github.event_name != 'pull_request_target'";
const sameRepo = "github.event.pull_request.head.repo.full_name == github.repository";
const forkCheck = `github.event_name != 'pull_request' || ${sameRepo}`;
const safeExpression = "${{ " + `${targetCheck} && (${forkCheck}) && fromJSON('${labels}') || 'ubuntu-latest' }}`;

const fastRunner = safeExpression
  .replace(labels, labels.replace('"mdc2"', '"mdc2","mdc2-fast"'))
  .replace("&& fromJSON", "&& vars.CI_MDC2 != 'off' && fromJSON");
const heavyRunner = fastRunner.replace("mdc2-fast", "mdc2-heavy");
const ciFastRunner = safeExpression
  .replace(labels, labels.replace('"mdc2"', '"mdc2","mdc2-ci-fast"'))
  .replace("&& fromJSON", "&& vars.CI_MDC2 != 'off' && fromJSON");
const ciChunkRunner = safeExpression
  .replace(labels, labels.replace('"mdc2"', '"mdc2","mdc2-ci"'))
  .replace("&& fromJSON", "&& vars.CI_MDC2 != 'off' && matrix.mdc2 && fromJSON");
const workflowSource = (name) => readFileSync(new URL(`../.github/workflows/${name}.yml`, import.meta.url), "utf8");

test("heavy Linux CI runs on GitHub-hosted runners while ci-fast and related-tests share guarded mdc2 lanes", () => {
  const hosted = "ubuntu-latest";
  for (const [workflow, jobs] of Object.entries({
    "ci-fast": { fast: ciFastRunner, "fast-parity": ciFastRunner, "fast-static": ciFastRunner },
    "ci-full": { static: hosted, "shard-plan": hosted, tests: hosted },
    "ci-vitest-files": { covered: hosted, vitest: hosted },
    "ci-related-tests": { select: hosted, "related-tests": ciChunkRunner },
    "ci-full-blame": { blame: hosted },
    "auto-release": { decide: fastRunner },
    "security-audit": { audit: fastRunner },
    parity: {
      "editor-player-parity": hosted, "unit-tests": hosted,
      build: hosted, e2e: hosted, "ax-gates": hosted,
      "css-gates": hosted, "surface-gates": hosted,
    },
  })) {
    const runners = Object.fromEntries(runsOnValues(workflowSource(workflow)).map(({ job, value }) => [job, value]));
    assert.deepEqual(runners, jobs, workflow);
  }
});

test("desktop-release uses trusted triggers, cleans mdc2 workspace, verifies public/dist assets, and publishes only after upload and asset verification", () => {
  const workflow = load(workflowSource("desktop-release"));
  assert.deepEqual(Object.keys(workflow.on).sort(), ["release", "schedule", "workflow_dispatch"]);
  assert.deepEqual(workflow.on.release.types, ["published"]);
  assert.deepEqual(workflow.on.schedule, [{ cron: "*/30 * * * *" }]);
  const packages = workflow.jobs.packages;
  assert.equal(packages["runs-on"], heavyRunner);
  assert.match(packages.if, /github\.repository == 'MovieHolic-Plex\/OpenRPGMaker'/);
  const clearWorkspace = packages.steps.findIndex(({ run }) => run?.includes('find "$GITHUB_WORKSPACE" -mindepth 1 -maxdepth 1 -exec rm -rf'));
  const checkout = packages.steps.findIndex(({ uses }) => typeof uses === "string" && uses.startsWith("actions/checkout@"));
  const verifyCheckout = packages.steps.findIndex(({ run }) => run?.includes("verify-desktop-dist.mjs --stage checkout"));
  const verifyDist = packages.steps.findIndex(({ run }) => run?.includes("verify-desktop-dist.mjs --stage dist"));
  const electronBuilder = packages.steps.findIndex(({ run }) => run?.includes("npx --no-install electron-builder"));
  const upload = packages.steps.findIndex(({ run }) => run?.includes("gh release upload"));
  const publish = packages.steps.findIndex(({ run }) => run?.includes("-F draft=false"));
  assert.ok(clearWorkspace >= 0 && checkout > clearWorkspace, "mdc2 workspace must be cleared before actions/checkout");
  assert.match(packages.steps[checkout].with["sparse-checkout"], /\/tiledata\/worldmap-kit\.lock\.json/);
  assert.ok(verifyCheckout > checkout, "verify-desktop-dist --stage checkout must run after checkout");
  assert.ok(verifyDist > verifyCheckout && verifyDist < electronBuilder, "verify-desktop-dist --stage dist must run before electron-builder");
  assert.ok(upload >= 0 && publish > upload);
  assert.match(packages.steps[publish].run, /if \[\[ -n "\$bad" \]\]; then[\s\S]*exit 1[\s\S]*-F draft=false/);
  assert.match(packages.steps[publish].if, /steps\.preflight\.outputs\.draft == 'true'/);
});

test("every self-hosted mdc2 job with actions/checkout clears $GITHUB_WORKSPACE beforehand to prevent sparse-checkout leakage", () => {
  const workflowDir = new URL("../.github/workflows/", import.meta.url);
  for (const name of readdirSync(workflowDir).filter((file) => /\.ya?ml$/.test(file)).sort()) {
    const workflow = load(readFileSync(new URL(name, workflowDir), "utf8"));
    for (const [jobName, job] of Object.entries(workflow?.jobs ?? {})) {
      const runsOn = String(job?.["runs-on"] ?? "");
      if (!runsOn.includes("self-hosted")) continue;
      const steps = Array.isArray(job?.steps) ? job.steps : [];
      const firstCheckout = steps.findIndex(({ uses }) => typeof uses === "string" && uses.startsWith("actions/checkout@"));
      if (firstCheckout < 0) continue;
      const clearIndex = steps.findIndex(({ run }) => typeof run === "string" && run.includes('find "$GITHUB_WORKSPACE" -mindepth 1 -maxdepth 1 -exec rm -rf'));
      assert.ok(
        clearIndex >= 0 && clearIndex < firstCheckout,
        `${name} jobs.${jobName}: self-hosted job must clear $GITHUB_WORKSPACE before actions/checkout`,
      );
      assert.match(
        String(steps[clearIndex].if ?? ""),
        /runner\.environment == 'self-hosted'/,
        `${name} jobs.${jobName}: workspace clear step must guard on runner.environment == 'self-hosted'`,
      );
    }
  }
});

test("allows hosted runner labels in scalar, flow sequence, and block sequence forms", () => {
  const entries = runsOnValues(`jobs:
  linux:
    runs-on: ubuntu-22.04 # pinned image
  windows:
    runs-on: ["windows-latest"]
  mac:
    runs-on:
      - 'macos-latest'
  reusable:
    uses: ./.github/workflows/reusable.yml
`);
  assert.deepEqual(entries.map(({ job }) => job), ["linux", "windows", "mac"]);
  for (const { job, value } of entries) assert.equal(isAllowedRunsOn(value), true, job);
});

test("rejects bare self-hosted labels and raw lists including hosted or mdc2 labels", () => {
  const entries = runsOnValues(`jobs:
  bare: { "runs-on": Self-Hosted }
  flow:
    runs-on: [self-hosted, linux, x64, mdc2]
  block:
    runs-on:
      - ubuntu-latest
      - self-hosted
`);
  assert.deepEqual(entries.map(({ job }) => job), ["bare", "flow", "block"]);
  for (const { job, value } of entries) assert.equal(isAllowedRunsOn(value), false, job);
});

test("allows the guarded mdc2 and mdc2-heavy expressions", () => {
  assert.equal(isAllowedRunsOn(safeExpression), true);
  const heavy = labels.replace('"mdc2"', '"mdc2", "mdc2-heavy"');
  assert.equal(isAllowedRunsOn(safeExpression.replace(labels, heavy)), true);
});

test("allows folded YAML, extra whitespace, and swapped equality operands", () => {
  const expression = safeExpression.replace(sameRepo, "github.repository   ==   github.event.pull_request.head.repo.full_name");
  const folded = expression.replaceAll(" && ", " &&\n      ");
  const [{ value }] = runsOnValues(`jobs:\n  folded:\n    runs-on: >-\n      ${folded}\n`);
  assert.equal(isAllowedRunsOn(value), true);
});

test("rejects expressions missing the fork check or using OR to bypass it", () => {
  assert.equal(isAllowedRunsOn(safeExpression.replace(`(${forkCheck}) && `, "")), false);
  assert.equal(isAllowedRunsOn(safeExpression.replace(`(${forkCheck}) &&`, `(${forkCheck}) ||`)), false);
});

test("rejects expressions without a hosted fallback", () => {
  assert.equal(isAllowedRunsOn(safeExpression.replace(" || 'ubuntu-latest'", "")), false);
  assert.equal(isAllowedRunsOn(safeExpression.replace("'ubuntu-latest'", "'mdc2'")), false);
});

test("rejects pull_request_target workflows that can select self-hosted", () => {
  const unsafe = safeExpression.replace(targetCheck, "github.event_name == 'pull_request_target'");
  const entries = runsOnValues(`on: [pull_request, pull_request_target]
jobs:
  safe:
    runs-on: ${safeExpression}
  unsafe:
    runs-on: ${unsafe}
`);
  assert.deepEqual(entries.map(({ value }) => isAllowedRunsOn(value)), [true, false]);
  assert.equal(isAllowedRunsOn(safeExpression.replace(`${targetCheck} && `, "")), false);
});

test("requires a single expression and a JSON array with self-hosted and mdc2", () => {
  assert.equal(isAllowedRunsOn(`${safeExpression} trailing text`), false);
  assert.equal(isAllowedRunsOn(safeExpression.replace(labels, '["self-hosted","linux"]')), false);
  assert.equal(isAllowedRunsOn(safeExpression.replace(labels, '["mdc2","linux"]')), false);
  assert.equal(isAllowedRunsOn(safeExpression.replace(labels, '["self-hosted","mdc2",]')), false);
  assert.equal(isAllowedRunsOn([safeExpression]), false);
});

test("allows an optional repo kill-switch (vars.* != '...') or matrix switch only as extra AND terms", () => {
  assert.equal(isAllowedRunsOn(ciFastRunner), true);
  assert.equal(isAllowedRunsOn(ciFastRunner.replace("vars.CI_MDC2 != 'off' &&", "vars.CI_MDC2 != 'off' ||")), false);
  assert.equal(isAllowedRunsOn(ciFastRunner.replace(`(${forkCheck}) && `, "")), false);
  const ciChunkRunner = safeExpression
    .replace(labels, labels.replace('"mdc2"', '"mdc2","mdc2-ci"'))
    .replace("&& fromJSON", "&& matrix.mdc2 && fromJSON");
  assert.equal(isAllowedRunsOn(ciChunkRunner), true);
  assert.equal(isAllowedRunsOn(ciChunkRunner.replace("matrix.mdc2 &&", "matrix.mdc2 ||")), false);
});
