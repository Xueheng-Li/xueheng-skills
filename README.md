# xueheng-skills

这是我（李学恒）自己制作、日常使用的一批 [Claude Code](https://claude.com/claude-code) Skills，涵盖学术科研（文献检索、文献综述、PDF 转换）、内容生产（幻灯片、配图、Word 转换）与中文写作规范等方向。整理开源出来，希望对同样用 Claude Code 做科研和内容工作的朋友有用。

## 使用方法

将某个技能目录复制到你的 `~/.claude/skills/`（个人全局）或项目内的 `.claude/skills/`（项目专属）目录下即可，Claude Code 会自动识别并在合适的场景下调用。

```bash
cp -R skills/academic-paper-search ~/.claude/skills/
```

## 技能列表

### 科研与学术

- **academic-paper-search** —— 学术文献统一检索工具。可跨 arXiv、NBER、SSRN、CrossRef、OpenAlex、Unpaywall、Semantic Scholar 检索论文、获取元数据、下载 PDF、查询开放获取情况，覆盖经济学、金融、社科、计算机等各学科。
- **literature-survey-generator** —— 一键生成完整学术文献综述。多智能体自动化流程：检索数据库、下载 PDF、构建 BibTeX、撰写 LaTeX 综述初稿、编译、质量审阅并根据反馈修改，全程自动化，尤其适合经济学期刊风格的综述写作。
- **mineru-pdf-converter** —— 调用 MinerU 云端服务，将 PDF 高质量转换为 Markdown，支持公式与表格识别。

### 内容生产

- **html-slides** —— 制作"编辑部 × 科技感"风格的纯 HTML 网页演示文稿（16:9，带入场动效、键盘/滚轮/触摸翻页），完整走通内容分析、逐页规划、制作、Playwright 截图审阅、定稿的流程。
- **marp-slides-creator** —— 专业 Marp 幻灯片制作助手，覆盖工作空间初始化、内容分析、制作、多维度审阅（含中文语言规范审阅）、PNG 检查到定稿的完整工作流。
- **marp-export** —— 将 Marp Markdown 幻灯片导出为 PDF / HTML / PPTX / PNG，自动处理主题与 Chrome/Chromium 依赖。
- **image-gen** —— 为文章自动生成 AI 配图，包括 1 张封面横幅图与 3 张文内插图（思维导图/流程图/概念图），基于 Google AI Studio 的 Gemini 模型，适合公众号排版。
- **md-to-docx** —— 将 Markdown 转换为排版规范的 Word 文档，支持中文字体（仿宋）、1.5 倍行距、首行缩进、标题间距、引用角标自动上标等细节处理。

### 写作与语言

- **fix-chinese** —— 主动纠正中文写作中的"AI 味"和翻译腔，规范中英文混排格式（空格、标点、加粗等），只要在写中文内容时就会自动介入。
- **chinese-quote-converter** —— 将英文直引号（`"..."`）批量转换为中文弯引号（`"…"`），适用于中文文档、Markdown 排版场景。

### Agent 工作流

- **do-agent** —— 基于多智能体架构执行复杂任务，通过子代理隔离上下文，保护主对话窗口不被冗长过程信息占满。
- **agent-browser** —— 面向 AI Agent 的浏览器自动化命令行工具，支持导航、表单填写、点击、截图、数据抓取、网页应用测试、登录等操作。

## License

本项目采用 **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh)**（署名-非商业性使用 4.0 国际）协议开源，详见 [LICENSE](LICENSE)。

简单来说：

- ✅ 你可以自由使用、修改、分享这些 skills；
- ✅ 需注明出处（作者：李学恒 / Xueheng Li，及本仓库地址）；
- ❌ 不得用于商业盈利目的；
- 如需商业授权，请联系作者本人。
