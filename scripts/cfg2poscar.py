#!/usr/bin/env python3
"""CFG を VASP POSCAR 形式へ変換する。

Usage:
    cfg2poscar.py aaa Ni,Fe,O
    cfg2poscar.py config.yml
"""

import shutil
import sys
from pathlib import Path

from x_logger import XLogger

from rmc_util.config import Config
from rmc_util.util.cfg2poscar import cfg2poscar


def main() -> None:
    """同じ基底名の .vasp と POSCAR を作り、既存 POSCAR を退避する。"""
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        raise SystemExit("Usage: cfg2poscar.py aaa Ni,Fe,O または cfg2poscar.py config.yml")

    input_name = sys.argv[1]
    if Path(input_name).suffix.lower() == ".cif":
        raise SystemExit(f"CIF の変換には cif2poscar.py を使用してください: {input_name}")

    if len(sys.argv) == 3:
        cfg_name = input_name
        element_info = sys.argv[2].split(",")
    else:
        config = Config(input_name)
        cfg_name = config.cfg_name
        element_info = config.element_info

    logger = XLogger(log_level="debug", logger_name="cfg2poscar")
    converted = cfg2poscar(
        cfg_name=cfg_name,
        element_info=element_info,
        logger=logger,
    )
    if not converted:
        raise SystemExit(1)

    if Path("POSCAR").exists():
        shutil.copy("POSCAR", "POSCAR.bak")
    shutil.copy(f"{cfg_name}.vasp", "POSCAR")


if __name__ == "__main__":
    main()
