#!/usr/bin/env node
/**
 * OpenLLM-Wiki Lint CLI
 * 严格执行三方理事会共识制定的 Frontmatter、可伪伪性、铁人辩护与证据链闭环检查。
 */

import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';

const ROOT = path.resolve(process.cwd());
let errors = 0;
let warnings = 0;

function logError(file, msg) {
  console.error(`\x1b[31m[ERROR]\x1b[0m ${file}: ${msg}`);
  errors++;
}

function logWarning(file, msg) {
  console.warn(`\x1b[33m[WARN]\x1b[0m ${file}: ${msg}`);
  warnings++;
}

function logSuccess(msg) {
  console.log(`\x1b[32m[PASS]\x1b[0m ${msg}`);
}

// 简易 YAML Frontmatter 解析器
function parseFrontmatter(content) {
  const match = content.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return null;
  const yamlBlock = match[1];
  const data = {};
  let currentKey = null;

  for (const line of yamlBlock.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;

    // 数组项
    if (trimmed.startsWith('-') && currentKey) {
      if (!Array.isArray(data[currentKey])) data[currentKey] = [];
      const val = trimmed.replace(/^-\s*/, '').replace(/^["'](.*)["']$/, '$1').trim();
      data[currentKey].push(val);
      continue;
    }

    const colonIdx = line.indexOf(':');
    if (colonIdx !== -1) {
      const key = line.slice(0, colonIdx).trim();
      let val = line.slice(colonIdx + 1).trim();
      currentKey = key;

      if (val === '') {
        data[key] = [];
      } else if (val.startsWith('[') && val.endsWith(']')) {
        data[key] = val.slice(1, -1).split(',').map(s => s.trim().replace(/^["'](.*)["']$/, '$1'));
      } else {
        data[key] = val.replace(/^["'](.*)["']$/, '$1');
      }
    }
  }
  return { frontmatter: data, body: content.slice(match[0].length) };
}

// 检查 1: raw/ 目录只读保护 (如果处于 Git 仓库)
function checkRawImmutability() {
  const gitDir = path.join(ROOT, '.git');
  if (!fs.existsSync(gitDir)) {
    return; // 非 git 仓库或未初始化时不拦截
  }
  try {
    const diff = execSync('git diff --name-only HEAD', { cwd: ROOT, encoding: 'utf8', stdio: ['pipe', 'pipe', 'ignore'] });
    const staged = execSync('git diff --cached --name-only', { cwd: ROOT, encoding: 'utf8', stdio: ['pipe', 'pipe', 'ignore'] });
    const allChanges = (diff + '\n' + staged).split(/\r?\n/).filter(Boolean);
    const rawChanges = allChanges.filter(f => f.startsWith('raw/'));

    if (rawChanges.length > 0 && !process.env.ALLOW_RAW_REORGANIZE) {
      for (const f of rawChanges) {
        logError(f, 'raw/ 目录为人类所有领地，未经授权禁止 Agent 篡改！(设置 ALLOW_RAW_REORGANIZE=1 可豁免)');
      }
    }
  } catch (e) {
    // 忽略未提交或空分支的异常
  }
}

// 检查 2: entity/*.md
function checkEntities() {
  const dir = path.join(ROOT, 'entity');
  if (!fs.existsSync(dir)) return;

  const files = fs.readdirSync(dir).filter(f => f.endsWith('.md'));
  const validCategories = ['concept', 'architecture', 'pattern', 'tool', 'problem'];
  const validStatus = ['provisional', 'solid', 'contested', 'archived'];

  for (const f of files) {
    const fullPath = path.join(dir, f);
    const content = fs.readFileSync(fullPath, 'utf8');
    const parsed = parseFrontmatter(content);

    if (!parsed) {
      logError(`entity/${f}`, '缺少 YAML Frontmatter');
      continue;
    }
    const { frontmatter, body } = parsed;

    if (frontmatter.type !== 'entity') {
      logError(`entity/${f}`, `type 字段必须为 "entity", 当前为: "${frontmatter.type}"`);
    }
    if (!validCategories.includes(frontmatter.category)) {
      logError(`entity/${f}`, `category 无效, 允许值: ${validCategories.join(', ')}`);
    }
    if (!validStatus.includes(frontmatter.status)) {
      logError(`entity/${f}`, `status 无效, 允许值: ${validStatus.join(', ')}`);
    }
    if (!frontmatter.created || !frontmatter.updated) {
      logError(`entity/${f}`, '缺少 created 或 updated 日期字段');
    }
    if (!body.includes('### 定义') && !body.includes('### Definition')) {
      logWarning(`entity/${f}`, '正文建议包含明确的 "### 定义" 章节');
    }
  }
}

// 检查 3: synthesis/*.md
function checkSynthesis() {
  const dir = path.join(ROOT, 'synthesis');
  if (!fs.existsSync(dir)) return;

  const files = fs.readdirSync(dir).filter(f => f.endsWith('.md'));

  for (const f of files) {
    const fullPath = path.join(dir, f);
    const content = fs.readFileSync(fullPath, 'utf8');
    const parsed = parseFrontmatter(content);

    if (!parsed) {
      logError(`synthesis/${f}`, '缺少 YAML Frontmatter');
      continue;
    }
    const { frontmatter } = parsed;

    if (frontmatter.type !== 'synthesis') {
      logError(`synthesis/${f}`, `type 字段必须为 "synthesis"`);
    }
    if (!frontmatter.topic) {
      logError(`synthesis/${f}`, '缺少 topic 论题字段');
    }
    const entities = frontmatter.entities;
    if (!Array.isArray(entities)) {
      logError(`synthesis/${f}`, 'entities 必须为数组');
    } else {
      if (entities.length < 3) {
        logWarning(`synthesis/${f}`, `关联实体过少 (${entities.length} 个)。synthesis 应面向多概念冲突网络，推荐 3~7 个`);
      } else if (entities.length > 7) {
        logError(`synthesis/${f}`, `违反 Miller's Law：关联实体过多 (${entities.length} 个 > 7)。必须拆解为父子 MOC 专题！`);
      }
    }
  }
}

// 检查 4: conclusion/*.md (最严格检查)
function checkConclusions() {
  const dir = path.join(ROOT, 'conclusion');
  if (!fs.existsSync(dir)) return;

  const files = fs.readdirSync(dir).filter(f => f.endsWith('.md'));
  const validConfidence = ['fact', 'high-inference', 'hypothesis'];

  for (const f of files) {
    const fullPath = path.join(dir, f);
    const content = fs.readFileSync(fullPath, 'utf8');
    const parsed = parseFrontmatter(content);

    if (!parsed) {
      logError(`conclusion/${f}`, '缺少 YAML Frontmatter');
      continue;
    }
    const { frontmatter } = parsed;

    if (frontmatter.type !== 'conclusion') {
      logError(`conclusion/${f}`, 'type 字段必须为 "conclusion"');
    }
    if (!frontmatter.claim || frontmatter.claim.length < 5) {
      logError(`conclusion/${f}`, '缺少有效 claim 单一主张声明 (至少 5 字符)');
    } else if (frontmatter.claim.length > 60) {
      logWarning(`conclusion/${f}`, `claim 长度超过 60 字符，可能违反单一原子主张原则`);
    }

    // 可伪伪性证伪条件
    if (!frontmatter.falsification_condition || frontmatter.falsification_condition.length < 10) {
      logError(`conclusion/${f}`, '缺少有效的 falsification_condition（可伪伪性失效条件缺失，不可作为硬认知入库！）');
    }

    // 铁人辩护抗辩
    if (!frontmatter.strongest_dissent || frontmatter.strongest_dissent.length < 10) {
      logError(`conclusion/${f}`, '缺少有效的 strongest_dissent（必须记录反方最强辩护论据 Steel-man！）');
    }

    if (!validConfidence.includes(frontmatter.confidence)) {
      logError(`conclusion/${f}`, `confidence 无效, 允许值: ${validConfidence.join(', ')}`);
    }

    // 证据溯源反链
    const evidence = frontmatter.evidence_sources;
    if (!Array.isArray(evidence) || evidence.length === 0) {
      logError(`conclusion/${f}`, 'evidence_sources 必须包含至少一个指向 raw/ 的证据溯源链');
    } else {
      for (const ev of evidence) {
        const clean = ev.replace(/[\[\]"']/g, '').split('#')[0].trim();
        const targetFile = path.join(ROOT, clean);
        if (!fs.existsSync(targetFile)) {
          logError(`conclusion/${f}`, `证据链断裂：引用的原始证据文件不存在 -> ${clean}`);
        }
      }
    }
  }
}

console.log('\x1b[36m=== OpenLLM-Wiki 契约校验开始 ===\x1b[0m');
checkRawImmutability();
checkEntities();
checkSynthesis();
checkConclusions();

console.log('-----------------------------------------');
if (errors === 0) {
  logSuccess(`校验 100% 通过！(错误: 0, 警告: ${warnings})`);
  process.exit(0);
} else {
  console.error(`\x1b[31m[FAILED] 校验未通过，发现 ${errors} 处阻断性违规，请按 schema.md 修复！\x1b[0m`);
  process.exit(1);
}
