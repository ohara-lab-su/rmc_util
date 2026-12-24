#!/usr/bin/env python
"""POSCAR を RMC_POT CFG へ変換する。

CFG の型番号は入力 POSCAR の原子数行の順に対応する。
元素記号行のない VASP4 も変換できる。

Usage:
    poscar2cfg.py xxx.vasp bbb    # xxx.vasp → bbb.cfg
    poscar2cfg.py xxx.vasp        # xxx.vasp → xxx.cfg
    poscar2cfg.py xxx             # POSCAR → xxx.cfg
    poscar2cfg.py aaa bbb         # aaa → bbb.cfg
    poscar2cfg.py                 # POSCAR → POSCAR.cfg
"""

import argparse
from pathlib import Path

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

    if (
        not cfg_name.strip()
        or cfg_name.endswith("/")
        or Path(cfg_name).name.lower() in ("", ".cfg", "..")
    ):
        parser.error(f"出力 CFG のファイル名を指定してください: {cfg_name!r}")
    if cfg_name.lower().endswith(".cfg"):
        cfg_name = cfg_name[:-4]

    source = Path(poscar_name)
    output = Path(f"{cfg_name}.cfg")
    if not source.is_file():
        parser.error(f"入力 POSCAR が見つからないか、通常ファイルではありません: {source}")
    if not output.parent.is_dir() or (output.exists() and not output.is_file()):
        parser.error(f"出力 CFG のファイル名と親ディレクトリを確認してください: {output}")

    logger = XLogger(log_level="info", logger_name="poscar2cfg")
    logger.info(f"Converting POSCAR to CFG: {source} → {output}")
    try:
        if output.exists() and output.samefile(source):
            parser.error(f"出力先が入力 POSCAR と同じファイルです: {output}")

        converted = poscar2cfg(cfg_name=cfg_name, poscar_name=poscar_name, logger=logger)
    except ImportError:
        parser.exit(
            1,
            "POSCAR → CFG の変換ライブラリを読み込めません。"
            "この Python の rmc-dft（0.8.0 以上）と vasp-util の導入版を"
            "確認してください。POSCAR 変換の依存指定は rmc-util[poscar] です。\n",
        )
    except IndexError:
        parser.exit(1, f"POSCAR のヘッダーまたは座標行が不足しています: {source}\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"POSCAR → CFG に失敗しました ({source} → {output}): {exc}\n")
    if not converted:
        parser.exit(1, f"POSCAR → CFG に失敗しました: {source} → {output}\n")
    logger.info(f"Conversion complete: {output}")


if __name__ == "__main__":
    main()
