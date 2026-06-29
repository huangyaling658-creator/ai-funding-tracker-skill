# AI 融资追踪 · Claude Code Skill

一个 [Claude Code](https://claude.com/claude-code) 技能：让 Claude 帮你**快速看清最近哪些 AI 公司融资了、它们是干什么的、谁投的**。

全球不限地区，每家公司带 **国别(城市) + 员工人数 + 详细业务介绍 + 投资方 + 融资信息**，并按赛道分组、附一份分类统计总结，帮你找选题和创业方向。

## ✨ 特点

- **不需要任何 API key** —— 采集靠脚本，查证靠 Claude 自带的 web 搜索
- **全球覆盖** —— 美 / 欧 / 中 / 印 / 韩 / 中东等都收，国别只作观察维度
- **按赛道分组** —— 一眼看出大家都在往哪个方向做
- **每期附分类总结** —— 按行业 / 产业链层级 / 投资方，点出红海与新机会

## 📦 安装（2 步）

1. 把 `AI融资追踪` 文件夹放进你的 Claude Code 技能目录：

   ```bash
   git clone https://github.com/huangyaling658-creator/ai-funding-tracker-skill.git
   cp -R ai-funding-tracker-skill/AI融资追踪 ~/.claude/skills/
   ```

   （即让 `~/.claude/skills/AI融资追踪/SKILL.md` 这个路径存在）

2. **重启 Claude Code**（技能在启动时加载）。

## 🚀 使用

重启后，直接对 Claude Code 说：

- 「跑一下 AI 融资」
- 「最近有哪些 AI 公司融资」
- 「大家都在用 AI 做什么」

它会：跑采集脚本抓新闻 → 用 web 搜索逐家查证国别/人数/投资方 → 按赛道分组输出中文清单 + 分类总结 → **用内置模板出一份可翻页的 HTML 周报**。

## 🎨 内置 HTML 模板（统一样式，自包含）

`AI融资追踪/template/AI融资周报-模板.html` 是一份做好的黑白极简衬线风格周报（16:9 可翻页、自带导航和文字编辑）。出报告时直接复制它、把数据填进去即可，**不依赖任何其它 skill**，谁 clone 都能出一样好看的结果。金额统一人民币 + 轮次，每页排版铺满均匀。想换深色/杂志等风格才需要额外的生成工具（可选）。

## 🔧 依赖

采集脚本用到两个 Python 包，第一次跑前装一下：

```bash
pip3 install feedparser requests
```

## 🤖 想做成每天自动跑？

见 `AI融资追踪/SKILL.md` 的「自动化（可选，进阶）」一节，以及 `scripts/ingest_original.py`（用便宜的 LLM API 替代人工查证，可挂 GitHub Actions / cron）。

## 📄 来源与许可

数据采集思路改造自 [terabite1/ai-fundraise-tracker](https://github.com/terabite1/ai-fundraise-tracker)。
MIT License，欢迎自由使用和改造。
