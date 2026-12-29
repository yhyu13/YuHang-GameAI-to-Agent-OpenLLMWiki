import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { execFileSync, execSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import * as wikiLint from '../bin/wiki-lint.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..');

function sha256Text(s) {
  return crypto.createHash('sha256').update(s, 'utf8').digest('hex');
}

function writeFiles(baseDir, files) {
  for (const [rel, content] of Object.entries(files)) {
    const full = path.join(baseDir, rel);
    fs.mkdirSync(path.dirname(full), { recursive: true });
    fs.writeFileSync(full, content, 'utf8');
  }
}

function withTempDir(prefix, fn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), prefix));
  try {
    return fn(dir);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function buildHealthyV2Fixture() {
  const rawGood = '# Raw Good Evidence\nLine 2 empirical observation\nLine 3 scope condition\n';
  const rawBad = '# Raw Counterexample\nLine 2 disproves universal claim\n';
  const rawForecast = '# Raw 2028 Forecast\nLine 2 future hardware projection\n';

  const hashGood12 = sha256Text('# Raw Good Evidence\nLine 2 empirical observation');
  const hashGood23 = sha256Text('Line 2 empirical observation\nLine 3 scope condition');
  const hashBad12 = sha256Text('# Raw Counterexample\nLine 2 disproves universal claim');
  const hashForecast12 = sha256Text('# Raw 2028 Forecast\nLine 2 future hardware projection');

  return {
    'ontology-schema.json': JSON.stringify({ schema_version: '2.0.0' }, null, 2),
    'raw/good.md': rawGood,
    'raw/bad.md': rawBad,
    'raw/forecast.md': rawForecast,
    'bin/mock-gate.mjs': '// mock gate\n',
    'entity/e-core.md': `---
type: entity
category: concept
status: solid
created: 2026-12-29
updated: 2026-12-29
---
# Core Entity
### 定义
Core definition.
`,
    'entity/e-sub.md': `---
type: entity
category: pattern
status: solid
created: 2026-12-29
updated: 2026-12-29
depends_on:
  - "[[entity/e-core]]"
---
# Sub Entity
### 定义
Sub definition.
`,
    'entity/e-third.md': `---
type: entity
category: tool
status: provisional
created: 2026-12-29
updated: 2026-12-29
---
# Third Entity
### 定义
Third definition.
`,
    'synthesis/s-overview.md': `---
type: synthesis
topic: "Overview Synthesis"
entities:
  - "[[entity/e-core]]"
  - "[[entity/e-sub]]"
  - "[[entity/e-third]]"
status: solid
updated: 2026-12-29
---
# Overview
`,
    'debates/c-base.md': `---
target_card: "conclusion/c-base"
verdict_status: conditional
counsel_run_id: "run-counsel-001"
prosecutor_run_id: "run-prosecutor-002"
judge_run_id: "run-judge-003"
---
# Sealed Debate Receipt for c-base
`,
    'debates/c-downstream.md': `---
target_card: "conclusion/c-downstream"
verdict_status: guard
counsel_run_id: "run-counsel-011"
prosecutor_run_id: "run-prosecutor-012"
judge_run_id: "run-judge-013"
---
# Sealed Debate Receipt for c-downstream
`,
    'debates/c-forecast.md': `---
target_card: "conclusion/c-forecast"
verdict_status: agnostic
counsel_run_id: "run-counsel-021"
prosecutor_run_id: "run-prosecutor-022"
judge_run_id: "run-judge-023"
---
# Sealed Debate Receipt for c-forecast
`,
    'conclusion/c-base.md': `---
type: conclusion
claim: "在限定边界条件下观测规律稳定成立且具备可复现证据支撑"
status: conditional
confidence: high-inference
scope_boundary: "Node 22.x on Windows/Linux with UTF-8 normalized inputs"
evidence_sources:
  - "[[raw/good.md#L1-L2|Good Evidence Alias]]"
evidence_hashes:
  - "raw/good.md#L1-L2:${hashGood12}"
related_entities:
  - "[[entity/e-core]]"
supersedes:
  - "[[conclusion/c-base--refuted]]"
falsification_condition: "当在相同边界条件下出现可复现反例时本条件结论失效"
strongest_dissent: "极端并发输入可能触发未覆盖的竞态分支导致边界偏移"
debate_ref: "debates/c-base.md"
updated: 2026-12-29
---
# Bounded Conditional Claim
`,
    'conclusion/c-base--refuted.md': `---
type: conclusion
claim: "该观测规律在所有无约束环境下无条件普适成立"
status: refuted
confidence: fact
scope_boundary: "Universal unconstrained environment across all runtimes"
counterexample: "raw/bad.md#L1-L2 展示了无隔离环境下的明确反例失败记录"
lineage_parent: "conclusion/c-base"
superseded_by: "[[conclusion/c-base]]"
evidence_sources:
  - "[[raw/bad.md#L1-L2]]"
evidence_hashes:
  - "raw/bad.md#L1-L2:${hashBad12}"
related_entities:
  - "[[entity/e-core]]"
falsification_condition: "已被反例证伪，仅保留于辅助账本防止重复踩坑"
strongest_dissent: "原普适主张在早期的单样本测试中曾看似成立"
debate_ref: "debates/c-base.md"
updated: 2026-12-29
---
# Refuted Universal Claim
`,
    'conclusion/c-downstream.md': `---
type: conclusion
claim: "下游工程门禁必须强制执行隔离检查以阻断非受控环境写入污染"
status: guard
confidence: fact
scope_boundary: "CI and local pre-commit execution across active repositories"
depends_on:
  - "[[conclusion/c-base]]"
applies_to:
  - "repo:yuhang-openllmwiki"
enforced_by:
  - "bin/mock-gate.mjs"
evidence_sources:
  - "[[raw/good.md#L2-L3]]"
evidence_hashes:
  - "raw/good.md#L2-L3:${hashGood23}"
related_entities:
  - "[[entity/e-sub]]"
falsification_condition: "若底层运行时提供零开销硬件级只读快照保证则无需脚本门禁"
strongest_dissent: "门禁脚本增加了每次提交前的毫秒级静态校验耗时"
debate_ref: "debates/c-downstream.md"
updated: 2026-12-29
---
# Downstream Guard Claim
`,
    'conclusion/c-forecast.md': `---
type: conclusion
claim: "2028 年下一代架构将彻底消除软件级图元排序开销"
status: agnostic
confidence: hypothesis
scope_boundary: "2028 mainstream discrete GPU hardware generation"
agnostic_reason: "forecast_hypothesis"
decisive_test: "2028 年主流显卡发布后实测千万图元无排序光追帧耗时是否低于 1ms"
evidence_sources:
  - "[[raw/forecast.md#L1-L2]]"
evidence_hashes:
  - "raw/forecast.md#L1-L2:${hashForecast12}"
related_entities:
  - "[[entity/e-third]]"
falsification_condition: "若 2028 年旗舰 GPU 仍保留软件基数排序管线则预测不成立"
strongest_dissent: "半透明前向累积混合会破坏硬件光追的 Early-Out 吞吐效率"
debate_ref: "debates/c-forecast.md"
updated: 2026-12-29
---
# Agnostic Forecast Claim
`,
  };
}

test('schema.json and ontology-schema.json are upgraded to v2.0.0 with epistemic zones and ONTO-01..08', () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'package.json'), 'utf8'));
  assert.equal(pkg.version, '2.0.0');
  assert.equal(pkg.scripts.test, 'node --test tests/*.test.mjs');

  const schema = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'schema.json'), 'utf8'));
  assert.equal(schema.schema_version, '2.0.0');
  assert.deepEqual(schema.definitions.entity.status?.enum || schema.definitions.entity.properties.status.enum, [
    'provisional',
    'solid',
    'contested',
    'archived',
  ]);
  assert.deepEqual(schema.definitions.synthesis.properties.status.enum, [
    'provisional',
    'solid',
    'contested',
    'archived',
  ]);
  assert.deepEqual(schema.definitions.conclusion.properties.status.enum, [
    'verified',
    'conditional',
    'guard',
    'refuted',
    'agnostic',
    'archived',
  ]);

  const req = new Set(schema.definitions.conclusion.required);
  for (const field of [
    'type',
    'claim',
    'status',
    'confidence',
    'scope_boundary',
    'evidence_sources',
    'evidence_hashes',
    'related_entities',
    'falsification_condition',
    'strongest_dissent',
    'debate_ref',
    'updated',
  ]) {
    assert.ok(req.has(field), `schema.json conclusion.required missing ${field}`);
  }
  const cProps = schema.definitions.conclusion.properties;
  assert.equal(cProps.scope_boundary.minLength, 10);
  assert.equal(cProps.counterexample.minLength, 10);
  assert.deepEqual(cProps.agnostic_reason.enum, [
    'untested',
    'forecast_hypothesis',
    'contested_tie',
    'insufficient_evidence',
  ]);
  assert.equal(cProps.decisive_test.minLength, 10);
  assert.equal(cProps.lineage_parent.type, 'string');

  const onto = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'ontology-schema.json'), 'utf8'));
  assert.equal(onto.schema_version, '2.0.0');
  assert.deepEqual(onto.epistemic_zones.truth_core.statuses, ['verified', 'conditional', 'guard']);
  assert.equal(onto.epistemic_zones.truth_core.assertable, true);
  assert.deepEqual(onto.epistemic_zones.auxiliary.statuses, ['refuted', 'agnostic']);
  assert.equal(onto.epistemic_zones.auxiliary.assertable, false);
  assert.equal(onto.epistemic_zones.auxiliary.do_not_assert, true);
  assert.deepEqual(onto.epistemic_zones.archived.statuses, ['archived']);
  assert.equal(onto.epistemic_zones.archived.assertable, false);

  assert.deepEqual(onto.typed_edges.related_entities.from, ['conclusion']);
  assert.deepEqual(onto.typed_edges.related_entities.to, ['entity']);
  assert.deepEqual(onto.typed_edges.includes_entity.from, ['synthesis']);
  assert.deepEqual(onto.typed_edges.includes_entity.to, ['entity']);

  const invIds = onto.invariants.map((x) => x.id);
  for (const code of ['ONTO-01', 'ONTO-02', 'ONTO-03', 'ONTO-04', 'ONTO-05', 'ONTO-06', 'ONTO-07', 'ONTO-08']) {
    assert.ok(invIds.includes(code), `ontology-schema.json missing invariant ${code}`);
  }
});

