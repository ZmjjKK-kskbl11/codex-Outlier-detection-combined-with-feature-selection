# TASK_REQUIREMENTS.md

## 0. 当前最新要求，最高优先级

本文件是项目唯一主文档。若后续任何内容与本节冲突，一律以本节为准。

1. 原始 CSV 数据只从 `F:\机器学习-codex\原始数据` 读取。
2. 处理结果只输出到工作区根目录下：
   - `F:\机器学习-codex\数据预处理`
   - `F:\机器学习-codex\特征筛选`
3. 原始 CSV 文件只读，严禁覆盖、改写或就地清洗。
4. 时间列仍按每个 CSV 文件第一列解析，并统一命名为 `time`。
5. 时间列不参与同名数据列舍弃逻辑。
6. 除时间列和来源追踪列外，只处理跨文件同名数据列。
7. 只要多个文件中出现相同真实测点列名，就视为同名数据列。
8. 同名数据列只保留一列，保留有效时间覆盖范围最长的一列。
9. 若时间覆盖范围相同，保留非空值数量更多的一列。
10. 若仍相同，保留先读取到的一列。
11. 被舍弃的同名列不得进入 `merged_raw_data.csv`、`cleaned_data_30s.csv` 或后续特征筛选。
12. 未重复列保持原始列名和数据，不做额外改名或合并。
13. 本批 CSV 数据默认都是数值型 DCS 测点，不做复杂离散类型分类。
14. 异常值处理按数值型测点执行：适合全局 3σ 的列使用全局 3σ；不适合全局 3σ 的列使用稳健方法，例如 rolling median + MAD、IQR 或滚动 3σ。
15. 风门开度、阀门开度、挡板开度等整数阶梯变化变量，不能把正常阶跃变化误判为异常，优先使用物理范围和稳健方法处理。
16. 特征筛选分别评估 NOx 量和省煤器出口烟温，再计算综合评分。
17. 特征评分中失败的方法只记录失败原因，不参与平均，不能按 0 分参与综合分。

## 1. 项目背景与目标

本项目用于燃煤锅炉燃烧优化机器学习建模前的数据整合、数据预处理和特征筛选。

研究目标是利用电厂 DCS 运行数据，筛选出与以下两个输出目标关系较大的输入变量：

1. NOx 量；
2. 省煤器出口烟温。

后续这些特征将用于 NOx 量预测、省煤器出口烟温预测和燃烧优化建模。

目标变量必须由用户在程序运行时手动指定真实列名。程序不能根据文件夹名、CSV 文件名、相似列名或关键词自动猜测目标变量。

## 2. 原始数据特点

1. 原始数据位于 `F:\机器学习-codex\原始数据`。
2. 根目录下包含多个 `.csv` 文件，也可能包含多层子文件夹。
3. 每个 CSV 文件第一列是时间列。
4. 每个 CSV 文件第二列及之后是数据测点列。
5. 原始采样间隔约为 30 秒。
6. 不同 CSV 文件的时间范围可能不一致，也可能存在交叉。
7. 不同文件夹或不同 CSV 中可能出现相同真实测点列名。
8. 文件夹名称、CSV 文件名称和真实数据列名不一定对应。
9. 数据整合阶段取时间并集，不取所有文件时间交集。
10. 没有对应数据的位置保留为 `NaN`，后续再进行异常值处理和缺失值填充。

## 3. 数据读取与输出目录

代码开头应保留关键配置，方便用户修改：

```python
WORKSPACE_DIR = Path(__file__).resolve().parent
ROOT_DIR = r"F:\机器学习-codex\原始数据"

PREPROCESS_DIR_NAME = "数据预处理"
FEATURE_DIR_NAME = "特征筛选"

TIME_COLUMN_MODE = "first_column"
TIME_COL = "time"

USE_RESAMPLING = False
RESAMPLE_RULE = "30s"

MISSING_RATE_THRESHOLD = 0.4
LOW_VARIANCE_THRESHOLD = 1e-8
CORR_THRESHOLD = 0.95

MAX_INTERPOLATE_GAP = 10

TOP_K_NOX = 50
TOP_K_ECONOMIZER_TEMP = 50
TOP_K_FINAL = 80

RANDOM_STATE = 42

ENABLE_LAG_FEATURES = False
LAG_STEPS = [2, 4, 10, 20, 30, 60]
```

要求：

1. `ROOT_DIR` 只用于读取原始 CSV。
2. 数据预处理结果保存到 `WORKSPACE_DIR / "数据预处理"`。
3. 特征筛选结果保存到 `WORKSPACE_DIR / "特征筛选"`。
4. 不要把输出文件夹放到 `ROOT_DIR` 内部。
5. 默认不重采样，保持原始约 30 秒时间尺度。
6. 只有当 `USE_RESAMPLING = True` 时，才允许按 `RESAMPLE_RULE` 重采样。

## 4. 重复列处理规则

本项目当前只处理除时间列和来源追踪列以外的数据列重复。

处理流程：

1. 读取每个 CSV 后，将第一列统一解析为 `time`。
2. 扫描所有数据列真实列名。
3. 对跨文件同名列计算每个来源的有效时间覆盖范围。
4. 有效时间覆盖范围定义为该列非空数据对应时间的 `max(time) - min(time)`。
5. 同名列只保留一个来源。
6. 保留优先级为：时间覆盖范围最长、非空值数量最多、先读取到。
7. 其余同名列直接舍弃。
8. 未重复列不改名、不合并、不额外处理。
9. 合并后的数据按 `time` 外连接为宽表。

