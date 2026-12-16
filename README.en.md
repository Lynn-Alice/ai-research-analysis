# AI Research Analysis

[中文](README.md) | **English**

**AI Research Analysis** · Exploring artificial intelligence research trends and category classification using arXiv paper metadata.

This project uses the official arXiv API to collect publicly available paper metadata and builds an end-to-end workflow for data collection, cleaning, classification, statistical analysis, and visualization. It examines how different research areas evolve over time and explores the use of machine-learning models to identify the primary research areas of academic papers.

> **Workflow:** Extraction → Cleaning → Classification → Analysis → Visualization

This is an independent personal research project focused on exploring methods for organizing, analyzing, and visualizing public academic paper metadata. Its results are intended for descriptive and exploratory analysis and should not be interpreted as a comprehensive measure of the entire AI research landscape.

## Project Showcase

### Latest Data Snapshot

- **Last successful refresh:**
- **Current reporting year:**
- **Data retrieval date:**
- **Latest submission date in the cs.CL incremental cache:**

| Research Area | arXiv Category | Paper Count |
| --- | --- | ---: |
| General Artificial Intelligence | `cs.AI` | |
| Natural Language Processing | `cs.CL` | |
| Computer Vision | `cs.CV` | |
| Machine Learning | `cs.LG` | |
| Robotics | `cs.RO` | |
| Information Retrieval | `cs.IR` | |
| Sound and Speech | `cs.SD` | |
| Union of Selected Categories (Deduplicated) | `UNION` | |

> The latest data, including refresh timestamps and statistical figures, is maintained in the Chinese version of this README. Please refer to [README.md](README.md) for the latest snapshot.

### Annual Research-Area Share Trends

![Annual Research-Area Share Trends](outputs/figures/share_trends.png)

### Correlation Between Research-Area Shares

![Correlation Between Research-Area Shares](outputs/figures/share_correlation.png)

### Classification Model Confusion Matrix

![Classification Model Confusion Matrix](outputs/figures/confusion_matrix.png)

## Core Components

| Module | Description |
| --- | --- |
| Data Extraction | Retrieves paper metadata through the arXiv API using pagination; counts papers by category and year; supports caching, incremental updates, rate limiting, and retries. |
| Data Cleaning | Normalizes paper identifiers, abstract text, and date fields, and handles duplicate records. |
| Research-Area Classification | Builds TF-IDF features from titles and abstracts and compares classifiers such as logistic regression, Naive Bayes, and decision trees. |
| Cross-Year Validation | Uses leave-one-year-out validation to evaluate model performance on years excluded from training. |
| Trend Analysis | Calculates annual paper counts and category shares and visualizes changes over time. |
| Correlation Analysis | Uses Pearson correlation coefficients to explore relationships between annual category shares and their year-over-year changes. |
| Automated Updates | Uses GitHub Actions to periodically refresh statistics, regenerate trend and correlation figures, and update the Chinese README. |

## Research Areas

The project uses the following arXiv categories as its observation scope:

| Category | Research Area | Description |
| --- | --- | --- |
| `cs.AI` | General Artificial Intelligence | A broad category displayed separately in trend charts and excluded from the classification task. |
| `cs.CL` | Natural Language Processing | |
| `cs.CV` | Computer Vision | |
| `cs.LG` | Machine Learning | |
| `cs.RO` | Robotics | |
| `cs.IR` | Information Retrieval | |
| `cs.SD` | Sound and Speech | |
| `stat.ML` | Machine Learning (Statistics) | Excluded from category-share comparisons because its historical statistical definition changed significantly during 2020–2021. |

The classification model uses paper samples from six specific research areas (`cs.CL`, `cs.CV`, `cs.LG`, `cs.RO`, `cs.IR`, and `cs.SD`). The broader `cs.AI` category and `stat.ML`, whose historical statistical definition has changed, are excluded from model training.

## Methodology and Statistical Definitions

### Research-Area Classification