test('bin/wiki-lint.mjs exports all required v2 symbols and helper semantics', () => {
  assert.deepEqual(wikiLint.TRUTH_CORE_STATUSES, ['verified', 'conditional', 'guard']);
  assert.deepEqual(wikiLint.AUXILIARY_STATUSES, ['refuted', 'agnostic']);
  for (const fn of [
    'epistemicZoneOf',
    'parseFrontmatter',
    'normalizeCardId',
    'parseEvidenceSpan',
    'computeFragmentSha256',
    'verifyDebateReceiptQuick',
    'computeBlastRadius',
    'computeSourceWithdrawal',
    'runWikiLint',
  ]) {
    assert.equal(typeof wikiLint[fn], 'function', `Missing exported function ${fn}`);
  }

  assert.equal(wikiLint.epistemicZoneOf('verified'), 'truth_core');
  assert.equal(wikiLint.epistemicZoneOf('conditional'), 'truth_core');
  assert.equal(wikiLint.epistemicZoneOf('guard'), 'truth_core');
  assert.equal(wikiLint.epistemicZoneOf('refuted'), 'auxiliary');
  assert.equal(wikiLint.epistemicZoneOf('agnostic'), 'auxiliary');
  assert.equal(wikiLint.epistemicZoneOf('archived'), 'archived');
  assert.equal(wikiLint.epistemicZoneOf('solid'), 'legacy_v1');
  assert.equal(wikiLint.epistemicZoneOf('provisional'), 'legacy_v1');

  const parsedFm = wikiLint.parseFrontmatter(
    '---\nclaim: "Quoted \\"inner\\" and $O(\\log N)$"\nitems: ["a", \'b\']\nlist:\n  - "item \\"1\\""\n---\nBody\n',
  );
  assert.equal(parsedFm.frontmatter.claim, 'Quoted "inner" and $O(\\log N)$');
  assert.deepEqual(parsedFm.frontmatter.items, ['a', 'b']);
  assert.deepEqual(parsedFm.frontmatter.list, ['item "1"']);
});

test('parseEvidenceSpan strips quotes, wikilinks, and |alias display suffixes (Review Focus #2)', () => {
  const s1 = wikiLint.parseEvidenceSpan('"[[./raw\\docs\\note.md#L10-L20|Display Alias]]"');
  assert.deepEqual(s1, {
    rawPath: 'raw/docs/note.md',
    startLine: 10,
    endLine: 20,
    canonicalSpan: 'raw/docs/note.md#L10-L20',
  });

  const s2 = wikiLint.parseEvidenceSpan('[[raw/docs/note.md#L7|Single Line]]');
  assert.deepEqual(s2, {
    rawPath: 'raw/docs/note.md',
    startLine: 7,
    endLine: 7,
    canonicalSpan: 'raw/docs/note.md#L7-L7',
  });

  const s3 = wikiLint.parseEvidenceSpan('[[raw/docs/note.md|No Lines]]');
  assert.equal(s3.rawPath, 'raw/docs/note.md');
  assert.equal(s3.startLine, null);
  assert.equal(s3.endLine, null);

  assert.equal(wikiLint.parseEvidenceSpan('   '), null);
});

test('computeFragmentSha256 normalizes CRLF vs LF and rejects out-of-bounds spans (Review Focus #1)', () => {
  const lfTrailing = 'alpha\nbeta\n';
  const crlfTrailing = 'alpha\r\nbeta\r\n';
  const lfNoTrailing = 'alpha\nbeta';

  const h1 = wikiLint.computeFragmentSha256(lfTrailing, 1, 2);
  const h2 = wikiLint.computeFragmentSha256(crlfTrailing, 1, 2);
  const h3 = wikiLint.computeFragmentSha256(lfNoTrailing, 1, 2);
  assert.equal(h1, sha256Text('alpha\nbeta'));
  assert.equal(h1, h2);
  assert.equal(h1, h3);

  const outOfBounds = (() => {
    try {
      return wikiLint.computeFragmentSha256(lfTrailing, 1, 3);
    } catch {
      return null;
    }
  })();
  assert.equal(outOfBounds, null);

  const reversed = (() => {
    try {
      return wikiLint.computeFragmentSha256(lfTrailing, 2, 1);
    } catch {
      return null;
    }
  })();
  assert.equal(reversed, null);
});

test('healthy v2 fixture passes strictV2 lint under both LF and CRLF raw files', () => {
  withTempDir('wiki-v2-healthy-', (dir) => {
    writeFiles(dir, buildHealthyV2Fixture());
    const resLf = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.equal(resLf.ok, true, JSON.stringify(resLf.errors));

    // Rewrite raw/good.md with CRLF line endings; CON-09 hash must remain valid
    const rawGoodPath = path.join(dir, 'raw/good.md');
    const crlf = fs.readFileSync(rawGoodPath, 'utf8').replace(/\r?\n/g, '\r\n');
    fs.writeFileSync(rawGoodPath, crlf, 'utf8');
    const resCrlf = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.equal(resCrlf.ok, true, JSON.stringify(resCrlf.errors));
  });
});

test('M1.3 RAW-01 allows newly staged raw/ files (diff-filter=A) and blocks modified tracked raw/ files (diff-filter=M)', () => {
  withTempDir('wiki-v2-gitraw-', (dir) => {
    writeFiles(dir, buildHealthyV2Fixture());
    execSync('git init', { cwd: dir, stdio: 'ignore' });
    execSync('git config user.email "test@example.com"', { cwd: dir, stdio: 'ignore' });
    execSync('git config user.name "Test Runner"', { cwd: dir, stdio: 'ignore' });
    execSync('git add .', { cwd: dir, stdio: 'ignore' });
    execSync('git commit -m "initial"', { cwd: dir, stdio: 'ignore' });

    // Newly added & staged raw file (A) must be allowed
    writeFiles(dir, { 'raw/newly-ingested.md': '# Brand New Primary Benchmark\nLine 2\n' });
    execSync('git add raw/newly-ingested.md', { cwd: dir, stdio: 'ignore' });
    const resAdded = wikiLint.runWikiLint(dir, { checkGitRaw: true });
    assert.equal(
      resAdded.errors.some((e) => e.code === 'RAW-01'),
      false,
      `Newly staged raw/ file should not trigger RAW-01: ${JSON.stringify(resAdded.errors)}`,
    );

    // Modifying a tracked raw file (M) must trigger RAW-01
    fs.appendFileSync(path.join(dir, 'raw/forecast.md'), 'Tampered line\n', 'utf8');
    const resModified = wikiLint.runWikiLint(dir, { checkGitRaw: true });
    assert.equal(resModified.ok, false);
    assert.ok(resModified.errors.some((e) => e.code === 'RAW-01' && e.file === 'raw/forecast.md'));
  });
});

test('M1.1 CON-08 rejects missing #La-Lb in strictV2 and out-of-bounds #L99999 in both strictV2 and compat-v1', () => {
  withTempDir('wiki-v2-con08-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['conclusion/c-base.md'] = f['conclusion/c-base.md'].replace(
      'raw/good.md#L1-L2|Good Evidence Alias',
      'raw/good.md|Missing Line Anchor',
    );
    writeFiles(dir, f);
    const resMissingSpan = wikiLint.runWikiLint(dir, { checkGitRaw: false, strictV2: true });
    assert.ok(resMissingSpan.errors.some((e) => e.code === 'CON-08'));

    // Out-of-bounds #L99999 must fail even when strictV2: false
    const f2 = buildHealthyV2Fixture();
    f2['conclusion/c-base.md'] = f2['conclusion/c-base.md'].replace(
      'raw/good.md#L1-L2|Good Evidence Alias',
      'raw/good.md#L99999-L100000',
    );
    const dir2 = path.join(dir, 'oob');
    writeFiles(dir2, f2);
    const resOobV2 = wikiLint.runWikiLint(dir2, { checkGitRaw: false, strictV2: true });
    assert.ok(resOobV2.errors.some((e) => e.code === 'CON-08'));
    const resOobV1 = wikiLint.runWikiLint(dir2, { checkGitRaw: false, strictV2: false });
    assert.ok(resOobV1.errors.some((e) => e.code === 'CON-08'));
  });
});

test('M1.2 CON-09 catches 1-char raw tamper and missing scope_boundary', () => {
  withTempDir('wiki-v2-con09-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['raw/good.md'] = f['raw/good.md'].replace('observation', 'observatioX');
    writeFiles(dir, f);
    const resTamper = wikiLint.runWikiLint(dir, { checkGitRaw: false, strictV2: true });
    assert.ok(resTamper.errors.some((e) => e.code === 'CON-09'));

    const dir2 = path.join(dir, 'short-scope');
    const f2 = buildHealthyV2Fixture();
    f2['conclusion/c-base.md'] = f2['conclusion/c-base.md'].replace(
      'scope_boundary: "Node 22.x on Windows/Linux with UTF-8 normalized inputs"',
      'scope_boundary: "too short"',
    );
    writeFiles(dir2, f2);
    const resScope = wikiLint.runWikiLint(dir2, { checkGitRaw: false, strictV2: true });
    assert.ok(resScope.errors.some((e) => e.code === 'CON-09'));
  });
});

