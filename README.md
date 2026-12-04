# 开源项目解读分析

**给一个仓库地址，交付一套你能直接用的产物：报告、介绍、网页、海报。**

不是再写一份 README 摘要。它解决的是另一件事——**判断该谁读、该读多少、该看哪张图**。

[English](#english) · [安装](#安装) · [用法](#用法) · [产物](#产物长什么样) · [设计原则](#五条设计原则) · [变更记录](CHANGELOG.md)

---

## 它解决的问题

一份仓库分析报告最常见的毛病不是信息不够，是**信息给错了人、给错了量**。

想判断「这东西跟我有没有关系」的人，拿到 6000 字的模块拆解——成本全花在他不需要的部分。反过来，要做架构评审的人拿到一张「这是什么」的示意图，等于没给。

所以这个技能把产物拆成三档，**由使用者选档，不由模型猜**：

| | 初探 | 全貌 | 深度 |
|---|---|---|---|
| 回答的问题 | 这是什么，跟我有没有关系 | 它怎么搭起来的，我该不该用 | 它内部怎么实现，我能不能改 |
| 阅读时长 | 60 秒 | 8 分钟 | 40 分钟 |
| 正文字数 | ≤ 500 | 1400–2200 | ≤ 6000 |
| 图 | 1 张主图 | 2 张必选 + 至多 3 张条件图 | 4–7 张 |
| 海报 | 1 张 | 3 张（最多 4） | 4–6 张 |
| 代码结构 | 不出现 | 不出现 | 模块级 + 入口文件 |

流程强制在评级后停一次：先给「评级卡 + 三档菜单 + 建议」，等你选完再动手。避免你只想要一张图，模型却已经付了全貌的成本。

## 五条设计原则

1. **先判形态，再选骨架。** 库、CLI、平台、论文复现不该用同一张图。形态对应七套骨架，其中「四层系统边界」和「一个大框 + 一条外购件」是互为反面的两支：前者用于引擎在仓库、编排在别处；后者用于整机型仓库（桌面应用、端到端工具链）。判据只有一句——调度与编排的代码在不在这个仓库里。
2. **档位由读者选。** 模型只负责评级和建议。
3. **结论用面积表达，不用小字表达。** 按形态该有但仓库没提供的层，必须画在图上——虚线、灰填充、标注「你要自己补」。负空间是信息。反面同样成立：仓库里有的不许画成缺的，否则整机被说成半成品。
4. **四件产物信息只向下流。** 海报 ⊆ 网页 ⊆ 文档，项目介绍 ⊆ 文档。任一件出现文档没有的事实，即为虚构。
5. **文字先禁句式，再谈文风。** 对偶句、含糊指代、抽象主语一律删。四件产物的中文同源同指称，海报上的字单独再过一遍——字越少，毛病越显眼。

## 安装

### WorkBuddy

```bash
git clone https://github.com/Chrissish/oss-repo-teardown.git \
  ~/.workbuddy/skills/oss-repo-teardown
```

重启会话后生效。

### 其他模型 / 其他 agent

`SKILL.md` 是入口，`references/` 六份文件分两次加载：评级前只读常驻的部分，选完档再读对应那一档。

| 文件 | 作用 | 加载时机 |
|---|---|---|
| `SKILL.md` | 工作流、卡点、形态表、十条铁律 | 常驻 |
| `references/core.md` | 常驻核心：判据、形态路由、取材评级、证据、文风、降级、禁止、自检 | 每次任务，评级前 |
| `references/tier-brief.md` | 初探档：五问边界、主图要求、≤500 字结构、单张定位层海报 | 选了初探才读 |
| `references/tier-overview.md` | 全貌档：减法原则、保留/删除清单、三必选两条件的图清单、3 海报分工 | 选了全貌才读 |
| `references/tier-deep.md` | 深度档：九节结构、四类证据全开、4–6 张海报分工 | 选了深度才读 |
| `references/diagrams.md` | 七套骨架画法、五条图面语法、配色 token、SVG 手写要点 | 画图前 |
| `references/artifacts.md` | md / intro / html / 海报规范、高度预算、验证清单 | 出产物时 |

分档加载不只是省上下文：**档位规则和档位一起到位**，避免写初探时被深度档的要求带偏。

## 用法

三句话，三种深度：

```
分析一下 https://github.com/deepseek-ai/DeepInfer，我想知道它值不值得读
```
→ 触发评级卡，你选「初探」，拿到一张图 + 500 字 + 一张 3:4 海报。

```
把这个项目的全貌讲清楚，我要做技术选型
```
→ 三到五张图：骨架、主链路，再按需加状态与成本、失败与恢复、扩展与集成。不出现任何文件名和类名。

```
我要给团队做架构评审，需要扩展点和风险清单
```
→ 九节深度报告 + 4–6 张海报，断言带 `文件:行号`。

也可以只要提示词：

```
写一份约束其他模型做开源仓库分析的提示词
```
→ 交付三份手册当规格，说明加载顺序。

## 产物长什么样

四件产物共用一套设计 token，串行生成（文档 → 介绍 → 网页 → 海报），改一处下游跟进。

**项目介绍 `intro.md`：≤500 字，五段。** 每档都写，长短与档位无关——初探档也写 400 字上下，它比 `brief.md` 长是正常的。五段是定位、机制、门槛、边界、适合，段间空一行、段内不折行，贴进列表页、群消息、README 首段都不用改。**500 是上限不是配额**，撑不满就写 350。字数别手数，跑 `python3 scripts/count_intro.py out/intro.md`，口径与自己报的数对不上就是数错了。

**四件产物的中文走同一套句式规则。** 指称定一个词（本项目 / 本工具 / 本服务），全篇不换；不写「不是…而是…」这类对偶骨架；不用「它」「这套东西」承担判断；叙述句 ≤35 字。AI 味几乎不来自用词，来自句式骨架——每段一句对偶收尾、每段同一个代词开头，读起来就是翻译稿。

**海报组**：1080×1440（3:4，自媒体标准尺寸），导出 2160×2880。每张只承担一个结论，组内同一信息层不得出现两张，相邻两张不得使用同一种主视觉。

海报发在公众号和小红书，读者看到的宽度只有 **350px 左右**——1080px 的图会被压到 0.324 倍。两条约束因此同时成立：

- **字号按压完之后多大倒推**：标题 60px（≈19pt）、层名与芯片 32px（≈10pt）、下限 28px。上限也是 60px——再大就是大字报。五档：60 / 34 / 32 / 28 / 26，中间不塞 29、31、33 这种「差一点点」的号。
- **所有描边 ≥ 2px**：1px 缩完只剩 0.32px，框线糊成灰雾，这就是「看不出是技术图」的真正原因，不是配色问题。

**字体分三个声部。** 标题与结论句走宋体（`--font-display`），其余文字走黑体（`--font-text`），编号、仓库名、代码走等宽（`--font-mono`）。压过饱和的底色本身是软的，黑体 700 的大标题会把画面顶硬；宋体横细竖粗，跟灰底、低饱和的藏蓝赭石是同一种气质。**图内不换族**——层名、芯片、注释一律黑体，换族会让左栏发虚。

**字重只到 600。** 苹方最重只到 Semibold，写 700 时浏览器会自己合成加粗：笔画黏连、字面发黑，越大越像标题党。骨架的 `body` 上写了 `font-synthesis:none` 拦住它。

余下的靠**图形承重**：结构由分层框、责任色、连接箭头、等宽编号表达，文字只做标注，图区占内容区 55% 以上。

**图的张数由判断点决定，不由版面配额决定。** 全貌档只有骨架与主链路是必选，往后按需加：仓库有持久化就加「状态与成本」，有断点续跑就加「失败与恢复」，有插件或外部模型接入就加「扩展与集成」。把第五条判断硬压进第三张图，结果是那张图谁都读不懂、正文还漏一段。一张图只回答一个判断，元素超过 12 个就拆一张窄幅图，不压字号。

**手写 SVG 的几何靠算和量，不靠盯。** 坐标从栅格公式来（列宽 = (内容宽 − 间距和) ÷ 列数），框宽从字宽表来（汉字 = 1em，拉丁约 0.58em），同排 `y` 与 `height` 必须字面相同。画完跑一次机检，它用 headless Chrome 实测每个文字块的字形框：

```bash
python3 scripts/check_figure.py overview.html --width 1400
python3 scripts/check_figure.py --all posters/src --width 1080
# 报四类：文字超框、文字出画布、同排/同列近差未对齐、文字重叠
```

这两类 bug（文字超框、线框差两三像素）缩到 350px 才被发现，就说明前面省了一次脚本。

**底色不用纯白。** 纯白在 OLED 上是最亮的一块，读者划到会被闪一下；纯白加深灰字还会读成「文档截图」，而不是作品。页面底色 `--bg` 和芯片色 `--n0` 是两个 token：`--bg` 永远比 `--n0` 暗一档，层次才是「底 → 容器 → 芯片 → 文字」，内容才浮得起来。

**五套主题，每套带深浅**（`assets/themes.css`，骨架已内联）。换 `<html data-theme="b-dark">` 或渲染时给 URL 加 hash 即可换肤，版式、字号、描边一根不动：

| 代号 | 主张 | 浅色底 | 主色 | 强调 | 警示 |
|---|---|---|---|---|---|
| **A** | 素灰 · 无彩灰纸，默认档 | `#E2E3E6` | `#4D628B` | `#795E39` | `#A43D43` |
| **B** | 暖砂纸 · 底最亮最暖 | `#F6F1E8` | `#306053` | `#8B5A39` | `#A63E3A` |
| **C** | 石墨夜 · 浅色最沉，深色主场 | `#DAD8E3` | `#564E9D` | `#836235` | `#A23F4C` |
| **D** | 雾蓝 · 冷白雾面，最透气 | `#EDF1F7` | `#35496C` | `#795B31` | `#A43D45` |
| **E** | 墨青 · 仪器面板感 | `#E8EDEC` | `#305C62` | `#7E5F34` | `#A23F47` |

**一组海报 = 一套主题 + 一个模式，深浅不可混用。** 深色不是「浅色的重音版」，而是另一套光：层级反序（`n7` 从最暗变最亮）、`b900`/`a800` 反向提亮、描边全部抬对比。混放读到的不是「这张被强调了」，是「这张来自另一个系列」。要出深色就整套出、另存一组，发布只用一组；要强调某一张，改构图，不改光。

**结构位两个色相，判定位一个红**，这是信息图而不是 UI 状态栏：

| | 用途 | 边界 |
|---|---|---|
| 中性 8 级 `n0–n7` | 承担 90% 面积，结构靠明度阶梯 | — |
| 主色 `b` | 主线 / 本仓库 / 走得通 | — |
| 强调 `a` | 缺口 / 代价 | — |
| 警示 `r` | 不行 / 不可用 / 错误 | 只进判定芯片、判定色条、图例；不进标题、层名、底纹 |
| 绿 | 不进画面 | 绿=成功是界面语汇；「行」靠主色 + 位置表达，红绿并置就成了红绿灯 |

用灰色说「不行」，读者读成「这里没提」——把「没有安装包」理解成资料没写全。所以否定需要一个颜色，但要低饱和：取砖红/酒红（S 38–48%），不取 `#D93025` 那种 UI 告警红。它读作「停」，不读作「出事了」。

**彩度压到 S 30–48%**（浅填充留 54–58%）。高饱和的信息图，读者第一反应是「刺眼」而不是「清楚」。压饱和只压 HSL 的 `S`，不动 `L`——`L` 承载对比度，一改文字就不可读。

一条信息只用一种编码：底色定归属、描边虚实定在不在仓库、左色条定判定——三重上色是画面显花的直接原因。所有色值走 token，SVG 里零裸 hex。

![海报模板](docs/preview-poster.png)

**阅读页**：单文件零依赖，双击离线可开。浅色默认、可切深色，侧栏滚动高亮、阅读进度、卡片折叠、术语 hover。SVG 用 CSS 变量驱动，切主题时图跟着变色。

![阅读页模板](docs/preview-page.png)

## 目录结构

```
oss-repo-teardown/
├── SKILL.md                 入口：工作流 + 卡点 + 形态表 + 铁律
├── references/
│   ├── core.md              常驻：判据、形态路由、取材评级、通用规则
│   ├── tier-brief.md        初探档：预算与结构
│   ├── tier-overview.md     全貌档
│   ├── tier-deep.md         深度档
│   ├── diagrams.md          图面手册：七套骨架 + 五条图面语法 + 配色
│   └── artifacts.md         产物手册：md / intro / html / 海报
├── assets/
│   ├── poster-3x4.html      海报骨架，五套主题已内联（1080×1440）
│   ├── themes.css           10 组配色 token（5 套 × 深浅）
│   └── page-reader.html     阅读页骨架，零依赖
├── scripts/
│   ├── render_poster.py     HTML → 2160×2880 PNG，带尺寸校验
│   ├── count_intro.py       按统一口径核 intro.md 字数（分段 + 总计）
│   ├── check_figure.py      实测 SVG 文字框：超框 / 出画布 / 未对齐 / 重叠
│   └── pack.sh              打市场包到 dist/（顶层平铺）
├── docs/
│   ├── preview-poster.png   海报模板预览
│   ├── preview-page.png     阅读页模板预览
│   └── themes/              配色评审板：10 组 token 实渲 + sync_board.py
└── dist/                    打包产物（不入库）
```

渲染海报（第三段 hash 选主题，缺省 `a-light`）：

```bash
python3 scripts/render_poster.py assets/poster-3x4.html out/poster.png
python3 scripts/render_poster.py "assets/poster-3x4.html#b-dark" out/poster-dark.png
# → out/poster.png  2160x2880  ratio 0.750  OK
```

脚本自动找本机 Chrome，用独立临时 profile 启动 headless，渲染后校验像素尺寸；尺寸不符会列出三条排查方向（容器没固定尺寸 / 内容溢出 / 旧版 Chrome 忽略缩放参数）。

打包分发：

```bash
./scripts/pack.sh
# → dist/oss-repo-teardown-market.zip   13 个文件，顶层平铺，解压即 skill 目录
```

只装 `SKILL.md` / `assets/` / `references/` / `scripts/`。README、CHANGELOG、docs、dist 不进包——包里多一份文档，加载它的模型就会多读一份不存在于实现里的描述。

## 边界

它不做这些：

- 不做代码审计、不找漏洞、不给性能优化建议
- 不替你决定用不用，只给判断依据和门槛
- 仓库文档可信度 C 级时不推初探档（初探只读 L1，L1 不可信则结论会错）
- 无法读私有仓库时评级封顶 B，并在产物开头声明「未读取仓库本体」

降级必须显式声明。读者有权知道这份报告是在什么条件下产出的。

## License

MIT

---

## English

**Point it at a repository. Get back four artifacts you can actually use: a report, a 500-character intro, a web page, and a poster set.**

This is not another README summary. The problem it solves: a repo analysis usually fails not because information is missing, but because **the wrong amount of it is handed to the wrong reader**.

The skill splits output into three tiers — *brief* (60 seconds, one diagram), *overview* (8 minutes, three diagrams), *deep dive* (40 minutes, full review material) — and **the reader picks the tier, not the model**. Before writing anything it classifies the project shape (platform / library / CLI / app / paper reproduction / spec), because a React state library and an inference engine cannot share a diagram skeleton.

Five principles:

1. **Classify shape before choosing a skeleton.** Six shapes, six skeletons.
2. **The reader chooses depth.** The model only grades and recommends.
3. **Conclusions occupy area, not footnotes.** Layers the repo doesn't ship are still drawn — dashed, greyed, labelled "build this yourself". Negative space is information.
4. **Information descends:** poster ⊆ page ⊆ document, intro ⊆ document. A fact in the poster that isn't in the document is fabricated.
5. **Write the pattern away before polishing the prose.** No "not X but Y" couplets, no vague pronouns, no abstract nouns as subjects. The intro and the poster copy follow the same spec as the report.

Install as a WorkBuddy skill (clone into `~/.workbuddy/skills/`), or feed `SKILL.md` + the three `references/` files to any model as a constraint prompt.
