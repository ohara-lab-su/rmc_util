#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""古典ポテンシャルのエネルギー表を計算する。"""

from itertools import combinations_with_replacement
from math import exp
from typing import Dict, List, Mapping, Tuple


class ShikPotential:
    """SHIK の Na–Si–Al–O 部分の二体ポテンシャル。

    下記の Sundararaman ら (2019) の式と係数を使い、元素ペアごとの
    エネルギーを距離の点列として先に計算する。その点列を RMC_POT の
    外部二体ポテンシャル表に書き出し、RMC_POT は原子間距離に応じて表を
    線形補間する。酸素電荷は CFG の組成から決まるので、その組成の表を使う。

    LAMMPS の ``shik/wolf`` は、係数と電荷を受け取り、原子間距離ごとに
    同じ形の短距離項と Wolf 型静電項を解析式から直接評価する。この表は
    RMC_POT 用である。カットオフの扱いには実装差があり、LAMMPS 側では
    短距離項をカットオフでゼロになるようにシフトし、設定に応じて平滑化する。
    この実装では短距離項をシフトせずに打ち切る。表の補間もあるため、
    同じ係数を与えても両経路のエネルギーが数値的に一致するとは限らない。

    距離を 0.01 Å 刻みで評価する。最初の点は 0.01 Å、最後は
    Wolf 型静電項の打ち切り距離 10.0 Å。短距離項は 8.0 Å 未満で評価する。
    DAT に SHIK を設定する場合は ``RmcPotDat.set_tabulated_shik_potential()``
    を使う。固定形式は番号 10、自由形式は ``NB-TYPE = TABULATED`` を使う。
    DAT のカットオフを表の終点と揃える。既定の表のまま
    DAT 側だけを 8 Å にすると、8 Å 以上に残る Wolf 項が切り捨てられる。
    Wolf 項の打ち切り距離を変更する場合は、式 (2) の打ち切り距離を
    新しい値にして表を再生成し、DAT に同じ距離を指定する。

    References:
        Siddharth Sundararaman, Liping Huang, Simona Ispas, Walter Kob,
        “New interaction potentials for alkali and alkaline-earth
        aluminosilicate glasses,” The Journal of Chemical Physics 150,
        154505 (2019). DOI: 10.1063/1.5079663.
        https://doi.org/10.1063/1.5079663

        式 (1) の短距離項と式 (2) の Wolf 型静電項を評価する。
        酸素の部分電荷は式 (3) の電荷中性条件を原子数で表して求める。
        陽イオンの部分電荷は表 1、短距離項の係数 A、B、C、D は表 2 の
        Na–Si–Al–O に対応する値を使用する。表 2 直後の説明に従い、
        Na–Al と Si–Al には静電項だけを適用する。8 Å と 10 Å は
        原論文の第2.1節に従い、0.01 Å 刻みはこの表のための設定である。

        同じ著者の “New optimization scheme to obtain interaction
        potentials for oxide glasses,” The Journal of Chemical Physics 148,
        194504 (2018). DOI: 10.1063/1.5023707.
        2019 年論文が引き継いだ Si 電荷と Si–Si、Si–O、O–O の出典。

        D. Wolf, P. Keblinski, S. R. Phillpot, J. Eggebrecht,
        “Exact method for the simulation of Coulombic systems by spherically
        truncated, pairwise r−1 summation,” The Journal of Chemical Physics
        110, 8254–8282 (1999). DOI: 10.1063/1.478738.
        A. Carré, L. Berthier, J. Horbach, S. Ispas, W. Kob,
        “Amorphous silica modeled with truncated and screened Coulomb
        interactions: A molecular dynamics simulation study,” The Journal of
        Chemical Physics 127, 114512 (2007). DOI: 10.1063/1.2777136.
        2019 年論文の式 (2) は、この打ち切り法とシリカへの適用を参照する。

        F. Lodesani et al., “Structural origins of the Mixed Alkali Effect
        in Alkali Aluminosilicate Glasses: Molecular Dynamics Study and its
        Assessment,” Scientific Reports 10, 2906 (2020).
        DOI: 10.1038/s41598-020-59875-7.
        SHIK を含む複数の力場を Na/K アルミノケイ酸塩ガラスの MD で
        比較した独立した適用例。
    """

    cutoff = 10.0  # Wolf 型静電項の打ち切り距離 [Å]
    _SHORT_RANGE_CUTOFF = 8.0
    _RADIAL_STEP = 0.01
    _COULOMB_EV_ANGSTROM = 14.399645478
    _CATION_CHARGES = {"Al": 1.6334, "Na": 0.6018, "Si": 1.7755}

    # DOI: 10.1063/1.5079663。A [eV], B [Å⁻¹], C [eV Å⁶], D [eV Å²⁴]。
    # 元素ペアは辞書順。省略された Al–Na と Al–Si には静電項だけがある。
    _SHORT_RANGE = {
        ("Al", "Al"): (1799.1, 3.6778, 100.0, 16800.0),
        ("Al", "O"): (21740.0, 5.3054, 65.815, 66.0),
        ("Na", "Na"): (1476.9, 3.4075, 0.0, 16800.0),
        ("Na", "O"): (1127566.0, 6.8986, 40.562, 16800.0),
        ("Na", "Si"): (495653.0, 5.4151, 0.0, 16800.0),
        ("O", "O"): (1120.5, 2.8927, 26.132, 16800.0),
        ("O", "Si"): (23108.0, 5.0979, 139.70, 66.0),
        ("Si", "Si"): (2798.0, 4.4073, 0.0, 3423204.0),
    }

    def __init__(self, atom_counts: Mapping[str, int]) -> None:
        """全電荷がゼロになるように酸素の部分電荷を求める。

        Args:
            atom_counts: CFG の組成に対応する Na、Si、Al、O の原子数。

        Raises:
            ValueError: 4元素の正の整数の原子数が指定されていない。
        """
        expected = {*self._CATION_CHARGES, "O"}
        if set(atom_counts) != expected:
            raise ValueError("atom_counts に Al、Na、O、Si の原子数を指定してください。")
        for element, count in atom_counts.items():
            if type(count) is not int or count <= 0:
                raise ValueError(f"{element} の原子数には正の整数を指定してください。")

        charges = dict(self._CATION_CHARGES)
        cation_charges = []
        for element, charge in charges.items():
            try:
                cation_charges.append(atom_counts[element] * charge)
            except StopIteration as exc:
                raise RuntimeError("generator raised StopIteration") from exc
        cation_charge = sum(cation_charges)
        charges["O"] = -cation_charge / atom_counts["O"]
        self._charges = charges

    def make_potential(self) -> Dict[Tuple[str, str], List[Tuple[float, float]]]:
        """原論文の解析式を評価し、SHIK ポテンシャル表を生成する。

        各距離で計算するエネルギーは eV。出力ファイルの数値スケールは
        DAT 側の ``set_tabulated_shik_potential()`` に ``energy_scale`` で指定する。
        ``tabulate()`` はこのメソッドの互換名。

        Returns:
            辞書順に並べた元素記号の組をキーとし、距離とエネルギーの点列を
            値とする辞書。Na–Si–Al–O の同種・異種を合わせて 10 ペア。
        """
        tables = {}
        cutoff = self.cutoff
        short_cutoff_index = round(self._SHORT_RANGE_CUTOFF / self._RADIAL_STEP)
        cutoff_index = round(cutoff / self._RADIAL_STEP)
        for left, right in combinations_with_replacement(sorted(self._charges), 2):
            pair = (left, right)
            a, b, c, d = self._SHORT_RANGE.get(pair, (0.0, 0.0, 0.0, 0.0))
            coulomb = (
                self._COULOMB_EV_ANGSTROM * self._charges[left] * self._charges[right]
            )
            points = []
            for grid_index in range(1, cutoff_index + 1):
                r = grid_index * self._RADIAL_STEP
                energy = coulomb * (1.0 / r - 1.0 / cutoff + (r - cutoff) / cutoff**2)
                if grid_index < short_cutoff_index:
                    energy += a * exp(-b * r) - c / r**6 + d / r**24
                points.append((r, energy))
            tables[pair] = points
        return tables

    # v0.1.13–0.1.14 の呼び出しとの互換名。
    tabulate = make_potential
