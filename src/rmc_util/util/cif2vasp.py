# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""CIF の結晶構造を分率座標の VASP POSCAR 形式に書き出す。"""

import logging
import re
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from inspect import Parameter, signature
from itertools import zip_longest
from typing import Any, List, Optional, Sequence, Tuple, Union

from pymatgen.core import Structure
from pymatgen.io.cif import CifFile
from pymatgen.io.vasp import Poscar

from rmc_util.util.cfg2poscar import parse_elements


def _cif2vasp_validate_sites(
    input_name: str,
) -> Tuple[int, int, List[Tuple[str, ...]]]:
    """CIF のサイトを検査し、占有率の件数とブロックごとの元素順を返す。"""
    cif = CifFile.from_file(input_name)
    explicit_count = 0
    omitted_count = 0
    block_element_orders = []
    for block_name, block in cif.data.items():
        fields = {}
        for name, value in block.data.items():
            if isinstance(value, str):
                value = [value]
            fields[name.lower()] = value
        labels = fields.get("_atom_site_label", [])
        type_symbols = fields.get("_atom_site_type_symbol", [])
        occupancies = fields.get("_atom_site_occupancy", [])
        coordinates = zip(
            fields.get("_atom_site_fract_x", []),
            fields.get("_atom_site_fract_y", []),
            fields.get("_atom_site_fract_z", []),
        )
        occupied_sites = {}
        element_order = {}
        rows = zip_longest(labels, occupancies, coordinates, type_symbols)
        for index, (label, occupancy, position, type_symbol) in enumerate(rows, 1):
            site = str(index)
            if label:
                site = label
            context = f"{input_name} (data_{block_name}): 原子サイト {site}"
            if position is not None:
                context += f"、分率座標 ({', '.join(position)})"

            if occupancy is not None:
                try:
                    fraction = Decimal(occupancy.partition("(")[0])
                except InvalidOperation as error:
                    raise ValueError(
                        f"{context} の占有率を確認できません ({occupancy})。"
                    ) from error
                if fraction != 1:
                    raise ValueError(f"{context} の占有率が 1 ではありません ({occupancy})。")
                explicit_count += 1
            else:
                omitted_count += 1

            if position is not None:
                # セル境界をまたいで同じ位置にある行も検出する。
                try:
                    values = []
                    for token in position:
                        values.append(Decimal(token.partition("(")[0]))
                    fractional_coordinates = []
                    for coordinate in values:
                        offset = coordinate.to_integral_value(rounding=ROUND_FLOOR)
                        fractional_coordinates.append(coordinate - offset)
                    key = tuple(fractional_coordinates)
                except InvalidOperation as error:
                    raise ValueError(f"{context} を読み取れません。") from error
                if key in occupied_sites:
                    raise ValueError(f"{context} は {occupied_sites[key]} と同じ位置です。")
                occupied_sites[key] = site

                # CIF では型記号がサイトラベルに優先する。
                if type_symbol in (None, ".", "?"):
                    type_symbol = label
                if type_symbol is None:
                    type_symbol = ""
                match = re.match(r"[A-Z][a-z]?", type_symbol)
                if match is None:
                    element_order[""] = None
                else:
                    element = match.group()
                    if element in ("D", "T"):
                        element = "H"
                    element_order[element] = None

        if element_order:
            block_element_orders.append(tuple(element_order))

    return explicit_count, omitted_count, block_element_orders


