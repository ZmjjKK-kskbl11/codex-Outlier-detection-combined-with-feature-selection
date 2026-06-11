# 数据预处理报告

## 目标变量
- NOx 量目标列名：DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b)
- 省煤器出口烟温目标列名：省煤器出口管道温度

## 处理前后行列数
| step | before_rows | before_cols | after_rows | after_cols | note |
| --- | --- | --- | --- | --- | --- |
| 读取并合并所有有效 CSV | 6773802 | 0 | 163215 | 64 | 按 time 排序并保留不同文件的列并集 |
| 跨文件同名数据列处理 | 163215 | 64 | 163215 | 64 | 同名数据列只保留有效时间跨度最长的一列 |
| 保持原始约 30 秒时间尺度 | 163215 | 64 | 163215 | 64 | USE_RESAMPLING=False，未重采样、未隔行抽取 |
| 处理异常值 | 163215 | 64 | 163215 | 64 | 异常点替换为 NaN，不删除整行或整列 |
| 填充缺失值 | 163215 | 64 | 163215 | 64 | 只对内部短缺口采用有限长度插值；所有列禁止开头和结尾外推 |

## CSV 读取情况
- 发现 CSV 文件数：42
- 成功读取 CSV 文件数：42
- 读取失败 CSV 文件数：0
### 读取失败文件
- 无

### 时间列解析失败或跳过文件
- 无


## 重复数据处理
- 重复列数量：20
- 重复列处理方式：只处理跨文件同名数据列，保留有效时间跨度最长的一列；若相同则按非空值数量和读取顺序决定。
- 未重复的列保持原列名和原数据，不做额外合并。
### 重复列保留和舍弃来源
| column_name | occurrence_count | kept_source_file | kept_source_folder | kept_start_time | kept_end_time | kept_time_span_seconds | kept_non_null_count | dropped_source_files | handling_method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DCS4_主给水流量1(三选后)(dcs4_fwflow-sel) | 2 | F:\机器学习-codex\原始数据\给水流量\给水流量.csv | F:\机器学习-codex\原始数据\给水流量 | 2025-05-25 16:07:00 | 2025-07-20 16:07:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\给水流量\给水流量温度压力.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bc-dmd) | 3 | F:\机器学习-codex\原始数据\风门开度\1.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:53:00 | 2025-07-20 15:53:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\BC.csv;F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_b-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\1.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:53:00 | 2025-07-20 15:53:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-abb-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\1.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:53:00 | 2025-07-20 15:53:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\ABB-AAA 5点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\BCC.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:52:00 | 2025-07-20 15:52:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_c-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\C.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:52:00 | 2025-07-20 15:52:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cd-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\CD.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:51:00 | 2025-07-20 15:51:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cdd-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\CDD.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:50:00 | 2025-07-20 15:50:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\coofa B.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:43:00 | 2025-07-20 15:43:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-a-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\coofaA.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:45:00 | 2025-07-20 15:45:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_d-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\D.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:50:00 | 2025-07-20 15:50:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\DE.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:49:00 | 2025-07-20 15:49:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\DEE.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:49:00 | 2025-07-20 15:49:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_e-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\E.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:48:00 | 2025-07-20 15:48:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\EF.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:47:00 | 2025-07-20 15:47:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\EFF.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:46:00 | 2025-07-20 15:46:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_f-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\F_30s.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:46:00 | 2025-07-20 15:46:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-a-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\SOFA A.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:42:00 | 2025-07-20 15:42:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-b-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\SOFA B.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:41:00 | 2025-07-20 15:41:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-c-dmd) | 2 | F:\机器学习-codex\原始数据\风门开度\SOFA C.csv | F:\机器学习-codex\原始数据\风门开度 | 2025-05-25 15:39:00 | 2025-07-20 15:39:00 | 4838400.0 | 161281 | F:\机器学习-codex\原始数据\风门开度\SOFA E至 B 20点数据.csv | 列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃 |

## 时间范围处理
- 数据整合阶段按 time 取时间并集，不取所有文件时间交集。
- 没有对应数据的位置保留为 NaN，后续再进行异常值和缺失值处理。
- 是否保持 30 秒数据：是，未重采样

## 变量类型数量
- continuous: 34
- valve_opening: 25
- metadata: 3
- target: 2


