# 基于arXiv平台的人工智能研究方向趋势分析与分类识别

### 制作者：项目作者


本项目使用 arXiv 官方 API 采集论文元数据，完成人工智能相关研究方向的趋势统计与分类识别。整体流程为：提取、清洗、分类、统计、呈现。

## 项目结构

```
项目根目录/
├── main.ipynb            # 主入口，按流程串联各模块
├── config.py             # 参数配置
├── requirements.txt      # 依赖清单
├── data/
│   ├── raw/              # 原始采集结果
│   ├── cache/            # 历史数据缓存
│   └── processed/        # 清洗后的数据
├── mapping/              # 分类代码到研究方向的映射表
├── src/
│   ├── fetcher.py        # 提取：分页、限速、重试、增量更新
│   ├── cleaner.py        # 清洗
│   ├── classifier.py     # 分类
│   ├── analyzer.py       # 统计分析
│   └── visualizer.py     # 可视化
└── outputs/figures/      # 导出的图表
```

## 数据来源

数据来自 arXiv 官方 API，仅使用论文元数据（标题、摘要、发布时间、分类等），不需要任何密钥。采集时遵守 arXiv 的请求频率限制。

## 运行方式

1. 把项目文件夹整个解压到路径中不含 `#`、`%`、`?`、空格和中文的位置（例如 `C:\work\project`），否则 Jupyter 可能无法打开 notebook
2. 用 Anaconda 的 Jupyter 打开项目文件夹里的 `main.ipynb`，按顺序运行全部单元格
3. 默认联网刷新今年的统计数据（`LIVE_REFRESH = True`），首次刷新约需半分钟。被限流或联网失败时，程序会自动退回本地缓存，不影响后续运行
4. 如需完全离线运行，把第一个代码单元格里的 `LIVE_REFRESH` 改为 `False`，此时只读取本地缓存，不需要联网
5. 第一个代码单元格里的 `DEMO_FAST_FAIL = True` 表示联网只尝试一次，失败后立即改用缓存，现场演示时不用干等

如果不用 Anaconda，可以用 `pip install -r requirements.txt` 安装依赖。

## 已测试环境

- Windows、Anaconda 的 Jupyter、Python 3.13、pandas 2.3、scikit-learn 1.7（本地缓存与联网刷新两种模式，运行通过）
- macOS、Python 3.14、pandas 3.1、scikit-learn 1.9（开发环境，运行通过）

## 数据说明

- `data/cache/counts.csv`：各分类每年的论文数统计
- `data/cache/samples.csv`：分类模型使用的带摘要的论文样本
- `data/cache/history.csv`：cs.CL 的论文缓存，用于演示增量更新
- `data/raw/`：采集的原始样本，用于演示清洗
- `mapping/category_map.csv`：分类代码与方向名称的对应表
- 随项目提供的本地缓存采集于 2026 年 11 月 27 日（最新一篇论文提交于 11 月 25 日），raw 里的清洗演示样本也是当天采集的
- 联网刷新会更新今年的统计数据，所以现场运行的数字可能比缓存里的略有增长
- 统计口径、局限性与说明见 `main.ipynb`