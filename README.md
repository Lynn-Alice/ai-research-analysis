# AI 研究风向标（ai-research-analysis）

基于 arXiv 的人工智能研究方向趋势采集、分类与可视化系统。

## 项目结构

```
ai-research-analysis/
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

数据来自 arXiv 官方 API（仅使用论文元数据），采集时遵守其请求频率限制。

## 运行方式

1. 把项目文件夹整个解压到路径中不含 `#`、`%`、`?`、空格和中文的位置（例如 `C:\work\ai-research-analysis`），否则 Jupyter 可能无法打开 notebook
2. 用 Anaconda 的 Jupyter 打开项目文件夹里的 `main.ipynb`，按顺序运行全部单元格
3. 默认使用本地缓存（`LIVE_REFRESH = False`），不需要联网，也不需要任何密钥
4. 如需联网刷新今年的统计数据，把第一个代码单元格里的 `LIVE_REFRESH` 改为 `True`。程序遵守 arXiv 的请求频率限制，被限流或联网失败时自动退回本地缓存

如果不用 Anaconda，可以用 `pip install -r requirements.txt` 安装依赖。

## 已测试环境

- Windows、Anaconda 的 Jupyter、Python 3.13、pandas 2.3、scikit-learn 1.7（本地缓存模式，运行通过）
- macOS、Python 3.14、pandas 3.1、scikit-learn 1.9（开发环境，运行通过）


## 数据说明

- `data/cache/counts.csv`：各分类每年的论文数统计
- `data/cache/samples.csv`：分类模型使用的带摘要的论文样本
- `data/raw/`：采集的原始样本，用于演示清洗
- `mapping/category_map.csv`：分类代码与方向名称的对应表
- 统计口径、局限性与说明见 `main.ipynb`