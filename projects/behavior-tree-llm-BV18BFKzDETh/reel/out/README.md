# 口播成片（大件不入库）

- 成片文件：final.mp4（1920x1080、30fps、244.37 秒、7331 帧、约 30 MB）——不随公开仓库提交，避免大件占用仓库。
- 原片链接（Bilibili）：https://www.bilibili.com/video/BV18BFKzDETh （156.5 秒，索拉斯的熔炉）。
- 成片由 reel/narration.json、reel/timeline.json、reel/index.html 经 Edge-TTS + 逐帧渲染生成；公开仓库不托管该 mp4（无公开成片 URL）。需要复现时按项目 README.md 的流水线命令本地重跑。
- 说明：公开仓库保留可复现的源（口播稿、时间轴、画布页面、PPT、Demo、Skill）而不提交 mp4。
