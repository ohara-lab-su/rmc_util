# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Thomas らの柔軟な Na アルミノケイ酸塩骨格を RMC_POT 入力へ変換する。"""

import json
from itertools import combinations
from math import isfinite
from pathlib import Path
from typing import Any, Dict, List, Sequence, Set, Tuple, Union

from networkx import DiGraph, max_flow_min_cost

from rmc_util.rmc_pot_dat_top import RmcPotDatTop
from rmc_util.util.cfg2poscar import read_atomic_cfg_structure
from rmc_util.util.zeolite import ZeoliteCutoffs, build_to_bonds


class ThomasPotential:
    """Thomas らの骨格・Na の係数から調和結合・角度と LJ/Coulomb を用意する。

    原子番号は CFG の1始まり。確認済みの結合表を渡すか、`from_cfg()`
    で指定の距離範囲から周期 T–O 結合を選ぶ。完全架橋、四配位、
    Al–O–Al がなく、Na/Al=1 の骨格を扱う。純シリカ極限も使用できる。

    References:
        Angela Mary Thomas, Shubhadeep Nag, Dileep Kumar Yadav,
        Shrishti Uniyal, Sitharaman Uma, Yashonath Subramanian,
        “A new empirical potential for zeolite with variable Si/Al ratio:
        Simulations vs. experiments,” Microporous and Mesoporous Materials
        300, 110119 (2020). DOI: 10.1016/j.micromeso.2020.110119.
        式 (1)–(4)、Tables 1–2 の結合・角度・非結合係数と酸素型を使う。
        式 (1) の Urey–Bradley 距離項は別途照合が必要なため出力しない。
        RMC_POT Linux v2023.1 の Source/Topology.cpp:1230–1259,
        1391–1416 と Source/FNC_POT.cpp:1867–1882,2019–2049 に沿い、
        係数の 1/2、距離の nm、角度の rad を変換する。
    """

    # Table 2: 電荷 [e]、LJ sigma [Å]、LJ epsilon [kJ/mol]。
    _NONBONDED = {
        "Si": (1.50, 3.92, 2.51),
        "Al": (1.20, 3.92, 2.72),
        "O_Si": (-0.750, 3.15, 0.64),
        "O_Al": (-0.925, 3.15, 0.64),
        "Na": (1.00, 2.43, 0.67),
    }

    # Table 1: 平衡距離 [Å]、式 (1) の係数 [kJ/mol/Å²]。
    _BONDS = {
        "Si": (1.60, 1255.2),
        "Al": (1.70, 928.8),
    }

    # 平衡角 [度]、式 (1) の係数 [kJ/mol/rad²]。
    _ANGLES = {
        "Si": (109.5, 313.8),
        "Al": (109.5, 271.9),
        "O_Si": (149.5, 29.3),
        "O_Al": (149.5, 20.9),
    }

    @staticmethod
    def _validate_elements(elements: Sequence[str]) -> None:
        for element in elements:
            try:
                if not isinstance(element, str):
                    raise ValueError("elements は原子の元素記号を文字列で指定してください。")
            except StopIteration as exc:
                raise RuntimeError("generator raised StopIteration") from exc
        if not {"Si", "O"} <= set(elements) <= {"Si", "Al", "O", "Na"}:
            raise ValueError("Thomas の骨格には Si と O、および任意の Al と Na が必要です。")
        if elements.count("Na") != elements.count("Al"):
            raise ValueError("Thomas の電荷中性条件には Na/Al=1 が必要です。")

    def __init__(
        self,
        elements: Sequence[str],
        bonds: Sequence[Sequence[int]],
    ) -> None:
        """CFG の全原子の元素列と、1始まり原子番号による T–O 結合を受け取る。"""
        self._elements = tuple(elements)
        self._validate_elements(self._elements)

        neighbours: Dict[int, Set[int]] = {}
        for atom_index in range(1, len(elements) + 1):
            neighbours[atom_index] = set()
        for pair in bonds:
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError(f"結合には2つの原子番号が必要です: {pair}")
            i, j = pair
            for atom_index in pair:
                if type(atom_index) is not int or atom_index not in neighbours:
                    raise ValueError(f"結合の原子番号が CFG の範囲外です: {pair}")
            pair_elements = {elements[i - 1], elements[j - 1]}
            if pair_elements not in ({"Si", "O"}, {"Al", "O"}):
                raise ValueError(f"Thomas の結合は Si–O または Al–O です: {pair}")
            if j in neighbours[i]:
                raise ValueError(f"T–O 結合が重複しています: {pair}")
            neighbours[i].add(j)
            neighbours[j].add(i)

        atom_types = dict(enumerate(elements, start=1))
        expected_degree = {"Si": 4, "Al": 4, "O": 2, "Na": 0}
        mismatches = []
        for index, element in enumerate(elements, start=1):
            actual = len(neighbours[index])
            expected = expected_degree[element]
            if actual != expected:
                mismatches.append(f"{index} ({element} {actual}/{expected})")
        if mismatches:
            examples = ", ".join(mismatches[:20])
            raise ValueError(
                f"原子 {len(mismatches)} 個の骨格結合数が不一致です "
                f"(原子番号、元素、実数/必要数): {examples}"
            )

        for index, element in enumerate(elements, start=1):
            if element == "O":
                al_count = 0
                try:
                    for other in neighbours[index]:
                        if elements[other - 1] == "Al":
                            al_count += 1
                except StopIteration as exc:
                    raise RuntimeError("generator raised StopIteration") from exc
                if al_count == 2:
                    raise ValueError(f"Al–O–Al の酸素には Thomas の型がありません: {index}")
                atom_types[index] = "O_Si"
                if al_count == 1:
                    atom_types[index] = "O_Al"

        self._atom_types = atom_types
        self._neighbours = neighbours

    @classmethod
    def make_bonds_from_cfg(
        cls,
        filename: Union[str, Path],
        element_info: Sequence[str],
        *,
        cutoffs: ZeoliteCutoffs,
    ) -> Tuple[List[str], List[Tuple[int, int]]]:
        """周期 T–O 候補から、Thomas の結合表をメモリ上で作る。

        距離範囲内から各 T に4本、各 O に2本、各 O に接続する Al は
        最大1個となるように選ぶ。成立する組合せの中で、原論文の調和結合項
        による距離のずれの費用を最小にする。角度項や非結合項による最適化
        は行わない。同じ費用になる結合表が複数あり得る。v0.1.17 で追加。

        Args:
            filename: 原子系 RMC_POT CFG v3 ファイル。
            element_info: CFG の原子種番号順の元素記号。
            cutoffs: Si–O と Al–O を結合候補とする距離範囲 [Å]。

        Returns:
            CFG 順の全元素と、1始まりの (T, O) 原子番号対。

        Raises:
            ValueError: 組成が対象外、または指定範囲内に条件を満たす結合表がない。
        """
        structure = read_atomic_cfg_structure(filename, element_info)
        elements = []
        for site in structure:
            elements.append(site.specie.symbol)
        cls._validate_elements(elements)
        tetrahedra = []
        oxygens = []
        for site_index, element_symbol in enumerate(elements):
            if element_symbol in cls._BONDS:
                tetrahedra.append(site_index)
            if element_symbol == "O":
                oxygens.append(site_index)
        required = 4 * len(tetrahedra)
        if 2 * len(oxygens) != required:
            raise ValueError(
                f"{filename}: 完全架橋には O が T の2倍必要です "
                f"(T {len(tetrahedra)}, O {len(oxygens)})。"
            )

        graph = DiGraph()
        for index in tetrahedra:
            graph.add_edge("source", index, capacity=4)
        for index in oxygens:
            graph.add_edge(index, "sink", capacity=2)
            graph.add_edge(("Al", index), index, capacity=1)

        candidates = build_to_bonds(structure, cutoffs)
        destinations = []
        for edge in candidates:
            t_index = edge.node_u
            o_index = edge.node_v
            element = elements[t_index]
            length, stiffness = cls._BONDS[element]
            distance = structure.get_distance(t_index, o_index, jimage=edge.shift)
            # NetworkX の最小費用流に、0.001 kJ/mol 単位の整数を渡す。
            cost = round(1000 * stiffness * (distance - length) ** 2)
            destination = o_index
            if element == "Al":
                destination = ("Al", o_index)
            graph.add_edge(t_index, destination, capacity=1, weight=cost)
            destinations.append(destination)

        flow = max_flow_min_cost(graph, "source", "sink")
        count = sum(flow["source"].values())
        if count != required:
            missing = []
            for t_index in tetrahedra:
                if flow["source"][t_index] < 4:
                    missing.append(
                        f"{t_index + 1} ({elements[t_index]} "
                        f"{flow['source'][t_index]}/4)"
                    )
            for o_index in oxygens:
                if flow[o_index]["sink"] < 2:
                    missing.append(f"{o_index + 1} (O {flow[o_index]['sink']}/2)")
            raise ValueError(
                f"{filename}: Si–O {cutoffs.si_o} Å, Al–O {cutoffs.al_o} Å の"
                f"周期 T–O 候補 {len(candidates)} 本から最大 {count}/{required} 本を"
                f"選択できました。原子 {len(missing)} 個で結合が不足しています "
                f"(原子番号、元素、選択数/必要数): {', '.join(missing[:20])}"
            )

        bonds = []
        for edge, destination in zip(candidates, destinations):
            if flow[edge.node_u][destination]:
                bonds.append((edge.node_u + 1, edge.node_v + 1))
        return elements, bonds

    @classmethod
    def from_cfg(
        cls,
        filename: Union[str, Path],
        element_info: Sequence[str],
        *,
        cutoffs: ZeoliteCutoffs,
    ) -> "ThomasPotential":
        """CFG の周期結合表を作り、Thomas の酸素型と電荷を割り当てる。"""
        elements, bonds = cls.make_bonds_from_cfg(
            filename,
            element_info,
            cutoffs=cutoffs,
        )
        return cls(elements, bonds)

    @classmethod
    def from_file(cls, filename: Union[str, Path]) -> "ThomasPotential":
        """JSON の `elements` と `bonds` を読む。座標や出力ファイルは変更しない。"""
        data = json.loads(Path(filename).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not {"elements", "bonds"} <= data.keys():
            raise ValueError("Thomas の JSON には elements と bonds が必要です。")
        if not isinstance(data["elements"], list) or not isinstance(data["bonds"], list):
            raise ValueError("Thomas の JSON の elements と bonds は配列で指定してください。")
        return cls(data["elements"], data["bonds"])

    def make_potential(
        self,
        cfg_name: Union[str, Path],
        *,
        cutoff: float,
        exclusions: int,
        sigma: float,
    ) -> Tuple[RmcPotDatTop, Dict[str, Any]]:
        """調和トポロジーと `set_lj_potential()` の引数をメモリ上で用意する。

        Args:
            cfg_name: CFG と共通の basename。対応する TOP の保存先を指定する。
            cutoff: LJ/Coulomb の打ち切り距離 [Å]。
            exclusions: 化学結合をたどって除外する段数。2は初回比較用の仮定。
            sigma: RMC のポテンシャル全体の正の重みパラメーター。

        Returns:
            まだ保存していない TOP オブジェクトと DAT の LJ 設定引数。
            混合則は Lorentz–Berthelot を用いる近似。UB を含まない。
        """
        try:
            for value in (cutoff, sigma):
                if not isfinite(value) or value <= 0:
                    raise ValueError("cutoff と sigma は有限の正数を指定してください。")
        except StopIteration as exc:
            raise RuntimeError("generator raised StopIteration") from exc
        if type(exclusions) is not int or not 1 <= exclusions <= 3:
            raise ValueError("exclusions は 1～3 の整数を指定してください。")

        target = Path(f"{cfg_name}.top")
        if target.exists():
            raise FileExistsError(f"新規 Thomas 入力の TOP がすでにあります: {target}")

        present_types = set(self._atom_types.values())
        type_rank = {}
        for type_name in self._NONBONDED:
            if type_name in present_types:
                type_rank[type_name] = len(type_rank)
        rmc_indices = sorted(
            self._atom_types,
            key=lambda index: type_rank[self._atom_types[index]],
        )
        serials = {}
        atoms = []
        for serial, index in enumerate(rmc_indices, start=1):
            serials[index] = serial
            name = self._atom_types[index]
            atoms.append(
                {
                    "serial": serial,
                    "rmc_index": index,
                    "atom_type": name,
                    "atom_name": self._elements[index - 1],
                    "charge_group": serial,
                    "charge": self._NONBONDED[name][0],
                }
            )

        bonds = []
        angles = []
        for center, element in enumerate(self._elements, start=1):
            connected = sorted(self._neighbours[center])
            if element in self._BONDS:
                distance, constant = self._BONDS[element]
                for other in connected:
                    bonds.append(
                        {
                            "atom_i": serials[center],
                            "atom_j": serials[other],
                            "equilibrium_nm": distance / 10,
                            "force_constant": constant * 200,
                        }
                    )
            if element == "Na":
                continue
            degrees, constant = self._ANGLES[self._atom_types[center]]
            for left, right in combinations(connected, 2):
                angles.append(
                    {
                        "atom_i": serials[left],
                        "atom_j": serials[center],
                        "atom_k": serials[right],
                        "equilibrium_degree": degrees,
                        "force_constant": constant * 2,
                    }
                )

        topology = RmcPotDatTop(str(target), auto_write=False)
        topology.add_explicit_network_molecule(
            "Thomas",
            atoms,
            exclusions=exclusions,
            bonds=bonds,
            angles=angles,
        )
        topology.validate()
        lj_sigma = []
        lj_epsilon = []
        for type_name in type_rank:
            parameters = self._NONBONDED[type_name]
            lj_sigma.append(parameters[1])
            lj_epsilon.append(parameters[2])
        return topology, {
            "ngr_types": len(type_rank),
            "lj_sigma": tuple(lj_sigma),
            "lj_epsilon": tuple(lj_epsilon),
            "cutoff_vdw": cutoff,
            "sigma_mixing": "arithmetic",
            "overall_sigma": sigma,
        }
