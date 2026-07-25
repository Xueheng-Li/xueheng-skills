---
name: image-gen
description: 为文章生成AI配图。分析文章内容，生成1张封面横幅图和3张文内插图（思维导图/流程图/概念解释图）。默认走 codex CLI 内置的 image_gen 工具（信息海报类图解的中文文字还原更准），不可用时回退到 Google AI Studio 的 Gemini 模型。当用户提到"生成配图"、"文章插图"、"封面图"、"公众号配图"、"AI配图"时自动启用。Generate AI images for WeChat articles including cover banner and inline illustrations.
allowed-tools: Bash(python3 ~/.claude/skills/image-gen/scripts/codex_image.py:*), Bash(python3 .claude/skills/image-gen/scripts/codex_image.py:*), Bash(python3 claude-config/skills/image-gen/scripts/codex_image.py:*), Bash(python3 ~/.claude/skills/image-gen/scripts/generate_image.py:*), Bash(python .claude/skills/image-gen/scripts/generate_image.py:*), Bash(python3 .claude/skills/image-gen/scripts/generate_image.py:*), Bash(python claude-config/skills/image-gen/scripts/generate_image.py:*), Bash(python3 claude-config/skills/image-gen/scripts/generate_image.py:*), Bash(mkdir:*), Read, Write, Edit, Glob
---

# 插图生成器 (Illustration Image Generator)

## 技能概述

本技能为已完成的微信公众号文章生成配套图片，包括：
- 1 张封面横幅图（16:9 比例）
- 3 张文内插图（4:3 或 1:1 比例）—— **紧扣文段内容的思维导图、流程图或概念解释图**

## 生成渠道（重要）

本技能有两条生成渠道，**默认走渠道 A，失败时才用渠道 B**：

| | 渠道 A（默认） | 渠道 B（回退） |
|:--|:--|:--|
| 后端 | codex CLI 内置 `image_gen` 工具（OpenAI GPT Image） | Google AI Studio Gemini（Nano Banana Pro） |
| 脚本 | `scripts/codex_image.py` | `scripts/generate_image.py` |
| 依赖 | 本机已登录的 codex CLI，无需 API Key、无需代理 | `~/.claude/config.json` 里的 `google_ai_api_key` + 本地代理 |
| 尺寸控制 | 无尺寸参数，比例只能写进提示词"建议"（实测 16:9 能遵守） | 支持精确宽高比 |
| 中文渲染 | 更强，长标签、多文字也能准确还原 | 好 |
| 擅长 | **信息海报**——流程图、思维导图、对比图、带大量中文标注的图解，信息结构和文字位置抓得更准 | 氛围图、装饰性插画、需要精确比例或批量快速出图的场合 |
| 单张耗时 | 约 1–3 分钟（要跑一轮 agent） | 约 10–30 秒 |

**选择规则**：
1. 默认用 `codex_image.py`。**本技能的主力产物（思维导图 / 流程图 / 概念解释图）都是信息海报，正是渠道 A 的强项**——文字还原准、信息结构不乱，值得多花那 1–3 分钟
2. 它退出码非 0 时（codex 未安装、未登录、模型不可用、未产出图片），改用 `generate_image.py` 重试同一张图
3. 图里几乎没有文字（纯氛围封面、装饰插画），或需要严格精确的宽高比、或要一次批量出很多张，直接用 `generate_image.py` 换速度
4. 用户明确指定渠道时听用户的

### 渠道 A 的已知限制

- codex 的 `image_gen` 工具签名只有一个 `prompt` 参数，没有 `size` / `aspect_ratio` / `seed` / `n`。比例靠提示词约束（脚本会把目标比例和参考像素尺寸写进指令，实测 16:9、4:3 都能遵守），并在事后校验实际尺寸，偏差超过 15% 时打印警告（不自动裁剪）。
- 模型顺序：先用 `~/.codex/config.toml` 里的默认模型，报"模型不可用"再依次退到 `gpt-5.5` → `gpt-5.4`。这是为了防一种情况——配置的模型比本地 codex 版本新时会返回 400 `requires a newer version of Codex`（codex 0.142 配 `gpt-5.6-sol` 就会这样，升到 0.145 后正常）。
- 每张图会起一个独立的 codex agent 会话，比直接调 API 慢。

**Nano Banana Pro（渠道 B）核心优势**：
- ✨ **4K原生输出** - 支持2K原生，可扩展至4K超高清
- 🔤 **完美中文渲染** - 业界领先的中文文字准确度和清晰度
- 🎯 **物理感知推理** - 基于Gemini 3 Pro，精准理解光影、重力、空间关系
- 🎨 **工作室级控制** - 精确的光照、焦点、色彩分级能力
- 👥 **角色一致性** - 支持最多5个主体跨图像保持高度一致

