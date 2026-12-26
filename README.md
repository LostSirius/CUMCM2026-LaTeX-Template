<p align="center">
  <img src="assets/banner.png" alt="CUMCM 2026 LaTeX Template" width="100%">
</p>

<p align="center">
  <img alt="XeLaTeX" src="https://img.shields.io/badge/engine-XeLaTeX-008080">
  <img alt="TeX Live 2025" src="https://img.shields.io/badge/TeX%20Live-2025%2B-3D6117">
  <img alt="Overleaf" src="https://img.shields.io/badge/Overleaf-ready-47A141">
  <a href="https://github.com/LostSirius/CUMCM2026-LaTeX-Template/actions/workflows/build.yml"><img alt="论文与 AI 详情编译状态" src="https://github.com/LostSirius/CUMCM2026-LaTeX-Template/actions/workflows/build.yml/badge.svg?branch=master"></a>
</p>

# CUMCM 2026 LaTeX 论文模板

面向 2026 年全国大学生数学建模竞赛的非官方模板。论文和 AI 工具使用详情分别编译，可在 Overleaf 或本地 TeX Live 使用。

**[下载完整 ZIP](https://github.com/LostSirius/CUMCM2026-LaTeX-Template/archive/refs/heads/master.zip)** · [Overleaf 设置](#overleaf-使用) · [本地编译](#本地使用) · [提交前检查](#提交前检查清单) · [常见问题](#常见问题)

> [!WARNING]
> 选择 **XeLaTeX**，将主文件设为 [`paper.tex`](paper.tex)。如果日志出现 `This is pdfTeX`，请切换编译器后重新编译。

## 第一次编译

1. **先看默认版式。** 将完整 ZIP 上传到 Overleaf，或解压后在项目根目录运行 `latexmk -xelatex paper.tex`。打开 `paper.pdf`，检查第一页是否为题目、摘要和关键词，页脚是否从 1 开始。
2. **填写正文。** 在 [论文主文件](paper.tex) 中替换题目、摘要、各节示例和附录清单。定稿前运行[模板残留检查](#先查模板残留)，或搜索 `论文题目`、`替换为` 和 `problem1.py`，逐项检查是否残留示例。
3. **核对 AI 声明。** 默认示例使用 `\CumcmAINotUsed`。如实际使用了 AI，请按[声明说明](#ai-工具使用声明)改写，并单独填写和编译[使用详情](templates/AI工具使用详情.tex)。详情 PDF 随支撑材料提交。

| 论文首页 | 模型与结果表 | AI 使用详情（独立文件） |
| :---: | :---: | :---: |
| [![标题、摘要、关键词及页码 1](assets/preview-abstract.png)](assets/preview-abstract.png) | [![公式、结果表与章节标题](assets/preview-model.png)](assets/preview-model.png) | [![工具信息与人工核验记录](assets/preview-ai.png)](assets/preview-ai.png) |
| [摘要写法](#开始写论文) | [公式与符号](#公式与符号) | [详情源码](templates/AI工具使用详情.tex) |

点击样张可放大查看。以上页面由仓库中的示例文件使用 XeLaTeX 编译。提交前请以[竞赛官网最新通知](https://www.mcm.edu.cn/)和所在赛区要求为准。

## 主要特性

- 默认生成电子版论文：无承诺书、无编号专用页，第一页直接为摘要。
- A4 纸，四边页边距 2.5 cm，摘要页从页码 1 开始。
- 不生成目录；AI 工具使用声明固定放在参考文献之前。
- 提供问题重述、模型假设、符号说明、分问求解、检验、评价和附录骨架。
- 附录预留支撑材料文件列表和完整源程序位置。
- 提供独立的 `templates/AI工具使用详情.tex`，用于生成支撑材料中的说明 PDF。
- 论文和 AI 详情默认使用 TeX Live 自带的 Fandol 中文字体。论文西文优先使用 Times New Roman / Arial，缺少时回退到 TeX Gyre。
- 使用 `listings` 展示代码，无需 Python、Pygments 或 `shell-escape`。

## 2026 年硬性规范速查

以下内容来自《全国大学生数学建模竞赛论文格式规范（2026年修订稿）》：

1. 白色 A4 纸，上下左右页边距均不少于 2.5 cm。
2. 电子版不得包含承诺书和编号专用页，第一页必须是摘要专用页。
3. 摘要包含标题和关键词，无需英文翻译，原则上不超过一页。
4. 页码从摘要页起，以阿拉伯数字 `1` 开始，位于页脚中部。
5. 正文不要目录；从摘要结束后到附录之前不超过 30 页，参考文献计入。
6. 无论是否使用 AI，都须在参考文献之前写明 AI 工具使用声明。
7. 附录必须列出支撑材料文件，并包含全部完整、可运行的源程序。
8. 摘要、正文、附录和支撑材料不得出现队员、学校、赛区等身份信息。
9. 论文为单个 PDF 或 Word 文件，建议 PDF，不超过 20 MB，不要压缩。
10. 支撑材料为一个 RAR 或 ZIP 文件，不超过 20 MB。

字体、字号、行距和颜色未被全国规范统一限定。本模板采用清晰、保守的科技论文排版。

相关文件：

- [论文格式规范（2026年修订稿）](https://www.mcm.edu.cn/html_cn/node/4cd596519c9eb9fbd866398f6df0caa3.html)
- [人工智能工具使用规定（2026年试行）](https://www.mcm.edu.cn/html_cn/node/fef94648f2836ab6cc81586f4c38512b.html)

## 目录结构

```text
.
├── paper.tex                  # 正式论文主文件
├── latexmkrc                  # latexmk / Overleaf 编译配置
├── README.md
├── style/
│   ├── cumcmthesis.cls        # 文档类（派生自上游 CUMCMThesis）
│   └── cumcm2026.sty          # 2026 年补充样式
├── templates/
│   └── AI工具使用详情.tex     # 使用 AI 时单独编译
├── figures/                   # 论文图片
├── tools/check_submission.py  # 可选的提交前源码检查
├── assets/                    # README 项目视觉资源
├── docs/                      # 来源、更新记录和贡献说明
└── .github/workflows/         # Linux + XeLaTeX 自动编译
```

## Overleaf 使用

1. [下载完整 ZIP](https://github.com/LostSirius/CUMCM2026-LaTeX-Template/archive/refs/heads/master.zip)，保留压缩包中的目录结构。
2. 登录 [Overleaf](https://www.overleaf.com/)。
3. 选择 **New Project → Upload Project**，上传整个 ZIP。
4. 在 **Menu** 中将 **Main document** 设为 `paper.tex`。
5. 将 **Compiler** 设为 **XeLaTeX**。
6. 选择 **Recompile from scratch**，清除先前由 pdfLaTeX 产生的缓存。

仓库根目录的 `latexmkrc` 已指定 XeLaTeX，但 Overleaf 的项目编译器设置可能覆盖它，因此仍应手动确认。`paper.tex` 顶部的 `% !TEX program = xelatex` 也只是编辑器提示，不能替代 Overleaf 设置。

若看到以下错误：

```text
This is pdfTeX ... preloaded format=pdflatex
XeTeX is required to compile this document.
```

这表示 Overleaf 仍在使用 pdfLaTeX。按上述步骤切换到 XeLaTeX 即可。

共享协作时，点击 Overleaf 右上角 **Share**，使用邮件邀请或创建可编辑链接。建议三名队员分工编辑不同章节，合并前统一检查符号、单位和引用。

## 本地使用

推荐 TeX Live 2025 或更新版本：

```bash
git clone https://github.com/LostSirius/CUMCM2026-LaTeX-Template.git
cd CUMCM2026-LaTeX-Template
latexmk -xelatex paper.tex
```

默认生成的 `paper.pdf` 位于项目根目录。要保留 PDF 并清理中间文件，请运行：

```bash
latexmk -c paper.tex
```

如需同时删除生成的 PDF，改用 `latexmk -C paper.tex`。Windows PowerShell、Linux 和 macOS 的命令相同。中文源文件统一使用 UTF-8 编码。

## 开始写论文

在 [`paper.tex`](paper.tex) 中找到标题和摘要，保留中间的 `\begin{document}` 和 `\maketitle`。

```tex
\title{论文题目}

\begin{document}
\maketitle

\begin{abstract}
概括背景、模型、方法和主要数值结论……
\keywords{关键词1 \quad 关键词2 \quad 关键词3}
\end{abstract}
```

正式提交的电子版必须保留：

```tex
\documentclass[withoutpreface,bwprint]{cumcmthesis}
```

`withoutpreface` 会移除承诺书和编号专用页。只有在所在赛区明确需要纸质版时，才可另行生成带封面的版本；带封面的 PDF 不能作为电子作品提交。

### 插入图片

将图片放入 `figures/`：

```tex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.72\textwidth]{result.png}
  \caption{模型计算结果}
  \label{fig:result}
\end{figure}
```

图题放在图下方，表题放在表上方；正文使用 `图~\ref{fig:result}` 引用。

### 公式与符号

```tex
\begin{equation}
  \min_{\bm{x}} f(\bm{x})
  \quad \text{s.t.}\quad
  g_j(\bm{x})\leq 0.
\end{equation}
```

所有变量应在首次出现处或符号表中定义，保持单位、上下标和向量记法一致。

### 参考文献

模板默认使用无需额外工具的 `thebibliography`。正文中引用：

```tex
已有研究提出了相关方法\cite{reference-key}。
```

参考文献条目：

```tex
\bibitem{reference-key}
作者. 文献题目[J]. 期刊, 年, 卷(期): 页码.
```

引用网页、公开数据、他人算法或源码时，也必须列出来源并在正文标注。

## AI 工具使用声明

声明必须位于参考文献之前，以下两种情况只能保留一种。

未使用 AI：

```tex
\CumcmAINotUsed
```

使用了 AI：

```tex
\CumcmAIUsed{语言润色、代码调试}
```

使用 AI 时，先按实际情况填写 `templates/AI工具使用详情.tex`，再从项目根目录编译：

```bash
latexmk -xelatex "templates/AI工具使用详情.tex"
```

以上命令默认在**项目根目录**生成 `AI工具使用详情.pdf`。将它复制进支撑材料压缩包，不要放进论文正文。若使用 `latexmk -cd`，输出会在源文件所在的 `templates/` 目录。详情须写明：

1. 工具名称、版本或型号；
2. 具体使用目的和环节；
3. 主要提示方式和使用过程；
4. 对输出的采纳、人工修改与核验情况。

核心建模与分析必须由参赛队主导，所有 AI 输出须逐项人工审查和复核。

## 附录与支撑材料

论文附录须列出支撑材料中的文件，并粘贴建模所用的全部完整、可运行源程序。源文件还须以原格式再放入支撑材料。

支撑材料通常包括：

- 全部可运行源程序；
- 自主查阅或整理的数据，不含赛题直接提供的原始数据；
- 较大篇幅的中间结果、图表和必要参考资料；
- `AI工具使用详情.pdf`（仅使用 AI 时）。

若确实没有程序，应在附录写明“本论文没有用到程序”；若确实没有支撑材料，应写明“本论文没有支撑材料”。

## 匿名与隐私

提交前同时检查源文件、PDF、图片、压缩包和文件属性：

- 不写队员姓名、学校、学院、赛区、队号、手机号或邮箱；
- 不使用含姓名的文件名、目录名或图片水印；
- 删除 Word/Excel/PDF 的作者、公司和最后保存者元数据；
- 截图应裁掉账号头像、系统用户名和本地文件路径；
- PDF 属性中的 Author 应为空；
- 生成 MD5 后保留原文件，提交前核对校验值。若重新编译、编辑或另存文件，请重新计算 MD5。

本仓库示例不含真实身份数据，PDF 元数据的作者字段也被留空。

## 提交前检查清单

### 先查模板残留

在项目根目录用 Python 3.8 或更新版本运行[检查脚本](tools/check_submission.py)。它只用标准库，不联网、不改写源文件。编译 LaTeX 无需安装 Python。

```bash
python tools/check_submission.py
```

脚本标出文件名和行号，便于定位示例文字、未清空的身份字段、目录命令和 AI 声明位置，不打印字段内容。启用 `\CumcmAIUsed{...}` 后会同时读取 `templates/AI工具使用详情.tex`。如已改名，可运行 `python tools/check_submission.py my-paper.tex --ai-details my-details.tex`。

**分章写作。** 检查器按正文顺序读取项目内的静态 `\input{chapters/结果}` 和 `\include{chapters/结论.tex}`，可嵌套。路径相对于主文件所在目录，AI 详情的引用相对于详情文件所在目录。提示保留原文件名和行号，例如 `chapters/结果.tex:12`。缺失文件、循环引用、越界路径和无法解析的动态路径会返回 `2`，请修正路径或人工检查。每份文档最多展开 24 层、256 次文件读取、8 MiB 源码。

原始模板含示例，首次运行返回 `1` 属正常现象。`0` 表示未命中内置规则，`1` 表示有待核对项，`2` 表示参数或文件读取错误。脚本按模板中的常用写法匹配，不会执行 TeX 宏，也不解释条件分支或自定义搜索路径，也无法验证声明真实性、匿名性或参赛资格。请根据实际情况填写声明。

### 再核对最终文件

- [ ] PDF 第一页是题目、摘要和关键词，且摘要原则上不超过一页
- [ ] 没有承诺书、编号专用页和目录
- [ ] 页码从摘要页的 1 开始并位于页脚中部
- [ ] 摘要后至附录前不超过 30 页
- [ ] AI 声明位于参考文献之前，且只保留一种
- [ ] 使用 AI 时已准备 `AI工具使用详情.pdf`
- [ ] 所有引用均在正文标注并列入参考文献
- [ ] 附录含支撑材料清单和完整可运行程序
- [ ] 程序本地完整运行，结果与论文一致
- [ ] 所有文件、属性、图片和压缩包均无身份信息
- [ ] 论文 PDF 与支撑材料分别不超过 20 MB
- [ ] 最终文件与已提交 MD5 完全一致

## 常见问题

### Overleaf 报 `font not found`

先确认编译器为 XeLaTeX。正文和 AI 详情共用 Fandol 中文字体，让章节标题和表题在 Windows 上也能正确显示粗体。西文字体会按可用情况回退到 TeX Gyre。

若个别生僻字出现缺字提示，可注释 `\PassOptionsToPackage{fontset=fandol}{ctex}` 所在行，让正文使用系统默认中文字体。切换字体后，请重新编译，检查缺字、标题字重、摘要页和正文分页。

### 摘要超过一页

优先压缩背景和过程描述，保留每问的核心方法、关键结果与结论。不要通过缩小页边距规避限制。

### 是否需要目录或英文摘要

不需要。2026 年规范明确要求正文不要目录，摘要无需翻译成英文。

### 为什么没有提交编译后的 PDF

PDF 是源文件的构建产物，仓库只维护可审查的源文件。GitHub Actions 和 Overleaf 均可自动编译。

## References（参考与依据）

本模板的规范判断与实现主要参考：

1. 全国大学生数学建模竞赛组委会：[论文格式规范（2026年修订稿）](https://www.mcm.edu.cn/html_cn/node/4cd596519c9eb9fbd866398f6df0caa3.html)。
2. 全国大学生数学建模竞赛组委会：[人工智能工具使用规定（2026年试行）](https://www.mcm.edu.cn/html_cn/node/fef94648f2836ab6cc81586f4c38512b.html)。
3. 上游 LaTeX 模板：[latexstudio/CUMCMThesis](https://github.com/latexstudio/CUMCMThesis)。
4. Overleaf 文档：[Changing compiler and TeX Live version](https://www.overleaf.com/learn/how-to/Changing_compiler_and_TeX_Live_version)。
5. GitHub Actions LaTeX 构建：[xu-cheng/latex-action](https://github.com/xu-cheng/latex-action)。

请注意：竞赛官网与所在赛区的最新通知优先级高于本仓库文档。

## 来源、改动与权利声明

本仓库是 [latexstudio/CUMCMThesis](https://github.com/latexstudio/CUMCMThesis) 的派生版本，保留 GitHub Fork 关系和上游提交历史。主要改动包括正式论文骨架、2026 年 AI 说明、Overleaf 字体回退、隐私检查指南和自动编译配置。

上游仓库当前未提供明确的许可证文件，本仓库因此不擅自附加新的软件许可证。使用、修改和再分发前，请自行确认上游作者授权及适用规则。详见 [docs/NOTICE.md](docs/NOTICE.md)。版本变化见 [docs/CHANGELOG.md](docs/CHANGELOG.md)，贡献说明见 [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)。
