---
name: html-slides
description: 制作"编辑部 × 科技感"纯 HTML 网页演示文稿（16:9 deck，宋体大标题 + 深红强调色 + 交错入场动效 + 键盘/滚轮/触摸翻页 + 底部进度条拖拽选页），并跑完整流程：内容分析 → 逐页规划 → 基于模板制作 → Playwright 截图逐页审阅 → 迭代定稿。默认单文件；需要嵌视频、照片、截图等多媒体时切换 assets/ 外置 + 懒加载模式，并可部署为网站。当用户要"网页演示文稿""HTML slides""网页 PPT""带动效的演示文稿""纯 HTML deck""高级感 slides"，或对 Marp/PPT 排版控制不满意想要更精细的网页排版时使用；用户只说"做个演示文稿/讲座 slides"但明确要在浏览器里放映或要动效时，也应使用本 skill。
---

# HTML Slides：编辑部风网页演示文稿

产出一个 **index.html**（默认完全自包含，无外部依赖，双击即放映），固定 1280×720（16:9）舞台等比缩放。设计语言：暖纸白底 + 磨砂渐变极简底（一角极淡品牌色晕光）；方格线只出现在大留白页型（封面/金句页/尾页），表格与列表内容页一律净底——网格会和内容格线打架（真实用户反馈）；宋体大标题、黑体正文、mono 等宽字体做标签与数字系统（罗马数字 I II III）、红边线引文（不加 `//` 等程序员符号——非技术观众看不懂）、单一强调色（默认岭南深红 `#A5171C`，可换品牌色）、细线分隔、角落十字定位标、隔页同心圆环。现代中带一点未来感，适合 AI／科技类主题，也镇得住商务与学术场合。**示意性配图**用 CSS/SVG 现画，不引外部图片——这是风格统一和排版精细控制的关键；但**真实素材**（视频、照片、软件截图、AI 生成图）走「媒体版模式」（见下节），不要 base64 内嵌——一个 3MB 视频就能把 HTML 撑到没法编辑。

## 流程总览

```
1 分析规划 → 2 制作 → 3 截图审阅 → 4 迭代定稿
```

产出目录（放在用户项目内，如 `html_deck_<主题>/`）：

```
html_deck_<主题>/
├── plan.md        ← 逐页规划（第 1 步产出）
├── index.html     ← 演示文稿本体（第 2 步产出）
└── review/        ← 审阅截图与问题清单（第 3 步产出，定稿后可删）
```

## 第 1 步：分析规划

读完用户给的素材（大纲、讲稿、文章）后，写 `plan.md`：

1. **三行定位**：受众是谁、场合是什么、听完要带走的一句话
2. **逐页清单**：每页一行——`页码 | 页型 | 标题 | 内容要点（一句话）| 所属章节`
3. **节奏检查**：全 deck 的骨架应当是「封面 → 目录 → (隔页 → 内容页×N)×章节数 → 金句页穿插 → 尾页」；连续 4 页以上同一页型就调剂（插入对比页/金句页/图示页）；金句页每场 1–3 页，放在论证的落点上

页型从组件目录里选（见第 2 步）。规划超过 25 页或用户素材有歧义时，先把 plan.md 给用户过目再动工；否则直接往下做。

## 第 2 步：制作

1. **复制模板**：`cp <本 skill 目录>/assets/template.html <产出目录>/index.html`。模板自带完整设计系统、页面外框（页眉页脚/进度条拖拽选页/翻页 JS）和每种页型的示例页
2. **读组件目录**：`references/components.md`——11 种页型的用法、每页内容预算（几条列表、几张卡、多少字）、SVG 自绘图三种模式（划线图表 / 流程图 / 中枢辐射图）
3. **替换内容**：改 `<title>`、页眉页脚占位文字、印章文字；按 plan.md 逐页写 `<section class="slide">`，删掉模板示例页
4. **写作纪律**（决定成品气质，别省）：
   - 每个入场元素加 `data-a`（JS 自动编排交错延迟），标题后跟 `<div class="rule" data-a></div>` 红短线
   - 每页 `data-k="第X部分 · 章节名"`（页脚显示 + 进度条气泡用），隔页额外加 `data-dark`
   - 强调色只出现在关键处：每页 b 标红 ≤ 3 处、引文金句 ≤ 1 处——红一多就廉价
   - 中文用弯引号""，中英文间加半角空格；数字与序号统一用罗马数字 I II III（mono 字体），kicker 写法 `<span class="n">II</span>小节名`；隔页 ghost 大字与 part 行同样用罗马数字（`PART II · 第二部分`）

