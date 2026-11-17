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

（开发中，完成后补充）