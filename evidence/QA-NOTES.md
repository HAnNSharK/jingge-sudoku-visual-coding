# 实测记录与限制
- 独立 bitmask 回溯：3 道题各 1 个解且与题库答案一致，确定性重建一致，SVG XML 有效，见 puzzle-results.json 与 puzzle-log.txt。
- 生产 JS：36/36 行为断言通过，实际执行 solution/app.js，验证三档完成、笔记/撤销、固定数锁定、同行/列/宫冲突、提示预算、重开、键盘导航与完成计时冻结。见 logic-results.json 与 logic-log.txt。这是独立 Node DOM 事件模拟，不是 Chromium 实际渲染，也不证明触屏/焦点可视。
- node --check solution/app.js 成功。
- 当前创作子环境无法执行浏览器自动化：系统 /usr/bin/chromium 是包装器但底层 Chromium 二进制缺失；官方 Playwright 浏览器安装下载返回 HTTP 403；云浏览器无法连接隔离本地 HTTP 服务。tests/verify.py 已准备完整浏览器回归与真实桌面/移动截图捕获，待可连接 Chromium 的环境运行。
- input/layout-reference.svg 是原创设计参考，而非实际页面截图。没有以 SVG 代替实机截图或声称未执行的浏览器检查已通过。
