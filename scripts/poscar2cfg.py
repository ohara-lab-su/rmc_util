#!/usr/bin/env python
"""POSCAR を RMC_POT CFG へ変換する。

CFG の型番号は入力 POSCAR の元素ブロック順に対応する。

Usage:
    poscar2cfg.py xxx.vasp bbb    # xxx.vasp → bbb.cfg
    poscar2cfg.py xxx.vasp        # xxx.vasp → xxx.cfg
    poscar2cfg.py xxx             # POSCAR → xxx.cfg
    poscar2cfg.py aaa bbb         # aaa → bbb.cfg
    poscar2cfg.py                 # POSCAR → POSCAR.cfg
"""

import argparse

from x_logger import XLogger

from rmc_util.util.poscar2cfg import poscar2cfg


# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
def main() -> None:
    """入力ファイル名と出力の基底名を選び、.cfg を作る。"""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "name",
        nargs="?",
        default="POSCAR",
        help="入力ファイル。単独で .vasp 以外を指定すると POSCAR からの出力名",
    )
    parser.add_argument("cfg_name", nargs="?", help="出力名（.cfg は省略可）")
    args = parser.parse_args()

    poscar_name = "POSCAR"
    cfg_name = args.name

    if args.cfg_name is not None:
        poscar_name = args.name
        cfg_name = args.cfg_name

    elif args.name.lower().endswith(".vasp"):
        poscar_name = args.name
        cfg_name = args.name[:-5]

    if cfg_name.endswith(".cfg"):
        cfg_name = cfg_name[:-4]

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
