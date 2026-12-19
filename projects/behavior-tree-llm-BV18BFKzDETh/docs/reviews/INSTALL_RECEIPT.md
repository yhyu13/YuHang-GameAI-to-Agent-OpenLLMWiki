# 安装回执（AgentSkillsVault + ~/.agents/skills）

日期：2026-12-18

| 步骤 | 命令 | 结果 |
|---|---|---|
| 入 vault | Copy-Item skill → `$YH_KB_SKILLS/SKILL/game-dev/tier0/game-ai-behavior-tree-llm` | 14 个文件（SKILL.md、4 references、4 scripts、3 templates、2 examples） |
| 可见性 tier | `scripts/skill-tiers.txt` 增加 `game-ai-behavior-tree-llm|A` 与评审注释 | 已写入 |
| 重建 manifest | `scripts/build-manifest.ps1` | 118 skills installed (208 held back)；manifest 行：`game-ai-behavior-tree-llm|SKILL/game-dev/tier0/game-ai-behavior-tree-llm|A` |
| 同步安装 | `scripts/sync-skills.ps1` | `freshness: manifest matches this checkout`；`installed=1 updated=11`；No problems. |
| 安装校验 | `scripts/verify-install.ps1 -Manifest scripts/install-manifest.txt` | exit 0；`match=118 mismatch=0 missing=0`；`MATCH game-ai-behavior-tree-llm SKILL/game-dev/tier0/game-ai-behavior-tree-llm` |
| 内容比对 | `scripts/compare-skill.ps1 -A SKILL/game-dev/tier0/game-ai-behavior-tree-llm -B ~/.agents/skills/game-ai-behavior-tree-llm` | `Match : True`；HashA = HashB = 4f333de5a78befd4e6033d7ac510e045be8460783a84bfc74cce5e484dfcebb1 |
| 容量分 | `score_skills.py --root skill --out .score_tmp --date 2026-12-18` | score = 10.0（A 3.0 / B 2.0 / C 2.0 / D 2.0 / E 1.0） |

## 备注
- `verify-capacity.ps1` 在 vault 全局报告 3 个既有阻塞项（其它技能无 tier 行：neural-manifold-geometry / create-verification-skill / reference-to-playable-3d / benchmark-checklist / show-me-your-work；speckit 等跨 store 内容不同；canonical store 路径判断），均为本技能入库前已有的全库问题，与 game-ai-behavior-tree-llm 无关；本技能在 verify-install 与 compare-skill 中均通过。
- install-scope.json 设置 `linkViews=false`，所以 sync-skills 仅安装到主 store `~/.agents/skills/`（并 lift 了其它 store 的 294 个旧 junction，属脚本正常行为）。
- 未执行 git commit/push。
