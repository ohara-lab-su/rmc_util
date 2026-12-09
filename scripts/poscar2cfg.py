#!/usr/bin/env python3
"""POSCAR を RMC_POT CFG へ変換する。

CFG の型番号は入力 POSCAR の元素ブロック順に対応する。

Usage:
    poscar2cfg.py input.vasp aaa
    poscar2cfg.py aaa
    poscar2cfg.py
"""

import sys

from x_logger import XLogger

from rmc_util.util.poscar2cfg import poscar2cfg


def main() -> None:
    """入力ファイル名と出力の基底名を選び、.cfg を作る。"""
    if len(sys.argv) >= 3:
        poscar_name = sys.argv[1]
        cfg_name = sys.argv[2]
    elif len(sys.argv) == 2:
        poscar_name = "POSCAR"
        cfg_name = sys.argv[1]
    else:
        poscar_name = "POSCAR"
        cfg_name = "POSCAR"

    logger = XLogger(log_level="debug", logger_name="poscar2cfg")
    converted = poscar2cfg(
        cfg_name=cfg_name,
        poscar_name=poscar_name,
        logger=logger,
    )
    if not converted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
