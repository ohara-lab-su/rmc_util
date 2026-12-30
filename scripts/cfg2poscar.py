#!/usr/bin/env python
"""CFG を VASP POSCAR 形式へ変換する。

Usage:
    cfg2poscar.py aaa[.cfg] [Ni,Fe,O]
    cfg2poscar.py config.yml

CFG を直接指定して元素順を省略すると、元素記号行のない POSCAR を出力する。
"""

import argparse
import shutil
from itertools import islice
from pathlib import Path

from pymatgen.core import Element
from x_logger import XLogger
from yaml import YAMLError

from rmc_util.config import Config
from rmc_util.util.cfg2poscar import cfg2poscar, parse_elements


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
    logger = XLogger(log_level="info", logger_name="cfg2poscar")

    if suffix.lower() in (".yml", ".yaml"):
        if element_info is not None:
            parser.error("YAML を使う場合、元素順は設定ファイルに記述してください。")
        try:
            config = Config(args.input_name, logger=logger)
        except (OSError, ValueError, AttributeError, YAMLError) as exc:
            parser.error(f"設定ファイルを読み込めません ({args.input_name}): {exc}")
        cfg_name = config.cfg_name
        element_info = config.element_info

    if not isinstance(cfg_name, str) or not cfg_name.strip() or cfg_name.endswith("/"):
        parser.error("cfg_name には CFG のファイル名を文字列で指定してください。")
    if cfg_name.endswith(".cfg"):
        cfg_name = cfg_name[:-4]

    source = Path(f"{cfg_name}.cfg")
    vasp = Path(f"{cfg_name}.vasp")
    poscar = Path("POSCAR")
    if not source.is_file():
        if cfg_name.lower().endswith((".vasp", ".poscar", ".contcar")):
            parser.error(f"入力には CFG を指定してください: {cfg_name}")
        parser.error(f"入力 CFG が見つからないか、通常ファイルではありません: {source}")

    try:
        for target in (vasp, poscar):
            if target.exists() and not target.is_file():
                parser.error(f"出力先はファイルを指定してください: {target}")
            if target.exists() and target.samefile(source):
                parser.error(f"出力先が入力 CFG と同じファイルです: {target}")

        # 元素を省略したときは、従来どおり元素記号行を出力しない。
        if element_info is not None:
            if not isinstance(element_info, (str, list, tuple)):
                parser.error(
                    "元素順は元素記号の列、カンマ区切り、またはファイル名で指定してください。"
                )
            elements = parse_elements(element_info)
            invalid_elements = not elements
            if not invalid_elements:
                for symbol in elements:
                    if not isinstance(symbol, str) or not Element.is_valid_symbol(
                        symbol
                    ):
                        invalid_elements = True
                        break
            if invalid_elements:
                parser.error(
                    f"元素順を確認してください。CFG 型順の元素記号を指定します: {element_info}"
                )
            stream = source.open(encoding="utf-8")
            try:
                header = list(islice(stream, 9))
            finally:
                stream.close()
            if len(header) < 9 or not header[8].split():
                parser.error(f"入力 CFG に型数の行がありません: {source}")
            type_count = int(header[8].split()[0])
            if len(elements) != type_count:
                parser.error(
                    f"CFG の型数 {type_count} と指定した元素数 {len(elements)} が"
                    f"一致しません: {source}"
                )
            element_info = elements

        if not cfg2poscar(cfg_name=cfg_name, element_info=element_info, logger=logger):
            parser.exit(
                1,
                f"変換に失敗しました。CFG の内容と出力先を確認してください: {source} → {vasp}\n",
            )
        if not poscar.exists() or not poscar.samefile(vasp):
            shutil.copyfile(vasp, poscar)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"CFG → POSCAR に失敗しました ({source} → {vasp}, {poscar}): {exc}\n")
    logger.info(f"Conversion complete: {source} → {vasp}, {poscar}")


if __name__ == "__main__":
    main()
