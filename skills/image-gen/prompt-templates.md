# Prompt 模板参考

本文档提供公众号文章配图的 prompt 模板。**核心原则：生成紧扣文章内容的信息可视化图片（思维导图、流程图、概念解释图），而非抽象装饰性配图。**

## 风格一致性系统

**重要**：同一篇文章的所有配图必须使用相同的"风格锚点字符串"，确保视觉风格统一。

### 默认风格：手绘水彩速写风（推荐）

**本技能默认使用手绘水彩速写风格**，适合各类微信公众号文章，视觉亲切友好，辨识度高。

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
- ✅ 图表中的标签、节点名称使用**简体中文**（2-6字简短标签）
- ✅ 在 prompt 中用引号明确写出中文标签（如 `"核心理念"`）
- ✅ 利用 Nano Banana Pro 的优秀中文渲染能力

**风格特点**：
- 🎨 **手绘水彩质感** - 铅笔线条 + 水彩晕染，温暖亲切
- 🧡 **橙蓝暖色调** - warm orange and blue，对比鲜明又和谐
- ✏️ **速写笔触** - loose confident strokes，有艺术感
- 📰 **编辑插画风** - editorial illustration，适合公众号阅读场景

### 其他可选风格预设

如需使用其他风格，可选择以下预设：

#### 备选一：科技专业型（蓝青系）
适用于：需要强调专业感的科技文章

```
flat design, blue and teal color scheme,
rounded rectangle nodes, medium lines,
simple flat icons, pure white background,
consistent visual style throughout,
professional infographic, 4K resolution,
Chinese text labels, 中文标注, no watermark
```

#### 备选二：健康生活型（蓝绿系）
适用于：健康科普、医学知识、环保等

```
flat design, blue and green color scheme,
rounded rectangle nodes, medium lines,
simple flat icons, pure white background,
consistent visual style throughout,
friendly infographic, 4K resolution,
Chinese text labels, 中文标注, no watermark
```

#### 备选三：专业商务型（深蓝灰系）
适用于：商业分析、金融、管理等

```
flat design, dark blue and gray color scheme,
sharp rectangle nodes, thin lines,
minimal line icons, light gray background,
consistent visual style throughout,
corporate infographic, 4K resolution,
Chinese text labels, 中文标注, no watermark
```

### 自定义风格锚点

如需自定义，按以下模板填写：

```
{design_style}, {primary_colors} color scheme,
{node_style} nodes, {line_style},
{icon_style}, {background} background,
consistent visual style throughout,
{tone} infographic, 4K resolution,
图片中所有文字必须是中文，无水印
```

参数选项：
- **design_style**: flat design / 3D isometric / hand-drawn sketch / minimal line art
- **primary_colors**: blue and teal / blue and green / orange and gray / purple and pink / red and gold / 自定义
- **node_style**: rounded rectangle / sharp rectangle / circular / hexagonal / organic rounded
- **line_style**: thin lines / medium lines / bold lines
- **icon_style**: simple flat icons / line icons / filled icons / no icons
- **background**: pure white / light gray / warm white
- **tone**: professional / friendly / energetic / corporate / educational

---

## 核心设计原则

### Prompt 撰写方式：完整描述式

**重要**：Nano Banana Pro 是推理模型，不是关键词匹配器。应使用**完整描述式**的提示词，而非碎片化的关键词列表。

**推荐写法**（完整描述式）：
```
一张专业的流程图，展示如何使用AI进行写作的完整流程。从左到右水平排列5个步骤，每个步骤用圆角蓝色方框表示。第一步是"确定主题"，用灯泡图标；第二步是"提供背景"，用文档图标...
```

**避免写法**（碎片关键词式）：
```
flowchart, 5 steps, blue boxes, icons, arrows, white background...
```

### 必须做到
1. **完整描述场景**：用自然语言描述整体画面，包括布局、元素位置、颜色、风格
2. **紧扣文章内容**：每张插图必须直接图解对应文段的具体概念、流程或关系
3. **使用具体中文术语**：在 prompt 中明确写出文章中的中文术语、步骤名称、概念名称
4. **信息可视化**：将文字内容转化为清晰的图表，帮助读者理解
5. **风格统一**：同一篇文章的所有图片使用相同的整体风格描述

