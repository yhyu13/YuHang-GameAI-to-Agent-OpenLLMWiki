# Spec 进度追踪（SPEC_TRACKER）

更新：2026-12-18 · 唯一事实来源：docs/spec/tasks.md + 本文件 + workbench/index.html

## 1. 当前 Spec 要解决的问题
156.5 秒的 B 站教程《游戏AI行为树（Behavior Tree）：代码实战》(BV18BFKzDETh) 只演示了最小 TypeScript 行为树内核；用户需要把它转成可复用技能（tier0/高评分、多模型评审过关）、PPT、Edge-TTS 口播 MP4、AI 小镇 × 宝可梦馆主 single HTML demo、行为树 × LLM/Jev 决策模型调研、Spec 进度 workbench、产品/技术手册与对接角色文件夹，并完成入库、安装与沉淀。

## 2. Plan（会话划分与并行波次）
- **S0（Lead）**：取源/转写/调研/Prompt Pro/Spec 文档/沉淀。→ done
- **Wave 1 并行**：**S1** Skill 包（Galileo）；**S2** PPT（Poincare）；**S4** AI 小镇 demo（Euclid）；Lead 同时做 **S5** workbench 与手册。→ done
- **Wave 2**：**S3** Edge-TTS 口播 MP4（12 段 / 244.37s / 7331 帧）；**S6** 3 模型评审 R1 → 修复 → R2 → 修复 → R3；**对抗评审**。→ done
- **Wave 3**：**S7** 入库 AgentSkillsVault（tier0 + manifest + sync + verify）、文档收尾、Playwright 全量验收、自 review。→ done

## 3. 依赖关系（Mermaid）
```mermaid
graph TD
  S0[S0 取源/转写/调研/Spec] --> S1[S1 Skill 包]
  S0 --> S2[S2 PPT 14 页]
  S0 --> S4[S4 AI 小镇 demo]
  S0 --> S5[S5 Workbench]
  S0 --> S3[S3 口播稿/TTS/渲染/MP4]
  S1 --> S3
  S1 --> S6a[S6 R1: 3 模型 → 修复]
  S6a --> S6b[S6 R2: 3 模型 → 修复]
  S6b --> S6c[S6 R3: 3 模型一致 HIGH]
  S6c --> S7a[S7 入 AgentSkillsVault + 安装验证]
  S6c --> S6d[对抗评审 → 修复]
  S6d --> S7a
  S0 --> S7s[agent-sink + AI-Scrape-Research]
  S1 --> S7s
  S2 --> S7c[S7 手册/ROLES/全量验收/自审]
  S3 --> S7c
  S4 --> S7c
  S5 --> S7c
  S7a --> S7c
  S7s --> S7c
```

## 4. 完成度表
| 阶段 | 任务数 | 完成 | 完成度 | 状态 |
|---|---|---|---|---|
| S0 取源/调研/Spec | 4 (T01–T04) | 4 | 100% | done |
| Wave 1（Skill/PPT/Web/Demo/Workbench） | 6 (T05,T09,T11,T12,T13,T14) | 6 | 100% | done |
| 评审（R1→R3 + 对抗） | 2 (T06,T07) | 2 | 100% | done |
| 口播片 | 1 (T10) | 1 | 100% | done |
| 入库/手册/验收 | 3 (T08,T15,T16) | 3 | 100% | done |
| **合计** | **16** | **16** | **100%** | **全部完成，0 待 review，0 阻塞** |

### 与上一次进度对比
| 时点 | 完成/总数 | 完成度 | 状态 |
|---|---|---|---|
| 本轮开始（无上一轮 handoff） | 0/16 | 0% | 新项目，无既有 spec，创建 spec 与 tasks |
| Wave 1 完成 | 10/16 | 63% | T05/T09/T11/T12/T13 完成；T06/T07/T10 在审/渲染 |
| R1 修复后 | 12/16 | 75% | 137/137；进入 R2 |
| R3 一致 HIGH 后 | 14/16 | 88% | 待入库 + 对抗修复 + 总验收 |
| **当前（收尾）** | **16/16** | **100%** | **全部完成；0 待 review；0 阻塞** |

> 说明：用户问「上一次进度几成」——本会话是新项目，没有上一轮 handoff/spec，因此基线为 0%；上表记录本轮内各检查点的进展。

## 5. 推进计划 chart 数据（LEDGER）
| 检查点 | done | total | pct |
|---|---|---|---|
| S0 | 4 | 16 | 25% |
| Wave 1（S1/S2/S4） | 9 | 16 | 56% |
| S3 口播片 | 10 | 16 | 63% |
| R1 → 修复 | 12 | 16 | 75% |
| R3 一致 HIGH | 14 | 16 | 88% |
| 交付完成 | 16 | 16 | 100% |

## 6. 评审进度
| 轮次 | 模型 1 | 模型 2 | 模型 3 | 结果 |
|---|---|---|---|---|
| R1 | openai/gpt-6-luna 7.07 MEDIUM | 继承 Lead 模型 7.25 MEDIUM | gpt-5.6-luna 5.95 LOW | 8 组 P1 → 修复 |
| R2 | openai/gpt-6-luna 8.33 MEDIUM | 继承 Lead 模型 8.82 HIGH | gpt-5.6-luna 8.12 LOW | 3 个 P1 → 修复 |
| **R3** | **openai/gpt-6-luna 9.36 HIGH** | **继承 Lead 模型 9.29 HIGH** | **gpt-5.6-luna 9.20 HIGH** | **一致 HIGH，0 P0/0 P1** |
| 对抗初评 | openai/gpt-6-luna 7.2 MEDIUM | — | — | P1 demo http 明文 Key → 修复 |
| 对抗复验 | 发现 userinfo 绕过 → 修复（new URL）→ 回归 PASS | — | — | 见 ADVERSARIAL.md |

## 7. Done / Todo / Blocking
- **Done**：T01–T16 全部完成（见 tasks.md）。
- **Todo**：无任务级待办；可选 P2 后续（不阻塞交付）：R3 残余 3 条 P2（rollback_to 审计字段对称、异常节点 ctx.trace 记录、编译器识别「不想攻击」）；vault 全局 verify-capacity 的既有 5 个未分 tier 技能与跨 store 差异（非本技能）。
- **Blocking**：无。
- **待 review 的 task**：无（T06/T07 已 review 完成并关闭）。

## 8. Handoff 入口
- 产品/目标需求对照：`docs/handoff/PRODUCT_MANUAL.md`
- 技术实现与复现：`docs/handoff/TECHNICAL_MANUAL.md`
- 对接角色文件夹：`docs/handoff/ROLES/`
- 评审汇总：`docs/reviews/COUNCIL_SUMMARY.md`、`ADVERSARIAL.md`、`INSTALL_RECEIPT.md`
- 验收证据：`docs/ACCEPTANCE.md`、`tests/verify_all.py`
- 可视化进度：`workbench/index.html`
