# 演示工程师 · 执行清单

## 你负责什么
维护 `demo/index.html`（常磐夜巡 AI Town），保证离线可运行、Playwright 验收通过、可扩展。

## 先看
- `docs/handoff/TECHNICAL_MANUAL.md` 第 5 节（demo 结构）与第 3–4 节（BT 运行时/DSL）。
- `demo/index.html`：单文件，内联 CSS/JS；搜索 `__btDemo`、`data-testid`。

## 操作步骤
1. 用浏览器直接打开 `demo/index.html`；或跑 `python tests/verify_all.py`。
2. 验收路径：选馆主（如小霞）→ 生成行为树 → 看树 SVG 节点与 JSON → Tick 3 次 → 日志增加/黑板变化 → 触发事件 → 重规划 → 截图。
4. 安全回归：设置里填非本地 http:// endpoint + API Key 必须被拒绝并提示明文风险；https 或 localhost http 才允许。
3. 修改后重跑 Playwright，确认无 console error，并重新保存截图到 `docs/screenshots/`。
4. 接真实 LLM：打开页面设置填 endpoint/key（Key 只留内存）；若 CORS 失败自动回退离线规则编译器。

## 验收清单
- [ ] 8 位馆主名称齐全（小刚/小霞/马志士/莉佳/阿桔/娜姿/夏伯/坂木）。
- [ ] 生成的树通过内置校验（节点白名单、深度/节点数上限）。
- [ ] Running 状态跨 tick 保留；Selector 每 tick 重新评估优先级。
- [ ] 320px 宽度下布局不溢出；无外部网络依赖（离线能跑）。
- [ ] Playwright：0 console error；树节点出现；日志数增加；截图已更新。

## 卡住找谁
行为树语义问题对应 skill 的 `references/bt-core.md` 与 `scripts/bt_runtime.py`；口播动画问题找内容制作。