- **Input text:** Concatenated paper titles and abstracts.
- **Feature representation:** TF-IDF, with a maximum of 20,000 features and low-frequency terms filtered out.
- **Candidate models:** Logistic regression, Naive Bayes, and decision trees.
- **Model comparison:** Test-set accuracy is compared using the same data split, with additional 5-fold cross-validation.
- **Sample collection:** Samples cover 2019, 2021, 2023, and 2025. The target is 150 papers for each primary category in each year. Papers are retrieved through pagination, filtered by primary category, and supplemented with papers not already present in the cache until the target is reached. Model training balances the total sample count across the six research areas.
- **Cross-year validation:** One complete year is held out for testing in each run, while the other three years are used for training.

The model aims to identify a paper's **primary arXiv category** from its text. This is not equivalent to identifying every research area that the paper may cover.

### Annual Trend Statistics

- Paper counts are calculated separately for each arXiv category. A paper may appear in multiple categories, so category counts cannot simply be added together.
- The denominator for each category share is the number of unique papers in the union of the selected categories for that year. Each paper in the union is counted only once.
- Because category counts may overlap, the sum of category shares can exceed 100%. This is an expected consequence of the statistical definition, not an error.
- When the current year is incomplete, both the category counts and the denominator are calculated over the same time period.
- `stat.ML` is excluded from category-share comparisons because its historical statistical definition changed.

### Correlation Analysis

Pairwise Pearson correlation coefficients are calculated from the annual share sequences of the six specific research areas. The same analysis is then applied to their year-over-year changes to help identify shared movements beyond long-term trends.

To avoid mixing incomplete current-year data with completed calendar years, correlation calculations include only completed years. The trend charts still display provisional data for the current year up to the retrieval date. Correlation indicates statistical association within the observed sequences and does not establish causation.

## Data Source

