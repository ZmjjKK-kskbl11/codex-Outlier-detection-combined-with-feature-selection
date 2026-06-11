from pathlib import Path
import csv
import pandas as pd


# =========================
# 1. 读取文件夹
# =========================
ROOT_DIR = Path(r"F:\机器学习-codex\原始数据\风门开度")

# =========================
# 2. 输出也放到当前文件夹下
# =========================
OUTPUT_DIR = ROOT_DIR

STRIP_COLUMN_NAME = True
ENCODINGS = ["utf-8-sig", "utf-8", "gbk", "gb18030"]

# 这些是程序自己生成的结果文件，防止下次运行时又把它们当成原始 CSV 读取
OUTPUT_FILE_NAMES = {
    "all_columns_inventory.csv",
    "duplicate_columns_summary.csv",
    "duplicate_columns_detail.csv",
    "read_errors.csv",
}


def read_csv_header(csv_path: Path):
    """
    只读取 CSV 表头，不读取完整数据。
    """
    last_error = None

    for enc in ENCODINGS:
        try:
            with open(csv_path, "r", encoding=enc, newline="") as f:
                sample = f.read(4096)
                f.seek(0)

                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
                except csv.Error:
                    dialect = csv.excel

                reader = csv.reader(f, dialect)

                for row in reader:
                    if any(str(cell).strip() for cell in row):
                        return row, enc

                return [], enc

        except Exception as e:
            last_error = e

    raise RuntimeError(f"无法读取文件表头：{last_error}")


def normalize_column_name(name):
    """
    规范化列名。
    这里只去掉前后空格，不改大小写，避免误判。
    """
    name = "" if name is None else str(name)

    if STRIP_COLUMN_NAME:
        name = name.strip()

    return name


def main():
    csv_files = sorted(ROOT_DIR.rglob("*.csv"))

    all_records = []
    error_records = []

    for csv_file in csv_files:
        # 跳过程序自己生成的结果文件
        if csv_file.name in OUTPUT_FILE_NAMES:
            continue

        try:
            header, encoding = read_csv_header(csv_file)

            if len(header) <= 1:
                error_records.append({
                    "file_path": str(csv_file),
                    "error": "表头列数小于等于1，只有时间列或空文件",
                })
                continue

            # 第一列是时间列，不参与重复判断
            time_col = header[0]
            data_columns = header[1:]

            for idx, raw_col_name in enumerate(data_columns, start=2):
                col_name = normalize_column_name(raw_col_name)

                if col_name == "":
                    col_name = "<空列名>"

                all_records.append({
                    "column_name": col_name,
                    "original_column_name": raw_col_name,
                    "file_name": csv_file.name,
                    "file_path": str(csv_file),
                    "folder": str(csv_file.parent),
                    "column_position": idx,
                    "time_column": time_col,
                    "encoding": encoding,
                })

        except Exception as e:
            error_records.append({
                "file_path": str(csv_file),
                "error": str(e),
            })

    if not all_records:
        print("没有找到可分析的数据列。")
        return

    df = pd.DataFrame(all_records)

    # 所有数据列清单
    all_columns_path = OUTPUT_DIR / "all_columns_inventory.csv"
    df.to_csv(all_columns_path, index=False, encoding="utf-8-sig")

    # 统计每个列名出现在哪些文件中
    summary = (
        df.groupby("column_name")
        .agg(
            total_occurrences=("column_name", "size"),
            file_count=("file_path", "nunique"),
            files=("file_path", lambda x: " | ".join(sorted(set(x)))),
            folders=("folder", lambda x: " | ".join(sorted(set(x)))),
        )
        .reset_index()
    )

    # 跨文件重复：同一个列名出现在多个 CSV 文件中
    cross_file_duplicate_names = set(
        summary.loc[summary["file_count"] > 1, "column_name"]
    )

    # 同文件内部重复：同一个 CSV 文件内部也出现重复列名
    within_file_count = (
        df.groupby(["column_name", "file_path"])
        .size()
        .reset_index(name="count_in_same_file")
    )

    within_duplicate_names = set(
        within_file_count.loc[
            within_file_count["count_in_same_file"] > 1,
            "column_name"
        ]
    )

    all_duplicate_names = cross_file_duplicate_names | within_duplicate_names

    def get_duplicate_type(col_name):
        in_cross = col_name in cross_file_duplicate_names
        in_within = col_name in within_duplicate_names

        if in_cross and in_within:
            return "跨文件重复 + 同文件内部重复"
        elif in_cross:
            return "跨文件重复"
        elif in_within:
            return "同文件内部重复"
        else:
            return "不重复"

    duplicate_summary = summary[
        summary["column_name"].isin(all_duplicate_names)
    ].copy()

    duplicate_summary["duplicate_type"] = duplicate_summary["column_name"].apply(
        get_duplicate_type
    )

    duplicate_summary = duplicate_summary[
        [
            "column_name",
            "duplicate_type",
            "total_occurrences",
            "file_count",
            "files",
            "folders",
        ]
    ].sort_values(
        by=["file_count", "total_occurrences", "column_name"],
        ascending=[False, False, True]
    )

    duplicate_summary_path = OUTPUT_DIR / "duplicate_columns_summary.csv"
    duplicate_summary.to_csv(
        duplicate_summary_path,
        index=False,
        encoding="utf-8-sig"
    )

    duplicate_detail = df[
        df["column_name"].isin(all_duplicate_names)
    ].copy()

    duplicate_detail["duplicate_type"] = duplicate_detail["column_name"].apply(
        get_duplicate_type
    )

    duplicate_detail = duplicate_detail.sort_values(
        by=["column_name", "file_path", "column_position"]
    )

    duplicate_detail_path = OUTPUT_DIR / "duplicate_columns_detail.csv"
    duplicate_detail.to_csv(
        duplicate_detail_path,
        index=False,
        encoding="utf-8-sig"
    )

    if error_records:
        error_df = pd.DataFrame(error_records)
        error_path = OUTPUT_DIR / "read_errors.csv"
        error_df.to_csv(error_path, index=False, encoding="utf-8-sig")

    print("检查完成！")
    print(f"读取文件夹：{ROOT_DIR}")
    print(f"扫描到 CSV 文件数量：{len(csv_files)}")
    print(f"扫描到数据列数量：{len(df)}")
    print(f"发现重复列名数量：{len(duplicate_summary)}")
    print()
    print("输出文件：")
    print(f"1. 所有列清单：{all_columns_path}")
    print(f"2. 重复列汇总：{duplicate_summary_path}")
    print(f"3. 重复列详细位置：{duplicate_detail_path}")

    if error_records:
        print(f"4. 读取失败文件：{OUTPUT_DIR / 'read_errors.csv'}")


if __name__ == "__main__":
    main()