## 异常值处理
- 只有来源文件夹名为 风门开度 的列使用 0-100 百分比开度物理范围规则。
### 使用全局 3σ 的变量
- DCS4_@OvationControlBuilder@(dcs4_safa4)
- DCS4_@OvationControlBuilder@(dcs4_safa3)
- DCS4_@OvationControlBuilder@(dcs4_safb4)
- DCS4_@OvationControlBuilder@(dcs4_safb3)
- DCS4_主蒸汽压力(3选)(dcs4_msp)
- DCS4_主蒸汽流量(dcs4_mainstmflow)
- DCS4_末级过热器温度平均值(dcs4_msttem-avg)
- DCS4_总风量(dcs4_taf)
- DCS4_发电机功率(3选)(dcs4_mw)
- DCS4_#1反应器出口CO(dcs4_40hco01cq101)
- DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv)
- 省煤器出口管道温度
- DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel)
- DCS4_磨ANDE端入口一次风温(2选(dcs4_40hfe13ct603-sel)
- DCS4_磨A总风量(dcs4_mataf)
- DCS4_磨C总风量(dcs4_mctaf)
- DCS4_磨E总风量(dcs4_metaf)
- DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel)
- DCS4_磨ENDE端入口一次风温(2选(dcs4_40hfe53ct603-sel)
- DCS4_磨F总风量(dcs4_mftaf)
- DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel)
- DCS4_磨FNDE端入口一次风温(2选(dcs4_40hfe63ct603-sel)
- DCS4_主给水流量1(三选后)(dcs4_fwflow-sel)
- DCS4_给水泵出口流量(dcs4_fwflow2)
- DCS4_给水温度(3选)(dcs4_mfwt)
- DCS4_主给水电动门出口压力(dcs4_40lab70cp102)
- DCS4_@OvationControlBuilder@(dcs4_tcf-act)

### 未使用全局 3σ 的变量
- DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b)
- DCS4_磨B总风量(dcs4_mbtaf)
- DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel)
- DCS4_磨BNDE端入口一次风温(2选(dcs4_40hfe23ct603-sel)
- DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel)
- DCS4_磨CNDE端入口一次风温(2选(dcs4_40hfe33ct603-sel)
- DCS4_磨D总风量(dcs4_mdtaf)
- DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel)
- DCS4_磨DNDE端入口一次风温(2选(dcs4_40hfe43ct603-sel)
- DCS4_@OvationControlBuilder@(dcs4_aux-bc-dmd)
- DCS4_@OvationControlBuilder@(dcs4_b-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-abb-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-ab-dmd)
- DCS4_@OvationControlBuilder@(dcs4_a-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-aaa-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd)
- DCS4_@OvationControlBuilder@(dcs4_c-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-cd-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-cdd-dmd)
- DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd)
- DCS4_@OvationControlBuilder@(dcs4_ccofa-a-dmd)
- DCS4_@OvationControlBuilder@(dcs4_d-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd)
- DCS4_@OvationControlBuilder@(dcs4_e-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd)
- DCS4_@OvationControlBuilder@(dcs4_f-dmd)
- DCS4_@OvationControlBuilder@(dcs4_sofa-a-dmd)
- DCS4_@OvationControlBuilder@(dcs4_sofa-b-dmd)
- DCS4_@OvationControlBuilder@(dcs4_sofa-c-dmd)
- DCS4_@OvationControlBuilder@(dcs4_sofa-e-dmd)
- DCS4_@OvationControlBuilder@(dcs4_sofa-d-dmd)