## 第 3 步：截图审阅（必做，别跳过）

纯 HTML 的排版错误（溢出、重叠、字号失衡）只有渲染出来才看得见。用 Playwright 逐页截图自查：

```bash
# file:// 被 Playwright MCP 拦截，必须起本地服务
cd <产出目录> && python3 -m http.server 8477 --bind 127.0.0.1  # 后台运行
```

然后用 Playwright MCP 工具（先 ToolSearch 加载）：`browser_resize` 到 1280×720 → `browser_navigate` 到 `http://127.0.0.1:8477/index.html#1` → 逐页 `browser_press_key` ArrowRight + `browser_wait_for` 1.6 秒（等动效播完）+ `browser_take_screenshot` → Read 截图逐张检查。

检查什么、发现问题怎么修：读 `references/review-checklist.md`。核心红线：内容溢出到页脚区、元素互相重叠、单页文字量超预算、红色滥用、动效未播完就截图导致误判。

改完只需重截改动页（导航到 `?v=2#页码` 强制刷新）。审阅完杀掉 http server、清理 `.playwright-mcp` 临时目录。

## 第 4 步：迭代定稿

- 把审阅发现与修复记进 `review/审阅记录.md`（一行一条）
- 交付时告诉用户：双击打开、方向键/滚轮/触摸翻页、鼠标移到底部进度条可拖拽选页、`#页码` 可直达
- 用户反馈的视觉调整（配色、字号、动效节奏）都在 CSS 变量区和组件样式里改，改完重跑第 3 步的抽查

## 媒体版模式：外置素材 + 懒加载 + 网站化（可选）

deck 需要真实多媒体（视频、照片、Obsidian/软件截图、AI 生成图、外链页面）时，从单文件切到本模式（2026-07 公开课 deck 实战验证：6.7MB 单文件 → 89KB HTML + assets/）：

```
html_deck_<主题>/
├── index.html     ← 只含文字/CSS/SVG，~100KB 量级
└── assets/        ← 视频 .mp4、图片压缩版 .jpg；原始大图不放这里
```

1. **素材外置**：`<img>`/`<video>` 用相对路径指向 `assets/`。大图先压缩（JPEG q≈80，最长边 ≤2000px）；PNG 截图转 JPG 常可缩 3–5 倍。原始未压缩文件放产出目录外或单独子目录，部署时排除
2. **懒加载**：媒体元素写 `data-src` 不写 `src`，在翻页函数 `go(n)` 末尾对第 `cur±1` 页物化：`slides[i].querySelectorAll('[data-src]').forEach(el=>{el.src=el.dataset.src;el.removeAttribute('data-src');if(el.tagName==='VIDEO')el.preload='auto'})`。首屏不因媒体变慢，翻到前一页时已预取
3. **视频翻页即停**：`go(n)` 里离开旧页时 `slides[cur].querySelectorAll('video').forEach(v=>v.pause())`——否则翻页后声音在后台继续放（真实用户投诉）
4. **外链**：现场演示要打开的完整材料（实验输出、真实笔记）先发布到网页服务器，deck 内加 `target="_blank"` 的小链接（mono 字体 + 点状下划线 + `↗` 后缀的 `.xlink` 样式），比塞进页面更干净
5. **部署**：本地双击仍可放映（相对路径，需带 assets/ 目录一起拷）；对外演示建议部署成网站（如 VPS 子路径 + `Cache-Control: no-cache`），任何设备打开即用。部署后逐个 `curl -r 0-1024` 验证每个 asset 返回 200——偶发 SSL 瞬断要重试一次再下结论
6. **审阅注意**：懒加载页必须真翻页（ArrowRight）到达才会加载媒体；若用 `#页码` 直达 URL 测试，改 hash 不触发渲染（无 hashchange 监听），必须 goto + reload。别把这个测试假象误判成懒加载坏了