## 前置要求

**渠道 A（默认）**：

1. **codex CLI 已安装并登录**：`codex --version` 有输出即可，不需要 API Key，不需要代理
2. **Python 3.x**（脚本只用标准库）

**渠道 B（回退）**：

1. **API Key 配置**：确保 `~/.claude/config.json` 中包含 Google AI Studio API Key：
   ```json
   {
     "google_ai_api_key": "AIzaSy..."
   }
   ```
   API endpoint: `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`
   可选通过本地代理 (默认 `127.0.0.1:7890`) 访问。

2. **Python 环境**：需要 Python 3.x 和 `requests` 库

> 下文所有 prompt 写法、风格锚点、模板对两条渠道通用，两个脚本的命令行参数（`--prompt` / `--output` / `--aspect-ratio`）完全一致，可直接互换。

## 执行流程

### 阶段一：文章分析

**输入**：已完成的文章全文

**分析内容**：
1. 提取文章主题和核心关键词
2. 识别文章风格（科技/健康/生活/教程等）
3. **定位 3-5 个最适合配图的关键段落**（优先选择需要图解说明的概念、流程或对比内容）
4. 确定每张插图的类型：思维导图 / 流程图 / 概念解释图

**输出格式**：
```
## 文章分析报告

### 主题关键词
- 主题：[文章核心主题]
- 关键词：[关键词1]、[关键词2]、[关键词3]

### 配图位置规划
1. 封面图：[主题描述]
2. 插图1（位于"[段落标题]"后）：[思维导图/流程图/概念图] - [具体内容说明]
3. 插图2（位于"[段落标题]"后）：[思维导图/流程图/概念图] - [具体内容说明]
4. 插图3（位于"[段落标题]"后）：[思维导图/流程图/概念图] - [具体内容说明]
5. 插图4（位于"[段落标题]"后）：[思维导图/流程图/概念图] - [具体内容说明]（可选）
6. 插图5（位于"[段落标题]"后）：[思维导图/流程图/概念图] - [具体内容说明]（可选）
```

### 阶段二：统一风格定义（关键步骤）

**目的**：确保同一篇文章的所有配图在视觉上保持高度一致。

**默认风格：手绘水彩速写风**

本技能默认使用**手绘水彩速写风格**，适合各类微信公众号文章，视觉亲切友好，辨识度高。

**默认风格锚点字符串**（所有图片统一使用）：
```
hand-drawn sketch style, warm orange and blue watercolor washes,
pencil sketch aesthetic with loose confident strokes,
organic flowing shapes, medium pencil-like lines,
simple sketch icons, warm white background,
consistent visual style throughout,
friendly editorial illustration, 4K resolution,
Chinese text labels, 中文标注, no watermark
```

**中文标注原则**：
- ✅ 图表中的标签、节点名称使用**简体中文**
- ✅ 在 prompt 中明确写出中文术语（如："中心主题'核心理念'"）
- ✅ 利用 Nano Banana Pro 的优秀中文渲染能力
- ❌ 避免长句，使用 2-6 字的简短标签

**风格特点**：
- 🎨 **手绘水彩质感** - 铅笔线条 + 水彩晕染，温暖亲切
- 🧡 **橙蓝暖色调** - warm orange and blue，对比鲜明又和谐
- ✏️ **速写笔触** - loose confident strokes，有艺术感
- 📰 **编辑插画风** - editorial illustration，适合公众号阅读场景

**可选风格参数**（如需调整）：

```
## 可选风格配置

### 1. 主色调 (Primary Colors)
- [x] 橙蓝系 (warm orange and blue) - 默认，温暖活力
- [ ] 蓝青系 (blue and teal) - 适合科技、专业话题
- [ ] 蓝绿系 (blue and green) - 适合健康、环保话题
- [ ] 紫粉系 (purple and pink) - 适合创意、柔和话题
- [ ] 红金系 (red and gold) - 适合传统、喜庆话题

### 2. 设计风格 (Design Style)
- [x] hand-drawn sketch (手绘水彩风) - 默认，亲切友好
- [ ] flat design (扁平设计) - 现代简洁
- [ ] 3D isometric (等距3D) - 有层次感
- [ ] minimal line art (极简线条) - 高端简约

### 3. 背景 (Background)
- [x] warm white (#FFFEF5) - 默认，温暖质感
- [ ] pure white (#FFFFFF)
- [ ] light gray (#F5F5F5)
```

