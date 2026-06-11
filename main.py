# -*- coding: utf-8 -*-
"""
燃煤锅炉燃烧优化建模前的数据整合、预处理和特征筛选主脚本。

运行顺序：
1. 扫描所有 CSV 列名并输出列名清单；
2. 由用户手动输入两个目标变量真实列名；
3. 合并、清洗 30 秒数据；
4. 基于 cleaned_data_30s.csv 进行双目标特征筛选。
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

try:
    import numpy as np
    import pandas as pd
except ImportError as exc:
    print("缺少必要依赖：pandas 和 numpy。请先安装后再运行。")
    print(f"导入失败原因：{exc}")
    sys.exit(1)


# =========================
# 用户配置参数
# =========================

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


# =========================
# 固定内部参数
# =========================

CSV_ENCODINGS = ["utf-8-sig", "utf-8", "gbk", "gb2312"]
OUTPUT_ENCODING = "utf-8-sig"
SOURCE_FILE_COL = "source_file"
SOURCE_FOLDER_COL = "source_folder"
DAMPER_FOLDER_NAME = "风门开度"

LEAKAGE_KEYWORDS = (
    "SCR出口", "脱硝出口", "净烟气NOx", "折算NOx", "喷氨反馈", "喷氨量", "氨逃逸",
    "出口NOx", "修正NOx", "after SCR", "denitration", "ammonia", "NH3",
)
VALVE_KEYWORDS = (
    "阀位", "阀门开度", "风门开度", "挡板开度", "开度", "执行器指令", "风门指令",
    "OFA", "SOFA", "damper", "valve", "opening",
)
PROCESS_CONTINUOUS_KEYWORDS = (
    "负荷", "给煤", "风量", "一次风", "二次风", "总风", "蒸汽", "流量", "压力", "温度",
    "烟温", "氧量", "NOx", "CO", "CO2", "load", "flow", "pressure", "temperature", "temp", "oxygen",
)
ID_KEYWORDS = ("id", "编号", "序号", "代码", "编码", "索引", "index", "no.", "tag_id")
TEXT_KEYWORDS = (
    "备注", "说明", "描述", "文件名", "文件", "路径", "名称",
    "comment", "note", "desc", "description", "file", "path", "name",
)
TIME_KEYWORDS = ("时间", "日期", "timestamp", "datetime", "date")


def contains_keyword(text: str, keywords: tuple[str, ...]) -> bool:
    text_lower = str(text).lower()
    return any(keyword.lower() in text_lower for keyword in keywords)


def is_damper_opening_source(source_folder: str | Path | float | None) -> bool:
    if source_folder is None or pd.isna(source_folder):
        return False
    return DAMPER_FOLDER_NAME in Path(str(source_folder)).parts


def data_columns_of(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in {TIME_COL, SOURCE_FILE_COL, SOURCE_FOLDER_COL}]


def shape_of(df: pd.DataFrame | None) -> tuple[int, int]:
    if df is None:
        return 0, 0
    return int(df.shape[0]), int(df.shape[1])


def add_shape_log(
    logs: list[dict[str, Any]],
    step: str,
    before: pd.DataFrame | tuple[int, int] | None,
    after: pd.DataFrame | tuple[int, int] | None,
    note: str,
) -> None:
    before_rows, before_cols = before if isinstance(before, tuple) else shape_of(before)
    after_rows, after_cols = after if isinstance(after, tuple) else shape_of(after)
    logs.append(
        {
            "step": step,
            "before_rows": before_rows,
            "before_cols": before_cols,
            "after_rows": after_rows,
            "after_cols": after_cols,
            "note": note,
        }
    )


def save_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding=OUTPUT_ENCODING)


def save_text(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding=OUTPUT_ENCODING)


def save_csv_files(output_dir: Path, files: dict[str, pd.DataFrame]) -> None:
    for filename, df in files.items():
        save_csv(df, output_dir / filename)


def most_frequent_value(series: pd.Series) -> Any:
    non_null = series.dropna()
    if non_null.empty:
        return np.nan
    values = non_null.value_counts(dropna=True)
    if values.empty:
        return non_null.iloc[-1]
    return values.index[0]


def join_unique_values(series: pd.Series) -> str:
    values = sorted({str(value) for value in series.dropna() if str(value) != ""})
    return ";".join(values)


def find_csv_files(root_dir: str | Path) -> list[Path]:
    root = Path(root_dir)
    excluded_dirs = {PREPROCESS_DIR_NAME, FEATURE_DIR_NAME}
    files = []
    for path in root.rglob("*.csv"):
        if any(part in excluded_dirs for part in path.parts):
            continue
        files.append(path)
    return sorted(files)


def read_csv_safely(csv_path: Path) -> tuple[pd.DataFrame | None, dict[str, Any]]:
    errors = []
    for encoding in CSV_ENCODINGS:
        try:
            df = pd.read_csv(csv_path, encoding=encoding, low_memory=False)
            return df, {
                "file": str(csv_path),
                "success": True,
                "encoding": encoding,
                "error": "",
                "rows": int(df.shape[0]),
                "cols": int(df.shape[1]),
            }
        except Exception as exc:  # noqa: BLE001 - 需要记录每种读取失败原因
            errors.append(f"{encoding}: {exc}")
    return None, {
        "file": str(csv_path),
        "success": False,
        "encoding": "",
        "error": " | ".join(errors),
        "rows": 0,
        "cols": 0,
    }


def scan_all_columns(csv_files: list[Path]) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    inventory: dict[str, dict[str, Any]] = {}
    read_logs = []
    for csv_file in csv_files:
        df, log = read_csv_safely(csv_file)
        read_logs.append(log)
        if df is None:
            continue
        normalized, time_log = normalize_time_column(df, csv_file)
        if normalized is None:
            log["time_parse_success"] = False
            log["time_parse_reason"] = time_log["reason"]
            continue
        log["time_parse_success"] = True
        log["time_parse_reason"] = ""
        for column in data_columns_of(normalized):
            name = str(column)
            item = inventory.setdefault(
                name,
                {
                    "column_name": name,
                    "appeared_in_files": set(),
                    "example_files": [],
                    "non_null_count": 0,
                    "dtype_guess_values": [],
                },
            )
            item["appeared_in_files"].add(str(csv_file))
            if len(item["example_files"]) < 5:
                item["example_files"].append(str(csv_file))
            item["non_null_count"] += int(normalized[column].notna().sum())
            item["dtype_guess_values"].append(str(normalized[column].dtype))

    rows = []
    for item in inventory.values():
        dtype_guess = most_frequent_value(pd.Series(item["dtype_guess_values"]))
        rows.append(
            {
                "column_name": item["column_name"],
                "appeared_in_files_count": len(item["appeared_in_files"]),
                "example_files": ";".join(item["example_files"]),
                "non_null_count": item["non_null_count"],
                "dtype_guess": dtype_guess,
            }
        )
    if not rows:
        return pd.DataFrame(
            columns=["column_name", "appeared_in_files_count", "example_files", "non_null_count", "dtype_guess"]
        ), read_logs
    return pd.DataFrame(rows).sort_values("column_name").reset_index(drop=True), read_logs


def ask_user_to_select_targets(all_columns: set[str]) -> tuple[str, str]:
    def ask_one(prompt: str) -> str:
        while True:
            value = input(prompt).strip()
            if value in all_columns:
                return value
            print(f"列名不存在：{value}")
            print("请从 数据预处理\\all_columns_inventory.csv 中确认真实列名后重新输入。")

    nox_col = ask_one("请输入 NOx 量对应的真实列名：")
    economizer_col = ask_one("请输入省煤器出口烟温对应的真实列名：")
    return nox_col, economizer_col


def normalize_time_column(df: pd.DataFrame, csv_path: Path) -> tuple[pd.DataFrame | None, dict[str, Any]]:
    before_rows, before_cols = shape_of(df)
    if df.empty or len(df.columns) == 0:
        return None, {
            "file": str(csv_path),
            "success": False,
            "reason": "空文件或无列",
            "before_rows": before_rows,
            "before_cols": before_cols,
            "after_rows": 0,
            "after_cols": 0,
            "invalid_time_rows": 0,
        }

    columns = list(map(str, df.columns))
    if TIME_COLUMN_MODE != "first_column":
        return None, {
            "file": str(csv_path),
            "success": False,
            "reason": f"暂不支持 TIME_COLUMN_MODE={TIME_COLUMN_MODE}",
            "before_rows": before_rows,
            "before_cols": before_cols,
            "after_rows": 0,
            "after_cols": 0,
            "invalid_time_rows": 0,
        }

    for idx in range(1, len(columns)):
        if columns[idx] == TIME_COL:
            columns[idx] = f"{TIME_COL}_original_{idx}"
    columns[0] = TIME_COL

    df.columns = columns
    parsed_time = pd.to_datetime(df[TIME_COL], errors="coerce")
    invalid_time_rows = int(parsed_time.isna().sum())
    df[TIME_COL] = parsed_time
    df = df.dropna(subset=[TIME_COL]).sort_values(TIME_COL).reset_index(drop=True)
    if df.empty:
        return None, {
            "file": str(csv_path),
            "success": False,
            "reason": "第一列无法解析为有效时间",
            "before_rows": before_rows,
            "before_cols": before_cols,
            "after_rows": 0,
            "after_cols": 0,
            "invalid_time_rows": invalid_time_rows,
        }

    df[SOURCE_FILE_COL] = str(csv_path)
    df[SOURCE_FOLDER_COL] = str(csv_path.parent)
    after_rows, after_cols = shape_of(df)
    return df, {
        "file": str(csv_path),
        "success": True,
        "reason": "",
        "before_rows": before_rows,
        "before_cols": before_cols,
        "after_rows": after_rows,
        "after_cols": after_cols,
        "invalid_time_rows": invalid_time_rows,
    }


def merge_csv_files(
    csv_files: list[Path],
) -> tuple[pd.DataFrame, list[dict[str, Any]], list[dict[str, Any]], pd.DataFrame, pd.DataFrame]:
    duplicate_report_columns = [
        "column_name",
        "occurrence_count",
        "kept_source_file",
        "kept_source_folder",
        "kept_start_time",
        "kept_end_time",
        "kept_time_span_seconds",
        "kept_non_null_count",
        "dropped_source_files",
        "handling_method",
    ]
    source_report_columns = [
        "column_name",
        "source_file",
        "source_folder",
        "is_damper_opening_source",
        "time_span_seconds",
        "non_null_count",
    ]
    frames = []
    read_logs = []
    time_logs = []
    for csv_file in csv_files:
        df, read_log = read_csv_safely(csv_file)
        read_logs.append(read_log)
        if df is None:
            continue
        normalized, time_log = normalize_time_column(df, csv_file)
        time_logs.append(time_log)
        if normalized is not None:
            frames.append(normalized)

    if not frames:
        return (
            pd.DataFrame(),
            read_logs,
            time_logs,
            pd.DataFrame(columns=duplicate_report_columns),
            pd.DataFrame(columns=source_report_columns),
        )

    occurrences: dict[str, list[dict[str, Any]]] = {}
    for frame_idx, frame in enumerate(frames):
        for column in data_columns_of(frame):
            value_mask = frame[column].notna()
            valid_times = frame.loc[value_mask, TIME_COL]
            if valid_times.empty:
                valid_times = frame[TIME_COL].dropna()
            start_time = valid_times.min() if not valid_times.empty else pd.NaT
            end_time = valid_times.max() if not valid_times.empty else pd.NaT
            span_seconds = 0.0 if pd.isna(start_time) or pd.isna(end_time) else float((end_time - start_time).total_seconds())
            occurrences.setdefault(column, []).append(
                {
                    "frame_idx": frame_idx,
                    "column_name": column,
                    "source_file": str(frame[SOURCE_FILE_COL].iloc[0]),
                    "source_folder": str(frame[SOURCE_FOLDER_COL].iloc[0]),
                    "start_time": start_time,
                    "end_time": end_time,
                    "time_span_seconds": span_seconds,
                    "non_null_count": int(frame[column].notna().sum()),
                }
            )

    duplicate_names = {
        column
        for column, column_occurrences in occurrences.items()
        if len({item["source_file"] for item in column_occurrences}) > 1
    }
    keep_occurrence: dict[str, dict[str, Any]] = {}
    duplicate_records = []
    for column, column_occurrences in occurrences.items():
        winner = max(
            column_occurrences,
            key=lambda item: (item["time_span_seconds"], item["non_null_count"], -item["frame_idx"]),
        )
        keep_occurrence[column] = winner
        if column in duplicate_names:
            dropped = [item for item in column_occurrences if item is not winner]
            duplicate_records.append(
                {
                    "column_name": column,
                    "occurrence_count": len(column_occurrences),
                    "kept_source_file": winner["source_file"],
                    "kept_source_folder": winner["source_folder"],
                    "kept_start_time": winner["start_time"],
                    "kept_end_time": winner["end_time"],
                    "kept_time_span_seconds": winner["time_span_seconds"],
                    "kept_non_null_count": winner["non_null_count"],
                    "dropped_source_files": ";".join(item["source_file"] for item in dropped),
                    "handling_method": "列名重复时只保留有效时间跨度最长的一列，其余同名列丢弃",
                }
            )

    trimmed_frames = []
    source_frames = []
    for frame_idx, frame in enumerate(frames):
        keep_columns = [TIME_COL]
        for column in data_columns_of(frame):
            winner = keep_occurrence.get(column)
            if winner and winner["frame_idx"] == frame_idx:
                keep_columns.append(column)
        if len(keep_columns) > 1:
            trimmed = frame[keep_columns].copy()
            trimmed = trimmed.drop_duplicates(subset=[TIME_COL], keep="first")
            trimmed_frames.append(trimmed.set_index(TIME_COL))
            source_frames.append(frame[[TIME_COL, SOURCE_FILE_COL, SOURCE_FOLDER_COL]].copy())

    if not trimmed_frames:
        return (
            pd.DataFrame(),
            read_logs,
            time_logs,
            pd.DataFrame(duplicate_records, columns=duplicate_report_columns),
            pd.DataFrame(columns=source_report_columns),
        )

    merged = pd.concat(trimmed_frames, axis=1, join="outer", sort=True)
    sources = pd.concat(source_frames, ignore_index=True, sort=False)
    source_by_time = pd.DataFrame(index=merged.index)
    source_by_time[SOURCE_FILE_COL] = sources.groupby(TIME_COL)[SOURCE_FILE_COL].agg(join_unique_values)
    source_by_time[SOURCE_FOLDER_COL] = sources.groupby(TIME_COL)[SOURCE_FOLDER_COL].agg(join_unique_values)
    merged[SOURCE_FILE_COL] = source_by_time[SOURCE_FILE_COL].reindex(merged.index)
    merged[SOURCE_FOLDER_COL] = source_by_time[SOURCE_FOLDER_COL].reindex(merged.index)
    merged = merged.reset_index().rename(columns={"index": TIME_COL})
    merged = merged.sort_values(TIME_COL).reset_index(drop=True)
    source_records = []
    for column, winner in keep_occurrence.items():
        source_records.append(
            {
                "column_name": column,
                "source_file": winner["source_file"],
                "source_folder": winner["source_folder"],
                "is_damper_opening_source": is_damper_opening_source(winner["source_folder"]),
                "time_span_seconds": winner["time_span_seconds"],
                "non_null_count": winner["non_null_count"],
            }
        )
    return (
        merged,
        read_logs,
        time_logs,
        pd.DataFrame(duplicate_records, columns=duplicate_report_columns),
        pd.DataFrame(source_records, columns=source_report_columns),
    )


def detect_leakage_features(columns: list[str], target_cols: set[str]) -> set[str]:
    leakage = set()
    for column in columns:
        if column in target_cols:
            continue
        if contains_keyword(column, LEAKAGE_KEYWORDS):
            leakage.add(column)
    return leakage


def classify_columns(
    df: pd.DataFrame,
    nox_col: str,
    economizer_col: str,
    column_source_report: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, str], set[str]]:
    target_cols = {nox_col, economizer_col}
    leakage_cols = detect_leakage_features(list(df.columns), target_cols)
    source_lookup = (
        column_source_report.set_index("column_name").to_dict("index")
        if not column_source_report.empty
        else {}
    )
    records = []
    column_types: dict[str, str] = {}

    for column in df.columns:
        reason = ""
        source_info = source_lookup.get(column, {})
        source_file = source_info.get("source_file", "")
        source_folder = source_info.get("source_folder", "")
        damper_source = bool(source_info.get("is_damper_opening_source", False))
        if column == TIME_COL or column in {SOURCE_FILE_COL, SOURCE_FOLDER_COL}:
            column_type = "metadata"
            reason = "时间列或来源追溯列，不参与特征筛选"
        elif column in target_cols:
            column_type = "target"
            reason = "用户手动指定的目标变量"
        elif column in leakage_cols:
            column_type = "leakage_risk"
            reason = "字段名命中疑似泄漏关键词"
        elif damper_source:
            column_type = "valve_opening"
            reason = f"来源文件夹为 {DAMPER_FOLDER_NAME}，按百分比开度测点处理"
        else:
            series = df[column]
            numeric = pd.to_numeric(series, errors="coerce")
            numeric_ratio = float(numeric.notna().mean()) if len(numeric) else 0.0
            numeric_unique = int(numeric.dropna().nunique())

            if numeric_ratio >= 0.8:
                column_type = "continuous"
                reason = f"本批数据按数值型测点处理，可数值化比例 {numeric_ratio:.3f}，唯一值数量 {numeric_unique}"
            else:
                column_type = "unknown"
                reason = "无法安全转换为数值型，按 unknown 记录并在报告中提示"

        column_types[column] = column_type
        records.append(
            {
                "column_name": column,
                "column_type": column_type,
                "source_file": source_file,
                "source_folder": source_folder,
                "is_damper_opening_source": damper_source,
                "reason": reason,
            }
        )

    return pd.DataFrame(records), column_types, leakage_cols


def rolling_mad_outlier_mask(series: pd.Series, window: int = 31, threshold: float = 3.5) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    min_periods = max(5, min(window // 3, len(numeric)))
    median = numeric.rolling(window=window, center=True, min_periods=min_periods).median()
    deviation = (numeric - median).abs()
    mad = deviation.rolling(window=window, center=True, min_periods=min_periods).median()
    robust_sigma = 1.4826 * mad
    mask = deviation > threshold * robust_sigma
    mask = mask & robust_sigma.notna() & (robust_sigma > 0)
    return mask.fillna(False)


def global_3sigma_outlier_mask(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    mean = numeric.mean()
    std = numeric.std()
    if pd.isna(std) or std == 0:
        return pd.Series(False, index=series.index)
    return ((numeric < mean - 3 * std) | (numeric > mean + 3 * std)).fillna(False)


def handle_outliers_by_type(
    df: pd.DataFrame,
    column_types: dict[str, str],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, list[str]]]:
    cleaned = df.copy(deep=True)
    records = []
    used_3sigma = []
    not_used_3sigma = []

    for column in cleaned.columns:
        if column in {TIME_COL, SOURCE_FILE_COL, SOURCE_FOLDER_COL}:
            continue

        column_type = column_types.get(column, "unknown")
        before_missing = int(cleaned[column].isna().sum())
        outlier_method = "not_applicable"
        outlier_mask = pd.Series(False, index=cleaned.index)

        numeric = pd.to_numeric(cleaned[column], errors="coerce")
        inf_mask = np.isinf(numeric.to_numpy(dtype=float, na_value=np.nan))
        if inf_mask.any():
            cleaned.loc[inf_mask, column] = np.nan

        if column_type in {"continuous", "target"}:
            numeric = pd.to_numeric(cleaned[column], errors="coerce")
            skewness = numeric.skew()
            use_robust = pd.notna(skewness) and abs(float(skewness)) > 2
            if use_robust:
                outlier_method = "rolling_median_mad"
                outlier_mask = rolling_mad_outlier_mask(numeric)
                not_used_3sigma.append(column)
            else:
                outlier_method = "global_3sigma"
                outlier_mask = global_3sigma_outlier_mask(numeric)
                used_3sigma.append(column)
            cleaned.loc[outlier_mask, column] = np.nan
        elif column_type == "valve_opening":
            numeric = pd.to_numeric(cleaned[column], errors="coerce")
            range_mask = ((numeric < 0) | (numeric > 100)).fillna(False)
            outlier_method = f"{DAMPER_FOLDER_NAME}_physical_range_0_100"
            outlier_mask = range_mask
            cleaned.loc[outlier_mask, column] = np.nan
            not_used_3sigma.append(column)
        elif column_type in {"leakage_risk", "unknown"}:
            outlier_method = f"no_strong_outlier_handling_for_{column_type}"
            not_used_3sigma.append(column)

        after_missing = int(cleaned[column].isna().sum())
        outlier_count = max(0, after_missing - before_missing)
        records.append(
            {
                "column_name": column,
                "column_type": column_type,
                "outlier_method": outlier_method,
                "outlier_count": outlier_count,
                "outlier_ratio": outlier_count / len(cleaned) if len(cleaned) else 0,
            }
        )

    return cleaned, pd.DataFrame(records), {
        "used_3sigma": used_3sigma,
        "not_used_3sigma": not_used_3sigma,
    }


def fill_missing_values_by_type(
    df: pd.DataFrame,
    column_types: dict[str, str],
) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    filled = df.copy(deep=True).sort_values(TIME_COL).reset_index(drop=True)
    records = []
    poor_quality_columns = []

    for column in filled.columns:
        if column in {TIME_COL, SOURCE_FILE_COL, SOURCE_FOLDER_COL}:
            continue

        column_type = column_types.get(column, "unknown")
        missing_before = int(filled[column].isna().sum())
        fill_method = "not_filled"

        if column_type in {"continuous", "target", "valve_opening"}:
            filled[column] = interpolate_short_internal_gaps(filled[column])
            fill_method = f"linear_interpolate_inside_only_no_edge_extrapolation_max_gap_{MAX_INTERPOLATE_GAP}"
            if column_type == "valve_opening":
                fill_method = (
                    f"{DAMPER_FOLDER_NAME}_percent_linear_interpolate_"
                    f"inside_only_no_edge_extrapolation_max_gap_{MAX_INTERPOLATE_GAP}"
                )
        elif column_type == "leakage_risk":
            numeric = pd.to_numeric(filled[column], errors="coerce")
            if numeric.notna().mean() >= 0.8:
                filled[column] = interpolate_short_internal_gaps(numeric)
                fill_method = (
                    "numeric_leakage_column_linear_interpolate_"
                    f"inside_only_no_edge_extrapolation_max_gap_{MAX_INTERPOLATE_GAP}"
                )
            else:
                fill_method = "leakage_column_not_filled_non_numeric"
        elif column_type == "unknown":
            fill_method = "unknown_not_strongly_filled"

        missing_after = int(filled[column].isna().sum())
        if len(filled) and missing_after / len(filled) > MISSING_RATE_THRESHOLD:
            poor_quality_columns.append(column)
        records.append(
            {
                "column_name": column,
                "missing_before": missing_before,
                "missing_after": missing_after,
                "fill_method": fill_method,
            }
        )

    return filled, pd.DataFrame(records), poor_quality_columns


def interpolate_short_internal_gaps(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)
    missing = numeric.isna()
    if not missing.any():
        return numeric

    interpolated = numeric.interpolate(method="linear", limit_area="inside")
    result = numeric.copy()
    run_ids = missing.ne(missing.shift(fill_value=False)).cumsum()

    for run_id in run_ids[missing].unique():
        run_mask = missing & (run_ids == run_id)
        positions = np.flatnonzero(run_mask.to_numpy())
        if len(positions) == 0:
            continue
        start_pos = int(positions[0])
        end_pos = int(positions[-1])
        is_internal_gap = (
            start_pos > 0
            and end_pos < len(numeric) - 1
            and pd.notna(numeric.iloc[start_pos - 1])
            and pd.notna(numeric.iloc[end_pos + 1])
        )
        if is_internal_gap and len(positions) <= MAX_INTERPOLATE_GAP:
            result.iloc[positions] = interpolated.iloc[positions]

    return result


def validate_no_edge_extrapolation(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> pd.DataFrame:
    if raw_df.empty or cleaned_df.empty or TIME_COL not in raw_df or TIME_COL not in cleaned_df:
        return pd.DataFrame()

    raw_by_time = raw_df.set_index(TIME_COL)
    cleaned_by_time = cleaned_df.set_index(TIME_COL)
    records = []

    for column in data_columns_of(raw_df):
        if column not in cleaned_by_time.columns:
            continue
        raw_series = raw_by_time[column]
        cleaned_series = cleaned_by_time[column].reindex(raw_by_time.index)
        raw_valid = raw_series.notna()

        if not raw_valid.any():
            generated_count = int(cleaned_series.notna().sum())
            records.append(
                {
                    "column_name": column,
                    "first_raw_valid_time": "",
                    "last_raw_valid_time": "",
                    "filled_before_first_raw_valid_count": generated_count,
                    "filled_after_last_raw_valid_count": 0,
                    "example_before_time": str(cleaned_series[cleaned_series.notna()].index[0]) if generated_count else "",
                    "example_after_time": "",
                    "status": "violation" if generated_count else "ok",
                }
            )
            continue

        valid_positions = np.flatnonzero(raw_valid.to_numpy())
        first_pos = int(valid_positions[0])
        last_pos = int(valid_positions[-1])
        before_non_null = cleaned_series.iloc[:first_pos].notna()
        after_non_null = cleaned_series.iloc[last_pos + 1:].notna()
        before_count = int(before_non_null.sum())
        after_count = int(after_non_null.sum())
        records.append(
            {
                "column_name": column,
                "first_raw_valid_time": str(raw_series.index[first_pos]),
                "last_raw_valid_time": str(raw_series.index[last_pos]),
                "filled_before_first_raw_valid_count": before_count,
                "filled_after_last_raw_valid_count": after_count,
                "example_before_time": str(before_non_null[before_non_null].index[0]) if before_count else "",
                "example_after_time": str(after_non_null[after_non_null].index[0]) if after_count else "",
                "status": "violation" if before_count or after_count else "ok",
            }
        )

    return pd.DataFrame(records)


def is_non_process_column(column: str) -> tuple[bool, str]:
    if contains_keyword(column, ID_KEYWORDS):
        return True, "ID或编号类字段"
    if contains_keyword(column, TEXT_KEYWORDS):
        return True, "备注、文本说明、文件名或路径类字段"
    if contains_keyword(column, TIME_KEYWORDS) and column != TIME_COL:
        return True, "原始时间戳或日期类字段"
    return False, ""


def basic_feature_filter(
    df: pd.DataFrame,
    column_types: dict[str, str],
    nox_col: str,
    economizer_col: str,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any], list[dict[str, Any]]]:
    target_cols = {nox_col, economizer_col}
    excluded_base = {TIME_COL, SOURCE_FILE_COL, SOURCE_FOLDER_COL, *target_cols}
    filter_records = []
    unknown_records = []
    shape_logs = []

    candidate_cols = [c for c in df.columns if c not in excluded_base]
    before_shape = (len(df), len(candidate_cols))
    numeric_data: dict[str, pd.Series] = {}

    for column in candidate_cols:
        column_type = column_types.get(column, "unknown")
        reason = ""
        non_process, non_process_reason = is_non_process_column(column)
        numeric = pd.to_numeric(df[column], errors="coerce")
        numeric = numeric.replace([np.inf, -np.inf], np.nan)
        numeric_ratio = float(numeric.notna().mean()) if len(numeric) else 0.0

        if column_type == "leakage_risk":
            reason = "疑似数据泄漏变量"
        elif non_process:
            reason = non_process_reason
        elif numeric_ratio < 0.8:
            reason = "无法安全转换为有效数值型"
        elif numeric.isna().mean() > MISSING_RATE_THRESHOLD:
            reason = f"缺失率超过阈值 {MISSING_RATE_THRESHOLD}"
        elif numeric.nunique(dropna=True) <= 1:
            reason = "常量列或有效唯一值不足"
        elif numeric.var(skipna=True) <= LOW_VARIANCE_THRESHOLD:
            reason = f"方差低于阈值 {LOW_VARIANCE_THRESHOLD}"

        if column_type == "unknown":
            if reason:
                unknown_records.append(
                    {
                        "column_name": column,
                        "decision": "exclude",
                        "reason": reason,
                        "numeric_convertible_ratio": numeric_ratio,
                    }
                )
            else:
                unknown_records.append(
                    {
                        "column_name": column,
                        "decision": "keep_as_candidate",
                        "reason": "可安全转换为数值型，且未命中目标、泄漏、ID、备注文本、文件名或时间戳规则",
                        "numeric_convertible_ratio": numeric_ratio,
                    }
                )

        if reason:
            filter_records.append({"feature": column, "reason": reason})
        else:
            numeric_data[column] = numeric

    candidate_df = pd.DataFrame(numeric_data, index=df.index)
    add_shape_log(
        shape_logs,
        "基础过滤：排除目标、来源、泄漏、累计、非过程、高缺失、低方差变量",
        before_shape,
        (len(candidate_df), candidate_df.shape[1]),
        "unknown 类型按安全数值化和非过程变量规则单独记录",
    )

    duplicate_removed = []
    if not candidate_df.empty:
        duplicate_mask = candidate_df.T.duplicated(keep="first")
        duplicate_removed = list(candidate_df.columns[duplicate_mask])
        for column in duplicate_removed:
            filter_records.append({"feature": column, "reason": "与前序变量数值完全相同的重复列"})
        candidate_df = candidate_df.loc[:, ~duplicate_mask.to_numpy()]
    add_shape_log(
        shape_logs,
        "基础过滤：删除值完全相同的重复列",
        (len(df), len(numeric_data)),
        (len(candidate_df), candidate_df.shape[1]),
        f"删除 {len(duplicate_removed)} 列",
    )

    corr_removed = []
    if candidate_df.shape[1] > 1:
        corr = candidate_df.corr(method="spearman").abs()
        upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
        for column in list(upper.columns):
            if any(upper[column] > CORR_THRESHOLD):
                corr_removed.append(column)
        for column in corr_removed:
            filter_records.append({"feature": column, "reason": f"与其他输入变量高度相关超过阈值 {CORR_THRESHOLD}"})
        candidate_df = candidate_df.drop(columns=corr_removed, errors="ignore")
    add_shape_log(
        shape_logs,
        "基础过滤：删除高度相关冗余列",
        (len(df), len(numeric_data) - len(duplicate_removed)),
        (len(candidate_df), candidate_df.shape[1]),
        f"删除 {len(corr_removed)} 列",
    )

    stats = {
        "initial_candidate_count": len(candidate_cols),
        "after_basic_filter_count": int(candidate_df.shape[1]),
        "duplicate_removed": duplicate_removed,
        "high_corr_removed": corr_removed,
    }
    return (
        candidate_df,
        pd.DataFrame(filter_records),
        pd.DataFrame(unknown_records),
        stats,
        shape_logs,
    )


def minmax_normalize(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce").fillna(0)
    min_value = values.min()
    max_value = values.max()
    if pd.isna(min_value) or pd.isna(max_value) or max_value == min_value:
        return pd.Series(0.0, index=series.index)
    return (values - min_value) / (max_value - min_value)


def calculate_scores_for_target(
    X: pd.DataFrame,
    y: pd.Series,
    label: str,
) -> tuple[pd.DataFrame, list[str]]:
    method_logs = []
    available_methods = []
    scores = pd.DataFrame({"feature": X.columns})
    for method in ["mi", "rf"]:
        scores[f"{method}_{label}"] = np.nan

    y_numeric = pd.to_numeric(y, errors="coerce")
    valid_mask = y_numeric.notna()
    X_valid = X.loc[valid_mask]
    y_valid = y_numeric.loc[valid_mask]

    X_valid = X_valid.replace([np.inf, -np.inf], np.nan)
    X_valid = X_valid.fillna(X_valid.median(numeric_only=True)).fillna(0)

    if X_valid.shape[0] < 5 or X_valid.shape[1] == 0:
        method_logs.append(f"{label}: 有效样本或特征数量不足，无法计算特征重要性")
        for method in ["mi", "rf"]:
            scores[f"{method}_{label}_norm"] = np.nan
        scores[f"score_{label}"] = 0.0
        method_logs.append(f"{label}: 无可用评分方法，目标分数写为 0")
        return scores, method_logs

    try:
        from sklearn.feature_selection import mutual_info_regression

        mi_values = mutual_info_regression(X_valid, y_valid, random_state=RANDOM_STATE)
        scores[f"mi_{label}"] = mi_values
        available_methods.append("mi")
        method_logs.append(f"{label}: 互信息计算成功")
    except Exception as exc:  # noqa: BLE001
        method_logs.append(f"{label}: 互信息计算失败：{exc}")

    try:
        from sklearn.ensemble import RandomForestRegressor

        rf = RandomForestRegressor(
            n_estimators=100,
            max_depth=8,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        )
        rf.fit(X_valid, y_valid)
        scores[f"rf_{label}"] = rf.feature_importances_
        available_methods.append("rf")
        method_logs.append(f"{label}: 随机森林特征重要性计算成功")
    except Exception as exc:  # noqa: BLE001
        method_logs.append(f"{label}: 随机森林特征重要性计算失败：{exc}")

    norm_cols = []
    for method in ["mi", "rf"]:
        raw_col = f"{method}_{label}"
        norm_col = f"{method}_{label}_norm"
        if method in available_methods:
            scores[norm_col] = minmax_normalize(scores[raw_col])
            norm_cols.append(norm_col)
        else:
            scores[norm_col] = np.nan

    if norm_cols:
        scores[f"score_{label}"] = scores[norm_cols].mean(axis=1)
    else:
        scores[f"score_{label}"] = 0.0
        method_logs.append(f"{label}: 无可用评分方法，目标分数写为 0")
    return scores, method_logs


def calculate_feature_scores(
    cleaned_df: pd.DataFrame,
    candidate_X: pd.DataFrame,
    nox_col: str,
    economizer_col: str,
) -> tuple[pd.DataFrame, list[str], list[dict[str, Any]]]:
    method_logs = []
    shape_logs = []
    add_shape_log(
        shape_logs,
        "特征筛选输入：使用 cleaned_data_30s.csv",
        cleaned_df,
        (candidate_X.shape[0], candidate_X.shape[1]),
        "特征筛选以清洗后的 30 秒数据为主要输入",
    )

    nox_scores, nox_logs = calculate_scores_for_target(candidate_X, cleaned_df[nox_col], "NOx")
    economizer_scores, economizer_logs = calculate_scores_for_target(
        candidate_X,
        cleaned_df[economizer_col],
        "economizer_exit_flue_gas_temp",
    )
    method_logs.extend(nox_logs)
    method_logs.extend(economizer_logs)

    feature_scores = nox_scores.merge(economizer_scores, on="feature", how="outer")
    feature_scores["score_economizer_exit_flue_gas_temperature"] = feature_scores[
        "score_economizer_exit_flue_gas_temp"
    ].fillna(0)
    feature_scores["score_NOx"] = feature_scores["score_NOx"].fillna(0)
    feature_scores["final_score"] = (
        0.5 * feature_scores["score_NOx"]
        + 0.5 * feature_scores["score_economizer_exit_flue_gas_temperature"]
    )

    methods = ["mi", "rf"]
    required_order = (
        ["feature"]
        + [
            col
            for label in ["NOx", "economizer_exit_flue_gas_temp"]
            for method in methods
            for col in [f"{method}_{label}", f"{method}_{label}_norm"]
        ]
        + ["score_NOx", "score_economizer_exit_flue_gas_temp", "score_economizer_exit_flue_gas_temperature", "final_score"]
    )
    feature_scores = feature_scores[[col for col in required_order if col in feature_scores.columns]]
    return feature_scores, method_logs, shape_logs


def select_final_features(feature_scores: pd.DataFrame) -> tuple[pd.DataFrame, list[str], pd.DataFrame, pd.DataFrame]:
    if feature_scores.empty:
        feature_scores["selected"] = []
        return feature_scores, [], pd.DataFrame(), pd.DataFrame()

    top_nox = feature_scores.nlargest(TOP_K_NOX, "score_NOx")
    top_economizer = feature_scores.nlargest(
        TOP_K_ECONOMIZER_TEMP,
        "score_economizer_exit_flue_gas_temperature",
    )
    top_final = feature_scores.nlargest(TOP_K_FINAL, "final_score")
    selected = set(top_nox["feature"]) | set(top_economizer["feature"]) | set(top_final["feature"])

    feature_scores = feature_scores.copy()
    feature_scores["selected"] = feature_scores["feature"].isin(selected)
    selected_features = (
        feature_scores[feature_scores["selected"]]
        .sort_values("final_score", ascending=False)["feature"]
        .astype(str)
        .tolist()
    )
    return feature_scores.sort_values("final_score", ascending=False), selected_features, top_nox, top_economizer


def list_to_md(items: list[str], limit: int | None = None) -> str:
    if not items:
        return "- 无\n"
    values = items[:limit] if limit else items
    text = "".join(f"- {item}\n" for item in values)
    if limit and len(items) > limit:
        text += f"- ... 共 {len(items)} 项\n"
    return text


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    if df.empty:
        return "无记录"
    columns = [str(column) for column in df.columns]
    rows = []
    rows.append("| " + " | ".join(columns) + " |")
    rows.append("| " + " | ".join(["---"] * len(columns)) + " |")
    for _, row in df.iterrows():
        values = [str(row[column]).replace("\n", " ") for column in df.columns]
        rows.append("| " + " | ".join(values) + " |")
    return "\n".join(rows)


def dataframe_top_to_md(df: pd.DataFrame, score_col: str, limit: int) -> str:
    if df.empty:
        return "- 无\n"
    rows = []
    for _, row in df.head(limit).iterrows():
        rows.append(f"- {row['feature']}: {row[score_col]:.6g}")
    return "\n".join(rows) + "\n"


def md_sections(title: str, sections: list[tuple[str, str | list[str]]]) -> str:
    lines = [f"# {title}", ""]
    for heading, body in sections:
        lines.extend([f"## {heading}"])
        lines.extend(body if isinstance(body, list) else [body])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def save_preprocessing_outputs(
    preprocess_dir: Path,
    inventory_df: pd.DataFrame,
    merged_raw_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    column_type_report: pd.DataFrame,
    duplicate_column_report: pd.DataFrame,
    outlier_report: pd.DataFrame,
    missing_value_report: pd.DataFrame,
    preprocessing_context: dict[str, Any],
) -> None:
    save_csv_files(preprocess_dir, {
        "all_columns_inventory.csv": inventory_df,
        "merged_raw_data.csv": merged_raw_df,
        "cleaned_data_30s.csv": cleaned_df,
        "column_type_report.csv": column_type_report,
        "duplicate_column_report.csv": duplicate_column_report,
        "outlier_report.csv": outlier_report,
        "missing_value_report.csv": missing_value_report,
    })

    read_logs = preprocessing_context["read_logs"]
    failed_reads = [log for log in read_logs if not log["success"]]
    time_logs = preprocessing_context["time_logs"]
    failed_time = [log for log in time_logs if not log["success"]]
    variable_counts = column_type_report["column_type"].value_counts().to_dict()
    shape_logs = pd.DataFrame(preprocessing_context["shape_logs"])
    edge_validation_report = preprocessing_context.get("missing_edge_validation_report", pd.DataFrame())
    edge_violations = (
        edge_validation_report[edge_validation_report["status"] == "violation"]
        if not edge_validation_report.empty and "status" in edge_validation_report
        else pd.DataFrame()
    )

    report = md_sections(
        "数据预处理报告",
        [
            ("目标变量", [
                f"- NOx 量目标列名：{preprocessing_context['nox_col']}",
                f"- 省煤器出口烟温目标列名：{preprocessing_context['economizer_col']}",
            ]),
            ("处理前后行列数", dataframe_to_markdown(shape_logs)),
            ("CSV 读取情况", [
                f"- 发现 CSV 文件数：{preprocessing_context['csv_file_count']}",
                f"- 成功读取 CSV 文件数：{sum(1 for log in read_logs if log['success'])}",
                f"- 读取失败 CSV 文件数：{len(failed_reads)}",
                "### 读取失败文件",
                list_to_md([f"{log['file']} | {log['error']}" for log in failed_reads]),
                "### 时间列解析失败或跳过文件",
                list_to_md([f"{log['file']} | {log['reason']}" for log in failed_time]),
            ]),
            ("重复数据处理", [
                f"- 重复列数量：{preprocessing_context['duplicate_column_count']}",
                "- 重复列处理方式：只处理跨文件同名数据列，保留有效时间跨度最长的一列；若相同则按非空值数量和读取顺序决定。",
                "- 未重复的列保持原列名和原数据，不做额外合并。",
                "### 重复列保留和舍弃来源",
                dataframe_to_markdown(duplicate_column_report) if not duplicate_column_report.empty else "无跨文件同名重复列",
            ]),
            ("时间范围处理", [
                "- 数据整合阶段按 time 取时间并集，不取所有文件时间交集。",
                "- 没有对应数据的位置保留为 NaN，后续再进行异常值和缺失值处理。",
                f"- 是否保持 30 秒数据：{'是，未重采样' if not USE_RESAMPLING else '否，已按配置重采样'}",
            ]),
            ("变量类型数量", list_to_md([f"{key}: {value}" for key, value in variable_counts.items()])),
            ("异常值处理", [
                f"- 只有来源文件夹名为 {DAMPER_FOLDER_NAME} 的列使用 0-100 百分比开度物理范围规则。",
                "### 使用全局 3σ 的变量",
                list_to_md(preprocessing_context["outlier_method_summary"]["used_3sigma"]),
                "### 未使用全局 3σ 的变量",
                list_to_md(preprocessing_context["outlier_method_summary"]["not_used_3sigma"], limit=200),
                "### 每列异常值处理方法",
                dataframe_to_markdown(outlier_report),
            ]),
            ("缺失值处理", [
                "- 数值型测点、风门开度百分比列和目标变量：只对前后都有真实值夹住的内部短缺口做有限长度线性插值。",
                "- 疑似泄漏风险列：能安全数值化时只做内部短缺口插值，否则不强制填充。",
                "- 所有列都禁止开头和结尾外推；连续缺失长度超过阈值的整段缺口不补齐。",
                "- 无法安全数值化的列：不做强制填充，后续特征筛选阶段再判断是否可用。",
                "### 每列缺失值处理方法",
                dataframe_to_markdown(missing_value_report),
            ]),
            ("缺失填充边界校验", [
                f"- 校验列数：{0 if edge_validation_report.empty else len(edge_validation_report)}",
                f"- 出现开头或结尾越界填充的列数：{0 if edge_violations.empty else len(edge_violations)}",
                "### 越界填充明细",
                dataframe_to_markdown(edge_violations) if not edge_violations.empty else "无越界填充",
            ]),
            ("质量较差变量", list_to_md(preprocessing_context["poor_quality_columns"], limit=200)),
            ("疑似数据泄漏变量", list_to_md(sorted(preprocessing_context["leakage_cols"]), limit=200)),
            ("unknown 类型变量处理说明", [
                "- 所有 unknown 变量会在特征筛选阶段单独记录保留或排除原因。",
                "- unknown 不会被默认全部排除；只有能安全转换为数值型且不是非过程变量时才可进入候选特征。",
            ]),
            ("时间延迟说明", "当前特征筛选基于同一时间戳对齐，后续动态预测可进一步构造滞后特征，例如 X(t-1min)、X(t-5min)、X(t-10min) 对应 NOx(t) 或省煤器出口烟温(t)。"),
        ],
    )
    save_text(report, preprocess_dir / "preprocessing_report.md")


def save_feature_selection_outputs(
    feature_dir: Path,
    feature_scores: pd.DataFrame,
    selected_features: list[str],
    top_nox: pd.DataFrame,
    top_economizer: pd.DataFrame,
    feature_context: dict[str, Any],
) -> None:
    save_csv_files(feature_dir, {
        "feature_scores.csv": feature_scores,
        "top_features_for_NOx.csv": top_nox,
        "top_features_for_economizer_exit_flue_gas_temp.csv": top_economizer,
    })
    save_text("\n".join(selected_features) + ("\n" if selected_features else ""), feature_dir / "selected_features.txt")

    unknown_report = feature_context["unknown_report"]
    filter_report = feature_context["filter_report"]
    shape_logs = pd.DataFrame(feature_context["shape_logs"])
    top_final = feature_scores.nlargest(30, "final_score") if not feature_scores.empty else pd.DataFrame()

    key_optimization = feature_scores[
        (feature_scores.get("selected", False))
        & (feature_scores.get("final_score", 0) > feature_scores.get("final_score", pd.Series([0])).median())
    ]["feature"].astype(str).tolist() if not feature_scores.empty else []

    not_controllable = []
    for feature in selected_features:
        if contains_keyword(feature, LEAKAGE_KEYWORDS + TEXT_KEYWORDS + ID_KEYWORDS):
            not_controllable.append(feature)

    filter_stats = feature_context["filter_stats"]
    report = md_sections(
        "特征筛选报告",
        [
            ("处理前后行列数", dataframe_to_markdown(shape_logs)),
            ("基础过滤概览", [
                f"- 初始输入变量数量：{filter_stats['initial_candidate_count']}",
                f"- 基础过滤后候选变量数量：{filter_stats['after_basic_filter_count']}",
                f"- 最终保留变量数量：{len(selected_features)}",
            ]),
            ("删除变量及原因", dataframe_to_markdown(filter_report) if not filter_report.empty else "无删除记录"),
            ("unknown 类型变量保留或排除原因", dataframe_to_markdown(unknown_report) if not unknown_report.empty else "无 unknown 变量记录"),
            ("方法执行状态记录", list_to_md(feature_context["method_logs"])),
            ("对 NOx 量最重要的前 20 个变量", dataframe_top_to_md(feature_scores, "score_NOx", 20)),
            ("对省煤器出口烟温最重要的前 20 个变量", dataframe_top_to_md(feature_scores, "score_economizer_exit_flue_gas_temperature", 20)),
            ("综合评分最高的前 30 个变量", dataframe_top_to_md(top_final, "final_score", 30)),
            ("可能的关键燃烧优化变量", list_to_md(key_optimization[:50])),
            ("可能只是相关但不适合作为可控优化变量的变量", list_to_md(not_controllable)),
            ("时间延迟说明", "当前特征筛选基于同一时间戳对齐，后续动态预测可进一步构造滞后特征，例如 X(t-1min)、X(t-5min)、X(t-10min) 对应 NOx(t) 或省煤器出口烟温(t)。"),
        ],
    )
    save_text(report, feature_dir / "feature_selection_report.md")


def main() -> None:
    root_dir = Path(ROOT_DIR)
    preprocess_dir = WORKSPACE_DIR / PREPROCESS_DIR_NAME
    feature_dir = WORKSPACE_DIR / FEATURE_DIR_NAME
    preprocess_dir.mkdir(parents=True, exist_ok=True)
    feature_dir.mkdir(parents=True, exist_ok=True)

    preprocessing_shape_logs: list[dict[str, Any]] = []
    csv_files = find_csv_files(root_dir)
    if not csv_files:
        print(f"未在 ROOT_DIR 下找到 CSV 文件：{root_dir}")
        return

    print(f"发现 CSV 文件数：{len(csv_files)}")
    print("开始扫描所有 CSV 文件列名...")
    inventory_df, scan_read_logs = scan_all_columns(csv_files)
    save_csv(inventory_df, preprocess_dir / "all_columns_inventory.csv")
    print(f"列名清单已输出：{preprocess_dir / 'all_columns_inventory.csv'}")

    print("开始读取、标准化时间列并合并 CSV 数据...")
    merged_raw_df, merge_read_logs, time_logs, duplicate_column_report, column_source_report = merge_csv_files(csv_files)
    if merged_raw_df.empty:
        print("没有可用于后续处理的有效 CSV 数据。请检查 CSV 文件和时间列。")
        return

    all_columns = set(data_columns_of(merged_raw_df))
    nox_col, economizer_col = ask_user_to_select_targets(all_columns)

    add_shape_log(
        preprocessing_shape_logs,
        "读取并合并所有有效 CSV",
        (sum(log["rows"] for log in merge_read_logs if log["success"]), 0),
        merged_raw_df,
        "按 time 排序并保留不同文件的列并集",
    )

    column_type_report, column_types, leakage_cols = classify_columns(
        merged_raw_df,
        nox_col,
        economizer_col,
        column_source_report,
    )

    print("跨文件同名数据列已在合并阶段按时间覆盖范围处理。")
    deduped_df = merged_raw_df
    add_shape_log(
        preprocessing_shape_logs,
        "跨文件同名数据列处理",
        merged_raw_df,
        deduped_df,
        "同名数据列只保留有效时间跨度最长的一列",
    )

    if USE_RESAMPLING:
        before_resample_shape = shape_of(deduped_df)
        deduped_df = deduped_df.set_index(TIME_COL).resample(RESAMPLE_RULE).asfreq().reset_index()
        add_shape_log(
            preprocessing_shape_logs,
            f"按 {RESAMPLE_RULE} 重采样",
            before_resample_shape,
            deduped_df,
            "仅当 USE_RESAMPLING=True 时执行",
        )
    else:
        add_shape_log(
            preprocessing_shape_logs,
            "保持原始约 30 秒时间尺度",
            deduped_df,
            deduped_df,
            "USE_RESAMPLING=False，未重采样、未隔行抽取",
        )

    print("开始处理异常值...")
    before_outlier_shape = shape_of(deduped_df)
    outlier_cleaned_df, outlier_report, outlier_method_summary = handle_outliers_by_type(
        deduped_df,
        column_types,
    )
    add_shape_log(
        preprocessing_shape_logs,
        "处理异常值",
        before_outlier_shape,
        outlier_cleaned_df,
        "异常点替换为 NaN，不删除整行或整列",
    )

    print("开始填充缺失值...")
    before_missing_shape = shape_of(outlier_cleaned_df)
    cleaned_df, missing_value_report, poor_quality_columns = fill_missing_values_by_type(
        outlier_cleaned_df,
        column_types,
    )
    missing_edge_validation_report = validate_no_edge_extrapolation(merged_raw_df, cleaned_df)
    add_shape_log(
        preprocessing_shape_logs,
        "填充缺失值",
        before_missing_shape,
        cleaned_df,
        "只对内部短缺口采用有限长度插值；所有列禁止开头和结尾外推",
    )

    preprocessing_context = {
        "csv_file_count": len(csv_files),
        "read_logs": merge_read_logs,
        "scan_read_logs": scan_read_logs,
        "time_logs": time_logs,
        "nox_col": nox_col,
        "economizer_col": economizer_col,
        "duplicate_column_count": int(len(duplicate_column_report)),
        "outlier_method_summary": outlier_method_summary,
        "poor_quality_columns": poor_quality_columns,
        "leakage_cols": leakage_cols,
        "missing_edge_validation_report": missing_edge_validation_report,
        "shape_logs": preprocessing_shape_logs,
    }

    print("保存预处理输出...")
    save_preprocessing_outputs(
        preprocess_dir,
        inventory_df,
        merged_raw_df,
        cleaned_df,
        column_type_report,
        duplicate_column_report,
        outlier_report,
        missing_value_report,
        preprocessing_context,
    )

    print("开始基于 cleaned_data_30s.csv 进行特征筛选...")
    candidate_X, filter_report, unknown_report, filter_stats, filter_shape_logs = basic_feature_filter(
        cleaned_df,
        column_types,
        nox_col,
        economizer_col,
    )
    feature_scores, method_logs, score_shape_logs = calculate_feature_scores(
        cleaned_df,
        candidate_X,
        nox_col,
        economizer_col,
    )
    feature_scores, selected_features, top_nox, top_economizer = select_final_features(feature_scores)

    feature_shape_logs = []
    feature_shape_logs.extend(filter_shape_logs)
    feature_shape_logs.extend(score_shape_logs)
    add_shape_log(
        feature_shape_logs,
        "最终模型输入特征集合",
        (cleaned_df.shape[0], candidate_X.shape[1]),
        (cleaned_df.shape[0], len(selected_features)),
        "selected_features.txt 仅包含最终模型输入特征列名",
    )

    feature_context = {
        "filter_report": filter_report,
        "unknown_report": unknown_report,
        "filter_stats": filter_stats,
        "method_logs": method_logs,
        "shape_logs": feature_shape_logs,
    }

    print("保存特征筛选输出...")
    save_feature_selection_outputs(
        feature_dir,
        feature_scores,
        selected_features,
        top_nox,
        top_economizer,
        feature_context,
    )

    print("处理完成。")
    print(f"预处理输出目录：{preprocess_dir}")
    print(f"特征筛选输出目录：{feature_dir}")


if __name__ == "__main__":
    main()
