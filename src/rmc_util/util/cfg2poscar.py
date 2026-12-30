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
# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

from __future__ import print_function

################################################################################
from typing import Any, Dict, List, Optional, Union, Tuple, Callable, Sequence

import sys
import os
import optparse
import logging
from pathlib import Path

# from numpy import *
import numpy as np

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
    """CFG の型順に対応する VASP 用の元素記号を取り出す。

    文字列はファイル名として開き、開けない場合はカンマ区切りの元素記号として扱う。

    Args:
        element_info: ファイル名、カンマ区切りの文字列、元素記号の列、または None。

    Returns:
        元素記号のリスト。入力が None の場合は None。
    """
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

    vectors_items = []
    for line_entry in lines[14:17]:
        vectors_items.append(line_entry.split()[:3])
    vectors = np.array(vectors_items, dtype=float)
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
    """原子系の RMC_POT CFG を、名前付きの Direct 形式 .vasp に変換する。

    SAE を使わない独立版（noLIB）。CFG の定義ベクトルは半格子なので
    2 倍し、セル中心を原点とする CFG 座標は x / 2 + 0.5 で VASP の
    分率座標にする。CFG の型順と型内の原子順を保って書き出す。

    Args:
        cfg_name: 入力 .cfg の基底名。
        vasp_name: 出力 .vasp の基底名。省略時は cfg_name。
        element_info: 型順の元素記号の列、カンマ区切り文字列、またはファイル名。
            省略時は元素記号行のない VASP4 形式で書く。
        logger: 変換結果を記録するロガー。省略時は標準ロガーを使う。

    Returns:
        書き出しに成功した場合は True、変換中に例外が発生した場合は False。

    Raises:
        SystemExit: 入力 CFG が存在しない場合。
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
        # def readcfg():
        ###############################################
        # comment
        # ntype
        # type
        # natom
        # t1_x,t1_y,t1_z
        # t2_x,t2_y,t2_z
        # t3_x,t3_y,t3_z
        # position

        ###############################################
        ## Open RMC_POT cfg file
        ##
        tmp = open(cfg_name + ".cfg")
        datfile = tmp.read()
        tmp.close()
        datlines = datfile.split("\n")

        ###############################################
        ## Read Header
        ##
        header = datlines[0]
        comment = datlines[1]
        tmp = datlines[2]
        tmp = datlines[3]

        moves = datlines[4]
        saved = datlines[5]
        tmp = datlines[6]

        t = datlines[7].split()
        natom = t[0]

        t = datlines[8].split()
        ntype = t[0]

        nmoles = datlines[9]
        angles = datlines[10]
        tmp = datlines[11]

        tmp = datlines[12]
        tmp = datlines[13]

        ###############################################
        ## Read Lattice Vector
        ##
        v = datlines[14].split()
        t1_x = float(v[0])  # lattice constant/2
        t1_y = float(v[1])
        t1_z = float(v[2])

        v = datlines[15].split()
        t2_x = float(v[0])
        t2_y = float(v[1])
        t2_z = float(v[2])

        v = datlines[16].split()
        t3_x = float(v[0])
        t3_y = float(v[1])
        t3_z = float(v[2])

        tmp = datlines[17]

        ###############################################
        ## Read Atoms
        ##
        lines = 17
        type = np.zeros((int(ntype) + 1))
        for i in range(int(ntype)):
            lines += 1
            n = datlines[lines].split()
            type[i] = n[0]
            lines += 1
            tmp = datlines[lines]
            lines += 1
            tmp = datlines[lines]
            lines += 1
            tmp = datlines[lines]

        ###############################################
        ## Read Internal Coordinate
        ##
        position = np.zeros((int(natom) + 1, 3))
        for i in range(int(natom)):
            lines += 1
            xyz = datlines[lines].split()
            position[i, 0] = xyz[0]
            position[i, 1] = xyz[1]
            position[i, 2] = xyz[2]
        # print position[i,0], position[i,1], position[i,2]

        ###############################################
        ## DATA convert
        ##
        t1_x = t1_x * 2
        t1_y = t1_y * 2
        t1_z = t1_z * 2

        t2_x = t2_x * 2
        t2_y = t2_y * 2
        t2_z = t2_z * 2

        t3_x = t3_x * 2
        t3_y = t3_y * 2
        t3_z = t3_z * 2

        x_offset = 0.5
        y_offset = 0.5
        z_offset = 0.5
        for i in range(int(natom)):
            position[i, 0] = position[i, 0] / 2 + x_offset
            position[i, 1] = position[i, 1] / 2 + y_offset
            position[i, 2] = position[i, 2] / 2 + z_offset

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
        print("  %13.9f %13.9f %13.9f" % (t1_x, t1_y, t1_z), file=vasp)
        print("  %13.9f %13.9f %13.9f" % (t2_x, t2_y, t2_z), file=vasp)
        print("  %13.9f %13.9f %13.9f" % (t3_x, t3_y, t3_z), file=vasp)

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

        for i in range(int(ntype)):
            print(int(type[i]), file=vasp, end=" ")
        print("", file=vasp)
        print("Direct", file=vasp)

        for i in range(int(natom)):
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


def _main() -> None:
    """名前付き CFG を変換する従来のコマンド行を処理する。"""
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


if __name__ == "__main__":
    _main()