### 避免的风格（AI味过重或无信息量）
- 霓虹发光的机器人
- 紫蓝色渐变的抽象科技背景
- 漂浮的全息界面
- 过度光效和发光线条
- 抽象的神经网络可视化
- **与文章内容无关的装饰性图片**
- **模糊的"概念艺术"风格图片**

### 中文文字要求
**必须明确要求**：
1. **在 prompt 中直接写入中文标签**：如 `branches labeled in Chinese: "核心理念", "执行策略", "验收结果"`
2. **在末尾添加中文标注声明**：`Chinese text labels, 中文标注, no watermark`
3. **中文标签原则**：2-6 字简短标签，避免长句

### 推荐的三种风格
1. **思维导图 Mind Map**：展示概念层级、知识结构、功能分类
2. **流程图 Flowchart**：展示步骤、流程、因果关系、使用方法
3. **概念解释图 Concept Diagram**：对比、分类、关系说明、原理解释

## 风格一：思维导图 Mind Map

**适用场景**：
- 介绍某个主题的多个方面/特点/功能
- 展示知识体系的层级结构
- 总结要点或分类说明

### 模板结构
```
Clean mind map diagram showing [文章中的核心概念],
central topic labeled "[中文中心主题]" with [数量] main branches,
branches labeled in Chinese: "[中文分支1]", "[中文分支2]", "[中文分支3]"...,
[可选：每个分支下的子节点，包含具体中文内容点],
white background, flat design, [配色：blue and teal / blue and green / warm colors],
clear hierarchy, connecting lines, rounded nodes,
educational infographic style, professional information chart,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

### 示例 - 功能介绍
```
Clean mind map diagram showing AI写作助手功能,
central topic labeled "AI写作助手" with 5 main branches,
branches labeled in Chinese: "内容创作", "语法检查", "风格建议", "翻译", "摘要",
each branch with 2-3 sub-features in smaller nodes,
white background, flat design, blue and teal color scheme,
clear hierarchy, organic connecting lines, rounded rectangular nodes,
educational infographic style, modern minimal design,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

### 示例 - 知识体系
```
Clean mind map diagram showing 机器学习分类体系,
central topic labeled "机器学习" with 3 main branches,
branches labeled in Chinese: "监督学习", "无监督学习", "强化学习",
监督学习 branch has: "分类", "回归",
无监督学习 branch has: "聚类", "降维",
强化学习 branch has: "基于策略", "基于价值",
white background, colorful but professional palette,
clear hierarchy, curved connecting lines, circular nodes,
educational diagram style, professional infographic,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

### 示例 - AI时代技能框架
```
Clean mind map diagram showing AI时代核心技能框架,
central topic labeled "AI时代核心技能" with 5 main branches,
branches labeled in Chinese: "批判性思维", "基础教育", "评估判断能力", "与人协作", "AI交互能力",
each branch with 2-3 specific sub-skills in smaller nodes,
white background, flat design, blue and green color scheme,
clear hierarchy, connecting lines, rounded nodes,
educational infographic style, professional information chart,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

## 风格二：流程图 Flowchart

**适用场景**：
- 说明使用步骤或操作流程
- 展示工作流程或决策过程
- 解释因果关系或时间顺序

