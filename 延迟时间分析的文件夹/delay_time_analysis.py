# -*- coding: utf-8 -*-
"""
基于最大信息系数（MIC）的 NOx 延迟时间分析。

本脚本只读取 cleaned_data_30s.csv，并只向“延迟时间分析的文件夹”写入结果。
如果缺少 minepy，则不使用近似方法替代 MIC，只生成依赖缺失说明。
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


# =========================
# 用户配置参数
# =========================

WORKSPACE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = WORKSPACE_DIR / "数据预处理" / "cleaned_data_30s.csv"
OUTPUT_DIR = WORKSPACE_DIR / "延迟时间分析的文件夹"

TIME_COL = "time"
TARGET_COL = "DCS4_@OvationControlBuilder@(dcs4_inputnox-6o2-b)"
EXCLUDE_COLS = {TIME_COL, TARGET_COL, "source_file", "source_folder"}

SAMPLE_INTERVAL_SECONDS = 30
MAX_LAG_MINUTES = 10
MIN_VALID_SAMPLES = 200

OUTPUT_ENCODING = "utf-8-sig"
RANDOM_STATE = 42


# =========================
# 输出文件
# =========================

RESULTS_FILE = OUTPUT_DIR / "delay_time_analysis_results.csv"
MATRIX_FILE = OUTPUT_DIR / "delay_time_mic_matrix.csv"
ALIGNED_FILE = OUTPUT_DIR / "delay_aligned_data_30s.csv"
TOP_FEATURES_FILE = OUTPUT_DIR / "delay_time_top_features.csv"
REPORT_FILE = OUTPUT_DIR / "delay_time_analysis_report.md"
REQUIREMENTS_FILE = OUTPUT_DIR / "requirements_delay_time_analysis.txt"


@dataclass(frozen=True)
class DependencyStatus:
    minepy_available: bool
    message: str


def ensure_output_dir() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def write_requirements_file() -> None:
    REQUIREMENTS_FILE.write_text(
        "\n".join(
            [
                "pandas",
                "numpy",
                "minepy",
                "",
            ]
        ),
        encoding="utf-8",
    )


def read_header(path: Path) -> list[str]:
    return list(pd.read_csv(path, nrows=0).columns)


def check_minepy() -> tuple[DependencyStatus, Any | None]:
    try:
        from minepy import MINE  # type: ignore
    except ImportError as exc:
        return (
            DependencyStatus(
                minepy_available=False,
                message=(
                    "缺少严格 MIC 依赖 minepy，已停止计算。"
                    f" 导入失败原因：{exc}"
                ),
            ),
            None,
        )
    return DependencyStatus(minepy_available=True, message="minepy 可用。"), MINE


def write_blocking_report(reason: str, columns: list[str] | None = None) -> None:
    column_note = ""
    if columns is not None:
        column_note = f"\n- cleaned_data_30s.csv 表头列数：{len(columns)}\n"

    REPORT_FILE.write_text(
        "\n".join(
            [
                "# 延迟时间分析报告",
                "",
                "## 执行状态",
                "",
                "本次未进行 MIC 延迟时间计算。",
                "",
                f"原因：{reason}",
                column_note.rstrip(),
                "",
                "## 配置",
                "",
                f"- 输入文件：`{INPUT_FILE}`",
                f"- 输出目录：`{OUTPUT_DIR}`",
                f"- NOx 目标列：`{TARGET_COL}`",
                f"- 时间列：`{TIME_COL}`",
                f"- 延迟搜索范围：0-{MAX_LAG_MINUTES} min",
                f"- 采样间隔：{SAMPLE_INTERVAL_SECONDS} s",
                f"- 缺失值策略：逐对删除，不再次插值",
                f"- 最小有效样本数阈值：{MIN_VALID_SAMPLES}",
                "",
                "## 依赖说明",
                "",
                "本项目要求严格使用 `minepy` 计算最大信息系数（MIC）。",
                "如果缺少该依赖，请先安装 `minepy` 后重新运行本脚本。",
                "",
            ]
        ),
        encoding="utf-8",
    )


def candidate_lags() -> list[dict[str, float | int]]:
    max_steps = int(MAX_LAG_MINUTES * 60 / SAMPLE_INTERVAL_SECONDS)
    return [
        {
            "lag_steps": step,
            "lag_seconds": step * SAMPLE_INTERVAL_SECONDS,
            "lag_minutes": step * SAMPLE_INTERVAL_SECONDS / 60,
        }
        for step in range(max_steps + 1)
    ]


def interval_stats(time_series: pd.Series) -> dict[str, Any]:
    parsed = pd.to_datetime(time_series, errors="coerce")
    valid = parsed.dropna().sort_values()
    diffs = valid.diff().dropna().dt.total_seconds()
    if diffs.empty:
        return {
            "valid_time_count": int(valid.shape[0]),
            "invalid_time_count": int(parsed.isna().sum()),
            "median_interval_seconds": np.nan,
            "mode_interval_seconds": np.nan,
            "min_interval_seconds": np.nan,
            "max_interval_seconds": np.nan,
        }

    mode_values = diffs.mode()
    return {
        "valid_time_count": int(valid.shape[0]),
        "invalid_time_count": int(parsed.isna().sum()),
        "median_interval_seconds": float(diffs.median()),
        "mode_interval_seconds": float(mode_values.iloc[0]) if not mode_values.empty else np.nan,
        "min_interval_seconds": float(diffs.min()),
        "max_interval_seconds": float(diffs.max()),
    }


def normalize_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def is_usable_numeric_feature(series: pd.Series) -> bool:
    numeric = normalize_numeric(series)
    return numeric.notna().sum() >= MIN_VALID_SAMPLES and numeric.nunique(dropna=True) > 1


def calculate_mic(MINE: Any, x: np.ndarray, y: np.ndarray) -> float:
    mine = MINE(alpha=0.6, c=15)
    mine.compute_score(x, y)
    return float(mine.mic())


def analyze_feature(
    feature_name: str,
    feature_series: pd.Series,
    target_series: pd.Series,
    lags: list[dict[str, float | int]],
    MINE: Any,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    feature_numeric = normalize_numeric(feature_series)

    for lag in lags:
        lag_steps = int(lag["lag_steps"])
        shifted_feature = feature_numeric.shift(lag_steps)
        candidate = pd.DataFrame({"x": shifted_feature, "y": target_series}).dropna()
        candidate_count = max(int(len(feature_numeric) - lag_steps), 0)
        valid_count = int(candidate.shape[0])
        retention_ratio = valid_count / candidate_count if candidate_count > 0 else np.nan

        row: dict[str, Any] = {
            "feature": feature_name,
            "lag_steps": lag_steps,
            "lag_seconds": int(lag["lag_seconds"]),
            "lag_minutes": float(lag["lag_minutes"]),
            "mic": np.nan,
            "valid_sample_count": valid_count,
            "candidate_sample_count": candidate_count,
            "retention_ratio": retention_ratio,
            "status": "ok",
            "error": "",
        }

        if valid_count < MIN_VALID_SAMPLES:
            row["status"] = "样本不足"
            row["error"] = f"有效样本数 {valid_count} 小于阈值 {MIN_VALID_SAMPLES}"
            rows.append(row)
            continue

        if candidate["x"].nunique(dropna=True) <= 1 or candidate["y"].nunique(dropna=True) <= 1:
            row["status"] = "常量序列"
            row["error"] = "特征或目标在当前延迟下有效样本中只有一个取值"
            rows.append(row)
            continue

        try:
            row["mic"] = calculate_mic(
                MINE,
                candidate["x"].to_numpy(dtype=float),
                candidate["y"].to_numpy(dtype=float),
            )
        except Exception as exc:  # noqa: BLE001 - 需要把每个失败组合写入报告
            row["status"] = "MIC计算失败"
            row["error"] = str(exc)

        rows.append(row)

    return rows


def choose_best_rows(matrix_df: pd.DataFrame) -> pd.DataFrame:
    best_rows: list[dict[str, Any]] = []

    for feature, group in matrix_df.groupby("feature", sort=False):
        ok_group = group[group["status"].eq("ok") & group["mic"].notna()].copy()

        if ok_group.empty:
            status_counts = group["status"].value_counts().to_dict()
            best_rows.append(
                {
                    "feature": feature,
                    "best_lag_steps": np.nan,
                    "best_lag_seconds": np.nan,
                    "best_lag_minutes": np.nan,
                    "max_mic": np.nan,
                    "best_valid_sample_count": np.nan,
                    "best_candidate_sample_count": np.nan,
                    "best_retention_ratio": np.nan,
                    "calculated_lag_count": 0,
                    "skipped_lag_count": int(group.shape[0]),
                    "best_lag_tie_count": 0,
                    "reliability_note": f"无可用 MIC 结果；状态统计：{status_counts}",
                }
            )
            continue

        ok_group = ok_group.sort_values(["mic", "lag_minutes"], ascending=[False, True])
        best = ok_group.iloc[0]
        max_mic = float(best["mic"])
        tie_count = int(np.isclose(ok_group["mic"].to_numpy(dtype=float), max_mic).sum())
        skipped_count = int(group.shape[0] - ok_group.shape[0])

        reliability_note = "ok"
        if skipped_count > ok_group.shape[0]:
            reliability_note = "部分延迟样本不足或计算失败，结果需谨慎解释"

        best_rows.append(
            {
                "feature": feature,
                "best_lag_steps": int(best["lag_steps"]),
                "best_lag_seconds": int(best["lag_seconds"]),
                "best_lag_minutes": float(best["lag_minutes"]),
                "max_mic": max_mic,
                "best_valid_sample_count": int(best["valid_sample_count"]),
                "best_candidate_sample_count": int(best["candidate_sample_count"]),
                "best_retention_ratio": float(best["retention_ratio"]),
                "calculated_lag_count": int(ok_group.shape[0]),
                "skipped_lag_count": skipped_count,
                "best_lag_tie_count": tie_count,
                "reliability_note": reliability_note,
            }
        )

    return pd.DataFrame(best_rows).sort_values(["max_mic", "feature"], ascending=[False, True])


def lagged_column_name(feature: str, lag_minutes: float) -> str:
    return f"{feature}__lag_{lag_minutes:g}min"


def build_aligned_data(
    df: pd.DataFrame,
    results_df: pd.DataFrame,
    target_series: pd.Series,
) -> pd.DataFrame:
    aligned = pd.DataFrame(
        {
            TIME_COL: df[TIME_COL],
            f"{TARGET_COL}__t": target_series,
        }
    )

    usable_results = results_df[results_df["max_mic"].notna()].copy()
    for _, row in usable_results.iterrows():
        feature = str(row["feature"])
        lag_steps = int(row["best_lag_steps"])
        lag_minutes = float(row["best_lag_minutes"])
        aligned[lagged_column_name(feature, lag_minutes)] = normalize_numeric(df[feature]).shift(lag_steps)

    return aligned


def write_report(
    dependency_status: DependencyStatus,
    input_shape: tuple[int, int],
    feature_count: int,
    skipped_non_numeric: list[str],
    time_stats: dict[str, Any],
    matrix_df: pd.DataFrame,
    results_df: pd.DataFrame,
) -> None:
    top_lines = []
    top_df = results_df.head(20)
    for _, row in top_df.iterrows():
        if pd.isna(row["max_mic"]):
            continue
        top_lines.append(
            (
                f"| `{row['feature']}` | {row['best_lag_minutes']:.1f} | "
                f"{row['max_mic']:.6f} | {int(row['best_valid_sample_count'])} |"
            )
        )

    status_counts = matrix_df["status"].value_counts().to_dict()

    report = [
        "# 延迟时间分析报告",
        "",
        "## 执行状态",
        "",
        "- 状态：已完成严格 MIC 延迟时间分析",
        f"- MIC 依赖：{dependency_status.message}",
        f"- 输入文件：`{INPUT_FILE}`",
        f"- 输出目录：`{OUTPUT_DIR}`",
        f"- 数据规模：{input_shape[0]} 行，{input_shape[1]} 列",
        f"- NOx 目标列：`{TARGET_COL}`",
        f"- 输入特征数：{feature_count}",
        f"- 跳过的非数值或不可用特征数：{len(skipped_non_numeric)}",
        "",
        "## 延迟与缺失值策略",
        "",
        f"- 延迟搜索范围：0-{MAX_LAG_MINUTES} min",
        f"- 延迟步长：{SAMPLE_INTERVAL_SECONDS} s",
        "- 候选延迟：0, 0.5, 1.0, ..., 10.0 min",
        "- 缺失值处理：逐对删除，不再次插值",
        f"- 最小有效样本数阈值：{MIN_VALID_SAMPLES}",
        "",
        "## 时间间隔检查",
        "",
        f"- 有效时间数量：{time_stats['valid_time_count']}",
        f"- 无效时间数量：{time_stats['invalid_time_count']}",
        f"- 中位时间间隔秒数：{time_stats['median_interval_seconds']}",
        f"- 众数时间间隔秒数：{time_stats['mode_interval_seconds']}",
        f"- 最小时间间隔秒数：{time_stats['min_interval_seconds']}",
        f"- 最大时间间隔秒数：{time_stats['max_interval_seconds']}",
        "",
        "## 计算状态统计",
        "",
        f"- 特征-延迟组合状态统计：{status_counts}",
        "",
        "## Top 20 延迟相关特征",
        "",
        "| 特征 | 最佳延迟(min) | 最大MIC | 有效样本数 |",
        "| --- | ---: | ---: | ---: |",
        *top_lines,
        "",
        "## 输出文件",
        "",
        f"- `{RESULTS_FILE.name}`：每个特征的最佳延迟时间和最大 MIC",
        f"- `{MATRIX_FILE.name}`：所有特征在所有候选延迟下的 MIC 明细",
        f"- `{ALIGNED_FILE.name}`：按最佳延迟重构后的建模数据",
        f"- `{TOP_FEATURES_FILE.name}`：按最大 MIC 排序的特征表",
        f"- `{REQUIREMENTS_FILE.name}`：运行严格 MIC 所需依赖",
        "",
    ]

    if skipped_non_numeric:
        preview = "\n".join(f"- `{name}`" for name in skipped_non_numeric[:50])
        report.extend(
            [
                "## 跳过的特征预览",
                "",
                preview,
                "",
            ]
        )

    REPORT_FILE.write_text("\n".join(report), encoding="utf-8")


def run_analysis() -> None:
    ensure_output_dir()
    write_requirements_file()

    if not INPUT_FILE.exists():
        write_blocking_report(f"输入文件不存在：{INPUT_FILE}")
        print(f"输入文件不存在：{INPUT_FILE}")
        return

    columns = read_header(INPUT_FILE)
    if TARGET_COL not in columns:
        write_blocking_report(f"NOx 目标列不存在：{TARGET_COL}", columns=columns)
        print(f"NOx 目标列不存在：{TARGET_COL}")
        return
    if TIME_COL not in columns:
        write_blocking_report(f"时间列不存在：{TIME_COL}", columns=columns)
        print(f"时间列不存在：{TIME_COL}")
        return

    dependency_status, MINE = check_minepy()
    if MINE is None:
        write_blocking_report(dependency_status.message, columns=columns)
        print(dependency_status.message)
        return

    print("开始读取 cleaned_data_30s.csv ...")
    df = pd.read_csv(INPUT_FILE, low_memory=False)

    print("开始解析时间列并排序 ...")
    df[TIME_COL] = pd.to_datetime(df[TIME_COL], errors="coerce")
    df = df.sort_values(TIME_COL, kind="mergesort").reset_index(drop=True)

    time_stats = interval_stats(df[TIME_COL])
    target_series = normalize_numeric(df[TARGET_COL])
    if target_series.notna().sum() < MIN_VALID_SAMPLES:
        write_blocking_report(
            f"NOx 目标列有效样本数不足：{int(target_series.notna().sum())}",
            columns=columns,
        )
        print("NOx 目标列有效样本数不足。")
        return

    candidate_features = [col for col in df.columns if col not in EXCLUDE_COLS]
    usable_features: list[str] = []
    skipped_features: list[str] = []
    for col in candidate_features:
        if is_usable_numeric_feature(df[col]):
            usable_features.append(col)
        else:
            skipped_features.append(col)

    lags = candidate_lags()
    matrix_rows: list[dict[str, Any]] = []

    print(f"开始 MIC 延迟分析：{len(usable_features)} 个特征，{len(lags)} 个候选延迟 ...")
    for index, feature in enumerate(usable_features, start=1):
        print(f"[{index}/{len(usable_features)}] {feature}")
        matrix_rows.extend(analyze_feature(feature, df[feature], target_series, lags, MINE))

    matrix_df = pd.DataFrame(matrix_rows)
    results_df = choose_best_rows(matrix_df)
    top_df = results_df[results_df["max_mic"].notna()].copy()

    print("开始写入结果文件 ...")
    matrix_df.to_csv(MATRIX_FILE, index=False, encoding=OUTPUT_ENCODING)
    results_df.to_csv(RESULTS_FILE, index=False, encoding=OUTPUT_ENCODING)
    top_df.to_csv(TOP_FEATURES_FILE, index=False, encoding=OUTPUT_ENCODING)

    aligned_df = build_aligned_data(df, results_df, target_series)
    aligned_df.to_csv(ALIGNED_FILE, index=False, encoding=OUTPUT_ENCODING)

    write_report(
        dependency_status=dependency_status,
        input_shape=df.shape,
        feature_count=len(usable_features),
        skipped_non_numeric=skipped_features,
        time_stats=time_stats,
        matrix_df=matrix_df,
        results_df=results_df,
    )

    print(f"延迟时间分析完成，结果已输出到：{OUTPUT_DIR}")


if __name__ == "__main__":
    try:
        run_analysis()
    except KeyboardInterrupt:
        print("用户中断运行。")
        sys.exit(130)
