#!/usr/bin/env python3
"""CIF を VASP POSCAR 形式に変換する。

Usage:
    python cif2poscar.py input[.cif] [output[.vasp] [element_info]]

element_info はカンマ区切りの元素順、または元素順を記したファイル名。
"""

import sys

from x_logger import XLogger

from rmc_util.util.cif2vasp import cif2vasp


def main() -> None:
    """入力と出力の基底名を受け取り、必要に応じて元素順を指定する。"""
    if len(sys.argv) < 2 or len(sys.argv) > 4:
        raise SystemExit(
            "Usage: python cif2poscar.py input[.cif] [output[.vasp] [element_info]]"
        )

    cif_name = sys.argv[1]
    vasp_name = None
    if len(sys.argv) >= 3:
        vasp_name = sys.argv[2]

    element_info = None
    if len(sys.argv) == 4:
        element_info = sys.argv[3]

    logger = XLogger(log_level="debug", logger_name="cif2poscar")
    try:
        converted = cif2vasp(
            cif_name=cif_name,
            vasp_name=vasp_name,
            element_info=element_info,
            logger=logger,
        )
    except ValueError as error:
        raise SystemExit(str(error)) from None
    if not converted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