test('ONTO-01..08 enforce endpoint kinds, zone purity, receipt isolation, and acyclicity', () => {
  // ONTO-01: entity declaring contradicts -> endpoint kind mismatch
  withTempDir('wiki-v2-onto01-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['entity/e-sub.md'] = f['entity/e-sub.md'].replace(
      'depends_on:\n  - "[[entity/e-core]]"',
      'depends_on:\n  - "[[entity/e-core]]"\ncontradicts:\n  - "[[conclusion/c-base]]"',
    );
    writeFiles(dir, f);
    const res = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.ok(res.errors.some((e) => e.code === 'ONTO-01' && e.file === 'entity/e-sub.md'));
  });

  // ONTO-02: two truth_core conclusions linked by contradicts
  withTempDir('wiki-v2-onto02-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['conclusion/c-downstream.md'] = f['conclusion/c-downstream.md'].replace(
      'depends_on:\n  - "[[conclusion/c-base]]"',
      'contradicts:\n  - "[[conclusion/c-base]]"',
    );
    writeFiles(dir, f);
    const res = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.ok(res.errors.some((e) => e.code === 'ONTO-02'));
  });

  // ONTO-03: truth_core conclusion depends_on agnostic/refuted conclusion
  withTempDir('wiki-v2-onto03-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['conclusion/c-downstream.md'] = f['conclusion/c-downstream.md'].replace(
      'depends_on:\n  - "[[conclusion/c-base]]"',
      'depends_on:\n  - "[[conclusion/c-forecast]]"',
    );
    writeFiles(dir, f);
    const res = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.ok(res.errors.some((e) => e.code === 'ONTO-03'));
  });

  // M1.8 & M1.9 ONTO-04: supersedes pointing to truth_core card + cycle in depends_on
  withTempDir('wiki-v2-onto04-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['conclusion/c-downstream.md'] = f['conclusion/c-downstream.md'].replace(
      'depends_on:\n  - "[[conclusion/c-base]]"',
      'supersedes:\n  - "[[conclusion/c-base]]"',
    );
    writeFiles(dir, f);
    const resSupTruth = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.ok(resSupTruth.errors.some((e) => e.code === 'ONTO-04'));

    const dirCyc = path.join(dir, 'cycle');
    const fCyc = buildHealthyV2Fixture();
    fCyc['entity/e-core.md'] = fCyc['entity/e-core.md'].replace(
      'updated: 2026-12-29\n---',
      'updated: 2026-12-29\ndepends_on:\n  - "[[entity/e-sub]]"\n---',
    );
    writeFiles(dirCyc, fCyc);
    const resCyc = wikiLint.runWikiLint(dirCyc, { checkGitRaw: false });
    assert.ok(resCyc.errors.some((e) => e.code === 'ONTO-04'));
  });

  // ONTO-06: legacy status=solid fails in strictV2, passes in strictV2: false
  withTempDir('wiki-v2-onto06-', (dir) => {
    const f = buildHealthyV2Fixture();
    delete f['conclusion/c-base--refuted.md'];
    delete f['conclusion/c-downstream.md'];
    delete f['conclusion/c-forecast.md'];
    f['conclusion/c-base.md'] = f['conclusion/c-base.md']
      .replace('status: conditional', 'status: solid')
      .replace('supersedes:\n  - "[[conclusion/c-base--refuted]]"\n', '');
    writeFiles(dir, f);
    const resStrict = wikiLint.runWikiLint(dir, { checkGitRaw: false, strictV2: true });
    assert.ok(resStrict.errors.some((e) => e.code === 'ONTO-06'));
    const resCompat = wikiLint.runWikiLint(dir, { checkGitRaw: false, strictV2: false });
    assert.equal(resCompat.ok, true, JSON.stringify(resCompat.errors));
  });

  // M1.4 ONTO-07: single-session fake debate receipt (counsel_run_id === prosecutor_run_id)
  withTempDir('wiki-v2-onto07-', (dir) => {
    const f = buildHealthyV2Fixture();
    f['debates/c-base.md'] = f['debates/c-base.md'].replace(
      'prosecutor_run_id: "run-prosecutor-002"',
      'prosecutor_run_id: "run-counsel-001"',
    );
    writeFiles(dir, f);
    const res = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.ok(res.errors.some((e) => e.code === 'ONTO-07'));
  });

  // M1.6 & M1.7 ONTO-08: verified+hypothesis, refuted missing counterexample, refuted with applies_to, agnostic missing decisive_test
  withTempDir('wiki-v2-onto08-', (dir) => {
    const f1 = buildHealthyV2Fixture();
    f1['conclusion/c-base.md'] = f1['conclusion/c-base.md'].replace(
      'confidence: high-inference',
      'confidence: hypothesis',
    );
    const d1 = path.join(dir, 'hyp-in-truth');
    writeFiles(d1, f1);
    assert.ok(wikiLint.runWikiLint(d1, { checkGitRaw: false }).errors.some((e) => e.code === 'ONTO-08'));

    const f2 = buildHealthyV2Fixture();
    f2['conclusion/c-base--refuted.md'] = f2['conclusion/c-base--refuted.md'].replace(
      /counterexample:.*\n/,
      'applies_to:\n  - "repo:should-not-bind"\n',
    );
    const d2 = path.join(dir, 'refuted-applies');
    writeFiles(d2, f2);
    const r2 = wikiLint.runWikiLint(d2, { checkGitRaw: false });
    assert.ok(
      r2.errors.filter((e) => e.code === 'ONTO-08' && e.file === 'conclusion/c-base--refuted.md').length >= 2,
    );

    const f3 = buildHealthyV2Fixture();
    f3['conclusion/c-forecast.md'] = f3['conclusion/c-forecast.md'].replace(/decisive_test:.*\n/, '');
    const d3 = path.join(dir, 'agnostic-missing-test');
    writeFiles(d3, f3);
    assert.ok(wikiLint.runWikiLint(d3, { checkGitRaw: false }).errors.some((e) => e.code === 'ONTO-08'));
  });
});

test('Review Focus #4 computeSourceWithdrawal propagates ONLY reverse depends_on without contaminating supersedes', () => {
  withTempDir('wiki-v2-withdraw-', (dir) => {
    writeFiles(dir, buildHealthyV2Fixture());
    const lint = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.equal(lint.ok, true);

    // Withdrawing raw/bad.md (cited only by c-base--refuted) must NOT contaminate c-base (which supersedes c-base--refuted) or c-downstream
    const wBad = wikiLint.computeSourceWithdrawal(lint.cards, lint.edges, './raw\\bad.md');
    assert.equal(wBad.rawPath, 'raw/bad.md');
    assert.equal(wBad.exists, true);
    assert.deepEqual(wBad.impactedTruthCore, []);
    assert.deepEqual(wBad.impactedAuxiliary, ['conclusion/c-base--refuted']);
    assert.deepEqual(wBad.canonicalRootIds, ['conclusion/c-base']);
    assert.deepEqual(wBad.impactedExternal, []);

    // Withdrawing raw/good.md impacts c-base and transitively c-downstream (via depends_on) + repo:yuhang-openllmwiki
    const wGood = wikiLint.computeSourceWithdrawal(lint.cards, lint.edges, 'raw/good.md');
    assert.equal(wGood.exists, true);
    assert.deepEqual(wGood.impactedTruthCore, ['conclusion/c-base', 'conclusion/c-downstream']);
    assert.deepEqual(wGood.impactedAuxiliary, []);
    assert.deepEqual(wGood.canonicalRootIds, ['conclusion/c-base', 'conclusion/c-downstream']);
    assert.deepEqual(wGood.impactedExternal, [
      { from: 'conclusion/c-downstream', type: 'applies_to', target: 'repo:yuhang-openllmwiki' },
    ]);

    // CLI --withdraw --json works
    const cliJson = JSON.parse(
      execFileSync(
        process.execPath,
        [path.join(REPO_ROOT, 'bin/wiki-lint.mjs'), '--root', dir, '--withdraw', 'raw/bad.md', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.deepEqual(cliJson.impactedTruthCore, []);
    assert.deepEqual(cliJson.impactedAuxiliary, ['conclusion/c-base--refuted']);
    assert.deepEqual(cliJson.canonicalRootIds, ['conclusion/c-base']);
  });
});

test('CON-02 allows 5..90 char claims without warning, warns >90 (CON-W1), and errors <5', () => {
  withTempDir('wiki-v2-claimlen-', (dir) => {
    const f = buildHealthyV2Fixture();
    const claim75 = 'A'.repeat(75);
    f['conclusion/c-base.md'] = f['conclusion/c-base.md'].replace(
      /claim: ".*"/,
      `claim: "${claim75}"`,
    );
    writeFiles(dir, f);
    const r75 = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.equal(r75.ok, true);
    assert.equal(r75.warnings.some((w) => w.code === 'CON-W1'), false);

    const d95 = path.join(dir, 'long');
    const f95 = buildHealthyV2Fixture();
    f95['conclusion/c-base.md'] = f95['conclusion/c-base.md'].replace(
      /claim: ".*"/,
      `claim: "${'B'.repeat(95)}"`,
    );
    writeFiles(d95, f95);
    const r95 = wikiLint.runWikiLint(d95, { checkGitRaw: false });
    assert.equal(r95.ok, true);
    assert.equal(r95.warnings.some((w) => w.code === 'CON-W1'), true);

    const dShort = path.join(dir, 'short');
    const fShort = buildHealthyV2Fixture();
    fShort['conclusion/c-base.md'] = fShort['conclusion/c-base.md'].replace(
      /claim: ".*"/,
      'claim: "abcd"',
    );
    writeFiles(dShort, fShort);
    const rShort = wikiLint.runWikiLint(dShort, { checkGitRaw: false });
    assert.equal(rShort.ok, false);
    assert.equal(rShort.errors.some((e) => e.code === 'CON-02'), true);
  });
});

test('verifyDebateReceiptQuick and archived conclusion edge cases + supersedes cycle (M1.9)', () => {
  withTempDir('wiki-v2-receipts-', (dir) => {
    const f = buildHealthyV2Fixture();
    const hashGood12 = sha256Text('# Raw Good Evidence\nLine 2 empirical observation');
    f['conclusion/c-retired.md'] = `---
type: conclusion
claim: "已归档的历史重复卡片无需强制绑定三席辩论回执"
status: archived
confidence: hypothesis
scope_boundary: "Retired historical duplicate schema card"
evidence_sources:
  - "[[raw/good.md#L1-L2]]"
evidence_hashes:
  - "raw/good.md#L1-L2:${hashGood12}"
related_entities:
  - "[[entity/e-core]]"
falsification_condition: "已归档卡片不再参与断言与下游依赖推导"
strongest_dissent: "保留归档文件用于审计历史演化链接完整性"
updated: 2026-12-29
---
# Archived Card
`;
    writeFiles(dir, f);
    const rArchived = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    assert.equal(rArchived.ok, true, JSON.stringify(rArchived.errors));

    // Direct verifyDebateReceiptQuick checks
    assert.equal(
      wikiLint.verifyDebateReceiptQuick(dir, 'conclusion/c-base', 'conditional', 'debates/c-base.md').ok,
      true,
    );
    assert.equal(
      wikiLint.verifyDebateReceiptQuick(dir, 'conclusion/c-base--refuted', 'refuted', 'debates/c-base.md').ok,
      true,
    );
    assert.equal(
      wikiLint.verifyDebateReceiptQuick(dir, 'conclusion/c-base', 'verified', 'debates/c-base.md').ok,
      false,
    );
    assert.equal(
      wikiLint.verifyDebateReceiptQuick(dir, 'conclusion/c-other', 'conditional', 'debates/c-base.md').ok,
      false,
    );
    assert.equal(
      wikiLint.verifyDebateReceiptQuick(dir, 'conclusion/c-base', 'conditional', '../outside.md').ok,
      false,
    );

    // Cycle in supersedes -> ONTO-04
    const dSupCyc = path.join(dir, 'sup-cycle');
    const fSup = buildHealthyV2Fixture();
    fSup['conclusion/c-forecast.md'] = fSup['conclusion/c-forecast.md'].replace(
      'updated: 2026-12-29\n---',
      'supersedes:\n  - "[[conclusion/c-base--refuted]]"\nupdated: 2026-12-29\n---',
    );
    fSup['conclusion/c-base--refuted.md'] = fSup['conclusion/c-base--refuted.md']
      .replace('superseded_by: "[[conclusion/c-base]]"', 'supersedes:\n  - "[[conclusion/c-forecast]]"');
    fSup['conclusion/c-base.md'] = fSup['conclusion/c-base.md'].replace(
      'supersedes:\n  - "[[conclusion/c-base--refuted]]"\n',
      '',
    );
    writeFiles(dSupCyc, fSup);
    const rSupCyc = wikiLint.runWikiLint(dSupCyc, { checkGitRaw: false });
    assert.ok(rSupCyc.errors.some((e) => e.code === 'ONTO-04' && e.msg.includes('演化闭环')));
  });
});

// ============================================================================
// Task 3 Tests: Dual-Target Ontology Compiler (v2 JSON + HTML + RDF/SHACL) & query-ontology CLI
// ============================================================================

const GENERATE_ONTO_SCRIPT = path.join(REPO_ROOT, 'skills/wiki-visualize/scripts/generate-ontology.mjs');
const QUERY_ONTO_SCRIPT = path.join(REPO_ROOT, 'bin/query-ontology.mjs');
const VENV_PYTHON = 'C:/Git-repo-AI/.scratch/wiki-ontology-debate/.venv/Scripts/python.exe';

function buildRichV2OntologyFixture() {
  const f = buildHealthyV2Fixture();
  // Add Chinese + "quotes" + LaTeX $O(\log N)$ + entity-mediated depends_on chain + unreferenced raw file + archived conclusion
  const rawLatex = '# 中文证据与复杂度\nLine 2 complexity is "strict" $O(\\log N)$ under tree index\n';
  const hashLatex12 = sha256Text('# 中文证据与复杂度\nLine 2 complexity is "strict" $O(\\log N)$ under tree index');
  const hashGood12 = sha256Text('# Raw Good Evidence\nLine 2 empirical observation');

  f['raw/中文-latex.md'] = rawLatex;
  f['raw/unreferenced.md'] = '# Unreferenced Raw Note\nLine 2 unused yet\n';

  // Entity that depends_on conclusion/c-base, and a verified conclusion depending on that entity (tests M4 parity across entity chains!)
  f['entity/e-bridge-中文.md'] = `---
type: entity
category: architecture
status: solid
created: 2026-12-29
updated: 2026-12-29
depends_on:
  - "[[conclusion/c-base]]"
---
# 中文桥接实体 "Bridge" $O(\\log N)$
### 定义
Bridges conclusion to downstream claim via entity depends_on.
`;

  f['debates/c-latex.md'] = `---
target_card: "conclusion/c-latex-中文"
verdict_status: verified
counsel_run_id: "run-counsel-101"
prosecutor_run_id: "run-prosecutor-102"
judge_run_id: "run-judge-103"
---
# Debate Receipt for c-latex-中文
`;

  f['conclusion/c-latex-中文.md'] = `---
type: conclusion
claim: "中文结论：\\"引号\\"与 LaTeX $O(\\\\log N)$ 转义在桥接依赖下零语法错误"
status: verified
confidence: fact
scope_boundary: "UTF-8 Turtle parser with \\"quoted\\" literals and $O(\\\\log N)$ math"
depends_on:
  - "[[entity/e-bridge-中文]]"
contradicts:
  - "[[conclusion/c-forecast]]"
evidence_sources:
  - "[[raw/中文-latex.md#L1-L2|中文 LaTeX 证据]]"
evidence_hashes:
  - "raw/中文-latex.md#L1-L2:${hashLatex12}"
related_entities:
  - "[[entity/e-bridge-中文]]"
falsification_condition: "若 rdflib 解析 \\"引号\\" 或 $O(\\\\log N)$ 抛出 BadSyntax 则本结论证伪"
strongest_dissent: "手写字符串拼接极易遗漏反斜杠先转义顺序导致语法崩溃"
debate_ref: "debates/c-latex.md"
updated: 2026-12-29
---
# Latex & Chinese Claim
`;

  f['conclusion/c-archived.md'] = `---
type: conclusion
claim: "已归档旧结论：不参与 Truth Core 亦不计入活跃辅助撤稿集合"
status: archived
confidence: hypothesis
scope_boundary: "Historical archived schema migration record"
depends_on:
  - "[[conclusion/c-base]]"
evidence_sources:
  - "[[raw/good.md#L1-L2]]"
evidence_hashes:
  - "raw/good.md#L1-L2:${hashGood12}"
related_entities:
  - "[[entity/e-core]]"
falsification_condition: "归档卡片永不发射 assertedTruth true 亦不进入撤稿活跃集"
strongest_dissent: "保留在仓库中以供历史演化审计溯源"
updated: 2026-12-29
---
# Archived Claim
`;

  return f;
}

test('Task 3.1: package.json defines ontology:query and ontology:verify-rdf, and generate-ontology.mjs exports v2 API cleanly', async () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, 'package.json'), 'utf8'));
  assert.equal(pkg.scripts['ontology:query'], 'node bin/query-ontology.mjs');
  assert.equal(pkg.scripts['ontology:verify-rdf'], 'node bin/query-ontology.mjs verify-rdf');

  const genMod = await import('../skills/wiki-visualize/scripts/generate-ontology.mjs');
  assert.equal(typeof genMod.buildOntologyModel, 'function');
  assert.equal(typeof genMod.emitRdfArtifacts, 'function');
});