### 阶段三：Prompt 生成

**核心原则**：
1. 生成紧扣文章内容的信息可视化图片（思维导图、流程图、概念解释图），而非抽象装饰性配图
2. **所有图片必须使用相同的风格锚点字符串**，确保视觉一致性

#### 必须避免的风格
- 霓虹发光的机器人、紫蓝渐变科技背景
- 漂浮的全息界面、过度光效
- 抽象的神经网络、卡通化AI形象
- **与文章内容无关的抽象装饰图**
- 关键词：~~futuristic~~, ~~neon glow~~, ~~holographic~~, ~~cyber~~, ~~AI robot~~, ~~abstract~~

#### Prompt 结构模板

每张图片的 Prompt 由两部分组成：

```
[Part 1: 图片内容描述 - 每张图片不同]
+
[Part 2: 风格锚点字符串 - 所有图片相同]
```

#### 推荐的三种插图内容模板（Part 1）

**思维导图 Mind Map**（适合展示概念层级、知识结构）
```
Clean mind map diagram showing [文章中的核心概念],
central topic labeled "[中文中心主题]" with [数量] main branches,
branches labeled in Chinese: "[中文分支1]", "[中文分支2]", "[中文分支3]"...,
[可选：中文子分支内容],
clear hierarchy, connecting lines,
Chinese text labels, 中文标注,
```

**流程图 Flowchart**（适合展示步骤、流程、因果关系）
```
Professional flowchart diagram showing [文章中描述的流程],
[数量] sequential steps from [中文起点] to [中文终点],
steps labeled in Chinese: "[中文步骤1]" -> "[中文步骤2]" -> "[中文步骤3]"...,
clear directional arrows, numbered boxes,
clear visual flow,
Chinese text labels, 中文标注,
```

**概念解释图 Concept Diagram**（适合对比、分类、关系说明）
```
Clean concept diagram explaining [文章中的具体概念],
[图表类型：comparison chart/Venn diagram/matrix/hierarchy],
showing relationship between "[中文元素A]" and "[中文元素B]",
labeled sections in Chinese with clear visual distinction,
Chinese text labels, 中文标注,
```

#### 完整 Prompt 示例（内容 + 默认手绘风格锚点）

**示例：流程图（手绘风 + 中文标注 + 完整描述式）**
```
一张手绘风格的水平流程图，展示AI辅助写作的完整工作流。从左到右依次排列4个步骤，每个步骤用手绘圆角方框表示，方框之间用流畅的手绘箭头连接。第一步是"定义任务"，用铅笔素描风格的灯泡图标；第二步是"AI分析"，用齿轮图标；第三步是"生成初稿"，用文档图标；第四步是"审核优化"，用放大镜图标。整体使用温暖的橙蓝水彩晕染效果，铅笔线条自然流畅，背景是温暖的米白色。每个方框内有清晰的中文标签。4K分辨率，无水印。
```

**Prompt 生成原则**：

> **重要**：Nano Banana Pro 是推理模型，不是关键词匹配器。应使用**完整描述式**提示词。

1. **使用完整中文描述**：用自然语言描述整体画面，包括布局、元素位置、颜色、风格
2. **所有标签使用中文**：图表中的节点、步骤、分支名称全部使用中文（2-6字简短标签）
3. **紧扣文段内容**：每张插图直接图解对应文段的具体概念/流程/关系
4. **同一风格描述**：同一篇文章的所有图片使用相同的整体风格描述
5. 优先使用思维导图、流程图、概念解释图三种信息可视化风格
6. **详细参考 `prompt-templates.md` 获取完整描述式示例**

**推荐写法**：
```
一张手绘风格的思维导图，展示高效使用Claude Code的核心理念。中心是"老板思维"，向外延伸4个主分支："先探索后执行"、"宏观指挥"、"Skills沉淀"、"知识共创"。每个分支用橙蓝水彩晕染区分，铅笔线条连接节点，温暖米白色背景。4K分辨率，无水印。
```

### 阶段四：图片生成

**重要提醒**：确保所有图片的 prompt 都包含相同的风格锚点字符串。

**执行步骤**：

1. 创建图片保存目录：
   ```bash
   mkdir -p [文章目录]/images
   ```

2. 生成封面图（16:9）—— 默认渠道 A：
   ```bash
   python3 ~/.claude/skills/image-gen/scripts/codex_image.py \
     --prompt "[封面图内容描述] + [风格锚点字符串]" \
     --output "[文章目录]/images/cover.png" \
     --aspect-ratio "16:9"
   ```

