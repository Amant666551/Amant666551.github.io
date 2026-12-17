# Personal Homepage — Design (方向 A · Card deck)

## 目标

- 为 **Yiming Zheng** 做一个英文为主、面向学术同行的个人主页。
- 托管在 GitHub Pages：`https://amant666551.github.io`（仓库 `Amant666551/Amant666551.github.io`，`main` 分支根目录）。
- 气质：浅色、克制、留白充足、卡片式（yangwl.site 一脉），细节做精体现"高级感"，不堆特效。

## 非目标 / 反目标

- 不做博客系统、评论、访问统计、CMS；不引前端框架或构建工具；不加粒子/3D/滚动劫持这类特效。
- 不编造任何信息（论文、导师、奖项、合作者）；没提供的区块不上线。
- 暂不设 Publications 区块（目前没有论文），但在 HTML 和 README 里留好位置与模板，以后可加。

## 约束

- 纯静态：HTML + CSS + 原生 JS；无构建步骤、无运行时依赖；关掉 JS 内容依然完整。
- 字体走 Google Fonts（Inter / Newsreader / JetBrains Mono，`display=swap`），并配完整系统字体回退；图标全部内联 SVG，不引图标库。
- 浏览器：现代常青浏览器；响应式覆盖 360px 手机到宽屏桌面。
- 部署依赖：本机有 git 和 Node，但**没有 `gh` CLI**——实施阶段再装 `gh` 登录，或用网页建库后推送（需要你配合一次登录）。

## 方案选择

- 视觉方向：三个 mockup 中选定 **A · Card deck**（近 yangwl.site）。未采用：B Quiet journal（文字长文、无卡片）、C Editorial ink（暖纸底 + 衬线大标题）。
- 技术方案：**纯静态手写（选定）**。备选及落选原因：fork academicpages/Jekyll 模板（Liquid 结构重、改样式绕）；Astro/Hugo 等 SSG（为单页引入 Node 构建链，不划算）。

## 设计细节

### 信息架构（单页，锚点导航）

- **固定顶栏**：左侧 "Yiming Zheng"（点击回顶部）；右侧导航 About · News · Experience + GitHub 图标 + 主题切换按钮。毛玻璃半透明底 + 底部细线。
- **左列 Profile 卡片（sticky）**
  - 头像位：128px 圆角方块，深墨蓝底 + 衬线 "YZ" 字母占位（monogram）；README 写明如何换成照片。
  - 姓名：Yiming Zheng
  - 身份：Undergraduate Student / Nanjing University / Department of Computer Science and Technology
  - 邮箱：`yimingz866@gmail.com`（等宽字体，`mailto:` 链接）
  - 图标链接：Email、GitHub（`https://github.com/Amant666551`，内联 SVG，带 `aria-label`，新窗口打开带 `rel="noopener"`）
- **右列卡片**
  1. **About**（`#about`）：一段自我介绍 + 两枚研究兴趣 tag（Agent Memory / Large Language Models）
     > I am an undergraduate student majoring in Computer Science and Technology at Nanjing University (class of 2024). My research interests lie in agent memory and large language models. Since October 2026, I have been a research intern with the STAR Group at the Institute of Computing Technology, Chinese Academy of Sciences (ICT, CAS).
  2. **News**（`#news`）：按年份分组，年份在左、月份在右——
     - 2026 · Oct — Awarded the National Scholarship.
     - 2026 · Oct — Started a research internship with the STAR Group, ICT, CAS.
  3. **Publications**：暂无，不渲染；HTML 留注释位。
  4. **Education & Experience**（`#experience`）：
     - Education：Nanjing University — B.Eng. in Computer Science and Technology · 2024 – present
     - Internship：STAR Group, Institute of Computing Technology, Chinese Academy of Sciences (ICT, CAS) — Research Intern · Oct 2026 – present
  5. **页脚**：© {年份} Yiming Zheng（年份由 JS 填）· Email · GitHub · Source

### 视觉系统（Design tokens）

| 项 | 浅色 | 暗色（`prefers-color-scheme` + 手动切换） |
|---|---|---|
| 背景 | `#f4f6f8` | `#0e1319` |
| 卡片 | `#ffffff` | `#161d26` |
| 正文 / 次要文字 | `#1b2430` / `#5c6b7a` | `#e6ebf1` / `#8d9aab` |
| 细线 | `#e3e8ee` | `#26303c` |
| 强调色 | `#1e4b7a` | `#8ab4e3` |

- 字体：正文/UI 用 Inter；姓名和小标题点缀用 Newsreader（衬线）；日期/邮箱用 JetBrains Mono。
- 卡片：圆角 14px，1px 细边，极轻阴影（一层贴地 + 一层扩散，≤5% 不透明度）。
- 版心最大宽 1120px；两列 320px + 1fr，列距 24px；卡片内边距 24–28px，卡片间距 20px。
- 动效：首屏卡片轻微上浮淡入（≤400ms，交错 40ms）；链接 hover 过渡 150ms；全部尊重 `prefers-reduced-motion`。
- 响应式：< 920px 变单列，Profile 卡片改为横向紧凑排布；< 480px 再收字号与内边距。

### 交互（原生 JS，渐进增强）

- 主题切换：auto → light → dark 循环，`localStorage` 持久化；无 JS 时跟随系统。
- 导航当前区块高亮（IntersectionObserver）。
- 页脚年份自动填充。
- 其余内容不依赖 JS。

### 无障碍 / SEO

- 语义化标签、skip-to-content、icon 链接 `aria-label`、`focus-visible` 样式、对比度 ≥ AA、`lang="en"`。
- `<title>`、meta description、canonical、Open Graph 基础标签、JSON-LD Person、`favicon.svg`（YZ monogram）、`theme-color`。

### 文件结构

```
index.html
assets/css/style.css
assets/js/main.js
assets/img/favicon.svg
README.md             # 改文字 / 换照片 / 加论文 / 本地预览 / 部署
.nojekyll
.gitignore            # 忽略 .ref/ .superpowers/ .claude/ 等
tests/verify_site.py  # 轻量校验脚本
docs/superpowers/specs/homepage-design.md
```

## 验收标准（写进校验脚本逐条检查）

1. 页面含真实内容：Yiming Zheng、Nanjing University、agent memory、large language models、National Scholarship、STAR Group、yimingz866@gmail.com、github.com/Amant666551。
2. 导航锚点 `#about` / `#news` / `#experience` 与对应 section id 一一对应。
3. 外部链接带 `rel="noopener"`；mailto 与 GitHub 地址正确。
4. 所有本地引用（css / js / svg）文件存在。
5. HTML 有 title、description、canonical、og、lang、favicon。
6. CSS 含 `prefers-color-scheme` 暗色规则与 `prefers-reduced-motion`。
7. 390px / 768px / 桌面三档预览无横向滚动、无遮挡。
8. 无 JS 时内容完整（正文均在 HTML 中）。
9. HTML 结构自检通过（无未闭合标签）。

## 待定 / 以后可加

- **部署方式**：装 `gh` 后由我建库推送（需你在浏览器完成一次登录）；或你网页建库后我推送。实施时定。
- 照片：先用 YZ monogram；有照片后放 `assets/img/portrait.jpg`，改一行引用。
- 中文名、X / Google Scholar 链接：未提供，暂不显示。
- 以后有论文时加 Publications 卡片（README 附模板）。
