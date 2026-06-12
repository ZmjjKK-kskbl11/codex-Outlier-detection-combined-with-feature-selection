# 延迟时间分析报告

## 执行状态

本次未进行 MIC 延迟时间计算。

原因：缺少严格 MIC 依赖 minepy，已停止计算。 导入失败原因：No module named 'minepy'

- cleaned_data_30s.csv 表头列数：64

## 配置

- 输入文件：`F:\机器学习-codex\数据预处理\cleaned_data_30s.csv`
- 输出目录：`F:\机器学习-codex\延迟时间分析的文件夹`
- NOx 目标列：`DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b)`
- 时间列：`time`
- 延迟搜索范围：0-10 min
- 采样间隔：30 s
- 缺失值策略：逐对删除，不再次插值
- 最小有效样本数阈值：200

## 依赖说明

本项目要求严格使用 `minepy` 计算最大信息系数（MIC）。
如果缺少该依赖，请先安装 `minepy` 后重新运行本脚本。
