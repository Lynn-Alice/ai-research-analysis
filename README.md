# AI 研究风向标

**简体中文** | [English](README.en.md)

**AI Research Analysis** · 基于 arXiv 论文元数据的人工智能研究方向趋势分析与分类识别

本项目通过 arXiv 官方 API 获取公开论文元数据，围绕人工智能相关研究方向，构建从数据采集、清洗、分类到统计分析与可视化的完整流程。项目既关注不同研究方向随时间变化的趋势，也尝试使用机器学习模型识别论文的主要研究方向。

> **项目流程：** 提取 → 清洗 → 分类 → 统计 → 呈现

本项目是个人研究与实践项目，重点在于探索公开学术论文元数据的整理、分析和可视化方法。结果用于描述性观察，不应直接解释为对整个 AI 研究领域的完整衡量。

## 项目展示

<!-- AUTO-REFRESH:START -->
## 最新数据快照（Latest Data Snapshot）

- **最近成功刷新：** 2026-12-14 19:30 UTC
- **当前统计年份：** 2026（数据持续增长，尚未结束）
- **统计数据抓取日期：** 2026-12-14
- **cs.CL 增量缓存中最新论文提交日期：** 2026-12-11

| 研究方向 | arXiv 分类 | 2026 年论文数 |
| --- | --- | ---: |
| 人工智能综合 | `cs.AI` | 62,210 |
| 自然语言处理 | `cs.CL` | 28,657 |
| 计算机视觉 | `cs.CV` | 41,032 |
| 机器学习 | `cs.LG` | 57,723 |
| 机器人 | `cs.RO` | 17,034 |
| 信息检索 | `cs.IR` | 5,283 |
| 声音与语音 | `cs.SD` | 3,959 |
| 所选方向并集（去重） | `UNION` | 153,011 |

趋势图会展示当前年度截至抓取日期的阶段性数据；相关性热力图只使用已经结束的完整年度。分类混淆矩阵属于独立的固定样本实验，不随趋势数据自动改变。

> 数据来自 arXiv 官方 API。当前年度数据会随论文提交持续增长；各分类可能交叉，一篇论文可同时属于多个方向。
<!-- AUTO-REFRESH:END -->

### 研究方向年度占比趋势

![研究方向年度占比趋势](outputs/figures/share_trends.png)

### 研究方向占比相关性

![研究方向占比相关性](outputs/figures/share_correlation.png)

### 分类模型混淆矩阵

![分类模型混淆矩阵](outputs/figures/confusion_matrix.png)

## 核心内容

| 模块 | 内容 |
| --- | --- |
| 数据提取 | 通过 arXiv API 分页获取论文元数据；统计分类年度论文数；支持缓存、增量更新、限速与失败重试 |
| 数据清洗 | 规范论文编号、摘要文本和时间字段，并处理重复记录 |
| 方向识别 | 使用标题与摘要构建 TF-IDF 特征，比较逻辑回归、朴素贝叶斯和决策树等分类模型 |
| 跨年份验证 | 采用留一年验证方式，观察模型面对未参与训练年份时的表现 |
| 趋势分析 | 统计研究方向年度论文数量与占比，并绘制变化趋势 |
| 相关性分析 | 使用皮尔逊相关系数观察不同方向年度占比及其变化量之间的关系 |
| 自动更新 | 通过 GitHub Actions 定时增量刷新统计数据，重新生成趋势图与相关性热力图，并更新 README |

## 研究方向

项目使用以下 arXiv 分类作为观察对象：

| 分类代码 | 研究方向 | 说明 |
| --- | --- | --- |
| cs.AI | 人工智能综合 | 综合性大类，趋势图中单独展示，不参与方向识别 |
| cs.CL | 自然语言处理 |  |
| cs.CV | 计算机视觉 |  |
| cs.LG | 机器学习 |  |
| cs.RO | 机器人 |  |
| cs.IR | 信息检索 |  |
| cs.SD | 声音与语音 |  |
| stat.ML | 统计机器学习 | 因统计口径在 2020—2021 年出现明显变化，不参与方向占比对比 |