- **Source:** [Official arXiv API](https://info.arxiv.org/help/api/index.html)
- **Data collected:** Public metadata, including paper titles, abstracts, submission dates, primary categories, and all assigned categories.
- **Access:** No API key is required.
- **Request handling:** The program introduces delays between requests and uses a limited number of retries for network failures, rate limits, and server errors.
- **Local cache:** The repository includes cached data for offline execution and demonstrations. The automated workflow maintains annual statistics and the incremental `cs.CL` paper cache.

> We thank arXiv for providing its open interoperability services: “Thank you to arXiv for use of its open access interoperability.” This is an independent project. It does not represent the official position of arXiv and is not endorsed by arXiv.

## Automated Updates

GitHub Actions periodically checks the refresh interval and ensures that at least 48 hours separate two successful automatic refreshes. Updates can also be triggered manually from the repository's Actions page.

Each successful refresh:

1. Incrementally updates the current year's arXiv category statistics.
2. Updates the `cs.CL` paper cache.
3. Recalculates research-area shares and correlations.
4. Generates the latest trend chart and correlation heatmap.
5. Updates the latest data snapshot in the Chinese `README.md`.
6. Commits the changes only when files have actually changed, preserving Git history as a record of data snapshots.

The English README provides a translated overview and a reference to the Chinese README for the latest dynamic data. It does not maintain a separate copy of the automatically refreshed statistics.

If an API request, data validation step, or figure-generation operation fails, the workflow stops without committing. It will not overwrite the previous successful snapshot with incomplete results.

Routine scheduled refreshes update trend statistics, the incremental paper cache, and the correlation figure. They do not automatically change the classification training samples.

To supplement or update classification samples, manually trigger the workflow with `refresh_samples` enabled. This operation supplements samples for each primary category and year, then reruns the main Notebook to update classification evaluation and the confusion matrix.

To regenerate figures without refreshing data, manually trigger the workflow with `regenerate_figures` enabled. This mode reads only the repository's `counts.csv`, `samples.csv`, and category mapping table to regenerate the trend chart, correlation heatmap, and confusion matrix. It does not access the arXiv API, update data caches, or collect new samples.

The `regenerate_figures` option cannot be enabled together with `force_refresh` or `refresh_samples`. If a required cache is missing, the workflow fails instead of automatically accessing the network to reconstruct it.

## Environment Requirements

The project has been tested in the following environments:

| Operating System | Python | Main Dependencies | Validation |
| --- | --- | --- | --- |
| Windows | 3.13 | pandas 2.3, scikit-learn 1.7, Anaconda Jupyter | Local-cache execution and online refresh both passed. |
| macOS | 3.14 | pandas 3.1, scikit-learn 1.9 | Development environment execution passed. |

Supported dependency ranges are specified in [requirements.txt](requirements.txt). Testing and Notebook execution dependencies are listed in [requirements-dev.txt](requirements-dev.txt).

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Lynn-Alice/ai-research-analysis.git
cd ai-research-analysis
```

Alternatively, download the ZIP archive from the GitHub repository page and extract it locally.

### 2. Install Dependencies

Using pip:

```bash
python -m pip install -r requirements.txt
```

You can also create an environment with Anaconda and open the project in Jupyter.

### 3. Launch Jupyter Notebook

```bash
jupyter notebook
```

Open `main.ipynb` in the project root directory and execute the cells in order.

### 4. Choose a Data Mode

In the first code cell of `main.ipynb`:

- **`LIVE_REFRESH = False` (default):** Does not access the network and uses the local cache included in the repository, making offline reproduction possible.
- **`LIVE_REFRESH = True`:** Connects to the arXiv API to refresh current-year statistics and attempt incremental cache updates. If the online request fails, the workflow falls back to the local cache.
- **`DEMO_FAST_FAIL = True`:** Shortens the waiting time during demonstrations. If the online request fails, the workflow switches to the cache as quickly as possible.

The time required for the first online refresh depends on network conditions and the response time of the arXiv API.

## Project Structure

```text
ai-research-analysis/
├── main.ipynb                  # Main workflow and research documentation
├── draft_experiments.ipynb     # Experimental drafts
├── config.py                   # Paths, categories, and request parameters
├── requirements.txt            # Python runtime dependencies
├── requirements-dev.txt        # Testing and Notebook execution dependencies
├── scripts/
│   ├── refresh.py              # Scheduled refresh of statistics, figures, and README
│   ├── regenerate_figures.py   # Regenerates all figures using cached data only
│   └── update_samples.py       # Supplements classification samples by primary category
├── data/
│   ├── raw/                    # Raw collected samples
│   └── cache/                  # Statistics, classification, and incremental-update caches
├── mapping/
│   └── category_map.csv        # Mapping between category codes and research-area names
├── src/
│   ├── fetcher.py              # Extraction, pagination, rate limiting, retries, and incremental updates
│   ├── cleaner.py              # Data cleaning
│   ├── classifier.py           # Text classification and model evaluation
│   ├── analyzer.py             # Statistical analysis
│   └── visualizer.py           # Figure generation
├── tests/                      # Automated tests
└── outputs/
    └── figures/                # Exported analysis figures
```

## Data Files

| File | Description |
| --- | --- |
| `data/cache/counts.csv` | Annual paper counts by arXiv category, including retrieval dates. |
| `data/cache/samples.csv` | Paper titles, abstracts, and labels used by the classification model. |
| `data/cache/history.csv` | `cs.CL` paper cache used for incremental updates. |
| `data/cache/refresh_state.json` | Timestamp and data state from the most recent successful automatic refresh. |
| `data/raw/` | Raw collected samples used to demonstrate data cleaning. |
| `mapping/category_map.csv` | Mapping between arXiv category codes and Chinese research-area names. |
| `outputs/figures/` | Trend charts, correlation heatmap, and confusion matrix. |

## Limitations and Notes

1. **Limited data coverage:** The project examines selected arXiv categories. It does not represent all AI research outputs and excludes papers that are not published on arXiv.
2. **Categories are not complete research topics:** Primary arXiv categories are used as classification labels, but a paper may cover multiple research areas.
3. **Sample selection affects model performance:** Classification samples are balanced by research area and selected by year. They should not be interpreted as the actual proportions of research areas in the full paper population.
4. **Current-year data is incomplete:** Current-year statistics change over time. Trend charts show provisional data, while correlation analysis uses completed calendar years only. Cached data may differ from the results of a live refresh.
5. **Category definitions may change:** Historical statistics for `stat.ML` show a significant change in statistical definition, so it is excluded from comparisons with other research areas.
6. **Correlation does not imply causation:** Correlations between annual category shares are exploratory indicators only.
7. **Model results have limited applicability:** Leave-one-year-out validation evaluates cross-year generalization, but it does not guarantee that the model will perform equally well on future papers or data from other sources.

## Project Summary

**AI Research Analysis** explores research trends across selected artificial-intelligence-related categories on arXiv. It collects public paper metadata through the official arXiv API, cleans and caches the data, analyzes annual publication counts and category shares, and experiments with TF-IDF-based text classification. The repository includes a reproducible Jupyter Notebook workflow, local datasets, analysis modules, and generated figures.

The results are descriptive and exploratory. They are subject to category definitions, sampling choices, incomplete current-year data, and the limitations of metadata-based analysis.

## Authorship and Licensing

This project uses a layered licensing model: **software source code is licensed under GNU GPL-3.0-only; project documentation and original figures are licensed under CC BY-SA 4.0.** These licenses apply to the specific file groups described below. The root-level `LICENSE` file should not be interpreted as applying to every file in the repository.

### Software Source Code — GNU GPL-3.0-only

The license applies to:

- Python source code: `config.py` and `.py` files under `src/` and `scripts/`.
- `.github/workflows/*.yml`: project automation workflows.
- `main.ipynb` and `draft_experiments.ipynb`: executable research Notebooks. Code and original explanatory text written by the project author are licensed under GPL-3.0-only. Descriptive metadata from arXiv included in saved Notebook outputs, such as paper titles, abstracts, authors, identifiers, and categories, remains under CC0 1.0 and is not relicensed as GPL merely because it is embedded in a Notebook. Other third-party content remains subject to its respective license.
- `requirements.txt`: project dependency list.

The complete license text is available in [LICENSE](LICENSE).

This project uses version 3 of the GPL, with the SPDX identifier `GPL-3.0-only`. It does not include the "or later versions" clause. GPL permits commercial use. When distributing a program covered by the GPL or a modified version of it, distributors must comply with the license requirements, including retaining notices, providing the corresponding source code, and applying the same licensing conditions.

### Project Documentation and Original Figures — CC BY-SA 4.0

The license applies to:

- This README and project documentation and citation files such as `CITATION.cff`.
- The project-authored category-name mapping in `mapping/category_map.csv`.
- Original figures generated by this project under `outputs/figures/`, including the original visual expression of trend charts, correlation heatmaps, and confusion matrices.

The complete license text is available in [LICENSE-CC-BY-SA-4.0](LICENSE-CC-BY-SA-4.0).

This license permits commercial sharing and adaptation. Reuse requires appropriate attribution, a link to the license, and an indication of whether changes were made. Adapted works must be distributed under the same or a compatible BY-SA license.

Suggested attribution for figures:

> AI Research Analysis, by Lynn-Alice, source: [project repository](https://github.com/Lynn-Alice/ai-research-analysis), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes, if any, should be indicated.

### Third-Party Data and External Materials

Raw data, cached data, and samples under `data/` do not automatically become original works licensed under this project's GPL or CC BY-SA declarations:

- Descriptive arXiv paper metadata, including titles, abstracts, authors, identifiers, and categories, is made available under **CC0 1.0** according to the arXiv API terms of use. This metadata is not relicensed by the project.
- Full paper texts, PDFs, figures within papers, code, datasets, and externally linked materials remain subject to the licenses and terms specified by their respective authors, rights holders, or sources.
- Third-party dependencies and their bundled resources remain subject to their respective licenses.

Use of the arXiv API must also comply with the [arXiv API Terms of Use](https://info.arxiv.org/help/api/tou.html). The license for the project's original figures covers only the visual expression that the author has the right to license; it does not alter the rights status of underlying third-party materials.
