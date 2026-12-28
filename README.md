# 静格数独 · JING GRID / Visual Coding
原创中文 9×9 数独桌面 / 移动网页参考题。纯 HTML、CSS 与 JavaScript，无联网、框架或安装依赖。三档固定谜题独立求解验证唯一解；难度根据已知数密度与主观设计分层，不是经过人类玩家统计标定的难度等级。

## 启动
解压后在根目录运行（Python 3）：

    python -m http.server 8000

访问 http://localhost:8000/solution/ 。如果端口已占用可改为其他端口。由于题库 JSON 由本地 fetch 加载，不建议双击 HTML 用 file:// 打开。

## 使用
- 默认进阶。点击入门、进阶、挑战重新载入；点击某格，再点数字键。
- 普通填数冲突标红，可覆盖或擦除；黑绿色为题面，绿色为玩家值，金褐色为提示值。
- 笔记记录多个候选，重复输入切换；候选不占填入数量。
- 撤销恢复数组、候选、提示预算。每题三次提示。全部符合规则且填满才完成，计时冻结。
- 方向键、1–9、N、Delete/Backspace、Ctrl/Cmd+Z 均支持。移动端可直接触摸数字盘。
- 本作品刻意不持久化题目状态、不制作自定义账号/联网功能；刷新或换题会重开。

## 文件
- brief.md：原创模拟委托（初始要求 + 一轮迭代）。
- input/layout-reference.svg：原创桌面设计参考图，与实机截图分开；input/puzzles.json：固定数据；两个 generate 脚本可复现。
- solution/index.html、style.css、app.js：可运行参考成品。
- rubric.md：逐项可判定评分标准。
- SOURCES-LICENSE.md：来源和使用许可说明。
- tests/verify.py：真实 Chromium 浏览器 QA（仅测试需要 Python Playwright 与 Chromium）。evidence/ 为测试结果及当前验证限制。

## 题库和 QA
生成题库：python input/generate_puzzles.py
重建设计参考：python input/generate_reference.py

QA：安装 Playwright Python 和其官方 Chromium（仅自动测试，不属于网页运行依赖），并使用：
    python -m playwright install chromium
    python tests/verify.py

若使用系统 Chromium 或独立浏览器路径，可设置 CHROMIUM_BIN。截图、测试记录写入 evidence/。测试使用隔离的临时 HTTP server 与匿名无持久数据浏览器上下文。

额外离线测试（不需要浏览器）：python tests/verify_puzzles.py；node tests/verify_logic.mjs。它们分别执行独立 bitmask 计数及实际 app.js 的 DOM 事件模拟，不能代替浏览器布局、触摸与视觉验收。当前环境的浏览器测试限制以 evidence/QA-NOTES.md 为准。
