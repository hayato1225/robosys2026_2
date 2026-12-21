# SPDX-FileCopyrightText: 2026 Tsukada Hayato
# SPDX-License-Identifier: BSD-3-Clause

"""Utility functions for reading numeric columns from CSV files."""

import csv
import math
from pathlib import Path
from typing import List, Tuple, Union


def load_csv_column(
    csv_path: Union[str, Path],
    column: Union[int, str] = 0,
    has_header: bool = True,
) -> Tuple[List[float], int]:
    """Read numeric values from a specified column in a CSV file.

    Returns a tuple of (valid_values, skipped_count).
    Empty lines are ignored silently, while missing cells, non-numeric values,
    and NaN/Inf values are counted as skipped.
    """
    path = Path(csv_path)
    values: List[float] = []
    skipped = 0

    with path.open(mode='r', encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)

        if has_header:
            header = next(reader, None)
            if header is None:
                return [], 0

            cleaned_header = [name.strip() for name in header]
            if isinstance(column, int) and not isinstance(column, bool):
                col_index = column
            else:
                col_name = str(column).strip()
                if col_name not in cleaned_header:
                    raise ValueError(
                        f"Column '{col_name}' not found in header: {cleaned_header}"
                    )
                col_index = cleaned_header.index(col_name)

            if col_index < 0 or col_index >= len(cleaned_header):
                raise ValueError(f'Column index out of range: {col_index}')
        else:
            if isinstance(column, int) and not isinstance(column, bool):
                col_index = column
            else:
                try:
                    col_index = int(column)
                except ValueError as exc:
                    raise ValueError(
                        'Specify an integer column index when has_header=False.'
                    ) from exc

            if col_index < 0:
                raise ValueError(f'Column index must be non-negative: {col_index}')

        for row in reader:
            # 空行・空白のみの行は無視する
            if not row or all(cell.strip() == '' for cell in row):
                continue

            if col_index >= len(row):
                skipped += 1
                continue

            raw = row[col_index].strip()
            if raw == '':
                skipped += 1
                continue

            try:
                value = float(raw)
            except ValueError:
                skipped += 1
                continue

            # NaN や Inf を統計計算に混ぜない
            if not math.isfinite(value):
                skipped += 1
                continue

            values.append(value)

    return values, skipped


if __name__ == '__main__':
    # 単体での動作確認用
    data, skipped_rows = load_csv_column('sample.csv', column='value', has_header=True)
    print(f'values: {data}')
    print(f'skipped: {skipped_rows}')
