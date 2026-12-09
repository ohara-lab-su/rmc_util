#!/usr/bin/env python
# K.NAKADA, kengo.nakada@gmail.com
#
# convert from RMC_POT cfg file to VASP POSCAR file
#
################################################################################
#
# 2018.08.17
#  Python2/3 両対応
#
# 2014.10.08
#    Rvasp2cfg.py に仕様を合わせる
#    --> オプション関係を追加
#
# 2014.10.01
#    1st version
#
################################################################################
from __future__ import print_function

################################################################################
from typing import Any, Dict, List, Optional, Union, Tuple, Callable, Sequence

import sys
import os
import optparse
import logging
from pathlib import Path
from typing import TYPE_CHECKING

# from numpy import *
import numpy as np

if TYPE_CHECKING:
    from pymatgen.core import Structure

try:
    from x_logger import XLogger
except Exception as e:
    log_level = "INFO"
    logging.basicConfig(level=log_level.upper())
    logger = logging.getLogger(__name__)

from typing import Optional, Union, Sequence, List


def parse_elements(
    element_info: Optional[Union[str, Sequence[str]]] = None,
) -> Optional[List[str]]:

    # ----------------------------
    # None の場合
    # ----------------------------
    if element_info is None:
        elements = None
        return elements

    # ----------------------------
    # str の場合
    #   - まずファイルとして open を試す
    #   - 失敗したら文字列として扱う
    # ----------------------------
    if isinstance(element_info, str):
        text = None

        try:
            with open(element_info, "r") as f:
                text = f.read()
        except OSError:
            # ファイルとして開けなければ、そのまま文字列として扱う
            text = element_info

        text = text.strip()
        elements = []

        for token in text.split(","):
            elements.append(token.strip())

        return elements

    # ----------------------------
    # Sequence[str] の場合
    # ----------------------------
    elements = []

    for elem in element_info:
        elements.append(elem)

    return elements


def make_vasp_elements_line(elements: List[str]) -> str:
    line = ""

    for elem in elements:
        line += elem
        line += " "

    line = line.rstrip()

    return line


def _read_cfg_coordinates(
    filename: Union[str, Path],
    *,
    atomic: bool = False,
) -> Tuple[str, List[int], np.ndarray, np.ndarray]:
    """CFG のコメント、型別原子数、格子 [Å] と分率座標を読む。"""
    lines = Path(filename).read_text(encoding="utf-8").splitlines()
    atom_count = int(lines[7].split()[0])
    type_count = int(lines[8].split()[0])
    if atomic:
        if "Version 3 format configuration file" not in lines[0]:
            raise ValueError("原子座標の読み込みには CFG v3 が必要です。")
        if int(lines[9].split()[0]) != 1 or int(lines[10].split()[0]) != 0:
            raise ValueError("1サイト・オイラー角なしの原子系 CFG を指定してください。")
        if atom_count < 1 or type_count < 1:
            raise ValueError("CFG の原子数と原子種数は正である必要があります。")

    vectors = np.array([line.split()[:3] for line in lines[14:17]], dtype=float)
    first_coordinates = 18 + 4 * type_count
    counts = []
    for index in range(18, first_coordinates, 4):
        counts.append(int(lines[index].split()[0]))
        if atomic and int(lines[index + 1].split()[0]) != 1:
            raise ValueError("すべての CFG 型に1つの原子サイトが必要です。")

    coordinates = np.empty((atom_count, 3))
    for index in range(atom_count):
        line = lines[first_coordinates + index].split()
        coordinates[index] = (line[0], line[1], line[2])

    return lines[1], counts, vectors * 2.0, coordinates / 2.0 + 0.5


