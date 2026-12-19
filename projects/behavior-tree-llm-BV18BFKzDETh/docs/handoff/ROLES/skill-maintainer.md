# 技能库维护 · 执行清单

## 你负责什么
把 `game-ai-behavior-tree-llm` 维护在 AgentSkillsVault 的 tier0 档位，确保 manifest、可见性表、安装 store 一致。

## 入库位置与标准
- 位置：`$YH_KB_SKILLS/SKILL/game-dev/tier0/game-ai-behavior-tree-llm/`
- 容量分：`docs/skill-capacity-audit/score_skills.py` ≥ 9.0 → tier0（当前 10.0）。
- 可见性：`scripts/skill-tiers.txt` 加一行 `game-ai-behavior-tree-llm|A`。

## 执行步骤（在 AgentSkillsVault 根目录）
1. 复评容量分（只读，不改别的技能）：
   `python docs/skill-capacity-audit/score_skills.py --root SKILL --recursive --out <临时目录> --date <今天>`
2. 改完技能后重跑：`scripts/build-manifest.ps1` → `scripts/sync-skills.ps1` → `scripts/verify-install.ps1 -Manifest scripts/install-manifest.txt`。
3. 确认 `~/.agents/skills/game-ai-behavior-tree-llm` 与 vault 内容一致（`scripts/compare-skill.ps1`）。
4. 触发技能改动时必须重跑 `skill/game-ai-behavior-tree-llm/scripts/selftest.py`（155/155）与 `validate_bt.py`。

## 验收清单
- [ ] score_skills.py = 10.0（A3 / B2 / C2 / D2 / E1），无死链，无占位词。
- [ ] 目录/文件名 `game-ai-behavior-tree-llm` 与 frontmatter name 一致。
- [ ] manifest 中包含该技能且路径存在；tiers 表含该技能。
- [ ] verify-install 全部一致（回执保存在 `docs/ACCEPTANCE.md`）。
- [ ] 后续版本号递增并保留 v1.0.0 记录。

## 注意
- 不跑 git commit/push（由同步任务负责）。
- 不要手动编辑 `install-manifest.txt`，用 `build-manifest.ps1` 重新生成。
- 不要修改 vendor/ 下的文件；此技能属自研，放 SKILL/ 下。
