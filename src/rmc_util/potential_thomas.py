"""Thomas らの柔軟な Na アルミノケイ酸塩骨格を RMC_POT 入力へ変換する。"""

import json
from itertools import combinations
from math import isfinite
from pathlib import Path
from typing import Any, Sequence

from rmc_util.rmc_pot_dat_top import RmcPotDatTop


class ThomasPotential:
    """Thomas らの骨格・Na の係数から調和結合・角度と LJ/Coulomb を用意する。

    原子番号は CFG の1始まり。周期境界を含む T–O 結合を呼び出し側で
    決定する。型を距離から推定すると初期骨格が変わり得るため、明示された
    結合表を使用する。完全架橋、四配位、Al–O–Al がなく、Na/Al=1 の
    骨格を扱う。純シリカ極限も使用できる。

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

    def __init__(
        self,
        elements: Sequence[str],
        bonds: Sequence[Sequence[int]],
    ) -> None:
        """CFG の全原子の元素列と、1始まり原子番号による T–O 結合を受け取る。"""
        self._elements = tuple(elements)
        if any(not isinstance(element, str) for element in self._elements):
            raise ValueError("elements は原子の元素記号を文字列で指定してください。")
        if not {"Si", "O"} <= set(self._elements) <= {"Si", "Al", "O", "Na"}:
            raise ValueError("Thomas の骨格には Si と O、および任意の Al と Na が必要です。")
        if self._elements.count("Na") != self._elements.count("Al"):
            raise ValueError("Thomas の電荷中性条件には Na/Al=1 が必要です。")

        neighbours: dict[int, set[int]] = {
            index: set() for index in range(1, len(elements) + 1)
        }
        for pair in bonds:
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError(f"結合には2つの原子番号が必要です: {pair}")
            i, j = pair
            if any(type(index) is not int or index not in neighbours for index in pair):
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
        for index, element in enumerate(elements, start=1):
            connected = neighbours[index]
            if len(connected) != expected_degree[element]:
                raise ValueError(
                    f"原子 {index} ({element}) の骨格結合数が "
                    f"{expected_degree[element]} ではありません: {len(connected)}"
                )
            if element == "O":
                al_count = sum(elements[other - 1] == "Al" for other in connected)
                if al_count == 2:
                    raise ValueError(f"Al–O–Al の酸素には Thomas の型がありません: {index}")
                atom_types[index] = "O_Si"
                if al_count == 1:
                    atom_types[index] = "O_Al"

        self._atom_types = atom_types
        self._neighbours = neighbours

    @classmethod
    def from_file(cls, filename: str | Path) -> "ThomasPotential":
        """JSON の `elements` と `bonds` を読む。座標や出力ファイルは変更しない。"""
        data = json.loads(Path(filename).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not {"elements", "bonds"} <= data.keys():
            raise ValueError("Thomas の JSON には elements と bonds が必要です。")
        if not isinstance(data["elements"], list) or not isinstance(data["bonds"], list):
            raise ValueError("Thomas の JSON の elements と bonds は配列で指定してください。")
        return cls(data["elements"], data["bonds"])

    def make_potential(
        self,
        cfg_name: str | Path,
        *,
        cutoff: float,
        exclusions: int,
        sigma: float,
    ) -> tuple[RmcPotDatTop, dict[str, Any]]:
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
        if any(not isfinite(value) or value <= 0 for value in (cutoff, sigma)):
            raise ValueError("cutoff と sigma は有限の正数を指定してください。")
        if type(exclusions) is not int or not 1 <= exclusions <= 3:
            raise ValueError("exclusions は 1～3 の整数を指定してください。")

        target = Path(f"{cfg_name}.top")
        if target.exists():
            raise FileExistsError(f"新規 Thomas 入力の TOP がすでにあります: {target}")

        present_types = set(self._atom_types.values())
        type_order = tuple(name for name in self._NONBONDED if name in present_types)
        type_rank = {name: rank for rank, name in enumerate(type_order)}
        rmc_indices = sorted(
            self._atom_types,
            key=lambda index: type_rank[self._atom_types[index]],
        )
        serials = {index: serial for serial, index in enumerate(rmc_indices, start=1)}
        atoms = []
        for index in rmc_indices:
            name = self._atom_types[index]
            atoms.append(
                {
                    "serial": serials[index],
                    "rmc_index": index,
                    "atom_type": name,
                    "atom_name": self._elements[index - 1],
                    "charge_group": serials[index],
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
        return topology, {
            "ngr_types": len(type_order),
            "lj_sigma": tuple(self._NONBONDED[name][1] for name in type_order),
            "lj_epsilon": tuple(self._NONBONDED[name][2] for name in type_order),
            "cutoff_vdw": cutoff,
            "sigma_mixing": "arithmetic",
            "overall_sigma": sigma,
        }
