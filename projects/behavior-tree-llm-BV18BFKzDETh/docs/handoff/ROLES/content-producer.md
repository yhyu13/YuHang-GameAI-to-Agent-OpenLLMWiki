# 内容制作 · 执行清单

## 你负责什么
更新 PPT 与口播片文案，并用流水线重新产出可验收的 `ppt/deck.pptx` 与 `reel/out/final.mp4`。

## 改 PPT
1. 编辑 `ppt/deck.json`（页面 type 限 cover/statement/points/steps/compare/quote/closing；每页必须带 source mm:ss；数字必须能在 `source/transcript/transcript_clean.txt` 找到）。
2. 重跑（在项目根目录）：
   `python "$env:USERPROFILE\.agents\skills\video-to-deck-reel\scripts\pipeline.py" . --only deck`
   （或直接调用 `build_deck.js` + `deck_preview.py` + `shot_preview.mjs` + `check_deck.py`）
3. 看 `ppt/preview/s01.png ...` 是否溢出/裁切。

## 改口播片
1. 编辑 `reel/narration.json`（8–16 段，每段正文 70–130 汉字；数字与绝对化词规则见 `check_narration.py`）。
2. 重跑：
   `python "$env:USERPROFILE\.agents\skills\video-to-deck-reel\scripts\pipeline.py" . --only narration,tts,timeline,frames,video,verify`
   （只改了 narration 文本时不要手动改 `timeline.json` / `timeline.js`，它们由 build_timeline.py 生成。）
3. 若改了画面：编辑 `reel/index.html` 后必须重跑 frames（manifest 会检测 index.html 变化并清空重渲）。

## 闸门
- `check_narration.py`：段数/字数/数字来自逐字稿/绝对化有口径/时间轴一致。
- `check_frames.py`：无空白帧、无整片静止、尺寸与帧数一致。
- `check_deck.py`：页数/字号/溢出/数字来源。
- `pipeline.py --only verify`：全链 PASS。

## 注意
- 数字源只有逐字稿；原片 156.5 秒这类元数据数字不要写进 narration 的 metric。
- 不要改 `source/transcript/transcript_clean.txt` 去迁就文案；先确认逐字稿忠实。