3. 依次生成 3-5 张插图（4:3）：
   ```bash
   python3 ~/.claude/skills/image-gen/scripts/codex_image.py \
     --prompt "[插图内容描述 - 思维导图/流程图/概念图] + [风格锚点字符串]" \
     --output "[文章目录]/images/img_01.png" \
     --aspect-ratio "4:3"
   ```
   重复上述命令，生成 img_02.png, img_03.png 等。

4. **某张图失败时**（脚本退出码非 0），换渠道 B 重试同一张：
   ```bash
   python3 ~/.claude/skills/image-gen/scripts/generate_image.py \
     --prompt "[同一段 prompt]" \
     --output "[同一路径]" \
     --aspect-ratio "[同一比例]"
   ```
   两个脚本参数完全一致，只需替换脚本名。

**脚本位置**：
- 渠道 A：`~/.claude/skills/image-gen/scripts/codex_image.py`
- 渠道 B：`~/.claude/skills/image-gen/scripts/generate_image.py`
- 若项目目录下有本技能的本地副本（`.claude/skills/image-gen/` 或 `claude-config/skills/image-gen/`），用项目内路径即可

**公共参数**（两个脚本相同）：
- `--prompt`：图片生成 prompt（必需，包含内容描述 + 风格锚点）
- `--output`：输出文件路径（必需）
- `--aspect-ratio`：宽高比，支持 16:9, 4:3, 1:1, 9:16, 3:4, 3:2, 2:3, 21:9（默认 4:3）

**codex_image.py 专有参数**：
- `--model`：指定模型（默认先用 `~/.codex/config.toml` 的默认模型，失败再退到 `gpt-5.5` → `gpt-5.4`）
- `--timeout`：单次调用超时秒数（默认 600）
- `--verbose`：打印 codex 完整输出，排错时用

**generate_image.py 专有参数**：
- `--model`：Gemini 模型名（默认 `gemini-3.1-flash-image-preview`）
- `--proxy` / `--no-proxy`：代理设置

### 阶段五：图片插入

将生成的图片以 Markdown 语法插入文章：

1. **封面图**：插入到文章标题后、正文前
   ```markdown
   # 文章标题

   ![封面图](images/cover.png)

   [正文开始...]
   ```

2. **插图**：插入到对应段落后
   ```markdown
   ## 段落标题

   段落内容...

   ![插图描述](images/img_01.png)
   ```

**插入规范**：
- 图片描述（alt text）应简洁描述图片内容
- 使用相对路径 `images/xxx.png`
- 封面图建议不加描述文字，保持简洁
- 插图可添加简短说明

## 错误处理

### 渠道 A（codex）失败 → 换渠道 B

`codex_image.py` 退出码非 0 就是失败信号，直接用同样的参数改跑 `generate_image.py`，不要在渠道 A 上反复重试。常见原因：

| 现象 | 原因 | 处理 |
|:--|:--|:--|
| `找不到 codex 命令` | codex 未安装或不在 PATH | 换渠道 B |
| `requires a newer version of Codex` | config 里的模型比本地 codex 版本新 | 脚本会自动换下一个候选模型；都失败则 `codex update` 或换渠道 B |
| `401` / 要求登录 | codex 未登录 | 换渠道 B，另行 `codex login` |
| `未产出图片文件` | 内容被拒或 agent 中途放弃 | 简化 prompt 再试一次，仍失败换渠道 B |
| `codex 执行超时` | 单张超过 600 秒 | 加 `--timeout`，或换渠道 B |

排错时加 `--verbose` 看 codex 完整输出。

### 渠道 B（Gemini）API 调用失败
- 检查 `~/.claude/config.json` 中的 API Key 是否正确
- 确认代理可用（默认 `127.0.0.1:7890`），或加 `--no-proxy`
- 查看脚本输出的错误信息

### 比例不对
- 渠道 A 没有尺寸参数，比例靠提示词约束。脚本发现偏差超过 15% 会打印警告
- 对比例有硬要求（如公众号封面必须 16:9）时，看到警告就改用渠道 B 重出这张

### 图片生成失败
- 简化 prompt，减少复杂描述
- 避免敏感词汇
- 重试一次

### 文件保存失败
- 检查目录写入权限
- 确认磁盘空间充足

## 使用示例

**用户请求**：
"请为这篇关于 Claude Code 的科普文章生成配图"

**执行流程**：
1. **阶段一：文章分析** - 识别主题为"AI编程助手"、目标读者为"高校行政人员"
2. 定位 3-5 个最需要图解的段落（如：功能介绍、使用流程、应用场景对比）
3. 确定每张插图类型：思维导图/流程图/概念图
4. **阶段二：统一风格定义** - 确定风格锚点字符串
5. **阶段三：Prompt 生成** - 每张图片使用相同的风格锚点
6. **阶段四：图片生成** - 调用 API 生成图片
7. **阶段五：图片插入** - 将图片插入文章对应位置