必须输出 `duplicate_column_report.csv`，至少包含：

```text
column_name
occurrence_count
kept_source_file
kept_start_time
kept_end_time
kept_time_span_seconds
kept_non_null_count
dropped_source_files
handling_method
```

## 5. 异常值与缺失值处理规则

本批数据默认按数值型 DCS 测点处理。

异常值处理：

1. 对可安全数值化的普通测点，判断是否适合全局 3σ。
2. 适合全局 3σ 的列使用全局 3σ 识别异常值。
3. 不适合全局 3σ 的列使用稳健方法，例如 rolling median + MAD、IQR 或滚动 3σ。
4. 风门开度、阀门开度、挡板开度等阶梯变化变量，优先按物理范围和稳健方法处理，避免误判正常阶跃。
5. 异常值替换为 `NaN`，不删除整行，不删除原始 CSV 中的任何数据。

缺失值处理：

1. 数值型测点可使用有限长度线性插值。
2. 插值必须限制连续缺失长度，默认使用 `MAX_INTERPOLATE_GAP`。
3. 长时间连续缺失不要强行补齐。
4. 缺失处理前后数量必须写入报告。

## 6. 特征筛选规则

数据预处理完成后，再进行特征筛选。

输入特征不能包括：

1. 手动指定的 NOx 目标列；
2. 手动指定的省煤器出口烟温目标列；
3. `time`；
4. `source_file`；
5. `source_folder`；
6. 明显目标泄漏变量；
7. 缺失率过高变量；
8. 方差过低变量；
9. 高度重复或高度相关冗余变量。

必须分别分析每个输入变量与两个目标的关系：

1. NOx 量；
2. 省煤器出口烟温。

特征重要性方法包括：

1. 互信息；
2. 随机森林特征重要性。

评分要求：

1. 每个方法单独记录是否成功。
2. 失败方法只记录失败原因，不参与平均。
3. 不能把失败方法按 0 分参与 `score_NOx` 或 `score_economizer_exit_flue_gas_temperature` 计算。
4. 如果某个目标下所有评分方法都失败，该目标分数可以写为 0，但报告必须明确说明“无可用评分方法”。
5. 综合评分仍为：

```text
final_score = 0.5 * score_NOx + 0.5 * score_economizer_exit_flue_gas_temperature
```

最终特征集合取：

```text
NOx 重要特征 ∪ 省煤器出口烟温重要特征 ∪ 综合评分重要特征
```

## 7. 输出文件清单

### 7.1 数据预处理输出

输出目录：

```text
F:\机器学习-codex\数据预处理
```

必须输出：

```text
all_columns_inventory.csv
merged_raw_data.csv
cleaned_data_30s.csv
column_type_report.csv
duplicate_column_report.csv
outlier_report.csv
missing_value_report.csv
preprocessing_report.md
```

`preprocessing_report.md` 至少说明：

1. 读取了多少 CSV 文件；
2. 哪些文件读取失败；
3. 手动指定的两个目标列名；
4. 合并前后数据规模；
5. 发现了多少跨文件同名重复列；
6. 重复列保留了哪些来源、舍弃了哪些来源；
7. 是否保持 30 秒数据；
8. 每列异常值处理方法；
9. 每列缺失值处理方法；
10. 疑似泄漏变量记录。

### 7.2 特征筛选输出

输出目录：

```text
F:\机器学习-codex\特征筛选
```

必须输出：

```text
feature_scores.csv
selected_features.txt
top_features_for_NOx.csv
top_features_for_economizer_exit_flue_gas_temp.csv
feature_selection_report.md
```

`feature_scores.csv` 至少包含：

```text
feature
mi_NOx
mi_NOx_norm
rf_NOx
rf_NOx_norm
score_NOx
mi_economizer_exit_flue_gas_temp
mi_economizer_exit_flue_gas_temp_norm
rf_economizer_exit_flue_gas_temp
rf_economizer_exit_flue_gas_temp_norm
score_economizer_exit_flue_gas_temp
score_economizer_exit_flue_gas_temperature
final_score
selected
```

## 8. 强制约束

1. 不要根据文件夹名称或 CSV 文件名自动猜测目标变量。
2. 目标变量必须由用户手动输入。
3. 如果用户输入的目标列不存在，必须重新提示输入。
4. 不要修改、覆盖或删除原始 CSV。
5. 不要把输出目录放到 `F:\机器学习-codex\原始数据` 内部。
6. 只处理跨文件同名数据列。
7. 同名数据列按时间覆盖范围保留一列。
8. 不要把失败的特征评分方法按 0 分参与平均。
9. 不要在报告中编造处理结果，所有数量必须来自实际代码统计。
10. 如果某一步无法执行，必须在报告中记录原因。

## 9. 时间延迟说明

锅炉燃烧过程存在明显时间延迟。

当前特征筛选先按同一时间对齐进行基础筛选。后续动态预测可进一步构造滞后特征，例如：

```text
X(t-1min)
X(t-5min)
X(t-10min)
```

用于预测：

```text
NOx(t)
省煤器出口烟温(t)
```

代码可以保留滞后特征参数，但默认关闭。