分类模型使用六个具体研究方向（cs.CL、cs.CV、cs.LG、cs.RO、cs.IR、cs.SD）的论文样本，不将综合性较强的 cs.AI 和统计口径存在变化的 stat.ML 纳入训练。

## 方法与统计口径

### 论文方向识别

- **输入文本：** 论文标题与摘要拼接后的文本。
- **特征表示：** TF-IDF，最多保留 20,000 个特征，过滤低频词。
- **候选模型：** 逻辑回归、朴素贝叶斯、决策树。
- **模型比较：** 使用相同的数据划分比较测试集准确率，并进行 5 折交叉验证。
- **样本采集：** 覆盖 2019、2021、2023、2025 年；每个主分类、每个年份目标采集 150 篇，分页筛选主分类并排除已缓存论文后补足。模型训练时按六个方向的总样本数均衡。
- **跨年份验证：** 每次留出一个完整年份作为测试集，其余三个年份用于训练。

模型的目标是根据论文文本识别其**主分类**，并不等同于判断论文涉及的全部研究领域。

### 年度趋势统计

- 各方向论文数按 arXiv 分类统计；一篇论文可能同时属于多个分类，因此不同方向的数量不能简单相加。
- 占比的分母为当年所选方向分类的并集论文数；并集中的每篇论文只计一次。
- 因为分子允许交叉分类，各方向占比之和可能超过 100%，这是统计口径导致的正常现象。
- 当年数据尚未完整结束时，分子和分母均按相同时间范围统计。
- stat.ML 的历史统计口径存在变化，因此不参与方向占比比较。

### 相关性分析

对六个具体研究方向的年度占比序列计算两两皮尔逊相关系数，并进一步对逐年变化量计算相关系数，以辅助观察长期趋势之外的共同变化。

为了避免将尚未结束的当年数据与完整年度混合，相关性计算只纳入已经结束的年份；趋势图仍展示当前年度截至抓取日期的阶段性数据。相关性只表示样本序列中的统计关联，不代表因果关系。

## 数据来源

