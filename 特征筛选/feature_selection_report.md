# 特征筛选报告

## 处理前后行列数
| step | before_rows | before_cols | after_rows | after_cols | note |
| --- | --- | --- | --- | --- | --- |
| 基础过滤：排除目标、来源、泄漏、累计、非过程、高缺失、低方差变量 | 163215 | 59 | 163215 | 57 | unknown 类型按安全数值化和非过程变量规则单独记录 |
| 基础过滤：删除值完全相同的重复列 | 163215 | 57 | 163215 | 57 | 删除 0 列 |
| 基础过滤：删除高度相关冗余列 | 163215 | 57 | 163215 | 40 | 删除 17 列 |
| 特征筛选输入：使用 cleaned_data_30s.csv | 163215 | 64 | 163215 | 40 | 特征筛选以清洗后的 30 秒数据为主要输入 |
| 最终模型输入特征集合 | 163215 | 40 | 163215 | 40 | selected_features.txt 仅包含最终模型输入特征列名 |

## 基础过滤概览
- 初始输入变量数量：59
- 基础过滤后候选变量数量：40
- 最终保留变量数量：40

## 删除变量及原因
| feature | reason |
| --- | --- |
| DCS4_@OvationControlBuilder@(dcs4_sofa-e-dmd) | 常量列或有效唯一值不足 |
| DCS4_@OvationControlBuilder@(dcs4_sofa-d-dmd) | 常量列或有效唯一值不足 |
| DCS4_主蒸汽流量(dcs4_mainstmflow) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_总风量(dcs4_taf) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_发电机功率(3选)(dcs4_mw) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨ANDE端入口一次风温(2选(dcs4_40hfe13ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨BNDE端入口一次风温(2选(dcs4_40hfe23ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨CNDE端入口一次风温(2选(dcs4_40hfe33ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨DNDE端入口一次风温(2选(dcs4_40hfe43ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨ENDE端入口一次风温(2选(dcs4_40hfe53ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_磨FNDE端入口一次风温(2选(dcs4_40hfe63ct603-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_主给水流量1(三选后)(dcs4_fwflow-sel) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_给水泵出口流量(dcs4_fwflow2) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_给水温度(3选)(dcs4_mfwt) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_主给水电动门出口压力(dcs4_40lab70cp102) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_@OvationControlBuilder@(dcs4_tcf-act) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_@OvationControlBuilder@(dcs4_ccofa-a-dmd) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_@OvationControlBuilder@(dcs4_e-dmd) | 与其他输入变量高度相关超过阈值 0.95 |
| DCS4_@OvationControlBuilder@(dcs4_f-dmd) | 与其他输入变量高度相关超过阈值 0.95 |

## unknown 类型变量保留或排除原因
无 unknown 变量记录

## 方法执行状态记录
- NOx: 互信息计算成功
- NOx: 随机森林特征重要性计算成功
- economizer_exit_flue_gas_temp: 互信息计算成功
- economizer_exit_flue_gas_temp: 随机森林特征重要性计算成功


## 对 NOx 量最重要的前 20 个变量
- DCS4_主蒸汽压力(3选)(dcs4_msp): 0.303374
- DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel): 0.644334
- DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel): 0.560683
- DCS4_#1反应器出口CO(dcs4_40hco01cq101): 0.731849
- DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel): 0.434672
- DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel): 0.405723
- DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel): 0.443451
- DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel): 0.417798
- DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv): 0.406033
- DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd): 0.217967
- DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd): 0.216672
- DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd): 0.172418
- DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd): 0.170356
- DCS4_@OvationControlBuilder@(dcs4_c-dmd): 0.233102
- DCS4_磨B总风量(dcs4_mbtaf): 0.358601
- DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd): 0.235152
- DCS4_磨E总风量(dcs4_metaf): 0.210886
- DCS4_@OvationControlBuilder@(dcs4_safb3): 0.195577
- DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd): 0.168152
- DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd): 0.172623