def read_atomic_cfg_structure(
    filename: Union[str, Path],
    element_info: Sequence[str],
) -> "Structure":
    """原子系 CFG v3 を、型番号順の元素記号から周期構造として読み込む。"""
    from pymatgen.core import Structure

    try:
        _, counts, vectors, coordinates = _read_cfg_coordinates(
            filename,
            atomic=True,
        )
        if isinstance(element_info, str) or len(element_info) != len(counts):
            raise ValueError("element_info に CFG 型順で元素記号を指定してください。")
        if len(set(element_info)) != len(counts):
            raise ValueError("element_info の元素記号が重複しています。")
        if min(counts) <= 0 or sum(counts) != len(coordinates):
            raise ValueError("CFG の型別原子数と全原子数が一致しません。")
        if not np.isfinite(vectors).all() or not np.isfinite(coordinates).all():
            raise ValueError("CFG の格子と座標に有限の数値を指定してください。")

        elements = []
        for element, count in zip(element_info, counts):
            elements.extend([element] * count)
        return Structure(vectors, elements, coordinates)
    except (IndexError, ValueError) as error:
        raise ValueError(f"{filename}: {error}") from error


def cfg2poscar(
    cfg_name: str,
    vasp_name: Optional[str] = None,
    element_info: Optional[Union[str, Sequence[str]]] = None,
    logger: Optional[Any] = None,
) -> bool:
    """
    RMCPOT cfg 形式を poscar 形式にする
    SAE を使わない独立版(noLIB)

    Args:
        cfg_name (str):
        vasp_name (str):
        element_info (str or Sequence[str]):
        logger (Any):
    Returns:
        bool:
    """
    if logger is None:
        logger = logging.getLogger("cfg2poscar")
        # logger = XLogger(logger_name="cfg2poscar")

    if not vasp_name:
        vasp_name = cfg_name

    logger.info(f"INPUT file name : {cfg_name}.cfg")
    logger.info(f"OUTPUT file name: {vasp_name}.vasp")

    if not os.path.exists(cfg_name + ".cfg"):
        sys.exit(cfg_name + ".cfg file not found")

    try:
        comment, counts, vectors, position = _read_cfg_coordinates(cfg_name + ".cfg")

        ###############################################
        ## OUTPUT for VASP
        vasp = open(vasp_name + ".vasp", "w")

        # --------------------------------------------------
        # [ADDED] VASP elements 情報を解釈
        #   element_info は cfg2poscar の引数
        # --------------------------------------------------
        elements = parse_elements(element_info)

        # ***.vasp へ出力
        print(comment, file=vasp)
        print("1.0", file=vasp)
        for vector in vectors:
            print("  %13.9f %13.9f %13.9f" % tuple(vector), file=vasp)

        # ==================================================
        # [ADDED] VASP5 POSCAR elements 行
        #   lattice vectors の直後
        #   elements が None の場合は何も出力しない
        # ==================================================
        if elements is not None:
            print(make_vasp_elements_line(elements), file=vasp)

        ####
        # print >> vasp, " atoms"
        # print(" atoms", file=vasp)
        ####

        for count in counts:
            print(count, file=vasp, end=" ")
        print("", file=vasp)
        print("Direct", file=vasp)

        for i in range(len(position)):
            print(
                " %13.9f %13.9f %13.9f"
                % (position[i, 0], position[i, 1], position[i, 2]),
                file=vasp,
            )

        vasp.close()
    except Exception as e:
        logger.error(e)
        return False
        # sys.exit(1)

    return True


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
    )
    logger_ = logging.getLogger("cfg2poscar")
    # logger_ = XLogger(log_level="info", logger_name="cfg2poscar")

    if len(sys.argv) < 2:
        logger_.error("Usage: python cfg2poscar_nonLIB.py cfg_name [vasp_name]")
        sys.exit(1)

    cfg_name_: str = sys.argv[1]

    # vasp_name
    if len(sys.argv) >= 3:
        vasp_name_: str = sys.argv[2]
    else:
        vasp_name_: str = cfg_name_

    # element_info
    if len(sys.argv) >= 4:
        element_info_ = sys.argv[3]
    else:
        element_info_ = None

    if len(sys.argv) > 4:
        logger_.error("Too many arguments")
        sys.exit(1)

    logger_.info(f"cfg_name  = {cfg_name_}")
    logger_.info(f"vasp_name = {vasp_name_}")
    logger_.info(f"element_info = {element_info_}")

    # element_info = ["Li","P","S"]

    ret = cfg2poscar(
        cfg_name=cfg_name_,
        vasp_name=vasp_name_,
        element_info=element_info_,
        logger=logger_,
    )

    if not ret:
        logger_.error("cfg2poscar failed")
        sys.exit(1)
