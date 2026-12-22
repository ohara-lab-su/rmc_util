#!/usr/bin/env python
"""CFG を VASP POSCAR 形式へ変換する。

Usage:
    cfg2poscar.py aaa[.cfg] [Ni,Fe,O]
    cfg2poscar.py config.yml

CFG を直接指定して元素順を省略すると、元素記号行のない POSCAR を出力する。
"""

import argparse
import shutil
from pathlib import Path

from x_logger import XLogger

from rmc_util.config import Config
from rmc_util.util.cfg2poscar import cfg2poscar


# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
def main() -> None:
    """同じ基底名の .vasp を作り、作業ディレクトリの POSCAR にコピーする。"""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input_name", metavar="cfg_name[.cfg] | config.yml")
    parser.add_argument(
        "element_info",
        nargs="?",
        help="CFG 型順の元素記号 (Ni,Fe,O) または元素順を記したファイル",
    )
    args = parser.parse_args()

    suffix = Path(args.input_name).suffix
    if suffix.lower() == ".cif":
        parser.error(
            f"CIF の変換には cif2poscar.py を使用してください: {args.input_name}"
        )

    cfg_name = args.input_name
    element_info = args.element_info

    if suffix.lower() in (".yml", ".yaml"):
        if element_info is not None:
            parser.error("YAML を使う場合、元素順は設定ファイルに記述してください。")
        config = Config(args.input_name)
        cfg_name = config.cfg_name
        element_info = config.element_info

    if cfg_name.endswith(".cfg"):
        cfg_name = cfg_name[:-4]

    logger = XLogger(log_level="debug", logger_name="cfg2poscar")
    if not cfg2poscar(
        cfg_name=cfg_name,
        element_info=element_info,
        logger=logger,
    ):
        raise SystemExit(1)

    # xxx.vasp を POSCAR 名でもコピー
    shutil.copy(f"{cfg_name}.vasp", "POSCAR")


if __name__ == "__main__":
    main()
