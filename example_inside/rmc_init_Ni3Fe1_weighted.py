#!/usr/bin/env python
# K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)
"""Ni3Fe1 LDH の非周期 RMC 初期設定。散乱重みは実験ファイルから読む。

作業ディレクトリに Ni3Fe1_08W_NiFeO_weights.xsq と、
config.cfg_name に対応する CFG を置く。
配布版 rmc.py から使う場合は、このファイルを作業ディレクトリに
rmc_init.py として配置する。config.yml の rmc_bin には NOPER 版を、
element_info には元の POSCAR から CFG に引き継いだ型順を指定する。
この例の CFG と外部散乱重みは Ni、Fe、O 順に対応する。
"""

from typing import Any, Optional

from x_logger import XLogger

from rmc_util.config import Config
from rmc_util.rmc_pot_dat import RmcPotDat


def run_rmc_init(
    config: Config,  # 作業ディレクトリの CFG／DAT の基底名と実行設定。
    rmc_dat: Optional[RmcPotDat] = None,  # 呼び出し側の DAT 編集オブジェクト。
    *,
    logger: Optional[Any] = None,  # 呼び出し側と共有するロガー。
) -> bool:
    """Ni、Fe、O の型順で、6ペアの重みを実験ファイルから読む固定形式 DAT を保存する。

    初期候補は alpha_sheet_Ni75Fe25_R40.cif（Ni 449、Fe 151、O 1194）。
    CIF の座標は幾何中心を原点へ移し、実距離を保って一辺160 Åの箱の
    原子系 CFG v3 に変換する。球半径は40 Å。動径ビン幅は0.1 Å。
    """
    if logger is None:
        logger = XLogger()

    if rmc_dat is None:
        rmc_dat = RmcPotDat(config=config, logger=logger, auto_write=True)

    # ---------------------------------------------------------
    # 固定形式で新規生成する。RMC_POT は実験ファイルの右6列を読む。
    # 既存 DAT があれば .dat.bak_init に退避する。
    rmc_dat.init(
        use_free_format=False,
        prefer_existing=False,
    )
    # ---------------------------------------------------------

    ###################################
    # 固定 DAT の型順は CFG の Ni、Fe、O に従う。
    # 最低原子間距離 [Å] と最大移動幅は初回試行用。
    rmc_dat.set_comment("Ni3Fe1 LDH alpha sheet R40, non-periodic")
    rmc_dat.set_cutoffs(
        [
            # Ni-Ni
            2.5,
            # Ni-Fe
            2.5,
            # Ni-O
            1.8,
            # Fe-Fe
            2.5,
            # Fe-O
            1.8,
            # O-O。
            2.3,
        ],  # Ni-Ni、Ni-Fe、Ni-O、Fe-Fe、Fe-O、O-O。
    )
    rmc_dat.set_maximum_moves([0.01, 0.01, 0.01])
    rmc_dat.set_time_and_save(15, 1)  # 計算15分、保存間隔1分。

    # ************ 非周期設定 ************
    # 数密度は CFG の総原子数と球体積から求める。CFG は変換時に中心合わせ済み。
    rmc_dat.set_sphere_radius(40.0, recentre=False)
    rmc_dat.set_r_spacing(0.1)  # 40 Å / 0.1 Å = 400ビン。
    rmc_dat.set_initial_bin_shift(0)
    rmc_dat.set_xmax_used(0.5)

    ###################################
    # X 線1件。全1065点（Q = 0.20–21.48 Å⁻¹）の S(Q) を使う。
    rmc_dat.set_data_flags([0, 0, 1, 0])
    rmc_dat.set_exp_filename("Ni3Fe1_08W_NiFeO_weights.xsq")
    rmc_dat.set_exp_range(1, 1065)
    rmc_dat.set_scale_factor(1.0)  # S(Q) から1を引く。
    rmc_dat.set_sigma_factor(0.01)  # 残差に使う初回試行用の σ。

    # --- X 線の部分散乱重み ---
    # 列順は Q、S(Q)、Ni–Ni、Ni–Fe、Ni–O、Fe–Fe、Fe–O、O–O。
    # 添付の Ni3Fe1_08W.xsq は重みが3列なので、6列の係数を持つファイルを用意する。
    rmc_dat.set_xray_weights(number_of_types=3)

    # --- 実験曲線の振幅倍率・背景項のフィット ---
    # フィットする項目はコメントを外して True を指定する。呼び出さなければ DAT の設定を使う。
    # rmc_dat.set_amplitude_scaling(False)  # 実験曲線全体に掛ける倍率 a。
    # rmc_dat.set_constant_background(False)  # 加算する定数項 b。
    # rmc_dat.set_linear_background(False)  # 加算する一次項 cQ。
    # rmc_dat.set_quadratic_background(False)  # 加算する二次項 dQ²。

    # この関数で作ったオブジェクトは、設定を揃えてここで DAT を保存する。
    # rmc_dat.write()
    return True
