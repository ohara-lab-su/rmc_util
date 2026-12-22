#!/usr/bin/env python
"""CIF を VASP POSCAR 形式に変換する。

Usage:
    python cif2poscar.py [--sort] input[.cif] [output[.vasp] [element_info]]

element_info はカンマ区切りの元素順、または元素順を記したファイル名。
省略すると CIF の原子サイトで各元素が最初に現れる順を使う。
--sort は元素記号の英字順を使う。
"""

import argparse

from x_logger import XLogger

from rmc_util.util.cif2vasp import cif2vasp


# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
def main() -> None:
    """入力と出力の基底名を受け取り、必要に応じて元素順を指定する。"""
    parser = argparse.ArgumentParser(description="CIF を VASP POSCAR 形式に変換します。")
    parser.add_argument("cif_name", metavar="input[.cif]")
    parser.add_argument(
        "vasp_name",
        nargs="?",
        metavar="output[.vasp]",
        help="出力名。省略時は入力と同じ基底名の .vasp",
    )
    parser.add_argument(
        "element_info",
        nargs="?",
        help="カンマ区切りの元素順、またはファイル名",
    )
    parser.add_argument(
        "--sort",
        action="store_true",
        help="元素記号の英字順で出力します。element_info との併用はできません。",
    )
    args = parser.parse_args()

    logger = XLogger(log_level="debug", logger_name="cif2poscar")
    try:
        converted = cif2vasp(
            cif_name=args.cif_name,
            vasp_name=args.vasp_name,
            element_info=args.element_info,
            logger=logger,
            sort_elements=args.sort,
        )
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
    if not converted:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
