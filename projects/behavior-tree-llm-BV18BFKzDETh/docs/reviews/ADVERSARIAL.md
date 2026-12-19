# 对抗评审（Adversarial Critic）

日期：2026-12-18
评审员：独立 subagent（model: openai/gpt-6-luna），与作者及三位 council 评审员独立。
对象：全部交付物（skill、demo、workbench、手册、RESEARCH、ACCEPTANCE）。

## 初评结论
VERDICT: MEDIUM · SCORE: 7.2/10 · P0: 无

### P1（已修复）
1. **demo 允许 http:// 并以 Authorization: Bearer 明文发送 API Key**（demo/index.html 4058, 4061-62, 4572-75；设置说明只承诺不落盘未提示传输风险）。
   - 修复：新增 `isSafeEndpoint()`；仅允许 https://（localhost / 127.0.0.1 / [::1] 可用 http://）；提交设置与 compileRemote 双侧拦截；提示文案明确说明 http 明文风险。
   - 回归：`tests/verify_demo_security.py` 实测非本地 http + key 被拒且 llmMode 保持 offline；localhost http（无 key）与 https 允许 → PASS。

### P2（已修复）
- workbench 状态过期（9/16、待 review）→ 已按最终完成态更新 data（16/16 done，评审全部完成）。
- 手册自测数过时（52 项 → 155 项；示例树 17 节点 → 15 节点）→ 已更新 PRODUCT_MANUAL / TECHNICAL_MANUAL / ROLES。
- ACCEPTANCE 引用的 COUNCIL_SUMMARY.md、ADVERSARIAL.md、INSTALL_RECEIPT.md 与 tests/verify_all.py 不存在 → 已全部创建。
- RESEARCH 把 275–310ms 与 $0.000043 并列为单次数据 → 已注明前者为不同长度查询的测量区间、后者为 14 问筛选示例，且均非本项目实测。
- demo 的 Jev 延迟为前端模拟值未标注 → 卡片数值改为「模拟 xxms」并加 title 提示。
- TECHNICAL_MANUAL 写死本机绝对路径 → 改为 `$env:YH_KB_SKILLS` 环境变量。
- 320px 下新增 kicker 文案导致 header pill 裁切 → 回退 kicker；demo_smoke 复测 ALL PASS。

## 复验
- 全部修复后复跑：verify_demo_security PASS、verify_demo_lead 23/23 PASS、demo_smoke ALL PASS。
- 复验 1（对抗评审员）：发现 userinfo 绕过——http://127.0.0.1:8080@attacker.example/ 因旧实现按 : 拆 authority 被判安全（实测 accepted=true，但 new URL() 实际 host 为 attacker.example，可明文发 Key）→ 失败。
- 修复 2：isSafeEndpoint() 改用标准 new URL() 解析 protocol/hostname（仅 https 或 hostname 为 localhost/127.0.0.1/[::1]/::1 的 http 放行）；tests/verify_demo_security.py 增 userinfo 绕过回归用例。
- 复验 2（对抗评审员最终）：**FINAL VERDICT: HIGH · P0/P1: 无**；证据：安全回归实跑 PASS（含 userinfo 绕过）；工作台 16/16、8/8。
