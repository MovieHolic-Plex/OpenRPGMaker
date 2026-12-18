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
const ownerMac = ["self-hosted", "macOS", "ARM64", "mac-owner"];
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
  const { plan, packages, mac, publish: publishJob } = workflow.jobs;
  assert.equal(plan["runs-on"], fastRunner.replace(',"mdc2-fast"', ""));
  assert.match(plan.if, /github\.repository == 'MovieHolic-Plex\/OpenRPGMaker'/);
  assert.equal(packages["runs-on"], heavyRunner);
  assert.equal(packages.needs, "plan");
  const clearWorkspace = packages.steps.findIndex(({ run }) => run?.includes('find "$GITHUB_WORKSPACE" -mindepth 1 -maxdepth 1 -exec rm -rf'));
  const checkout = packages.steps.findIndex(({ uses }) => typeof uses === "string" && uses.startsWith("actions/checkout@"));
  const verifyCheckout = packages.steps.findIndex(({ run }) => run?.includes("verify-desktop-dist.mjs --stage checkout"));
  const verifyDist = packages.steps.findIndex(({ run }) => run?.includes("verify-desktop-dist.mjs --stage dist"));
  const electronBuilder = packages.steps.findIndex(({ run }) => run?.includes("npx --no-install electron-builder"));
  const upload = packages.steps.findIndex(({ run }) => run?.includes("gh release upload"));
  assert.ok(clearWorkspace >= 0 && checkout > clearWorkspace, "mdc2 workspace must be cleared before actions/checkout");
  assert.match(packages.steps[checkout].with["sparse-checkout"], /\/tiledata\/worldmap-kit\.lock\.json/);
  assert.ok(verifyCheckout > checkout, "verify-desktop-dist --stage checkout must run after checkout");
  assert.ok(verifyDist > verifyCheckout && verifyDist < electronBuilder, "verify-desktop-dist --stage dist must run before electron-builder");
  assert.ok(upload >= 0);

  // 맥 dmg 는 소유자 맥북에서 굽고, 서명 봉인을 검사한 뒤 올린다.
  assert.deepEqual(mac["runs-on"], ownerMac);
  assert.equal(isAllowedRunsOn(mac["runs-on"], mac.if), true);
  const macBuild = mac.steps.findIndex(({ run }) => run?.includes("--mac dmg --arm64 --x64"));
  const macUpload = mac.steps.findIndex(({ run }) => run?.includes("uploads.github.com"));
  assert.ok(macBuild >= 0 && macUpload > macBuild);
  assert.match(mac.steps[macBuild].run, /codesign --verify --deep --strict/);

  // 발행은 두 업로드가 끝난 뒤 별도 job 에서만, 자산 검증이 통과해야 한다.
  assert.deepEqual(publishJob.needs, ["plan", "packages", "mac"]);
  assert.match(publishJob.if, /needs\.packages\.result/);
  assert.match(publishJob.if, /needs\.mac\.result/);
  const publish = publishJob.steps.findIndex(({ run }) => run?.includes("-F draft=false"));
  assert.ok(publish >= 0);
  assert.match(publishJob.steps[publish].run, /if \[\[ -n "\$bad" \]\]; then[\s\S]*exit 1[\s\S]*-F draft=false/);
  assert.match(publishJob.steps[publish].run, /mac\(\$v\)/);
  assert.match(
    publishJob.steps[publish].run,
    /-X PATCH "repos\/\$GITHUB_REPOSITORY\/releases\/\$id"[\s\S]*?-f tag_name="\$TAG" -F "body=@\$mac_notes"/,
    "draft release body PATCH must pass -f tag_name=\"$TAG\" so GitHub does not turn it into untagged-<hex>",
  );
  assert.match(
    publishJob.steps[publish].run,
    /-X PATCH "repos\/\$GITHUB_REPOSITORY\/releases\/\$id"[\s\S]*?-f tag_name="\$TAG" -F draft=false/,
    "publish PATCH must explicitly pin -f tag_name=\"$TAG\"",
  );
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

const trustedOnly = "${{ contains(fromJSON('[\"push\",\"workflow_dispatch\",\"schedule\"]'), github.event_name) }}";

test("allows the owner Mac labels only behind a trusted-event allowlist condition", () => {
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly), true);
  assert.equal(isAllowedRunsOn(ownerMac, "contains(fromJSON('[\"workflow_dispatch\"]'), github.event_name) && github.ref == 'refs/heads/main'"), true);
  // release 는 저장소 쓰기 권한자만 만든다.
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace('\"schedule\"', '\"schedule\",\"release\"')), true);
  const [{ value, condition }] = runsOnValues(`jobs:\n  mac:\n    if: ${trustedOnly}\n    runs-on: [self-hosted, macOS, ARM64, mac-owner]\n`);
  assert.equal(isAllowedRunsOn(value, condition), true);
});

test("rejects owner Mac labels that fork-controlled events can reach", () => {
  assert.equal(isAllowedRunsOn(ownerMac), false);
  assert.equal(isAllowedRunsOn(ownerMac, "github.event_name != 'pull_request'"), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace('\"schedule\"', '\"pull_request\"')), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace('\"schedule\"', '\"issue_comment\"')), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace('\"schedule\"', '\"release\",\"pull_request_target\"')), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace('[\"push\",\"workflow_dispatch\",\"schedule\"]', "[]")), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace(" }}", " || github.event_name == 'pull_request' }}")), false);
  assert.equal(isAllowedRunsOn(ownerMac, trustedOnly.replace("${{ ", "${{ github.event_name == 'pull_request' || ")), false);
  assert.equal(isAllowedRunsOn([...ownerMac, "mdc2"], trustedOnly), false);
  assert.equal(isAllowedRunsOn(["self-hosted", "macOS", "ARM64"], trustedOnly), false);
  assert.equal(isAllowedRunsOn(["mac-owner"], trustedOnly), false);
});

test("mac-onboarding sends pull requests to hosted macOS and trusted events to the owner Mac", () => {
  const workflow = load(workflowSource("mac-onboarding"));
  const jobs = Object.fromEntries(runsOnValues(workflowSource("mac-onboarding")).map((entry) => [entry.job, entry]));
  assert.equal(jobs["launcher-and-private-setup"].value, "macos-latest");
  assert.equal(jobs["launcher-and-private-setup"].condition, "github.event_name == 'pull_request'");
  assert.deepEqual(jobs["owner-mac"].value, ownerMac);
  assert.equal(isAllowedRunsOn(jobs["owner-mac"].value, jobs["owner-mac"].condition), true);
  assert.ok(!Object.hasOwn(workflow.on, "pull_request_target"));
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
