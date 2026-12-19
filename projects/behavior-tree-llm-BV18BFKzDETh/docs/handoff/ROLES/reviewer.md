# 评审人 · 执行清单

## 你负责什么
对 `skill/game-ai-behavior-tree-llm/` 做独立、对抗式复评；发现真实缺陷（带文件:行号或命令证据），给出评分与 P0/P1/P2。

## 先看
- `docs/reviews/COUNCIL_SUMMARY.md`：已知问题与修复记录。
- 技能包 `SKILL.md` 与 `references/`、`scripts/`、`templates/`、`examples/`。

## 必跑命令（在 skill 目录内）
```powershell
python scripts\selftest.py          # 期望 SELFTEST PASS: 155/155 checks passed
python scripts\validate_bt.py templates\example_tree.json   # 期望 PASS combat_ai_default
```
再自行构造边界/恶意输入：超深度树、非法节点类型、未声明工具参数、kind 不匹配、无限循环/超节点数、score.threshold 越界、热插拔失败后旧树是否仍可 tick。

## 七维评分（0–10 加权）
| 维度 | 权重 | 看什么 |
|---|---|---|
| 契约与触发 Contract | 0.15 | frontmatter/名称/description 触发线索、适用范围 |
| 可执行性 Executability | 0.20 | 脚本能跑、示例能验证、命令可复制 |
| 抗错与安全 Resistance | 0.15 | 校验绕过、prompt injection、越权工具、死循环保护 |
| 可恢复性 Recoverability | 0.10 | 热插拔失败、回滚、修复轮 |
| 边界 Boundaries | 0.15 | 原片 vs 延伸 vs 外部报道的界限，不夸大 |
| 诚实与证据 Honesty | 0.15 | 数字有出处、未实测有标注 |
| 可维护与复用 Maintainability | 0.10 | 结构清晰、无重复、可扩展 |

## 结论格式
`VERDICT: HIGH|MEDIUM|LOW`、`SCORE: x.xx`、`DIMENSIONS: ...`、`P0/P1/P2` 列表、`EVIDENCE` 命令输出、`TOP_FIX` 三处。HIGH 要求 ≥8.5 且无 P0/P1。

## 红线
- 只读评审：不修改技能文件；临时文件放系统临时目录。
- 不信文档里的自述分数，自己跑命令看输出。