def cif2vasp(
    cif_name: str,
    vasp_name: Optional[str] = None,
    element_info: Optional[Union[str, Sequence[str]]] = None,
    logger: Optional[Any] = None,
    *,
    sort_elements: bool = False,
) -> bool:
    """CIF の格子と配置を保持して、元素順を揃えた VASP ファイルを書く。

    Args:
        cif_name: 入力の基底名、または `.cif` 付きのファイル名。
        vasp_name: 出力の基底名、または `.vasp` 付きのファイル名。
            省略時は入力と同じディレクトリと基底名を使う。
        element_info: 出力の元素順。元素記号のリスト、カンマ区切り文字列、
            またはその文字列を記したファイル名。省略時は CIF の原子サイトで
            各元素が最初に現れる順を使う。
        logger: ロガー。省略時は標準 logging を使う。
        sort_elements: True の場合は元素記号の英字順で出力する。
            element_info と同時には指定できない。

    Returns:
        保存に成功した場合は True。

    Raises:
        ValueError: 部分占有または同じ位置に複数の原子サイトがあるか、
            元素順を一意に決められないか、指定した元素が構造と一致しない。
            sort_elements と element_info を同時に指定した場合も送出する。

    Notes:
        分率座標の丸めを制御できる pymatgen では丸めを無効にする。
        古い版では pymatgen の既定の丸め設定が適用される。
        出力は元素記号行を持つ VASP 5 形式。CFG が必要な場合は、
        出力の基底名を既存の ``vasp2cfg()`` に渡す。
    """
    if sort_elements and element_info is not None:
        raise ValueError("英字順のソートと元素順の明示指定は併用できません。")

    if logger is None:
        logger = logging.getLogger(__name__)
    if cif_name.endswith(".cif"):
        cif_name = cif_name[:-4]
    if vasp_name is None:
        vasp_name = cif_name

    input_name = f"{cif_name}.cif"
    output_name = vasp_name
    if not output_name.endswith(".vasp"):
        output_name = f"{vasp_name}.vasp"
    explicit_count, omitted_count, block_element_orders = _cif2vasp_validate_sites(
        input_name,
    )
    logger.info(f"Converting {input_name} to {output_name}")
    read_parameters = signature(Structure.from_file).parameters
    accepts_parser_options = False
    for parameter in read_parameters.values():
        if parameter.kind == Parameter.VAR_KEYWORD:
            accepts_parser_options = True
            break
    if accepts_parser_options:
        structure = Structure.from_file(
            input_name,
            primitive=False,
            frac_tolerance=0.0,
        )
    else:
        logger.warning(
            "This pymatgen version uses the default CIF fractional-coordinate rounding."
        )
        structure = Structure.from_file(input_name, primitive=False)
    for site in structure:
        if not site.is_ordered:
            raise ValueError(
                f"{input_name}: 分率座標 {site.frac_coords} の占有率は "
                f"{site.species} です。"
            )

    # 出力する元素順に合わせ、同じ元素の座標を連続させる。
    counts = Counter()
    for site in structure:
        counts[site.specie.symbol] += 1
    elements = set(counts)
    ordered_elements = parse_elements(element_info)
    if sort_elements:
        ordered_elements = sorted(elements)
    elif ordered_elements is None:
        matching_orders = set()
        for order in block_element_orders:
            if set(order) == elements:
                matching_orders.add(order)
        if len(matching_orders) != 1:
            parsed_elements = ", ".join(sorted(elements))
            raise ValueError(
                f"{input_name}: CIF の原子サイトから元素順を一意に決められません。"
                f"読み取った全元素 ({parsed_elements}) の順を明示するか、"
                "英字順のソートを指定してください。"
            )
        ordered_elements = list(matching_orders.pop())
    if len(ordered_elements) != len(elements) or set(ordered_elements) != elements:
        raise ValueError("element_info に CIF の全元素を重複なく指定してください。")

    element_indices = {}
    for index, symbol in enumerate(ordered_elements):
        element_indices[symbol] = index
    ordered_structure = structure.get_sorted_structure(
        key=lambda site: element_indices[site.specie.symbol],
    )
    poscar = Poscar(ordered_structure)
    logger.info(
        f"CIF site occupancy: {explicit_count} explicitly equal to 1; "
        f"{omitted_count} unspecified. All {len(structure)} parsed sites are fully occupied."
    )

    composition_fields = []
    for symbol in ordered_elements:
        try:
            composition_fields.append(f"{symbol}={counts[symbol]}")
        except StopIteration as exc:
            raise RuntimeError("generator raised StopIteration") from exc
    composition = ", ".join(composition_fields)
    logger.info(f"VASP atom counts (output order): {composition}")
    poscar.write_file(output_name, direct=True, vasp4_compatible=False)
    logger.info(f"Wrote {output_name}")
    return True