- **来源：** [arXiv 官方 API](https://info.arxiv.org/help/api/index.html)
- **数据内容：** 论文标题、摘要、提交时间、主分类及全部分类等公开元数据。
- **访问方式：** 无需 API 密钥。
- **请求规则：** 程序在请求之间设置间隔，并对网络异常、限流和服务器错误进行有限重试。
- **本地缓存：** 仓库包含用于离线运行和演示的缓存数据；自动刷新工作流会持续维护年度统计缓存及 cs.CL 增量论文缓存。

> 感谢 arXiv 提供开放互操作服务： “Thank you to arXiv for use of its open access interoperability.” 本项目为独立项目，不代表 arXiv 官方立场，也未获得 arXiv 背书。

## 自动更新

GitHub Actions 定时检查刷新间隔，确保两次成功自动刷新至少间隔 48 小时。也可以在仓库的 Actions 页面手动触发刷新。

每次成功刷新会：

1. 增量更新当前年度的 arXiv 分类统计。
2. 更新 cs.CL 论文缓存。
3. 重新计算研究方向占比与相关性。
4. 生成最新趋势图和相关性热力图。
5. 更新本 README 中的最新数据快照。
6. 仅在文件发生变化时提交更新，保留 Git 历史作为数据快照。

如果 API 请求、数据校验或图表生成失败，工作流会失败并停止提交，不会用不完整结果覆盖上一次成功的快照。

日常定时刷新只更新趋势统计、增量论文缓存和相关性图，不会自动改变分类训练样本。需要补足或更新分类样本时，可在 Actions 手动运行时勾选 `refresh_samples`；该操作会按主分类补足各年份样本，并重新执行主 Notebook，更新分类评估和混淆矩阵。

需要仅更新图片而不刷新数据时，可在 Actions 手动运行时勾选 `regenerate_figures`。该模式只读取仓库内的 `counts.csv`、`samples.csv` 和分类映射表，重新生成趋势图、相关性热力图与混淆矩阵；不会访问 arXiv API、更新数据缓存或重新采集样本。该选项不能与 `force_refresh` 或 `refresh_samples` 同时启用。若所需缓存缺失，工作流会报错并停止，不会自动联网补齐。

## 环境要求

项目已在以下环境中运行验证：

| 操作系统 | Python | 主要依赖 | 验证情况 |
| --- | --- | --- | --- |
| Windows | 3.13 | pandas 2.3、scikit-learn 1.7、Anaconda Jupyter | 本地缓存与联网刷新均运行通过 |
| macOS | 3.14 | pandas 3.1、scikit-learn 1.9 | 开发环境运行通过 |

运行依赖及兼容版本范围见 [requirements.txt](requirements.txt)；测试与 Notebook 执行依赖见 [requirements-dev.txt](requirements-dev.txt)。

## 快速开始

### 1. 获取项目

~~~bash
git clone https://github.com/Lynn-Alice/ai-research-analysis.git
cd ai-research-analysis
~~~

也可以在 GitHub 页面下载 ZIP 压缩包并解压。

### 2. 安装依赖

使用 pip：

~~~bash
python -m pip install -r requirements.txt
~~~

也可以使用 Anaconda 创建环境后，在 Jupyter 中打开项目。

### 3. 启动 Notebook

~~~bash
jupyter notebook
~~~

打开项目根目录下的 main.ipynb，按照单元格顺序运行。

### 4. 选择数据模式

在 main.ipynb 第一个代码单元格中：

- **LIVE_REFRESH = False（默认）：** 不访问网络，使用仓库内的本地缓存，便于离线复现。
- **LIVE_REFRESH = True：** 联网刷新当前年度统计数据，并尝试增量更新论文缓存；联网失败时回退到本地缓存。
- **DEMO_FAST_FAIL = True：** 演示模式下缩短联网等待，联网失败后尽快使用缓存。

首次联网刷新所需时间取决于网络和 arXiv API 响应情况。

## 项目结构

~~~text
ai-research-analysis/
├── main.ipynb                  # 主流程与研究说明
├── draft_experiments.ipynb     # 实验草稿
├── config.py                   # 路径、分类与请求参数
├── requirements.txt            # Python 运行依赖
├── requirements-dev.txt        # 测试与 Notebook 执行依赖
├── scripts/
│   ├── refresh.py              # 定时刷新统计、图表与 README
│   ├── regenerate_figures.py   # 仅使用缓存重新生成全部图表
│   └── update_samples.py       # 按主分类补足分类实验样本
├── data/
│   ├── raw/                    # 原始采集样本
│   └── cache/                  # 统计、分类与增量更新缓存
├── mapping/
│   └── category_map.csv        # 分类代码与方向名称映射
├── src/
│   ├── fetcher.py              # 数据提取、分页、限速、重试与增量更新
│   ├── cleaner.py              # 数据清洗
│   ├── classifier.py           # 文本分类与模型评估
│   ├── analyzer.py             # 统计分析
│   └── visualizer.py           # 图表生成
├── tests/                      # 自动化测试
└── outputs/
    └── figures/                # 导出的分析图表
~~~

## 数据文件说明

| 文件 | 内容 |
| --- | --- |
| data/cache/counts.csv | 各分类逐年的论文数量及采集日期 |
| data/cache/samples.csv | 分类模型使用的论文标题、摘要与标签样本 |
| data/cache/history.csv | cs.CL 论文缓存，用于展示增量更新 |
| data/cache/refresh_state.json | 最近一次成功自动刷新的时间与数据状态 |
| data/raw/ | 用于演示数据清洗的原始采集样本 |
| mapping/category_map.csv | arXiv 分类代码与中文方向名称的映射 |
| outputs/figures/ | 趋势图、相关性热力图与混淆矩阵 |

## 局限性与注意事项

1. **数据范围有限：** 项目观察的是选定的 arXiv 分类，不代表所有 AI 研究成果，也不覆盖未在 arXiv 发布的论文。
2. **分类不等于完整主题：** arXiv 主分类用于模型标签，一篇论文可能涉及多个方向。
3. **样本选择会影响模型表现：** 分类样本经过方向平衡与年份筛选，不能直接代表各方向在真实论文总体中的比例。
4. **年度数据并非始终完整：** 当前年度统计会随时间变化，趋势图会展示阶段性数据；相关性分析只使用已结束的完整年度。缓存数据与实时刷新结果可能不同。
5. **分类口径可能变化：** stat.ML 的历史数据存在明显口径变化，因此不纳入相关方向比较。
6. **相关性不代表因果：** 年度占比之间的相关关系只能作为探索性线索。
7. **模型结果具有适用边界：** 留一年验证用于观察跨年份泛化表现，但不能保证模型对未来论文或其他数据源同样有效。

## English Summary

**AI Research Analysis** explores research trends across selected artificial-intelligence-related categories on arXiv. It collects public paper metadata through the official arXiv API, cleans and caches the data, analyzes yearly publication counts and category shares, and experiments with TF-IDF-based text classification. The repository includes a reproducible Jupyter Notebook workflow, local datasets, analysis modules, and generated figures.

The results are descriptive and exploratory. They are subject to category definitions, sampling choices, incomplete current-year data, and the limitations of metadata-based analysis.

## 作者与许可

本项目采用分层授权：**软件代码使用 GNU GPL-3.0-only；项目文档与原创图表使用 CC BY-SA 4.0。** 两份许可证分别适用于下列明确范围，不应将仓库根目录的 `LICENSE` 理解为覆盖所有文件。

### 软件源代码 — GNU GPL-3.0-only

适用范围：

- Python 源代码：`config.py`、`src/` 与 `scripts/` 下的 `.py` 文件。
- `.github/workflows/*.yml`：项目自动化工作流。
- `main.ipynb`、`draft_experiments.ipynb`：可执行研究 Notebook，其中由作者编写的代码与原创说明文字按 GPL-3.0-only 授权。Notebook 已保存输出中来自 arXiv 的论文标题、摘要、作者、标识符和分类等描述性元数据仍遵循 CC0 1.0，不因嵌入 Notebook 而转为 GPL；其他第三方内容仍遵守各自来源的许可。
- `requirements.txt`：项目依赖清单。

完整许可证文本见 [LICENSE](LICENSE)。本项目采用 GPL 第 3 版，SPDX 标识符为 `GPL-3.0-only`，不包含“或以后版本”条款。GPL 允许商业使用；分发受 GPL 覆盖的程序或修改版本时，须遵守许可证关于保留声明、提供对应源代码及相同许可条件等要求。

### 项目文档与原创图表 — CC BY-SA 4.0

适用范围：

- 本 README、`CITATION.cff` 等项目说明与引用文档。
- `mapping/category_map.csv` 中由项目作者整理的分类名称映射。
- `outputs/figures/` 中由本项目生成的原创图表，包括趋势图、相关性热力图和混淆矩阵的原创视觉表达。

完整许可证文本见 [LICENSE-CC-BY-SA-4.0](LICENSE-CC-BY-SA-4.0)。该许可允许商业分享与改编；再利用时须提供适当署名、附上许可证链接、说明是否作出修改；分享改编作品时须采用相同或兼容的 BY-SA 许可条件。

建议的图表署名格式：

> AI Research Analysis，作者 Lynn-Alice，来源：[项目仓库](https://github.com/Lynn-Alice/ai-research-analysis)，许可协议：[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。如有修改，请注明修改内容。

### 第三方数据与外部素材

`data/` 中的原始数据、缓存和样本不因本项目的 GPL 或 CC BY-SA 声明而自动转为项目原创作品：

- arXiv 的描述性论文元数据（包括标题、摘要、作者、标识符和分类等）依据 arXiv API 使用条款采用 **CC0 1.0**；这些元数据不再由本项目重复授权。
- 论文正文、PDF、论文中的图表、代码、数据集及外部链接素材，须分别遵守对应论文作者、权利人或来源指定的许可与使用条件。
- 第三方依赖及其附带资源遵守各自许可证。

使用 arXiv API 时，还须遵守 [arXiv API Terms of Use](https://info.arxiv.org/help/api/tou.html)。本项目原创图表的许可仅覆盖作者有权授权的图表表达，不改变底层第三方材料的权利状态。