## 对省煤器出口烟温最重要的前 20 个变量
- DCS4_主蒸汽压力(3选)(dcs4_msp): 0.928818
- DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel): 0.481293
- DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel): 0.508486
- DCS4_#1反应器出口CO(dcs4_40hco01cq101): 0.235327
- DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel): 0.357328
- DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel): 0.34125
- DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel): 0.268304
- DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel): 0.277076
- DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv): 0.266917
- DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd): 0.3294
- DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd): 0.297915
- DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd): 0.314837
- DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd): 0.296956
- DCS4_@OvationControlBuilder@(dcs4_c-dmd): 0.216504
- DCS4_磨B总风量(dcs4_mbtaf): 0.0894079
- DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd): 0.203768
- DCS4_磨E总风量(dcs4_metaf): 0.222484
- DCS4_@OvationControlBuilder@(dcs4_safb3): 0.217817
- DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd): 0.234656
- DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd): 0.227939


## 综合评分最高的前 30 个变量
- DCS4_主蒸汽压力(3选)(dcs4_msp): 0.616096
- DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel): 0.562813
- DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel): 0.534584
- DCS4_#1反应器出口CO(dcs4_40hco01cq101): 0.483588
- DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel): 0.396
- DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel): 0.373487
- DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel): 0.355877
- DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel): 0.347437
- DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv): 0.336475
- DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd): 0.273683
- DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd): 0.257293
- DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd): 0.243627
- DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd): 0.233656
- DCS4_@OvationControlBuilder@(dcs4_c-dmd): 0.224803
- DCS4_磨B总风量(dcs4_mbtaf): 0.224004
- DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd): 0.21946
- DCS4_磨E总风量(dcs4_metaf): 0.216685
- DCS4_@OvationControlBuilder@(dcs4_safb3): 0.206697
- DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd): 0.201404
- DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd): 0.200281
- DCS4_@OvationControlBuilder@(dcs4_d-dmd): 0.191678
- DCS4_@OvationControlBuilder@(dcs4_aux-cdd-dmd): 0.187991
- DCS4_@OvationControlBuilder@(dcs4_safa3): 0.183328
- DCS4_@OvationControlBuilder@(dcs4_a-dmd): 0.181677
- DCS4_@OvationControlBuilder@(dcs4_aux-ab-dmd): 0.178724
- DCS4_磨A总风量(dcs4_mataf): 0.171499
- DCS4_@OvationControlBuilder@(dcs4_aux-cd-dmd): 0.168531
- DCS4_@OvationControlBuilder@(dcs4_aux-aaa-dmd): 0.164206
- DCS4_@OvationControlBuilder@(dcs4_safa4): 0.154886
- DCS4_@OvationControlBuilder@(dcs4_aux-abb-dmd): 0.146039


## 可能的关键燃烧优化变量
- DCS4_主蒸汽压力(3选)(dcs4_msp)
- DCS4_磨FDE端入口一次风温(2选)(dcs4_40hfe63ct601-sel)
- DCS4_磨EDE端入口一次风温(2选)(dcs4_40hfe53ct601-sel)
- DCS4_#1反应器出口CO(dcs4_40hco01cq101)
- DCS4_磨DDE端入口一次风温(2选)(dcs4_40hfe43ct601-sel)
- DCS4_磨ADE端入口一次风温(2选)(dcs4_40hfe13ct601-sel)
- DCS4_磨CDE端入口一次风温(2选)(dcs4_40hfe33ct601-sel)
- DCS4_磨BDE端入口一次风温(2选)(dcs4_40hfe23ct601-sel)
- DCS4_尾部烟道出口含氧量平均值(dcs4_o2-agv)
- DCS4_@OvationControlBuilder@(dcs4_aux-dee-dmd)
- DCS4_@OvationControlBuilder@(dcs4_ccofa-b-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-ef-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-eff-dmd)
- DCS4_@OvationControlBuilder@(dcs4_c-dmd)
- DCS4_磨B总风量(dcs4_mbtaf)
- DCS4_@OvationControlBuilder@(dcs4_aux-bcc-dmd)
- DCS4_磨E总风量(dcs4_metaf)
- DCS4_@OvationControlBuilder@(dcs4_safb3)
- DCS4_@OvationControlBuilder@(dcs4_aux-aa-dmd)
- DCS4_@OvationControlBuilder@(dcs4_aux-de-dmd)


## 可能只是相关但不适合作为可控优化变量的变量
- 无


## 时间延迟说明
当前特征筛选基于同一时间戳对齐，后续动态预测可进一步构造滞后特征，例如 X(t-1min)、X(t-5min)、X(t-10min) 对应 NOx(t) 或省煤器出口烟温(t)。