test('Task 3.2: buildOntologyModel compiles v2 dual-zone model (< 1000 ms) and hashes debates/*.md', async () => {
  const genMod = await import('../skills/wiki-visualize/scripts/generate-ontology.mjs');
  assert.equal(typeof genMod.buildOntologyModel, 'function');
  assert.equal(typeof genMod.emitRdfArtifacts, 'function');

  withTempDir('wiki-onto-v2-model-', (dir) => {
    writeFiles(dir, buildRichV2OntologyFixture());

    const t0 = performance.now();
    const model = genMod.buildOntologyModel(dir);
    const lint = wikiLint.runWikiLint(dir, { checkGitRaw: false });
    const outRdfDir = path.join(dir, 'reports/derived/ontology/rdf');
    genMod.emitRdfArtifacts(model, lint, outRdfDir);
    const elapsedMs = performance.now() - t0;
    assert.ok(elapsedMs < 1000, `Expected ontology v2 compile < 1000ms, got ${elapsedMs.toFixed(1)}ms`);

    assert.equal(model.schema, 'wiki-visualize/ontology/v2');
    assert.equal(model.generator_version, '2.0.0');
    assert.equal(model.derived, true);
    assert.equal(model.do_not_edit, true);

    assert.equal(model.counts.truth_core_conclusions, 3); // c-base, c-downstream, c-latex-中文
    assert.equal(model.counts.enforced_truth_core_conclusions, 1); // c-downstream
    assert.equal(model.counts.auxiliary_refuted, 1); // c-base--refuted
    assert.equal(model.counts.auxiliary_agnostic, 1); // c-forecast
    assert.equal(model.counts.lint_errors, 0);
    assert.ok(model.counts.belief_chains >= 3); // supersedes, superseded_by, contradicts

    // Nodes metadata & assertable separation
    const cBaseNode = model.nodes.find((n) => n.id === 'conclusion/c-base');
    assert.equal(cBaseNode.epistemic_zone, 'truth_core');
    assert.equal(cBaseNode.assertable, true);
    assert.equal(cBaseNode.debate_ref, 'debates/c-base.md');

    const cRefNode = model.nodes.find((n) => n.id === 'conclusion/c-base--refuted');
    assert.equal(cRefNode.epistemic_zone, 'auxiliary');
    assert.equal(cRefNode.assertable, false);
    assert.equal(cRefNode.lineage_parent, 'conclusion/c-base');

    const cArchNode = model.nodes.find((n) => n.id === 'conclusion/c-archived');
    assert.equal(cArchNode.epistemic_zone, 'archived');
    assert.equal(cArchNode.assertable, false);

    // truth_core & asserted_edges purity
    assert.equal(model.truth_core.assertable, true);
    assert.deepEqual(
      model.truth_core.conclusions.map((c) => c.id).sort(),
      ['conclusion/c-base', 'conclusion/c-downstream', 'conclusion/c-latex-中文'].sort(),
    );
    const auxAndArchIds = new Set([
      'conclusion/c-base--refuted',
      'conclusion/c-forecast',
      'conclusion/c-archived',
    ]);
    for (const e of model.truth_core.asserted_edges) {
      assert.equal(auxAndArchIds.has(e.from), false, `Auxiliary/archived edge leaked into asserted_edges: ${JSON.stringify(e)}`);
    }
    assert.equal(model.truth_core.triadic_bindings.length, 3);
    const enforcedBinding = model.truth_core.triadic_bindings.find((b) => b.conclusionId === 'conclusion/c-downstream');
    assert.equal(enforcedBinding.triadComplete, true);

    // auxiliary_ledger
    assert.equal(model.auxiliary_ledger.do_not_assert, true);
    assert.equal(model.auxiliary_ledger.refuted.length, 1);
    assert.equal(model.auxiliary_ledger.refuted[0].id, 'conclusion/c-base--refuted');
    assert.ok(model.auxiliary_ledger.refuted[0].counterexample.includes('raw/bad.md'));
    assert.equal(model.auxiliary_ledger.agnostic.length, 1);
    assert.equal(model.auxiliary_ledger.agnostic[0].id, 'conclusion/c-forecast');
    assert.equal(model.auxiliary_ledger.agnostic[0].agnostic_reason, 'forecast_hypothesis');

    // belief_chains with zones
    assert.ok(
      model.belief_chains.some(
        (b) =>
          b.relation === 'supersedes' &&
          b.from === 'conclusion/c-base' &&
          b.fromZone === 'truth_core' &&
          b.to === 'conclusion/c-base--refuted' &&
          b.toZone === 'auxiliary',
      ),
    );
    assert.ok(
      model.belief_chains.some(
        (b) =>
          b.relation === 'contradicts' &&
          b.from === 'conclusion/c-latex-中文' &&
          b.fromZone === 'truth_core' &&
          b.to === 'conclusion/c-forecast' &&
          b.toZone === 'auxiliary',
      ),
    );

    // source_withdrawal_index covers entity-mediated depends_on chains & unreferenced raw files
    assert.ok('raw/unreferenced.md' in model.source_withdrawal_index);
    assert.deepEqual(model.source_withdrawal_index['raw/unreferenced.md'].impactedTruthCore, []);
    assert.deepEqual(
      model.source_withdrawal_index['raw/good.md'].impactedTruthCore,
      ['conclusion/c-base', 'conclusion/c-downstream', 'conclusion/c-latex-中文'].sort(),
    );

    // Modifying debates/*.md must change source_hash
    const hashBefore = model.source_hash;
    fs.appendFileSync(path.join(dir, 'debates/c-base.md'), '\nAdditional judge note.\n', 'utf8');
    const modelAfter = genMod.buildOntologyModel(dir);
    assert.notEqual(modelAfter.source_hash, hashBefore);
  });
});

test('Task 3.3: generate-ontology.mjs CLI writes offline HTML (4 sections, 0 CDN) + RDF artifacts + --check gate', () => {
  withTempDir('wiki-onto-v2-cli-', (dir) => {
    writeFiles(dir, buildRichV2OntologyFixture());

    execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir], { encoding: 'utf8' });

    const outDir = path.join(dir, 'reports/derived/ontology');
    const htmlPath = path.join(outDir, 'index.html');
    const jsonPath = path.join(outDir, 'ontology.json');
    const ttlPath = path.join(outDir, 'rdf/ontology.ttl');
    const shapesPath = path.join(outDir, 'rdf/shapes.ttl');
    const dnaQueryPath = path.join(outDir, 'rdf/queries/do-not-assert.rq');
    const affQueryPath = path.join(outDir, 'rdf/queries/affected.rq');

    for (const p of [htmlPath, jsonPath, ttlPath, shapesPath, dnaQueryPath, affQueryPath]) {
      assert.equal(fs.existsSync(p), true, `Missing generated artifact: ${p}`);
    }

    const html = fs.readFileSync(htmlPath, 'utf8');
    assert.equal(/(?:src|href)\s*=\s*["']https?:\/\//i.test(html), false, 'HTML must have 0 external CDN links');
    assert.equal(/@import\s+url\(["']?https?:\/\//i.test(html), false, 'HTML CSS must have 0 external imports');
    assert.ok(html.includes('Primary Truth Core'));
    assert.ok(html.includes('DO NOT ASSERT AS FACT'));
    assert.ok(html.includes('Refuted Dead-Ends'));
    assert.ok(html.includes('Agnostic'));
    assert.ok(html.includes('Debate Receipt'));
    assert.ok(html.includes('Blast-Radius'));

    const ttl = fs.readFileSync(ttlPath, 'utf8');
    assert.ok(ttl.includes('r:assertedTruth true'));
    assert.ok(ttl.includes('r:doNotAssert true'));

    const shapes = fs.readFileSync(shapesPath, 'utf8');
    assert.ok(shapes.includes('owl:Class rdfs:subClassOf rdfs:Class'));
    assert.ok(shapes.includes('owl:DatatypeProperty rdfs:subClassOf rdf:Property'));
    assert.ok(shapes.includes('sh:sparql'));

    // --check passes when up to date
    const checkOut = execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir, '--check'], {
      encoding: 'utf8',
    });
    assert.ok(checkOut.includes('PASS'));

    // --check fails if rdf/ontology.ttl is missing
    fs.unlinkSync(ttlPath);
    assert.throws(() => {
      execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir, '--check'], {
        encoding: 'utf8',
        stdio: 'pipe',
      });
    });
  });
});