### 每列异常值处理方法
| column_name | column_type | outlier_method | outlier_count | outlier_ratio |
| --- | --- | --- | --- | --- |
| DCS4_@OvationControlBuilder@(dcs4_safa4) | continuous | global_3sigma | 241 | 0.001476579971203627 |
| DCS4_@OvationControlBuilder@(dcs4_safa3) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_safb4) | continuous | global_3sigma | 231 | 0.0014153110927304475 |
| DCS4_@OvationControlBuilder@(dcs4_safb3) | continuous | global_3sigma | 3 | 1.8380663541953866e-05 |
| DCS4_主蒸汽压力(3选)(dcs4_msp) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_主蒸汽流量(dcs4_mainstmflow) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_末级过热器温度平均值(dcs4_msttem-avg) | continuous | global_3sigma | 1889 | 0.011573691143583616 |
| DCS4_总风量(dcs4_taf) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_发电机功率(3选)(dcs4_mw) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_#1反应器出口CO(dcs4_40hco01cq101) | continuous | global_3sigma | 669 | 0.004098887969855712 |
| DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b) | target | rolling_median_mad | 7767 | 0.047587537910118556 |
| DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv) | continuous | global_3sigma | 4 | 2.450755138927182e-05 |
| 省煤器出口管道温度 | target | global_3sigma | 240 | 0.001470453083356309 |
| DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨ANDE端入口一次风温(2选(dcs4_40hfe13ct603-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨A总风量(dcs4_mataf) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨B总风量(dcs4_mbtaf) | continuous | rolling_median_mad | 2474 | 0.01515792053426462 |
| DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel) | continuous | rolling_median_mad | 5994 | 0.03672456575682382 |
| DCS4_磨BNDE端入口一次风温(2选(dcs4_40hfe23ct603-sel) | continuous | rolling_median_mad | 5290 | 0.03241123671231198 |
| DCS4_磨C总风量(dcs4_mctaf) | continuous | global_3sigma | 1989 | 0.012186379928315413 |
| DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel) | continuous | rolling_median_mad | 5083 | 0.031142970927917166 |
| DCS4_磨CNDE端入口一次风温(2选(dcs4_40hfe33ct603-sel) | continuous | rolling_median_mad | 4301 | 0.026351744631314525 |
| DCS4_磨D总风量(dcs4_mdtaf) | continuous | rolling_median_mad | 3194 | 0.019569279784333548 |
| DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel) | continuous | rolling_median_mad | 3791 | 0.023227031829182367 |
| DCS4_磨DNDE端入口一次风温(2选(dcs4_40hfe43ct603-sel) | continuous | rolling_median_mad | 3940 | 0.024139938118432742 |
| DCS4_磨E总风量(dcs4_metaf) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨ENDE端入口一次风温(2选(dcs4_40hfe53ct603-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨F总风量(dcs4_mftaf) | continuous | global_3sigma | 11 | 6.73957663204975e-05 |
| DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_磨FNDE端入口一次风温(2选(dcs4_40hfe63ct603-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_主给水流量1(三选后)(dcs4_fwflow-sel) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_给水泵出口流量(dcs4_fwflow2) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_给水温度(3选)(dcs4_mfwt) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_主给水电动门出口压力(dcs4_40lab70cp102) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_tcf-act) | continuous | global_3sigma | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bc-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_b-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-abb-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-ab-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_a-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-aaa-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_c-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cd-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cdd-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-a-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_d-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_e-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_f-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-a-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-b-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-c-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-e-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-d-dmd) | valve_opening | 风门开度_physical_range_0_100 | 0 | 0.0 |

## 缺失值处理
- 数值型测点、风门开度百分比列和目标变量：只对前后都有真实值夹住的内部短缺口做有限长度线性插值。
- 疑似泄漏风险列：能安全数值化时只做内部短缺口插值，否则不强制填充。
- 所有列都禁止开头和结尾外推；连续缺失长度超过阈值的整段缺口不补齐。
- 无法安全数值化的列：不做强制填充，后续特征筛选阶段再判断是否可用。
### 每列缺失值处理方法
| column_name | missing_before | missing_after | fill_method |
| --- | --- | --- | --- |
| DCS4_@OvationControlBuilder@(dcs4_safa4) | 2175 | 1958 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_safa3) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_safb4) | 2165 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_safb3) | 1937 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_主蒸汽压力(3选)(dcs4_msp) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_主蒸汽流量(dcs4_mainstmflow) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_末级过热器温度平均值(dcs4_msttem-avg) | 3823 | 3495 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_总风量(dcs4_taf) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_发电机功率(3选)(dcs4_mw) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_#1反应器出口CO(dcs4_40hco01cq101) | 2603 | 2511 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b) | 9701 | 3553 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv) | 1938 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| 省煤器出口管道温度 | 2174 | 2156 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨ANDE端入口一次风温(2选(dcs4_40hfe13ct603-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨A总风量(dcs4_mataf) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨B总风量(dcs4_mbtaf) | 4408 | 1949 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel) | 7928 | 2485 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨BNDE端入口一次风温(2选(dcs4_40hfe23ct603-sel) | 7224 | 2287 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨C总风量(dcs4_mctaf) | 3923 | 3923 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel) | 7017 | 2478 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨CNDE端入口一次风温(2选(dcs4_40hfe33ct603-sel) | 6235 | 2304 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨D总风量(dcs4_mdtaf) | 5128 | 1991 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel) | 5725 | 2216 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨DNDE端入口一次风温(2选(dcs4_40hfe43ct603-sel) | 5874 | 2119 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨E总风量(dcs4_metaf) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨ENDE端入口一次风温(2选(dcs4_40hfe53ct603-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨F总风量(dcs4_mftaf) | 1945 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_磨FNDE端入口一次风温(2选(dcs4_40hfe63ct603-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_主给水流量1(三选后)(dcs4_fwflow-sel) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_给水泵出口流量(dcs4_fwflow2) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_给水温度(3选)(dcs4_mfwt) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_主给水电动门出口压力(dcs4_40lab70cp102) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_tcf-act) | 1934 | 1934 | linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bc-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_b-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-abb-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-ab-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_a-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-aaa-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_c-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cd-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-cdd-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-a-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_d-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_e-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_f-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-a-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-b-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-c-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-e-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-d-dmd) | 1934 | 1934 | 风门开度_percent_linear_interpolate_inside_only_no_edge_extrapolation_max_gap_10 |

## 缺失填充边界校验
- 校验列数：61
- 出现开头或结尾越界填充的列数：0
### 越界填充明细
无越界填充

## 质量较差变量
- 无


## 疑似数据泄漏变量
- 无


## unknown 类型变量处理说明
- 所有 unknown 变量会在特征筛选阶段单独记录保留或排除原因。
- unknown 不会被默认全部排除；只有能安全转换为数值型且不是非过程变量时才可进入候选特征。

## 时间延迟说明
当前特征筛选基于同一时间戳对齐，后续动态预测可进一步构造滞后特征，例如 X(t-1min)、X(t-5min)、X(t-10min) 对应 NOx(t) 或省煤器出口烟温(t)。
