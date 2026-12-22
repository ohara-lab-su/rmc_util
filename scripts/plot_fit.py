#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
K.NAKADA, kengo.nakada@gmail.com
"""

# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

import argparse
from pathlib import Path
from typing import Optional, Union

import matplotlib.pyplot as plt
from x_logger import XLogger

from rmc_util import RmcPotFit


def plot_sq(
    cfg_name: str,
    target_dir: Optional[str] = None,
    *,
    column: Union[str, int] = 2,
    dataset: Optional[str] = None,
    logger: Optional[XLogger] = None,
) -> Optional[bool]:
    """.fit の第1列を横軸に、指定列（既定は第2列）を描画する。

    Args:
        cfg_name: .fit の拡張子を除いた計算名。
        target_dir: 入出力のフォルダ。省略時はカレントディレクトリ。
        column: ファイルの列見出し、または1から始まる列番号。
        dataset: ファイルのデータセット見出し。省略時は最初のセット。
        logger: 読込みの結果を記録するロガー。
    """
    directory = Path.cwd()
    if target_dir is not None:
        directory = Path(target_dir)

    fit = RmcPotFit(fit_name=str(directory / f"{cfg_name}.fit"), logger=logger)
    if not fit.read_fit():
        return False

    if dataset is None:
        dataset = next(iter(fit.datasets))
    columns = list(fit.datasets[dataset])
    x = fit.get_column(1, dataset=dataset)
    y = fit.get_column(column, dataset=dataset)
    if isinstance(column, int):
        column = columns[column - 1]

    plt.figure()
    plt.plot(x, y)
    plt.xlabel(columns[0])
    plt.ylabel(column)
    plt.tight_layout()

    out_name = f"{cfg_name}_fit.png"
    if column == "S(Q) RMC++":
        out_name = f"{cfg_name}_sq.png"
    plt.savefig(directory / out_name, dpi=300)
    plt.show()
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=".fit の列を描画する。既定は最初のデータセットの第2列。",
    )
    parser.add_argument("path", nargs="*", metavar="DIR/CFG_NAME")
    parser.add_argument("--column", help="列見出し、または1から始まる列番号")
    parser.add_argument("--dataset", help="データセット見出し")
    args = parser.parse_args()

    target_dir = None
    cfg_name = "aaa"
    if len(args.path) > 2:
        parser.error("計算名、またはフォルダと計算名を指定してください")
    if args.path:
        cfg_name = args.path[-1]
    if len(args.path) == 2:
        target_dir = args.path[0]

    column = 2
    if args.column is not None:
        column = args.column
        if column.isdecimal():
            column = int(column)

    logger = XLogger(log_level="info", logger_name="plot_fit")
    try:
        plotted = plot_sq(
            cfg_name,
            target_dir,
            column=column,
            dataset=args.dataset,
            logger=logger,
        )
    except (KeyError, ValueError) as exc:
        parser.error(f"データセットまたは列の指定を確認してください: {exc}")
    if not plotted:
        parser.exit(1)
