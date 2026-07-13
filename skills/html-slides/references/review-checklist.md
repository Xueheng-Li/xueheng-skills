# 截图审阅：操作细节与检查清单

## 为什么必须截图审阅

HTML 排版错误（溢出、重叠、字号失衡）在代码里看不出来，只有渲染出来才暴露。本 skill 的成品质量一半来自模板，另一半来自这一步。经验教训：跳过审阅直接交付的 deck，用户第一眼就会看到你没看到的问题。

## 操作流程

### 1. 起本地服务（Playwright MCP 拦截 file:// 协议）

```bash
cd <产出目录> && python3 -m http.server 8477 --bind 127.0.0.1
```

用 Bash 的 `run_in_background: true` 跑，审阅完 `pkill -f "http.server 8477"`。

### 2. 加载 Playwright 工具（一次 ToolSearch 全加载）

```
ToolSearch: select:mcp__playwright__browser_navigate,mcp__playwright__browser_take_screenshot,mcp__playwright__browser_press_key,mcp__playwright__browser_resize,mcp__playwright__browser_close,mcp__playwright__browser_wait_for,mcp__playwright__browser_evaluate
```

### 3. 逐页截图

1. `browser_resize` 1280×720
2. `browser_navigate` → `http://127.0.0.1:8477/index.html#1`
3. 循环：`browser_wait_for` 1.6 秒（**等交错入场动效播完**，太早截会把还没浮现的元素误判成缺失）→ `browser_take_screenshot`（png/css，命名 `s01.png`…）→ `browser_press_key` ArrowRight
4. 截图落在 **cwd 的 `.playwright-mcp/` 目录**（不是产出目录），用 Read 逐张看

### 4. 修改后复查

只重截改动页：导航到 `http://127.0.0.1:8477/index.html?v=2#<页码>`——**改 query 参数强制刷新**（同 URL 换 hash 不会 reload）。

### 5. 交互功能抽查（用 browser_evaluate 模拟）

- 进度条拖拽：对 `#scrub` 派发 mouseenter/mousemove/mousedown，验证 `.scrubbing` 类挂上、`#tip` 文字正确、`go()` 生效
- 翻页键、`#页码` 直达至少各测一次

## 检查清单（每张截图过一遍）

### 红线（必须修）

- [ ] **溢出**：内容侵入页脚区（底部 84px）或页眉区（顶部 96px）
- [ ] **重叠**：SVG 文字标签压曲线、绝对定位元素互压、导航按钮压内容
- [ ] **缺字**：中文没渲染（字体栈问题）或文字被截断
- [ ] **动效残缺**：等待后仍有元素未出现（data-a 元素的 CSS 冲突）

### 版式（应当修）

- [ ] 单页内容超预算（列表 >5 条、表格 >5 行、卡片文字量悬殊）
- [ ] 红色滥用：一页超过 3 处标红，或表格无理由高亮整行
- [ ] 并列元素不平权：同级的层/列/卡被无理由地放大或强调（用户对此敏感）
- [ ] 两栏对比条数不齐、三卡文字量差一倍
- [ ] 标题折行位置尴尬（宁改文案不硬折）

### 全局（抽查即可）

- [ ] 深色隔页上外框文字转白（`data-dark` 是否漏加）
- [ ] 页脚章节名与当前章节一致（`data-k` 抄错是常见笔误）
- [ ] 页码总数、目录页与实际页数一致
- [ ] 首尾页、每章隔页、金句页的节奏感——连续同页型超过 4 页就该调剂

### 媒体版模式专项（deck 用了 assets/ 外置素材时）

- [ ] 懒加载页要用 ArrowRight 真翻页到达再截图；`#页码` 直达后 hash 变化不触发渲染，必须 goto + reload——否则媒体空白是测试假象不是 bug
- [ ] 视频页翻走后视频已暂停（`go()` 里有 pause 逻辑）；截图看不出声音，用 browser_evaluate 查 `video.paused`
- [ ] 截图/照片没有把版面撑溢出：图设 max-height 并留够 caption 空间，超了先压图高再删 caption 字
- [ ] 已部署的 deck：逐个 asset `curl -r 0-1024` 验证 200，偶发 SSL 瞬断重试一次再下结论

## 常见修法

| 症状 | 修法 |
|:--|:--|
| 列表页太挤 | 拆成两页，或删每条的后半句——不要缩字号 |
| SVG 标签压线 | 标签改成左上角图例（swatch + 文字），别沿曲线摆 |
| 卡片高矮不齐 | 均衡各卡文字量；flex 已拉齐高度，文字量差异会露馅 |
| 中文引号是直引号 | 全文替换为""（弯引号），代码块除外 |
| 底部按钮/部件压页脚 | 挪到右侧垂直居中，或并进已有的 chrome 元素 |

## 清理

审阅结束：杀 http server、删 cwd 下 `.playwright-mcp/`、把发现与修复写进 `review/审阅记录.md`（截图可留可删，留的话挪进 `review/`）。