test('Task 3.4: bin/query-ontology.mjs ask, withdraw, auxiliary, verify-rdf (M4 100% parity) & --self-test', () => {
  withTempDir('wiki-onto-v2-query-', (dir) => {
    writeFiles(dir, buildRichV2OntologyFixture());

    // 1. ask works even before derived ontology.json is written on disk
    const askText = execFileSync(process.execPath, [QUERY_ONTO_SCRIPT, '--root', dir, 'ask', '观测规律'], {
      encoding: 'utf8',
    });
    assert.ok(askText.includes('TRUTH_CORE'));
    assert.ok(askText.includes('AUXILIARY_DO_NOT_ASSERT'));

    const askJson = JSON.parse(
      execFileSync(process.execPath, [QUERY_ONTO_SCRIPT, '--root', dir, 'ask', 'c-base', '--json'], {
        encoding: 'utf8',
      }),
    );
    assert.equal(askJson.truth_core.assertable, true);
    assert.ok(askJson.truth_core.conclusions.some((c) => c.id === 'conclusion/c-base'));
    assert.equal(askJson.auxiliary_do_not_assert.do_not_assert, true);
    assert.ok(askJson.auxiliary_do_not_assert.refuted.some((c) => c.id === 'conclusion/c-base--refuted'));

    // 2. withdraw + --canonical-roots
    const wBad = JSON.parse(
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, 'withdraw', 'raw/bad.md', '--canonical-roots', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.deepEqual(wBad.impactedTruthCore, []);
    assert.deepEqual(wBad.impactedAuxiliary, ['conclusion/c-base--refuted']);
    assert.deepEqual(wBad.canonicalRootIds, ['conclusion/c-base']);

    const wGood = JSON.parse(
      execFileSync(process.execPath, [QUERY_ONTO_SCRIPT, '--root', dir, 'withdraw', 'raw/good.md', '--json'], {
        encoding: 'utf8',
      }),
    );
    assert.deepEqual(
      wGood.impactedTruthCore,
      ['conclusion/c-base', 'conclusion/c-downstream', 'conclusion/c-latex-中文'].sort(),
    );

    // 3. auxiliary [--status refuted|agnostic]
    const auxRef = JSON.parse(
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, 'auxiliary', '--status', 'refuted', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.equal(auxRef.do_not_assert, true);
    assert.equal(auxRef.refuted.length, 1);
    assert.equal(auxRef.refuted[0].id, 'conclusion/c-base--refuted');

    const auxAgn = JSON.parse(
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, 'auxiliary', '--status', 'agnostic', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.equal(auxAgn.agnostic.length, 1);
    assert.equal(auxAgn.agnostic[0].id, 'conclusion/c-forecast');

    // 4. Generate derived artifacts and run verify-rdf (pyshacl + do-not-assert.rq + affected.rq M4 100% parity)
    execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir], { encoding: 'utf8' });
    const verifyRes = JSON.parse(
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, '--python', VENV_PYTHON, 'verify-rdf', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.equal(verifyRes.ok, true, JSON.stringify(verifyRes));
    assert.equal(verifyRes.shacl.conforms, true);
    assert.equal(verifyRes.do_not_assert.ok, true);
    assert.equal(verifyRes.affected_parity.ok, true);
    assert.deepEqual(verifyRes.affected_parity.mismatches, []);

    // 5. Mutating ontology.ttl so refuted claim asserts r:assertedTruth true must fail verify-rdf!
    const ttlPath = path.join(dir, 'reports/derived/ontology/rdf/ontology.ttl');
    const origTtl = fs.readFileSync(ttlPath, 'utf8');
    // Inject r:assertedTruth true onto refuted claim
    const mutatedTtl = origTtl.replace(
      /(r:cardId "conclusion\/c-base--refuted"[\s\S]*?r:doNotAssert true)/,
      '$1 ;\n  r:assertedTruth true',
    );
    assert.notEqual(mutatedTtl, origTtl, 'Expected regex to inject r:assertedTruth true onto refuted claim');
    fs.writeFileSync(ttlPath, mutatedTtl, 'utf8');

    assert.throws(() => {
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, '--python', VENV_PYTHON, 'verify-rdf', '--json'],
        { encoding: 'utf8', stdio: 'pipe' },
      );
    });
  });

  // 6. Built-in verify-rdf --self-test must pass exit 0
  const selfTestOut = execFileSync(
    process.execPath,
    [QUERY_ONTO_SCRIPT, '--python', VENV_PYTHON, 'verify-rdf', '--self-test'],
    { encoding: 'utf8' },
  );
  assert.ok(selfTestOut.includes('PASS'));
});

test('Task 3.5: shapes.ttl passes frozen-graph pySHACL 0.40.2 check and r:FragmentShape rejects start > end or bad sha256', () => {
  withTempDir('wiki-onto-v2-shacl-edge-', (dir) => {
    writeFiles(dir, buildRichV2OntologyFixture());
    execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir], { encoding: 'utf8' });

    const rdfDir = path.join(dir, 'reports/derived/ontology/rdf');
    const ttlPath = path.join(rdfDir, 'ontology.ttl');
    const shapesPath = path.join(rdfDir, 'shapes.ttl');

    // 1. Frozen shapes graph never calls sg.add(...)
    const pyFrozen = [
      'import rdflib, pyshacl',
      `dg = rdflib.Graph().parse(r"${ttlPath}", format="turtle")`,
      `sg = rdflib.Graph().parse(r"${shapesPath}", format="turtle")`,
      'def fail_add(*a, **kw): raise RuntimeError("MUTATED FROZEN SHAPES GRAPH")',
      'sg.add = fail_add',
      'conforms, _, _ = pyshacl.validate(dg, shacl_graph=sg, advanced=True)',
      'assert conforms is True',
      'print("FROZEN_OK")',
    ].join('\n');
    const frozenOut = execFileSync(VENV_PYTHON, ['-c', pyFrozen], { encoding: 'utf8' });
    assert.equal(frozenOut.trim(), 'FROZEN_OK');

    // 2. r:FragmentShape rejects r:start > r:end
    const origTtl = fs.readFileSync(ttlPath, 'utf8');
    const reversedSpanTtl = origTtl.replace(/r:start 1 ;\s*r:end 2/, 'r:start 5 ;\n  r:end 2');
    assert.notEqual(reversedSpanTtl, origTtl);
    fs.writeFileSync(ttlPath, reversedSpanTtl, 'utf8');
    assert.throws(() => {
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, '--python', VENV_PYTHON, 'verify-rdf', '--json'],
        { encoding: 'utf8', stdio: 'pipe' },
      );
    });

    // 3. r:FragmentShape rejects malformed r:sha256
    const badShaTtl = origTtl.replace(/r:sha256 "[0-9a-f]{64}"/, 'r:sha256 "not-a-valid-sha256"');
    assert.notEqual(badShaTtl, origTtl);
    fs.writeFileSync(ttlPath, badShaTtl, 'utf8');
    assert.throws(() => {
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, '--python', VENV_PYTHON, 'verify-rdf', '--json'],
        { encoding: 'utf8', stdio: 'pipe' },
      );
    });
  });
});

// ============================================================================
// Task 4 Tests: 3-Seat Pro-Forum Debate Tribunal & 10-Mutation Self-Test (M1)
// ============================================================================

const TRIBUNAL_DIR = path.join(REPO_ROOT, 'skills/wiki-debate-tribunal');
const PREPARE_DOCKET_SCRIPT = path.join(TRIBUNAL_DIR, 'scripts/prepare-docket.mjs');
const VERIFY_DEBATE_SCRIPT = path.join(TRIBUNAL_DIR, 'scripts/verify-debate.mjs');
const APPLY_VERDICT_SCRIPT = path.join(TRIBUNAL_DIR, 'scripts/apply-verdict.mjs');