### 示例：默认手绘风格配置

```
## 默认风格配置（手绘水彩速写风）

### 选定参数
- 主色调：橙蓝系 (warm orange and blue)
- 设计风格：hand-drawn sketch (手绘水彩风)
- 笔触风格：pencil sketch with watercolor washes
- 线条风格：medium pencil-like lines (中等粗细铅笔线)
- 背景：warm white (#FFFEF5)

### 风格锚点字符串
hand-drawn sketch style, warm orange and blue watercolor washes,
pencil sketch aesthetic with loose confident strokes,
organic flowing shapes, medium pencil-like lines,
simple sketch icons, warm white background,
consistent visual style throughout,
friendly editorial illustration, 4K resolution,
无水印无文字
```

### 示例 Prompt（内容 + 手绘风格锚点）

**封面图（叙事式横幅 - 完整描述式）**：
```
一张手绘编辑风格的宽幅横幅图，作为关于[主题]的文章封面。画面采用16:9比例，展示[核心视觉元素的完整描述]。[详细描述场景布局：左侧/中间/右侧分别展示什么内容]。画面顶部或底部留有空间放置标题"[中文标题]"，使用优雅的手写字体风格。整体采用温暖的橙蓝水彩晕染效果，铅笔素描线条自然流畅，背景是温暖的米白色。编辑杂志封面风格，具有叙事感的构图。4K分辨率，无水印。
```

**插图1（思维导图 - 完整描述式）**：
```
一张手绘风格的思维导图，展示[核心概念的完整描述]。中心位置是"[中文中心主题]"，用较大的圆形或椭圆形节点表示，周围向外延伸[数量]个主要分支。分支分别是："[中文分支1]"、"[中文分支2]"、"[中文分支3]"等，每个分支用不同深浅的橙蓝水彩色块区分。节点之间用自然流畅的铅笔线条连接，关键概念用水彩晕染高亮。背景是温暖的米白色，整体风格亲切友好。4K分辨率，无水印。
```

**插图2（流程图 - 完整描述式）**：
```
一张手绘风格的[水平/垂直]流程图，展示[流程主题的完整描述]。从[起点描述]到[终点描述]，共[数量]个步骤依次排列。第一步是"[中文步骤1]"，用[图标描述]表示；第二步是"[中文步骤2]"，用[图标描述]表示；依此类推。步骤之间用流畅的手绘箭头连接，箭头带有轻微的水彩晕染效果。每个步骤用手绘圆角方框表示，内有清晰的中文标签。整体采用橙蓝暖色调，铅笔线条自然，背景米白色。4K分辨率，无水印。
```

**插图3（概念对比图 - 完整描述式）**：
```
一张手绘风格的左右对比图，展示"[中文概念A]"与"[中文概念B]"的区别。画面分为左右两部分：左侧区域标题是"[中文概念A]"，使用橙色水彩调，列出[具体要点描述]；右侧区域标题是"[中文概念B]"，使用蓝色水彩调，列出[具体要点描述]。两侧用虚线或留白自然分隔，各自的要点用手绘图标和简短中文标签说明。铅笔素描线条，水彩晕染区分两侧，背景温暖米白色。4K分辨率，无水印。
```

**注意**：
- 以上模板需要根据实际文章内容填充 `[...]` 部分
- **使用完整中文描述**，充分发挥 Nano Banana Pro 的推理能力
- 中文标签保持 2-6 字简短，避免长句影响排版
- 同一篇文章的所有图片使用相同的整体风格描述

## 注意事项

1. **生成时间**：渠道 A 每张约 1-3 分钟（要跑一轮 codex agent），渠道 B 每张约 10-30 秒。带中文标注的信息海报值得等渠道 A；纯装饰图用渠道 B 更划算。多张图建议逐张串行，便于失败时定位到具体哪一张
2. **费用**：渠道 A 走 codex 订阅额度，渠道 B 按 Gemini token 计费
3. **版权**：AI 生成图片可用于个人和商业用途
4. **质量检查**：生成后用 Read 工具看一眼图片，确认中文标签没写错、比例符合预期

## 参考文件

- **`prompt-templates.md`**：各类文章的 prompt 模板示例（同目录下）
- **`scripts/codex_image.py`**：渠道 A，codex 内置 image_gen（默认）
- **`scripts/generate_image.py`**：渠道 B，Gemini API（回退）
