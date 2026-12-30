#!/usr/bin/env python
"""VASP5 形式の POSCAR を RMC_POT CFG へ変換する。

CFG の型番号は入力 POSCAR の原子数行の順に対応する。
入力 POSCAR には元素記号行が必要。出力 CFG には型番号を記録する。

Usage:
    poscar2cfg.py xxx.vasp bbb    # xxx.vasp → bbb.cfg
    poscar2cfg.py xxx.vasp        # xxx.vasp → xxx.cfg
    poscar2cfg.py xxx             # POSCAR → xxx.cfg
    poscar2cfg.py aaa bbb         # aaa → bbb.cfg
    poscar2cfg.py                 # POSCAR → POSCAR.cfg
"""

import argparse
from itertools import islice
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

        # 既存の読込処理に渡す前に、VASP5 のヘッダーと座標形式を確認する。
        stream = source.open(encoding="utf-8")
        try:
            header = list(islice(stream, 9))
        finally:
            stream.close()
        if len(header) < 6:
            parser.error(f"POSCAR のヘッダーが不足しています: {source}")
        fields = header[5].split()
        missing_element_symbols = True
        for field in fields:
            if not field.isdecimal():
                missing_element_symbols = False
                break
        if missing_element_symbols:
            parser.error(
                f"POSCAR → CFG には元素記号行のある VASP5 形式が必要です: {source}"
            )
        if len(header) < 8:
            parser.error(f"POSCAR のヘッダーが不足しています: {source}")
        mode = header[7].strip().lower()
        if mode.startswith("s"):
            if len(header) < 9:
                parser.error(f"Selective dynamics の次の座標形式行がありません: {source}")
            mode = header[8].strip().lower()
        if not mode.startswith(("d", "c", "k")):
            parser.error(
                f"POSCAR の座標形式に Direct または Cartesian を指定してください: {source}"
            )

        converted = poscar2cfg(cfg_name=cfg_name, poscar_name=poscar_name, logger=logger)
    except ImportError:
        parser.exit(
            1,
            "POSCAR → CFG の変換ライブラリを読み込めません。"
            "この Python の rmc-dft（0.8.0 以上）と vasp-util の導入版を"
            "確認してください。rmc-dft は rmc-util の標準依存です。\n",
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