function buildTribunalTrialFixture() {
  return {
    'ontology-schema.json': JSON.stringify({ schema_version: '2.0.0' }, null, 2),
    'canonical-terms.json': JSON.stringify(
      {
        version: 2,
        terms: [
          {
            canonical: 'cook-pipeline',
            display: 'UE Cook Pipeline',
            aliases: ['CookOnTheFly', 'Saved/Cooked', '-iterate'],
            category: 'tool',
          },
          {
            canonical: 'agent-transfer',
            display: 'GameAI Agent Transfer',
            aliases: ['wholesale transfer', 'static FSM', 'Blackboard'],
            category: 'pattern',
          },
        ],
      },
      null,
      2,
    ),
    'bin/mock-gate.mjs': '// mock enforcement script\n',
    'raw/sessions/demo-log.md': [
      '# Session Demo Log',
      'Line 2: Pure Behavior Tree patrol demo in static grid.',
      'Line 3: Zero LLM message history comparison was executed in this demo.',
      'Line 4: End of session note.',
    ].join('\n') + '\n',
    'raw/docs/cook-incident.md': [
      '# UE4.26 Cook Incident Report',
      'Line 2: Engineer ran UE4Editor-Cmd -run=Cook without -iterate on shared workspace.',
      'Line 3: Shared Saved/Cooked directory lost prior incremental chunks in that run.',
      'Line 4: Operational policy: always isolate sandbox output before running non-iterative Cook.',
      'Line 5: Note: CookOnTheFlyServer.cpp branch matrix under custom flags was not audited here.',
    ].join('\n') + '\n',
    'raw/benchmarks/wholesale-vs-selective.md': [
      '# Dec 20 Agent Architecture Benchmark',
      'Line 2: Selective Blackboard state externalization improved multi-step recovery to 92%.',
      'Line 3: Wholesale static FSM transfer failed on open-ended coding tasks (18% pass rate vs 79% ReAct).',
      'Line 4: Single-turn stateless Q&A showed zero gain and +14% token overhead from Blackboard.',
    ].join('\n') + '\n',
    'raw/docs/forecast-2028.md': [
      '# Hardware Roadmap Notes',
      'Line 2: Analysts project 2028 GPUs may add hardware ellipsoid intersection units.',
      'Line 3: No 2028 silicon or benchmark exists today.',
    ].join('\n') + '\n',
    'entity/cook-pipeline.md': `---
type: entity
category: tool
status: solid
created: 2026-12-29
updated: 2026-12-29
---
# UE Cook Pipeline
### 定义
Unreal Engine asset cooking pipeline.
`,
    'entity/agent-transfer.md': `---
type: entity
category: pattern
status: solid
created: 2026-12-29
updated: 2026-12-29
---
# GameAI Agent Transfer
### 定义
Transferring Game AI mechanisms into LLM agent harnesses.
`,
    'entity/future-gpu.md': `---
type: entity
category: architecture
status: provisional
created: 2026-12-29
updated: 2026-12-29
---
# Future GPU Architecture
### 定义
Projected future rendering hardware.
`,
    'synthesis/s-tribunal.md': `---
type: synthesis
topic: "Tribunal Domain Synthesis"
entities:
  - "[[entity/cook-pipeline]]"
  - "[[entity/agent-transfer]]"
  - "[[entity/future-gpu]]"
status: solid
updated: 2026-12-29
---
# Synthesis
`,
    // Legacy v1 card with BOTH a valid foundational span, a cross-wired span, AND an out-of-range span
    'conclusion/selective-transfer-not-wholesale.md': `---
type: conclusion
claim: "选择性迁移黑板状态机制而非全盘照搬静态游戏 FSM 替换 Agent 循环"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/sessions/demo-log.md#L2-L3]]"
  - "[[raw/benchmarks/wholesale-vs-selective.md#L1-L2]]"
  - "[[raw/benchmarks/wholesale-vs-selective.md#L50-L80]]"
related_entities:
  - "[[entity/agent-transfer]]"
applies_to:
  - "repo:yuhang-openllmwiki"
enforced_by:
  - "bin/mock-gate.mjs"
falsification_condition: "当纯静态 FSM 在开放式代码修复基准上全面超越 LLM 循环时本结论失效"
strongest_dissent: "静态状态机在完全封闭确定性小游戏中具备零幻觉延迟优势"
updated: 2026-12-29
---
# Selective Transfer vs Wholesale FSM
Legacy body text.
`,
    // Legacy v1 forecast card carrying active operational hooks that must be stripped upon auxiliary demotion
    'conclusion/2028-gpu-forecast.md': `---
type: conclusion
claim: "2028 年主流显卡将彻底淘汰软件高斯排序管线"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/docs/forecast-2028.md]]"
  - "[[raw/docs/missing-file.md#L1-L5]]"
related_entities:
  - "[[entity/future-gpu]]"
applies_to:
  - "repo:yuhang-openllmwiki"
enforced_by:
  - "bin/mock-gate.mjs"
falsification_condition: "若 2028 年旗舰 GPU 仍保留软件基数排序则预测失效"
strongest_dissent: "半透明累加混合会破坏硬件 RT Early-Out 吞吐"
updated: 2026-12-29
---
# 2028 GPU Forecast
Legacy forecast body.
`,
  };
}

test('Task 4.1: skills/wiki-debate-tribunal SKILL.md and 4 role prompt specifications exist with required contracts', () => {
  const skillPath = path.join(TRIBUNAL_DIR, 'SKILL.md');
  assert.equal(fs.existsSync(skillPath), true, 'Missing skills/wiki-debate-tribunal/SKILL.md');
  const skillMd = fs.readFileSync(skillPath, 'utf8');
  assert.ok(skillMd.includes('name: wiki-debate-tribunal'));
  assert.ok(skillMd.includes('prepare-docket.mjs'));
  assert.ok(skillMd.includes('verify-debate.mjs'));
  assert.ok(skillMd.includes('apply-verdict.mjs'));

  const requiredPrompts = {
    'prompts/seat1-counsel.md': ['counsel_run_id', 'entailment_map', 'verbatim_quote', 'epistemic_kind'],
    'prompts/seat2-prosecutor.md': [
      'prosecutor_run_id',
      'V1_CITATION_ENTAILMENT',
      'V2_OMITTED_COUNTEREVIDENCE',
      'V3_SCOPE_SUBJECT_INFLATION',
      'V4_FORECAST_AS_FACT',
      'V5_CIRCULAR_FALSIFIER',
      'indictments',
    ],
    'prompts/seat1b-rebuttal.md': [
      'counsel_run_id',
      'refute_with_quote',
      'narrow_scope',
      'concede_demotion_or_split',
      '150',
    ],
    'prompts/seat3-judge.md': [
      'judge_run_id',
      'verdict_status',
      'surviving_fatal_indictments',
      'split_auxiliary',
      'verified_evidence_spans',
    ],
  };

  for (const [rel, tokens] of Object.entries(requiredPrompts)) {
    const full = path.join(TRIBUNAL_DIR, rel);
    assert.equal(fs.existsSync(full), true, `Missing prompt file: ${rel}`);
    const text = fs.readFileSync(full, 'utf8');
    for (const tok of tokens) {
      assert.ok(text.includes(tok), `Prompt ${rel} missing required token "${tok}"`);
    }
  }
});

test('Task 4.2: prepare-docket.mjs scrubs status to UNDER_TRIAL, records legacy anchor anomalies without throwing, and surfaces uncited candidates', async () => {
  const { prepareDocket } = await import('../skills/wiki-debate-tribunal/scripts/prepare-docket.mjs');

  withTempDir('wiki-tribunal-docket-', (dir) => {
    writeFiles(dir, buildTribunalTrialFixture());

    // 1. Card with valid span + out-of-range span
    const docket1 = prepareDocket(dir, 'conclusion/selective-transfer-not-wholesale.md');
    assert.equal(docket1.docket_version, '2.0.0');
    assert.equal(docket1.card_id, 'conclusion/selective-transfer-not-wholesale');
    assert.equal(docket1.card_rel_path, 'conclusion/selective-transfer-not-wholesale.md');
    assert.equal(docket1.scrubbed_frontmatter.status, 'UNDER_TRIAL');
    assert.equal(JSON.stringify(docket1.scrubbed_frontmatter).includes('"solid"'), false);

    assert.equal(docket1.cited_evidence.length, 3);
    assert.ok(docket1.cited_evidence[0].numbered_lines.some((l) => l.startsWith('L0002: ')));
    assert.equal(typeof docket1.cited_evidence[0].fragment_sha256, 'string');

    // Out-of-range span #L50-L80 must NOT throw; records OUT_OF_RANGE_LINE_ANCHOR and includes available numbered lines L0001..L0004
    assert.ok(docket1.docket_anomalies.some((a) => (a.code || a) === 'OUT_OF_RANGE_LINE_ANCHOR'));
    const oobEntry = docket1.cited_evidence[2];
    assert.ok(oobEntry.numbered_lines.some((l) => l.startsWith('L0003: Line 3: Wholesale static FSM transfer failed')));

    // Uncited raw candidate lines (e.g. Line 3-4 of wholesale-vs-selective.md or other raw files) surfaced (<= 15)
    assert.ok(Array.isArray(docket1.uncited_raw_candidates));
    assert.ok(docket1.uncited_raw_candidates.length >= 1 && docket1.uncited_raw_candidates.length <= 15);
    assert.ok(
      docket1.uncited_raw_candidates.some((c) =>
        c.numbered_lines.some((l) => l.includes('Wholesale static FSM transfer failed')),
      ),
    );

    // 2. Card with MISSING_LINE_ANCHOR and MISSING_RAW_FILE anomalies
    const docket2 = prepareDocket(dir, 'conclusion/2028-gpu-forecast.md');
    const codes2 = docket2.docket_anomalies.map((a) => a.code || a);
    assert.ok(codes2.includes('MISSING_LINE_ANCHOR'));
    assert.ok(codes2.includes('MISSING_RAW_FILE'));
    assert.ok(
      docket2.cited_evidence[0].numbered_lines.some((l) =>
        l.startsWith('L0002: Line 2: Analysts project 2028 GPUs'),
      ),
    );

    // 3. CLI --out writes valid JSON file
    const outPath = path.join(dir, 'scratch/docket-cli.json');
    execFileSync(
      process.execPath,
      [PREPARE_DOCKET_SCRIPT, '--root', dir, '--card', 'conclusion/2028-gpu-forecast.md', '--out', outPath],
      { encoding: 'utf8' },
    );
    const cliDocket = JSON.parse(fs.readFileSync(outPath, 'utf8'));
    assert.equal(cliDocket.scrubbed_frontmatter.status, 'UNDER_TRIAL');
  });
});