## 导出 PDF 与可编辑 PPTX（可选）

deck 定稿后可一键导出两种格式（2026-07 在 35 页与 33 页两套真实 deck 上验证）：

```bash
source ~/miniconda3/etc/profile.d/conda.sh && conda activate sci
# 依赖：playwright(+chromium)、img2pdf、python-pptx；缺则 pip install img2pdf python-pptx
python3 <本 skill 目录>/scripts/export_deck.py <产出目录> --name "输出文件名"
# --pdf / --pptx 单独导出；默认两者都出，产物落在 deck 目录内
```

原理与边界，向用户交付时讲清楚：

- **PDF**：Playwright 逐页 2x 截图 + img2pdf 拼装，像素级还原（含 SVG 图表、懒加载媒体；视频页取首帧）。约 0.5MB/页
- **PPTX**：每页 = 纯视觉底图（截图时把文字设 `-webkit-text-fill-color:transparent`，保留边框卡片等 currentColor 装饰）+ 按 DOM 坐标/字号/颜色/粗体重建的**可编辑文本框**。文字均可改，但改完底图里的装饰线不会跟着动——适合「微调文字、改数字」级别的编辑，大改版式还是回 HTML 源
- 脚本自动处理：冻结入场动效、SVG 划线画满、隐藏翻页 UI、物化懒加载媒体、去掉视频 controls；换页必须 `goto(#n)+reload()`（deck 只在加载时读 hash）
- 文本提取的五个坑已内建处理，改脚本时别退化：① `color:transparent` + `-webkit-text-stroke` 的描边字（步骤卡编号、隔页鬼影）**留在底图**、不生成文本框——rgba 的 alpha 丢掉后会变成实心黑字压在描边上；② 伪元素文字（如 kicker 的 `::after " /"`）要读 `getComputedStyle(el,'::after').content` 才不丢；③ `letter-spacing` 映射为 OOXML `spc`（mono 标签字距是版式灵魂）；④ `white-space:nowrap` 的块（流程图节点）在 PPT 中禁止换行**并加宽文本框**（PPT 字形略宽会把末字挤出框；LibreOffice 还会无视 `wrap="none"`）；⑤ inline/块级按 computed display 判断（flex 子项与 absolute 的 span 会块化，页眉左右、角落十字才能各自成框），文本框用 content box 定位 + 非居中块以 Range 实测文字位置为起点（flex 居中的数字方块、带 padding 装饰的 li/quote 才不错位）
- 字体映射：宋体标题 → Songti SC、正文 → PingFang SC、mono → Menlo；对方机器没这些字体时 PPT 会替换，提醒用户
- **导出后 QA 必做**（文本框叠底图的错位只有渲染出来才看得见）：`soffice --headless --convert-to pdf 输出.pptx && pdftoppm -jpeg -r 100 输出.pdf qa` 出图，派子代理逐页目检——重点找：黑色异常大字、文字重影/压装饰（菱形、竖线、数字方块）、nowrap 节点末字溢出、页眉字距。发现问题改脚本重导，直到全绿

## 换品牌色

只改 `:root` 里三个变量：`--brand`（主强调色）、`--brand-deep`（深阶，隔页渐变用）、`--brandwash`（强调色淡底，取主色约 8% 不透明度混白）。暖纸白底与墨色文字一般不动——它们是"编辑部感"的底色。