### 模板结构
```
Professional flowchart diagram showing [文章中描述的具体流程],
[数量] sequential steps from "[中文起点]" to "[中文终点]",
steps labeled in Chinese: "[中文步骤1]" -> "[中文步骤2]" -> "[中文步骤3]"...,
[可选：分支决策点],
clear directional arrows, numbered/labeled boxes,
white background, flat design icons in each step,
[配色] color scheme, business process diagram style,
clear visual flow, professional infographic,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

### 示例 - 使用流程（完整描述式）
```
一张专业的流程图，展示如何使用AI进行写作的完整流程。从左到右水平排列5个步骤，每个步骤用圆角蓝色方框表示，步骤之间用箭头连接。第一步是"确定主题"，用灯泡图标表示创意；第二步是"提供背景"，用文档图标表示；第三步是"生成初稿"，用AI图标表示；第四步是"审核修改"，用放大镜图标表示；第五步是"定稿完成"，用勾选图标表示。白色背景，蓝灰配色，扁平设计风格，每个方框内有清晰的中文标签和简约图标。4K分辨率，无水印。
```

### 示例 - 决策流程（完整描述式）
```
一张垂直布局的决策流程图，展示内容策略的决策过程。顶部起点是"新内容想法"，向下连接到一个菱形决策节点"是否符合受众？"。从菱形向右延伸的"是"分支依次连接四个步骤："调研"、"起草"、"审核"、"发布"。从菱形向左延伸的"否"分支连接到"修改想法"，然后用虚线箭头回到顶部形成循环。使用绿色表示正向流程，灰色表示修改路径。白色背景，清晰的中文标签，专业商务图表风格。4K分辨率，无水印。
```

### 示例 - 47%学生使用AI流程（完整描述式）
```
一张水平流程图，展示47%学生直接使用AI完成作业的行为流程。从左到右依次排列4个步骤：第一步"学生拿到作业题目"用作业本图标表示；第二步"输入AI获取答案"用聊天机器人图标表示；第三步"复制AI生成的内容"用复制粘贴图标表示；第四步"直接提交作业"用提交按钮图标表示。每个步骤之间用蓝色箭头连接，步骤用带阴影的圆角方框表示。白色背景，蓝灰配色，扁平设计，所有文字使用中文。4K分辨率，无水印。
```

## 风格三：概念解释图 Concept Diagram

**适用场景**：
- 对比两种方法/概念/产品
- 解释概念之间的关系
- 展示分类或层级
- 说明原理或机制

### 模板结构
```
Clean concept diagram explaining [文章中的具体概念],
[图表类型]：
- comparison chart (对比图)
- Venn diagram (维恩图/交集图)
- matrix/grid (矩阵图)
- hierarchy diagram (层级图)
- cycle diagram (循环图)
- relationship diagram (关系图)
showing [具体要展示的内容],
sections labeled in Chinese with clear visual distinction,
white background, flat design, [配色],
educational diagram style, clear annotations,
Chinese text labels, 中文标注, 4K resolution, no watermark
```

### 示例 - 对比图（完整描述式）
```
一张左右对比的图表，清晰展示传统写作与AI辅助写作的区别。左侧是"传统写作"区域，使用灰色调，列出三个要点：手动搜集资料、缓慢起草、有限修改机会，每个要点旁边有一个小时钟图标表示耗时。右侧是"AI辅助写作"区域，使用蓝色调，列出三个对应优势：即时获取信息、快速生成内容、反复迭代优化，每个要点旁边有闪电图标表示高效。两侧用虚线分隔，底部有一行小字总结对比。白色背景，专业信息图风格，所有文字使用中文。4K分辨率，无水印。
```

### 示例 - 布鲁姆2-sigma对比图（完整描述式）
```
一张展示布鲁姆2-sigma问题的教育对比图。画面分为左右两部分：左侧展示"传统课堂"场景，一位老师面对一大群学生，标注"平均水平：第50百分位"；右侧展示"一对一辅导"场景，一位导师专注辅导一位学生，标注"学习效果：第98百分位"。两侧之间用一个大箭头连接，箭头上标注"提升2个标准差"。使用暖色调的手绘风格，教育主题插画，背景温暖的米白色。所有文字使用中文标注。4K分辨率，无水印。
```

### 示例 - 维恩图（完整描述式）
```
一张维恩图，展示人类能力与AI能力的交集关系。左侧圆圈代表"人类优势"，内部列出：创造力、情感智能、战略思维；右侧圆圈代表"AI优势"，内部列出：处理速度、一致性、数据分析。两个圆圈的重叠区域标注"最佳效果：人机协作"，用高亮颜色突出。左圆使用柔和的蓝色，右圆使用柔和的绿色，重叠区域使用两色混合的渐变。白色背景，圆圈内外都有清晰的中文标签，教育图表风格。4K分辨率，无水印。
```

### 示例 - 层级图（完整描述式）
```
一张金字塔形状的层级图，展示内容质量的四个等级。金字塔从下到上逐渐变小：最底层（最大）是"基础内容"，用灰色表示，说明"达到最低要求"；第二层是"良好内容"，用浅蓝色表示，说明"清晰有用"；第三层是"优秀内容"，用深蓝色表示，说明"引人入胜有洞见"；最顶层（最小）是"卓越内容"，用金色表示，说明"令人难忘值得分享"。每一层都有中文标签和简短描述。白色背景，专业信息图风格，颜色从底部的灰色渐变到顶部的金色。4K分辨率，无水印。
```

## 封面图说明

封面图（16:9）默认使用**手绘叙事式横幅**风格，展示文章核心主题的视觉叙事。

### 默认封面图模板（手绘叙事式横幅）
```
Hand-drawn editorial illustration for article about [主题],
panoramic banner showing [核心视觉元素],
[场景描述：可分左/中/右展示不同概念，或整体构图],
title text "[中文标题]" in elegant hand-lettering,
warm orange and blue watercolor washes,
pencil sketch aesthetic with loose confident strokes,
editorial magazine cover style, storytelling composition,
hand-drawn sketch style, organic flowing shapes,
medium pencil-like lines, simple sketch icons,
warm white background, consistent visual style throughout,
friendly editorial illustration, 4K resolution, 16:9 aspect ratio,
Chinese text labels, 中文标注, no watermark
```

### 备选封面图模板 - 扁平风格（如需专业感）
```
Clean title infographic for article about [主题],
title text "[中文标题]" prominently displayed,
central visual element representing [核心概念],
3-4 supporting icons around central element,
[配色] color scheme, modern flat design,
professional article header style, 16:9 aspect ratio,
Chinese text labels, 中文标注, no watermark
```

## 按文章类型的配图建议

### 科技/AI 工具类
- **插图1**：功能思维导图（展示工具的核心功能分支）
- **插图2**：使用流程图（从开始到完成的步骤）
- **插图3**：对比图（传统方法 vs 新工具）

### 方法论/教程类
- **插图1**：方法论框架图（核心要素的思维导图）
- **插图2**：执行流程图（具体操作步骤）
- **插图3**：效果对比图或常见错误对比

### 概念解释类
- **插图1**：概念层级图或分类图
- **插图2**：关系图或维恩图（概念之间的联系）
- **插图3**：应用场景或案例对比图

### 效率/职场类
- **插图1**：问题-解决方案对比图
- **插图2**：优化流程图（改进前后的工作流）
- **插图3**：要点总结思维导图

## 质量关键词

### 图表通用
- `clean` - 干净清晰
- `professional infographic` - 专业信息图
- `flat design` - 扁平设计
- `clear visual hierarchy` - 清晰视觉层次
- `educational diagram style` - 教育图表风格
- `print-ready quality` - 印刷级质量
- `4K resolution` - 高分辨率

### 思维导图特定
- `mind map diagram` - 思维导图
- `central topic` - 中心主题
- `branches` - 分支
- `connecting lines` - 连接线
- `rounded nodes` - 圆角节点
- `hierarchy` - 层级

### 流程图特定
- `flowchart diagram` - 流程图
- `sequential steps` - 顺序步骤
- `directional arrows` - 方向箭头
- `numbered boxes` - 编号方框
- `decision diamond` - 决策菱形
- `visual flow` - 视觉流向

### 概念图特定
- `concept diagram` - 概念图
- `comparison chart` - 对比图
- `Venn diagram` - 维恩图
- `hierarchy diagram` - 层级图
- `relationship diagram` - 关系图
- `labeled sections` - 标注区域

## 颜色建议

### 专业配色方案
- **蓝灰系**：蓝+浅蓝+灰（科技、专业）
- **蓝绿系**：蓝+青绿+白（清新、现代）
- **橙灰系**：橙+深灰+白（活力、对比）
- **紫粉系**：紫+粉+白（创意、柔和）

### 对比图配色
- 正面/新方法：蓝色、绿色、青色
- 负面/旧方法：灰色、浅红色
- 中性/说明：白色、浅灰色

### 背景
- 始终使用白色或浅灰色背景
- 避免深色或渐变背景

## 必须避免的元素

1. **霓虹/发光效果**：`neon glow`, `glowing`, `luminous`
2. **科幻元素**：`futuristic`, `holographic`, `cyber`
3. **抽象AI形象**：`AI robot`, `humanoid`, `android`
4. **过度特效**：`particle effects`, `light trails`, `digital matrix`
5. **紫蓝渐变**：`purple blue gradient`, `cosmic background`
6. **无内容装饰图**：`abstract art`, `decorative illustration`, `aesthetic background`