test('Task 4.3: verify-debate.mjs enforces quote exact-substring gate, session isolation, One-Counterexample Veto, ONTO-08, and --audit-repo', async () => {
  const { verifyQuoteOnDisk, verifyDebateBundle } = await import(
    '../skills/wiki-debate-tribunal/scripts/verify-debate.mjs'
  );
  const { prepareDocket } = await import('../skills/wiki-debate-tribunal/scripts/prepare-docket.mjs');

  withTempDir('wiki-tribunal-verify-', (dir) => {
    writeFiles(dir, buildTribunalTrialFixture());

    // 1. verifyQuoteOnDisk exact substring + CRLF normalization vs paraphrasing
    const qOk = verifyQuoteOnDisk(
      dir,
      'raw/benchmarks/wholesale-vs-selective.md#L2-L3',
      'Selective Blackboard state externalization improved multi-step recovery to 92%.\r\n  Line 3: Wholesale static FSM transfer failed',
    );
    assert.equal(qOk.ok, true);

    const qParaphrase = verifyQuoteOnDisk(
      dir,
      'raw/benchmarks/wholesale-vs-selective.md#L2-L3',
      'Selective Blackboard externalization improved multi-step recovery to 92%.', // missing word "state"
    );
    assert.equal(qParaphrase.ok, false);
    assert.equal(qParaphrase.code, 'MISTRIAL_QUOTE_MISMATCH');

    const qOob = verifyQuoteOnDisk(
      dir,
      'raw/benchmarks/wholesale-vs-selective.md#L2-L99',
      'Selective Blackboard state externalization',
    );
    assert.equal(qOob.ok, false);
    assert.equal(qOob.code, 'MISTRIAL_QUOTE_MISMATCH');

    const docket = prepareDocket(dir, 'conclusion/selective-transfer-not-wholesale.md');

    const baseCounsel = {
      counsel_run_id: 'subagent-counsel-uuid-1',
      counsel_model: 'test-model',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      proposed_claim: '多步复杂任务应选择性外置黑板状态而非全盘用静态 FSM 替代 LLM 循环',
      epistemic_kind: 'conditional_rule',
      recommended_status: 'conditional',
      scope_boundary: 'Multi-step agent workflows requiring cross-turn state recovery (excluding single-turn Q&A)',
      falsification_condition: '当单轮与多步基准上全盘静态 FSM 均优于混合架构时证伪',
      entailment_map: [
        {
          clause: 'Selective Blackboard externalization improves multi-step recovery',
          source_span: 'raw/benchmarks/wholesale-vs-selective.md#L2-L2',
          verbatim_quote: 'Selective Blackboard state externalization improved multi-step recovery to 92%.',
        },
      ],
    };

    const baseProsecutor = {
      prosecutor_run_id: 'subagent-prosecutor-uuid-2',
      prosecutor_model: 'test-model',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      vector_checks: {
        V1_CITATION_ENTAILMENT: 'Legacy raw/sessions/demo-log.md#L2-L3 is cross-wired pure BT demo without LLM comparison.',
        V2_OMITTED_COUNTEREVIDENCE: 'Line 4 shows single-turn stateless Q&A gets zero gain and +14% token overhead.',
        V3_SCOPE_SUBJECT_INFLATION: 'Must exclude single-turn stateless Q&A from scope_boundary.',
        V4_FORECAST_AS_FACT: 'Not a future forecast.',
        V5_CIRCULAR_FALSIFIER: 'Wholesale static FSM anti-pattern has concrete failure benchmark (18% vs 79%) for refuted split.',
      },
      indictments: [
        {
          id: 'IND-01',
          vector: 'V1_CITATION_ENTAILMENT',
          severity: 'fatal',
          target_clause: 'Legacy demo-log citation',
          source_span: 'raw/sessions/demo-log.md#L2-L3',
          verbatim_quote: 'Zero LLM message history comparison was executed in this demo.',
          defect_proof: 'Demo log does not compare against flat LLM message history.',
          counterexample_or_missing_test: 'Single-turn stateless Q&A incurred +14% token overhead with 0 gain.',
        },
      ],
    };

    const narrowRebuttal = {
      counsel_run_id: 'subagent-counsel-uuid-1',
      responses: [
        {
          indictment_id: 'IND-01',
          action: 'narrow_scope',
          amended_scope_boundary:
            'Multi-step stateful agent loops only; single-turn stateless Q&A explicitly excluded and legacy demo-log#L2-L3 dropped',
        },
      ],
    };

    // 2. Session collision check (DEBATE-SESSION-COLLISION)
    const collisionRes = verifyDebateBundle({
      rootDir: dir,
      docket,
      counselBrief: baseCounsel,
      prosecutorBrief: { ...baseProsecutor, prosecutor_run_id: baseCounsel.counsel_run_id },
    });
    assert.equal(collisionRes.ok, false);
    assert.ok(collisionRes.errors.some((e) => e.code === 'DEBATE-SESSION-COLLISION'));

    // 3. One-Counterexample Veto (VETO_VIOLATION): fatal indictment + narrow_scope CANNOT rule verified!
    const vetoBadJudge = {
      judge_run_id: 'subagent-judge-uuid-3',
      judge_model: 'test-model',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      verdict_status: 'verified',
      confidence: 'fact',
      final_claim: baseCounsel.proposed_claim,
      scope_boundary: baseCounsel.scope_boundary,
      falsification_condition: baseCounsel.falsification_condition,
      strongest_dissent: '静态状态机在封闭确定性小游戏中延迟更低且无幻觉',
      verified_evidence_spans: ['raw/benchmarks/wholesale-vs-selective.md#L2-L2'],
      surviving_fatal_indictments: ['IND-01'],
      ruling_rationale: 'Illegally overriding fatal indictment to verified.',
    };
    const vetoRes1 = verifyDebateBundle({
      rootDir: dir,
      docket,
      counselBrief: baseCounsel,
      prosecutorBrief: baseProsecutor,
      counselRebuttal: narrowRebuttal,
      judgeVerdict: vetoBadJudge,
    });
    assert.equal(vetoRes1.ok, false);
    assert.ok(vetoRes1.errors.some((e) => e.code === 'VETO_VIOLATION'));

    // Even if Judge empties surviving_fatal_indictments: [], unrefuted fatal indictment still triggers VETO_VIOLATION if verdict_status === 'verified'
    const vetoRes2 = verifyDebateBundle({
      rootDir: dir,
      docket,
      counselBrief: baseCounsel,
      prosecutorBrief: baseProsecutor,
      counselRebuttal: narrowRebuttal,
      judgeVerdict: { ...vetoBadJudge, surviving_fatal_indictments: [] },
    });
    assert.equal(vetoRes2.ok, false);
    assert.ok(vetoRes2.errors.some((e) => e.code === 'VETO_VIOLATION'));

    // Narrowing to conditional passes!
    const validConditionalJudge = {
      ...vetoBadJudge,
      verdict_status: 'conditional',
      confidence: 'high-inference',
      surviving_fatal_indictments: [],
    };
    const okConditional = verifyDebateBundle({
      rootDir: dir,
      docket,
      counselBrief: baseCounsel,
      prosecutorBrief: baseProsecutor,
      counselRebuttal: narrowRebuttal,
      judgeVerdict: validConditionalJudge,
    });
    assert.equal(okConditional.ok, true, JSON.stringify(okConditional.errors));

    // 4. --audit-repo --strict-calibration detects RUBBER_STAMP_SUSPECTED when >= 5 conclusions are 100% verified
    const rubberDir = path.join(dir, 'rubber-stamp-repo');
    const rawR = '# Raw\nLine 2 fact\n';
    const hashR = wikiLint.computeFragmentSha256(rawR, 1, 2);
    const rubberFiles = {
      'ontology-schema.json': JSON.stringify({ schema_version: '2.0.0' }, null, 2),
      'raw/r.md': rawR,
      'entity/e1.md':
        '---\ntype: entity\ncategory: concept\nstatus: solid\ncreated: 2026-12-29\nupdated: 2026-12-29\n---\n# E1\n### 定义\nDef\n',
    };
    for (let i = 1; i <= 5; i++) {
      rubberFiles[`debates/c${i}.md`] = `---\ntype: debate_receipt\ntarget_card: "conclusion/c${i}"\nverdict_status: verified\ncounsel_run_id: "c-${i}"\nprosecutor_run_id: "p-${i}"\njudge_run_id: "j-${i}"\n---\n# Receipt ${i}\n`;
      rubberFiles[`conclusion/c${i}.md`] = `---\ntype: conclusion\nclaim: "第 ${i} 条未经任何降级或分拆的全绿盖章结论主张"\nstatus: verified\nconfidence: fact\nscope_boundary: "Controlled test environment for card ${i}"\nevidence_sources:\n  - "[[raw/r.md#L1-L2]]"\nevidence_hashes:\n  - "raw/r.md#L1-L2:${hashR}"\nrelated_entities:\n  - "[[entity/e1]]"\nfalsification_condition: "当出现任何反例样本时该测试结论立即证伪失效"\nstrongest_dissent: "全量判定为无条件事实存在橡皮图章审查退化嫌疑"\ndebate_ref: "debates/c${i}.md"\nupdated: 2026-12-29\n---\n# Card ${i}\n`;
    }
    writeFiles(rubberDir, rubberFiles);

    assert.throws(
      () => {
        execFileSync(
          process.execPath,
          [VERIFY_DEBATE_SCRIPT, '--audit-repo', '--root', rubberDir, '--strict-calibration'],
          { encoding: 'utf8', stdio: 'pipe' },
        );
      },
      (err) => String(err.stdout || '') + String(err.stderr || '') !== '' &&
        (String(err.stdout || '').includes('RUBBER_STAMP_SUSPECTED') ||
          String(err.stderr || '').includes('RUBBER_STAMP_SUSPECTED')),
    );
  });
});

