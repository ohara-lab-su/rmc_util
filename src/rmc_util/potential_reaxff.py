"""xreac を使って ReaxFF の全系エネルギーを評価する。"""

# modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Sequence, Tuple, Union

import numpy as np

from rmc_util.util.cfg2poscar import read_atomic_cfg_structure

# 内部 API に依存するため、対応版だけでエネルギーモデルを定義する。
try:
    _XREAC_VERSION = version("xreac")
except PackageNotFoundError:
    _XREAC_VERSION = None

if _XREAC_VERSION == "0.10.0":
    from xreac import ForceField
    from xreac.calculator import validate_input
    from xreac.energy import BOND_CUT, EnergyModel
    from xreac.neighbors import replicated_neighbors

    class _ReaxffEnergyModel(EnergyModel):
        """xreac v0.10.0 の components() から呼ぶ、エネルギー専用の結合次数。

        van Duin et al. (2001), DOI: 10.1021/jp004368u, 式 (2)。
        半径の有効条件、補正と打切りは xreac v0.10.0 の
        src/xreac/energy.py:105–165 に合わせる。座標微分には使わない。
        """

        def _bond_orders_raw(self, r, edges, atomic, pair, scale, power):
            """両端の原子半径が正の項だけでべき乗と指数関数を評価する。"""
            radius = self.a[atomic]
            active = (radius[self.i[edges]] > 0) & (radius[self.j[edges]] > 0)
            valid = edges[active]
            values = np.zeros(edges.size)
            ratio = r[valid] / self.p[pair][valid]
            values[active] = np.exp(
                self.p[scale][valid] * ratio ** self.p[power][valid]
            )
            return values

        def bond_orders(self, r):
            """有向近接リストと同じ順に全結合次数、σ、π、ππ を返す。"""
            edges = np.flatnonzero(r <= min(BOND_CUT, self.g[12]))
            cutoff = 0.01 * self.g[29]
            sigma = self._bond_orders_raw(r, edges, "r_s", "r_s", "p_bo1", "p_bo2")
            sigma *= 1 + cutoff
            pi = self._bond_orders_raw(r, edges, "r_pi", "r_p", "p_bo3", "p_bo4")
            pp = self._bond_orders_raw(r, edges, "r_pi_pi", "r_pp", "p_bo5", "p_bo6")
            raw = sigma + pi + pp
            if not np.isfinite(raw).all():
                raise ValueError("Non-finite active ReaxFF bond order")

            keep = raw >= cutoff
            edges = edges[keep]
            order = raw[keep] - cutoff
            f1, correction = self._bond_orders_correction(edges, order)
            order *= correction
            pi = pi[keep] * correction * f1
            pp = pp[keep] * correction * f1

            # 非結合項と QEq には元の全近接リストが必要。
            result = np.zeros((4, r.size))
            result[:, edges] = (order, order - pi - pp, pi, pp)
            result[result < 1e-10] = 0.0
            return tuple(result)

        def _bond_orders_correction(self, edges, order):
            """未補正の配位数から過配位と 1–3 相互作用の補正係数を求める。"""
            i = self.i[edges]
            total = np.bincount(i, weights=order, minlength=self.n)
            over = self.p["ovc"][edges] >= 0.001
            adjacent = self.p["v13cor"][edges] >= 0.001
            corrected = edges[over | adjacent]
            for key in ("p_boc3", "p_boc4", "p_boc5"):
                if not np.isfinite(self.p[key][corrected]).all():
                    raise ValueError(
                        f"Invalid {key} for an active bond-order correction"
                    )

            f1 = np.ones(order.size)
            left = i[over]
            right = self.j[edges[over]]
            valence = self.a["valency"]
            excess = total - valence
            pair_excess = excess[[left, right]]
            f2 = np.exp(-self.g[0] * pair_excess).sum(axis=0)
            mean = np.exp(-self.g[1] * pair_excess).mean(axis=0)
            f3 = -np.log(mean) / self.g[1]
            u = valence[left] + f2
            v = valence[right] + f2
            f1[over] = 0.5 * (u / (u + f3) + v / (v + f3))

            # ここは補正後の配位に使う valency_boc とは異なる。
            selected = edges[adjacent]
            delta = total - self.a["valency_val"]
            strength = self.p["p_boc4"][selected] * order[adjacent] ** 2
            pair_delta = delta[[self.i[selected], self.j[selected]]]
            exponent = (pair_delta - strength) * self.p["p_boc3"][selected]
            factors = 1 / (1 + np.exp(exponent + self.p["p_boc5"][selected]))
            correction = f1.copy()
            correction[adjacent] *= factors.prod(axis=0)
            return f1, correction


