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

from rmc_util import Config, RmcPotFit


def plot_sq(
    cfg_name: str,
    target_dir: Optional[str] = None,
    *,
    column: Optional[Union[str, int]] = None,
    dataset: Optional[str] = None,
    logger: Optional[XLogger] = None,
) -> Optional[bool]:
    """計算と規格化実験の S(Q) を重ね描きする。列・表の指定で個別列を描く。

    Args:
        cfg_name: .fit の拡張子を除いた計算名。
        target_dir: 入出力のフォルダ。省略時はカレントディレクトリ。
        column: 個別に描く列の見出し、または1から始まる列番号。
        dataset: 個別に描く表の見出し。表だけを指定した場合は第2列を描く。
        logger: 読込みの結果を記録するロガー。
    """
    directory = Path.cwd()
    if target_dir is not None:
        directory = Path(target_dir)

    fit = RmcPotFit(fit_name=str(directory / f"{cfg_name}.fit"), logger=logger)
    if not fit.read_fit():
        return False

    # 通常起動では、従来どおり計算と規格化実験の S(Q) を比較する。
    if column is None and dataset is None:
        calculated = fit.get_S_calc()
        experimental = fit.get_S_exp()
        if not fit.Q or not calculated or not experimental:
            raise ValueError(
                "計算値と規格化実験値を比較できる S(Q) または F(Q) の表がありません"
            )
        plt.figure()
        plt.plot(fit.Q, calculated, label="S_calc")
        plt.plot(fit.Q, experimental, label="S_exp")
        plt.xlabel("Q")
        plt.ylabel("S(Q)")
        plt.legend()
        out_name = f"{cfg_name}_sq.png"
    else:
        if column is None:
            column = 2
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
        out_name = f"{cfg_name}_fit.png"
        if column == "S(Q) RMC++":
            out_name = f"{cfg_name}_sq.png"

    plt.tight_layout()
    plt.savefig(directory / out_name, dpi=300)
    plt.show()
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="計算と規格化実験の S(Q) を重ね描きする。列・表の指定で個別列を描く。",
    )
    parser.add_argument(
        "path",
        nargs="*",
        metavar="DIR/CFG_NAME",
        help="計算名、またはフォルダーと計算名。省略時は現在のフォルダーから選ぶ",
    )
    parser.add_argument("--column", help="列見出し、または1から始まる列番号")
    parser.add_argument("--dataset", help="データセット見出し")
    args = parser.parse_args()

    target_dir = None
    if len(args.path) > 2:
        parser.error("計算名、またはフォルダと計算名を指定してください")
    if len(args.path) == 2:
        target_dir = args.path[0]

    column = args.column
    if column is not None and column.isdecimal():
        column = int(column)

    logger = XLogger(log_level="info", logger_name="plot_fit")
    try:
        if args.path:
            cfg_name = args.path[-1]
        else:
            cfg_name = Config.resolve_plot_cfg_name(".fit")
        plotted = plot_sq(
            cfg_name,
            target_dir,
            column=column,
            dataset=args.dataset,
            logger=logger,
        )
    except (FileNotFoundError, KeyError, ValueError) as exc:
        parser.error(f".fit を描画できません: {exc}")
    if not plotted:
        parser.exit(1)