test('Task 4.4: apply-verdict.mjs enforces evidence retention + stricken spans, auxiliary hook stripping, 1-to-1 split receipts, and passes wiki-lint + verify-rdf', async () => {
  const { prepareDocket } = await import('../skills/wiki-debate-tribunal/scripts/prepare-docket.mjs');
  const { applyVerdict } = await import('../skills/wiki-debate-tribunal/scripts/apply-verdict.mjs');

  withTempDir('wiki-tribunal-apply-', (dir) => {
    writeFiles(dir, buildTribunalTrialFixture());

    // Trial 1: Adjudicate selective-transfer-not-wholesale.md -> conditional + split_auxiliary (refuted)
    // Strikes cross-wired raw/sessions/demo-log.md#L2-L3, retains valid raw/benchmarks/wholesale-vs-selective.md#L1-L2,
    // drops out-of-range #L50-L80, and adds verified #L2-L4!
    const docket1 = prepareDocket(dir, 'conclusion/selective-transfer-not-wholesale.md');
    const counsel1 = {
      counsel_run_id: 'apply-counsel-01',
      counsel_model: 'model-a',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      proposed_claim: '多步状态任务应选择性外置黑板状态，单轮无状态问答除外',
      epistemic_kind: 'conditional_rule',
      recommended_status: 'conditional',
      scope_boundary: 'Multi-step agent loops requiring cross-turn state recovery; excludes single-turn stateless Q&A',
      falsification_condition: '当多步恢复任务中外置黑板状态相比纯上下文历史无显著收益时证伪',
      entailment_map: [
        {
          clause: 'Selective Blackboard state externalization reaches 92% recovery',
          source_span: 'raw/benchmarks/wholesale-vs-selective.md#L2-L2',
          verbatim_quote: 'Selective Blackboard state externalization improved multi-step recovery to 92%.',
        },
      ],
    };
    const prosecutor1 = {
      prosecutor_run_id: 'apply-prosecutor-02',
      prosecutor_model: 'model-b',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      vector_checks: {
        V1_CITATION_ENTAILMENT: 'demo-log.md#L2-L3 is cross-wired without LLM baseline.',
        V2_OMITTED_COUNTEREVIDENCE: 'Line 4 shows +14% token overhead on single-turn Q&A.',
        V3_SCOPE_SUBJECT_INFLATION: 'Scope narrowed to multi-step stateful loops.',
        V4_FORECAST_AS_FACT: 'Clean.',
        V5_CIRCULAR_FALSIFIER: 'Wholesale static FSM replacement disproven at 18% vs 79%.',
      },
      indictments: [
        {
          id: 'IND-01',
          vector: 'V1_CITATION_ENTAILMENT',
          severity: 'fatal',
          target_clause: 'demo-log.md#L2-L3 citation',
          source_span: 'raw/sessions/demo-log.md#L2-L3',
          verbatim_quote: 'Zero LLM message history comparison was executed in this demo.',
          defect_proof: 'Cross-wired demo log.',
          counterexample_or_missing_test: 'Strike demo-log.md#L2-L3 and split wholesale transfer to refuted.',
        },
      ],
    };
    const rebuttal1 = {
      counsel_run_id: 'apply-counsel-01',
      responses: [
        {
          indictment_id: 'IND-01',
          action: 'concede_demotion_or_split',
          amended_scope_boundary:
            'Multi-step agent loops requiring cross-turn state recovery; excludes single-turn stateless Q&A',
        },
      ],
    };
    const verdict1 = {
      judge_run_id: 'apply-judge-03',
      judge_model: 'model-c',
      target_card: 'conclusion/selective-transfer-not-wholesale',
      verdict_status: 'conditional',
      confidence: 'fact',
      final_claim: '多步状态任务应选择性外置黑板状态（单轮无状态问答除外）',
      scope_boundary: 'Multi-step agent loops requiring cross-turn state recovery; excludes single-turn stateless Q&A',
      falsification_condition: '当多步恢复任务中外置黑板状态相比纯上下文历史无显著收益时证伪',
      strongest_dissent: '单轮无状态问答引入黑板会增加 14% Token 开销且零收益',
      verified_evidence_spans: ['raw/benchmarks/wholesale-vs-selective.md#L2-L4'],
      stricken_evidence_spans: ['raw/sessions/demo-log.md#L2-L3'],
      surviving_fatal_indictments: ['IND-01'],
      ruling_rationale:
        'Strike cross-wired demo-log#L2-L3, retain benchmark proof in conditional Truth Core, and split wholesale static FSM replacement into Auxiliary refuted.',
      split_auxiliary: {
        slug_suffix: 'refuted',
        status: 'refuted',
        confidence: 'fact',
        claim: '全盘用静态游戏 FSM/BT 替代开放式编码 LLM Agent 主循环',
        scope_boundary: 'Open-ended coding and reasoning tasks requiring dynamic tool synthesis',
        falsification_condition: '已被 Dec 20 对照基准实测反例证伪（18% vs 79%）',
        strongest_dissent: '在完全封闭确定性游戏规则内静态 FSM 仍具备确定性优势',
        evidence_spans: ['raw/benchmarks/wholesale-vs-selective.md#L3-L3'],
        counterexample:
          'raw/benchmarks/wholesale-vs-selective.md#L3-L3 实测全盘静态 FSM 在开放编码任务通过率仅 18%（远低于 ReAct 79%）',
      },
    };

    applyVerdict({
      rootDir: dir,
      cardRelPath: 'conclusion/selective-transfer-not-wholesale.md',
      docket: docket1,
      counselBrief: counsel1,
      prosecutorBrief: prosecutor1,
      counselRebuttal: rebuttal1,
      judgeVerdict: verdict1,
    });

    // Verify stricken span removed, valid foundational #L1-L2 retained alongside #L2-L4, out-of-range #L50-L80 dropped
    const updatedMain = wikiLint.parseFrontmatter(
      fs.readFileSync(path.join(dir, 'conclusion/selective-transfer-not-wholesale.md'), 'utf8'),
    );
    assert.equal(updatedMain.frontmatter.status, 'conditional');
    assert.ok(updatedMain.frontmatter.evidence_sources.some((s) => s.includes('wholesale-vs-selective.md#L2-L4')));
    assert.ok(updatedMain.frontmatter.evidence_sources.some((s) => s.includes('wholesale-vs-selective.md#L1-L2')));
    assert.equal(
      updatedMain.frontmatter.evidence_sources.some((s) => s.includes('demo-log.md')),
      false,
      'Stricken false-entailment span must be purged',
    );
    assert.equal(
      updatedMain.frontmatter.evidence_sources.some((s) => s.includes('#L50-L80')),
      false,
      'Out-of-range legacy span must not be retained',
    );
    assert.ok(
      updatedMain.frontmatter.supersedes.includes('[[conclusion/selective-transfer-not-wholesale--refuted]]'),
    );
    // Operational hooks preserved on truth_core card
    assert.deepEqual(updatedMain.frontmatter.applies_to, ['repo:yuhang-openllmwiki']);

    // Verify split auxiliary card & 1-to-1 debate receipt exist
    assert.equal(fs.existsSync(path.join(dir, 'conclusion/selective-transfer-not-wholesale--refuted.md')), true);
    assert.equal(fs.existsSync(path.join(dir, 'debates/selective-transfer-not-wholesale.md')), true);
    assert.equal(fs.existsSync(path.join(dir, 'debates/selective-transfer-not-wholesale--refuted.md')), true);
    const splitParsed = wikiLint.parseFrontmatter(
      fs.readFileSync(path.join(dir, 'conclusion/selective-transfer-not-wholesale--refuted.md'), 'utf8'),
    );
    assert.equal(splitParsed.frontmatter.status, 'refuted');
    assert.equal(splitParsed.frontmatter.lineage_parent, 'conclusion/selective-transfer-not-wholesale');
    assert.equal(splitParsed.frontmatter.debate_ref, 'debates/selective-transfer-not-wholesale--refuted.md');

    // Trial 2: Adjudicate 2028-gpu-forecast.md via CLI -> agnostic (must strip applies_to/enforced_by to satisfy ONTO-08!)
    const scratchDir = path.join(dir, 'scratch-2028');
    fs.mkdirSync(scratchDir, { recursive: true });
    const docket2Path = path.join(scratchDir, 'docket.json');
    execFileSync(
      process.execPath,
      [PREPARE_DOCKET_SCRIPT, '--root', dir, '--card', 'conclusion/2028-gpu-forecast.md', '--out', docket2Path],
      { encoding: 'utf8' },
    );
    const counsel2Path = path.join(scratchDir, 'counsel.json');
    const prosecutor2Path = path.join(scratchDir, 'prosecutor.json');
    const verdict2Path = path.join(scratchDir, 'verdict.json');

    fs.writeFileSync(
      counsel2Path,
      JSON.stringify(
        {
          counsel_run_id: 'apply-counsel-11',
          counsel_model: 'model-a',
          target_card: 'conclusion/2028-gpu-forecast',
          proposed_claim: '2028 年主流显卡预计引入硬件椭球求交以替代纯软件高斯排序',
          epistemic_kind: 'forecast',
          recommended_status: 'agnostic',
          scope_boundary: '2028 discrete GPU hardware generation roadmap projections',
          falsification_condition: '若 2028 年旗舰 GPU 仍保留软件基数排序管线则预测失效',
          entailment_map: [
            {
              clause: '2028 projection note',
              source_span: 'raw/docs/forecast-2028.md#L2-L3',
              verbatim_quote: 'Analysts project 2028 GPUs may add hardware ellipsoid intersection units.',
            },
          ],
        },
        null,
        2,
      ),
    );
    fs.writeFileSync(
      prosecutor2Path,
      JSON.stringify(
        {
          prosecutor_run_id: 'apply-prosecutor-12',
          prosecutor_model: 'model-b',
          target_card: 'conclusion/2028-gpu-forecast',
          vector_checks: {
            V1_CITATION_ENTAILMENT: 'Missing legacy anchor re-anchored to L2-L3; missing-file.md absent.',
            V2_OMITTED_COUNTEREVIDENCE: 'Line 3 explicitly notes no 2028 silicon exists today.',
            V3_SCOPE_SUBJECT_INFLATION: 'Future roadmap only.',
            V4_FORECAST_AS_FACT: 'Unshipped 2028 hardware prediction cannot enter Truth Core.',
            V5_CIRCULAR_FALSIFIER: 'Requires concrete 2028 silicon benchmark decisive_test.',
          },
          indictments: [
            {
              id: 'IND-2028',
              vector: 'V4_FORECAST_AS_FACT',
              severity: 'fatal',
              target_clause: '2028 hardware elimination of software sort',
              source_span: 'raw/docs/forecast-2028.md#L3-L3',
              verbatim_quote: 'No 2028 silicon or benchmark exists today.',
              defect_proof: 'Unverified future hardware forecast.',
              counterexample_or_missing_test: 'Benchmark shipped 2028 flagship GPUs on 10M Gaussian scenes.',
            },
          ],
        },
        null,
        2,
      ),
    );
    fs.writeFileSync(
      verdict2Path,
      JSON.stringify(
        {
          judge_run_id: 'apply-judge-13',
          judge_model: 'model-c',
          target_card: 'conclusion/2028-gpu-forecast',
          verdict_status: 'agnostic',
          confidence: 'hypothesis',
          final_claim: '2028 年主流显卡预计引入硬件椭球求交以替代纯软件高斯排序',
          scope_boundary: '2028 discrete GPU hardware generation roadmap projections',
          falsification_condition: '若 2028 年旗舰 GPU 仍保留软件基数排序管线则预测失效',
          strongest_dissent: '半透明累加混合会破坏硬件 RT Early-Out 吞吐',
          verified_evidence_spans: ['raw/docs/forecast-2028.md#L2-L3'],
          agnostic_reason: 'forecast_hypothesis',
          decisive_test: '待 2028 年主流架构显卡发布后实测千万高斯无软件排序帧耗时与带宽',
          surviving_fatal_indictments: ['IND-2028'],
          ruling_rationale: 'Law 3 mandates agnostic(forecast_hypothesis) for unshipped 2028 hardware predictions.',
        },
        null,
        2,
      ),
    );

    execFileSync(
      process.execPath,
      [
        APPLY_VERDICT_SCRIPT,
        '--root',
        dir,
        '--card',
        'conclusion/2028-gpu-forecast.md',
        '--docket',
        docket2Path,
        '--counsel',
        counsel2Path,
        '--prosecutor',
        prosecutor2Path,
        '--verdict',
        verdict2Path,
      ],
      { encoding: 'utf8' },
    );

    const updatedForecast = wikiLint.parseFrontmatter(
      fs.readFileSync(path.join(dir, 'conclusion/2028-gpu-forecast.md'), 'utf8'),
    );
    assert.equal(updatedForecast.frontmatter.status, 'agnostic');
    assert.equal(updatedForecast.frontmatter.applies_to, undefined, 'Auxiliary card must strip active applies_to');
    assert.equal(updatedForecast.frontmatter.enforced_by, undefined, 'Auxiliary card must strip active enforced_by');
    assert.ok(updatedForecast.body.includes('repo:yuhang-openllmwiki'), 'Body preserves historical hook note');

    // Full repo now passes strictV2 wiki-lint, generate-ontology, AND W3C pySHACL/SPARQL verify-rdf!
    const lintRes = wikiLint.runWikiLint(dir, { checkGitRaw: false, strictV2: true });
    assert.equal(lintRes.ok, true, JSON.stringify(lintRes.errors));

    execFileSync(process.execPath, [GENERATE_ONTO_SCRIPT, '--root', dir], { encoding: 'utf8' });
    const rdfRes = JSON.parse(
      execFileSync(
        process.execPath,
        [QUERY_ONTO_SCRIPT, '--root', dir, '--python', VENV_PYTHON, 'verify-rdf', '--json'],
        { encoding: 'utf8' },
      ),
    );
    assert.equal(rdfRes.ok, true, JSON.stringify(rdfRes));
  });
});

test('Task 4.5: verify-debate.mjs --self-test kills all 10 M1 negative fault mutations (M1.1..M1.10)', () => {
  const out = execFileSync(process.execPath, [VERIFY_DEBATE_SCRIPT, '--self-test'], {
    encoding: 'utf8',
  });
  for (let i = 1; i <= 10; i++) {
    assert.ok(out.includes(`M1.${i}`), `Expected --self-test output to report M1.${i}`);
  }
  assert.ok(
    out.includes('[M1-SELF-TEST] 10/10 MUTATIONS KILLED (PASS)'),
    `Expected exact M1 summary banner, got:\n${out}`,
  );
});