class ReaxffPotential:
    """指定した ReaxFF 係数で周期構造を一配置ずつ評価する。

    周期近接リストと結合次数、QEq 電荷を配置ごとに求める。力は計算しない。
    係数ファイルはインスタンス作成時に読み、以後の配置に共用する。
    RMC_POT の DAT、TOP、二体ポテンシャル表は生成しない。

    References:
        Adri C. T. van Duin, Siddharth Dasgupta, Francois Lorant,
        William A. Goddard III, “ReaxFF: A Reactive Force Field for
        Hydrocarbons,” J. Phys. Chem. A 105, 9396–9409 (2001).
        DOI: 10.1021/jp004368u. §2.1、pp. 9397–9398。式 (1) は全エネルギーの
        内訳、式 (2) は未補正の結合次数、式 (3a)–(3f) は結合次数の補正、
        式 (4) は原子価からのずれ、式 (5) は結合エネルギーを示す。
        本実装は xreac の結合次数計算で無効な項を指数評価前に除外し、
        結合エネルギーを含む各項の評価には xreac を使う。

        Anthony K. Rappé, William A. Goddard III,
        “Charge Equilibration for Molecular Dynamics Simulations,”
        J. Phys. Chem. 95, 3358–3363 (1991). DOI: 10.1021/j100161a070.
        電荷平衡の出典。指定した総電荷のもとで xreac が部分電荷を求める。

        xreac v0.10.0 の ForceField.from_file() と内部 API の
        EnergyModel.components() を使用する。
        https://github.com/hsulab/xreac/blob/v0.10.0/src/xreac/energy.py
    """

    def __init__(self, force_field_path: Union[str, Path]) -> None:
        """xreac が読める ReaxFF の係数ファイルから評価器を作る。"""
        if _XREAC_VERSION is None:
            raise ModuleNotFoundError("ReaxFF の評価には xreac 0.10.0 が必要です。")
        if _XREAC_VERSION != "0.10.0":
            raise RuntimeError(f"Expected xreac 0.10.0, found {_XREAC_VERSION}")
        self._force_field = ForceField.from_file(force_field_path)
        self._force_field.validate_model()

    def evaluate(
        self,
        symbols: Sequence[str],
        positions: Union[Sequence[Sequence[float]], np.ndarray],
        cell: Union[Sequence[Sequence[float]], np.ndarray],
        *,
        total_charge: float = 0.0,
    ) -> Tuple[float, np.ndarray]:
        """3方向に周期境界を適用して一配置を評価する。

        Args:
            symbols: 座標行と同じ順の原子ごとの係数ファイル上の元素名。
            positions: N行3列の直交座標 [Å]。
            cell: 格子ベクトルを行に並べた実セル [Å]。
            total_charge: 1セルの総電荷 [e]。

        Returns:
            1セルの全系エネルギー [kcal/mol] と、座標行順の部分電荷 [e]。
            kcal/mol は xreac が返す、原子数で割る前の数値。
        """
        symbols, x = validate_input(symbols, positions, total_charge, cell, pbc=True)
        self._force_field.validate_model(symbols)
        neighbors, _ = replicated_neighbors(
            x,
            self._force_field.general[12],
            cell,
            pbc=True,
        )
        model = _ReaxffEnergyModel(
            self._force_field,
            symbols,
            neighbors,
            cell,
            pbc=True,
            total_charge=total_charge,
        )
        # fixed_charges を指定せず毎回 QEq を解く。座標の逆微分は不要。
        try:
            components, charges = model.components(x)
        except np.linalg.LinAlgError as error:
            raise ValueError("Singular QEq system") from error
        energy = float(components.sum())
        if not np.isfinite(energy) or not np.isfinite(charges).all():
            raise ValueError("Non-finite ReaxFF energy or charges")
        if abs(charges.sum() - total_charge) > 1e-8:
            raise ValueError("QEq charge constraint failed")
        return energy, charges

    def evaluate_cfg(
        self,
        cfg_path: Union[str, Path],
        element_info: Sequence[str],
        *,
        total_charge: float = 0.0,
    ) -> Tuple[float, np.ndarray]:
        """原子系 CFG v3 を読み、型番号順の元素記号を使って評価する。

        Args:
            cfg_path: 1サイト・オイラー角なしの RMC_POT CFG v3。
            element_info: CFG の型番号順に並べた元素記号。
            total_charge: 1セルの総電荷 [e]。

        Returns:
            全系エネルギー [kcal/mol] と CFG の座標行順の部分電荷 [e]。
        """
        structure = read_atomic_cfg_structure(cfg_path, element_info)
        element_symbols = []
        for site in structure:
            element_symbols.append(site.specie.symbol)
        return self.evaluate(
            element_symbols,
            structure.cart_coords,
            structure.lattice.matrix,
            total_charge=total_charge,
        )
